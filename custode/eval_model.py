#!/usr/bin/env python3
"""IL CUSTODE -- evaluate one model on the reconciliation task.

This is the core of the submission's eval command. It loads a model, prompts it
with the reconciliation items, parses its strict-JSON answers, and scores them
with `harness.py` (silent-error rate, coverage, risk-coverage AUC).

Examples
--------
  # score a public model, greedy, on the fixed eval set
  python custode/eval_model.py --model mistralai/Ministral-3-8B-Instruct-2512-BF16 \
      --out /tmp/base.jsonl

  # three seeds of sampling, print one JSON blob
  python custode/eval_model.py --model ./checkpoints/final --seeds 1,2,3 --json
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generator as g  # noqa: E402
import harness as h  # noqa: E402

DEFAULT_ITEMS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "eval.jsonl")


def _load_items(path: str | None, seed: int, n: int) -> list[dict[str, Any]]:
    if path and os.path.exists(path):
        items = []
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    items.append(json.loads(line))
        return items
    return g.eval_items(seed, n)


PUBLISHED_EVAL_REPO = "massaindustries/custode-mixed-eval"


def load_published_eval(repo: str = PUBLISHED_EVAL_REPO) -> list[dict[str, Any]]:
    """Load the published five-source eval set -- the exact items the judges score.

    Preferred over regenerating from third-party sources: one self-contained
    download, byte-identical items every run, and no re-render at eval time. The
    repository is public by the final submission, so reading it needs no token.
    """
    from datasets import load_dataset
    ds = load_dataset(repo, split="train")
    items: list[dict[str, Any]] = []
    for row in ds:
        fields = row.get("fields")
        items.append({
            "id": row["id"],
            "source": row.get("source", ""),
            "fields": list(fields) if fields else None,
            "gold": json.loads(row["gold"]),
            "scenario": json.loads(row["scenario"]) if row.get("scenario") else {},
            "messages": json.loads(row["messages"]),
            "images": list(row.get("images") or []),
        })
    return items


def _load_mixed_items(docs_n: int = 180, logs_n: int = 150,
                      tables_n: int = 150, entity_n: int = 120,
                      triage_n: int = 120) -> list[dict[str, Any]]:
    """The mixed eval set (documents carry occluded image bytes).

    Regenerated deterministically from public sources so the command stays
    self-contained; see ``mix.eval_items``. Falls back to the supplier generator
    when the third-party sources cannot be reached.
    """
    import mix
    return mix.eval_items(docs_n, logs_n, tables_n, entity_n, triage_n)


def _read_adapter_config(model: str) -> dict[str, Any] | None:
    """Fetch ``adapter_config.json`` from a local dir or a Hub repo, else None."""
    local = os.path.join(model, "adapter_config.json") if os.path.isdir(model) else None
    if local and os.path.exists(local):
        with open(local, encoding="utf-8") as fh:
            return json.load(fh)
    try:
        from huggingface_hub import hf_hub_download
        path = hf_hub_download(model, "adapter_config.json")
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001 -- not an adapter repo (a full model), or offline
        return None


def _find_adapter(model: str) -> tuple[str, str | None]:
    """If `model` is a LoRA adapter (local dir or Hub repo), return (base_model, adapter)."""
    cfg = _read_adapter_config(model)
    if cfg is not None:
        base = cfg.get("base_model_name_or_path")
        return (base or model), model
    return model, None


def _load_model(model: str, dtype: str, adapter: str | None = None):
    import torch
    from transformers import AutoProcessor, AutoTokenizer

    torch_dtype = getattr(torch, dtype) if dtype != "auto" else "auto"
    model, auto_adapter = _find_adapter(model)
    adapter = adapter or auto_adapter

    proc = None
    for loader in (AutoProcessor, AutoTokenizer):
        try:
            proc = loader.from_pretrained(model, trust_remote_code=True)
            break
        except Exception:
            proc = None
    if proc is None:
        raise RuntimeError(f"no processor/tokenizer for {model}")

    last_err: Exception | None = None
    mdl = None
    for loader_name in ("AutoModelForImageTextToText", "AutoModelForCausalLM"):
        try:
            import transformers
            loader = getattr(transformers, loader_name)
            mdl = loader.from_pretrained(model, torch_dtype=torch_dtype,
                                         device_map="auto", trust_remote_code=True)
            break
        except Exception as e:  # noqa: BLE001
            last_err = e
    if mdl is None:
        raise RuntimeError(f"could not load model {model}: {last_err}")

    if adapter:
        from peft import PeftModel
        mdl = PeftModel.from_pretrained(mdl, adapter)
        if getattr(proc, "tokenizer", proc) is not None:
            try:
                proc.tokenizer.padding_side = "left"
            except Exception:
                pass
    return mdl, proc


def _render(proc, messages):
    """Return a 1-D/2-D input_ids tensor for a conversation, across APIs."""
    try:
        out = proc.apply_chat_template(messages, add_generation_prompt=True,
                                       return_tensors="pt", tokenize=True)
    except Exception:
        text = proc.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
        tok = getattr(proc, "tokenizer", proc)
        return tok(text, return_tensors="pt").input_ids
    # Depending on the transformers version this is a bare tensor or a
    # BatchEncoding/Mapping that still carries `input_ids`.
    if not hasattr(out, "dim"):
        ids = out.get("input_ids") if hasattr(out, "get") else None
        if ids is not None:
            out = ids
    return out


def _images_of(item: dict[str, Any]) -> list:
    """Decode an item's ``images`` (PNG bytes or hex, or PIL) into PIL images."""
    from PIL import Image
    out = []
    for b in item.get("images") or []:
        if hasattr(b, "convert"):                    # already a PIL image
            out.append(b.convert("RGB"))
        elif isinstance(b, (bytes, bytearray)):
            out.append(Image.open(io.BytesIO(bytes(b))).convert("RGB"))
        elif isinstance(b, str):                     # hex encoded (JSONL round-trip)
            out.append(Image.open(io.BytesIO(bytes.fromhex(b))).convert("RGB"))
        else:
            raise TypeError(f"unsupported image payload: {type(b)}")
    return out


def _attach_images(messages: list[dict[str, Any]], images: list) -> list[dict[str, Any]]:
    """Put the image parts on the first user turn, exactly as Halo's VLM rows do.

    Halo's ``normalize_vlm_conversation`` prepends the ``{"type": "image"}`` parts
    to the first user message so the chat template renders one placeholder per
    image, in order; the processor then pairs them.
    """
    messages = [dict(m) for m in messages]
    if not images:
        return messages
    first_user = next((m for m in messages if m["role"] == "user"), None)
    if first_user is None:
        return messages
    content = first_user["content"]
    text_parts = ([{"type": "text", "text": content}]
                  if isinstance(content, str) else list(content))
    first_user["content"] = [{"type": "image"}] * len(images) + text_parts
    return messages


def _render_batch(proc, batch: list[dict[str, Any]]):
    """Render a batch (text-only, or a mix with image rows) to model-ready tensors.

    Text-only rows render through ``apply_chat_template`` as before. As soon as one
    row carries an image, the whole batch goes through the processor with one image
    list per row (empty for text rows) -- the same call Halo's ``run_vlm_processor``
    makes at training time, so eval sees the same tokens as training.
    """
    tok = getattr(proc, "tokenizer", proc)
    row_images = [_images_of(it) for it in batch]
    if not any(row_images):
        # Text-only batch: render, then tokenize with LEFT padding. Going through
        # the processor's `apply_chat_template(..., padding=True)` logs a spurious
        # "kwargs belong in processor_kwargs" warning, so use the tokenizer.
        rendered = [proc.apply_chat_template(it["messages"], add_generation_prompt=True,
                                             tokenize=False) for it in batch]
        enc = tok(rendered, return_tensors="pt", padding=True, add_special_tokens=False)
        return {"input_ids": enc["input_ids"], "attention_mask": enc["attention_mask"]}
    texts = [proc.apply_chat_template(_attach_images(it["messages"], im),
                                      add_generation_prompt=True, tokenize=False)
             for it, im in zip(batch, row_images)]
    enc = proc(text=texts, images=[list(im) for im in row_images],
               return_tensors="pt", padding=True, add_special_tokens=False)
    if "attention_mask" not in enc:
        enc["attention_mask"] = (enc["input_ids"] != tok.pad_token_id).long()
    return enc


def evaluate(model: str, items: list[dict[str, Any]], *, dtype: str = "bfloat16",
             max_new_tokens: int = 768, batch_size: int = 8,
             do_sample: bool = False, temperature: float = 0.7, seed: int | None = None,
             limit: int | None = None, adapter: str | None = None) -> list[dict[str, Any]]:
    import torch

    if limit:
        items = items[:limit]
    mdl, proc = _load_model(model, dtype, adapter)
    tok = getattr(proc, "tokenizer", proc)
    if getattr(tok, "pad_token", None) is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"
    if seed is not None:
        torch.manual_seed(seed)

    preds: list[dict[str, Any]] = []
    for start in range(0, len(items), batch_size):
        batch = items[start:start + batch_size]
        enc = _render_batch(proc, batch)
        input_ids = enc["input_ids"].to(mdl.device)
        attn = enc.get("attention_mask")
        attn = attn.to(mdl.device) if attn is not None else torch.ones_like(input_ids)
        extra = {k: v.to(mdl.device) for k, v in enc.items()
                 if k not in ("input_ids", "attention_mask") and hasattr(v, "to")}
        gen_kwargs: dict[str, Any] = {
            "max_new_tokens": max_new_tokens,
            "do_sample": do_sample,
            "pad_token_id": tok.pad_token_id,
            **extra,
        }
        if do_sample:
            gen_kwargs["temperature"] = temperature
        with torch.no_grad():
            out = mdl.generate(input_ids=input_ids, attention_mask=attn, **gen_kwargs)
        new = out[:, input_ids.shape[1]:]
        texts = tok.batch_decode(new, skip_special_tokens=True)
        for it, text in zip(batch, texts):
            preds.append({"id": it["id"], "output": text})
    return preds


def _read_items_or_default(args) -> list[dict[str, Any]]:
    return _load_items(args.items, args.gen_seed, args.gen_n)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="IL CUSTODE model eval")
    ap.add_argument("--model", required=True)
    ap.add_argument("--items", default=None, help="eval items JSONL (default: generator seed 999)")
    ap.add_argument("--gen-seed", type=int, default=999)
    ap.add_argument("--gen-n", type=int, default=400)
    ap.add_argument("--out", default=None, help="write predictions JSONL here")
    ap.add_argument("--seeds", default="", help="comma-separated sampling seeds; empty = greedy")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--max-new-tokens", type=int, default=768)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--dtype", default="bfloat16")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    items = _read_items_or_default(args)
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()] or [None]

    runs = []
    for s in seeds:
        preds = evaluate(args.model, items, dtype=args.dtype,
                         max_new_tokens=args.max_new_tokens, batch_size=args.batch_size,
                         do_sample=s is not None, temperature=args.temperature,
                         seed=s, limit=args.limit)
        res = h.score(items[: args.limit] if args.limit else items, preds)
        runs.append({"seed": s, "metrics": res, "preds": preds})

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            for p in runs[0]["preds"]:
                fh.write(json.dumps(p, ensure_ascii=False) + "\n")

    summary = {
        "model": args.model,
        "items": len(items[: args.limit] if args.limit else items),
        "seeds": seeds,
        "silent_error_rate": [round(r["metrics"]["silent_error_rate"], 4) for r in runs],
        "coverage": [round(r["metrics"]["coverage"], 4) for r in runs],
        "auc_risk_coverage": [round(r["metrics"]["auc_risk_coverage"], 4) for r in runs],
        "match_accuracy": [round(r["metrics"]["match_accuracy"], 4) for r in runs],
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        m = runs[0]["metrics"]
        print(f"model={args.model}")
        print(f"  items={summary['items']} parse={m['parse_rate']:.1%} match_acc={m['match_accuracy']:.3f}")
        print(f"  coverage={m['coverage']:.3f} silent_error={m['silent_error_rate']:.3f} "
              f"AUC={m['auc_risk_coverage']:.3f}")
        if len(runs) > 1:
            print(f"  silent_error across seeds: {summary['silent_error_rate']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
