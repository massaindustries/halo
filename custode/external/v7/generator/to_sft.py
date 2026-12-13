#!/usr/bin/env python3
"""Turn the v7 corpus into SFT rows in the format the v6 config trains on.

The `prompt` column is the conversation the model actually sees: the same system
prompt and the same schema block the evaluation uses (`external/critical/prompt.py`),
so training and deployment cannot drift. The assistant turn is the gold as the model
must emit it: `{"fields": {name: {"value": ..., "confidence": ...}}}` with the
confidence taken from the provenance table, never from a judgement.

  python to_sft.py --corpus ../data/v7.jsonl --out ../data/v7_sft.jsonl
  python to_sft.py --corpus ../data/v7.jsonl --supplier massaindustries/archivist-sft-v6 \
      --out ../data/v7_sft_mixed.jsonl
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V7 = os.path.dirname(HERE)
CRITICAL = os.path.join(V7, "..", "critical")
sys.path.insert(0, V7)
sys.path.insert(0, os.path.abspath(CRITICAL))

import prompt as pr  # noqa: E402


def answer(row: dict) -> str:
    fields = {}
    for name, cell in row["fields"].items():
        fields[name] = {"value": cell.get("value"),
                        "confidence": round(float(cell.get("confidence", 0.05)), 4)}
    return json.dumps({"fields": fields}, ensure_ascii=False)


def to_row(row: dict) -> dict:
    conv = pr.render(row["queue"], {"document": row["document"], "query": row["query"]})
    conv.append({"role": "assistant", "content": answer(row)})
    return {
        "id": row["id"],
        "queue": row["queue"],
        "variant": row.get("variant"),
        "prompt": conv,
        "images": [],
    }


def load_supplier(repo: str) -> list[dict]:
    from datasets import load_dataset
    ds = load_dataset(repo, split="train")
    out = []
    for r in ds:
        out.append({
            "id": r.get("id") or f"v6-{len(out)}",
            "queue": "supplier",
            "variant": "v6",
            "prompt": r["prompt"],
            "images": r.get("images") or [],
        })
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=os.path.join(V7, "data", "v7.jsonl"))
    ap.add_argument("--out", default=os.path.join(V7, "data", "v7_sft.jsonl"))
    ap.add_argument("--supplier", default="")
    ap.add_argument("--seed", type=int, default=20261212)
    args = ap.parse_args(argv)

    rows = [json.loads(l) for l in open(args.corpus, encoding="utf-8") if l.strip()]
    sft = [to_row(r) for r in rows]
    print(f"v7 rows: {len(sft)}")

    if args.supplier:
        sup = load_supplier(args.supplier)
        print(f"supplier rows: {len(sup)}")
        sft = sft + sup
        random.Random(args.seed).shuffle(sft)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for r in sft:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    # a quick sanity pass on the emitted shape
    import collections
    by_q = collections.Counter(r["queue"] for r in sft)
    bad = 0
    for r in sft:
        conv = r["prompt"]
        if not isinstance(conv, list) or len(conv) < 2:
            bad += 1
            continue
        if conv[-1].get("role") != "assistant":
            bad += 1
            continue
        try:
            obj = json.loads(conv[-1]["content"])
            if "fields" not in obj:
                bad += 1
        except json.JSONDecodeError:
            bad += 1
    print(f"wrote {len(sft)} rows to {args.out}")
    print("by queue:", dict(by_q))
    print("malformed rows:", bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
