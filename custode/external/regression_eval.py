"""Light regression check: MMLU-200 and ARC-Challenge-200, zero-shot, letter answer.

A small, self-contained substitute for lm-eval-harness that works with a
Mistral3 VLM through the submission's own loader. Base vs adapter, greedy.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.dirname(HERE)
sys.path.insert(0, CUSTODE)

import eval_model as em  # noqa: E402

LETTERS = "ABCD"


def _mmlu(n: int) -> list[dict]:
    from datasets import load_dataset
    ds = load_dataset("cais/mmlu", "all", split="test")
    if n:
        step = max(1, len(ds) // n)
        ds = ds.select(list(range(0, len(ds), step))[:n])
    out = []
    for r in ds:
        q = r["question"]
        choices = r["choices"]
        ans = LETTERS[int(r["answer"])]
        out.append({"id": f"mmlu-{len(out)}", "question": q, "choices": choices,
                    "answer": ans})
    return out


def _arc(n: int) -> list[dict]:
    from datasets import load_dataset
    ds = load_dataset("allenai/ai2_arc", "ARC-Challenge", split="test")
    if n:
        ds = ds.select(range(min(n, len(ds))))
    out = []
    for r in ds:
        labels = r["choices"]["label"]
        texts = r["choices"]["text"]
        out.append({"id": f"arc-{len(out)}", "question": r["question"],
                    "choices": texts, "labels": labels, "answer": r["answerKey"]})
    return out


def _prompt(row: dict) -> str:
    lines = ["Answer the multiple-choice question. Reply with the letter only.",
             "", row["question"], ""]
    labels = row.get("labels") or list(LETTERS[: len(row["choices"])])
    for lab, text in zip(labels, row["choices"]):
        lines.append(f"{lab}) {text}")
    lines += ["", "Answer:"]
    return "\n".join(lines)


def _letter(text: str) -> str | None:
    m = re.search(r"\b([ABCD])\b", text.strip().upper())
    return m.group(1) if m else None


def run(model: str, rows: list[dict], batch: int = 16) -> dict:
    import torch

    mdl, proc = em._load_model(model, "bfloat16")
    tok = getattr(proc, "tokenizer", proc)
    tok.padding_side = "left"

    correct = 0
    outs = []
    t0 = time.time()
    for i in range(0, len(rows), batch):
        chunk = rows[i:i + batch]
        texts = [proc.apply_chat_template(
            [{"role": "user", "content": _prompt(r)}], add_generation_prompt=True,
            tokenize=False) for r in chunk]
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(mdl.device)
        with torch.no_grad():
            gen = mdl.generate(**enc, max_new_tokens=8, do_sample=False)
        new = gen[:, enc["input_ids"].shape[1]:]
        for r, ids in zip(chunk, new):
            txt = tok.decode(ids, skip_special_tokens=True)
            got = _letter(txt)
            ok = got == r["answer"]
            correct += int(ok)
            outs.append({"id": r["id"], "got": got, "want": r["answer"], "text": txt[:40]})
    return {"model": model, "n": len(rows), "correct": correct,
            "accuracy": round(correct / len(rows), 6),
            "seconds": round(time.time() - t0, 1), "samples": outs[:5]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="massaindustries/archivist-ministral3-8b")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    rows = _mmlu(args.n) + _arc(args.n)
    res = run(args.model, rows)
    print("REGRESSION_RESULT " + json.dumps(res), flush=True)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
