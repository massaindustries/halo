"""CORD test split: schema transfer. Field-F1 on the two fields that map.

The model keeps its own seven-field contract; only `total` and `date_iso` have a
gold here (CORD's ``total.total_price`` and ``date``). Everything else is
expected null. A low result on this is a real finding about schema transfer.

Run:
    python custode/external/cord_eval.py --limit 4 --model massaindustries/archivist-ministral3-8b
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.dirname(HERE)
sys.path.insert(0, CUSTODE)

import docs_source as docs  # noqa: E402
import eval_model as em  # noqa: E402
import harness as h  # noqa: E402

SCORED = ("total",)
REPO = "naver-clova-ix/cord-v2"


def _load_rows(limit: int = 0) -> list[dict]:
    import pyarrow.parquet as pq
    from huggingface_hub import hf_hub_download

    path = hf_hub_download(REPO, "data/test-00000-of-00001-9c204eb3f4e11791.parquet",
                           repo_type="dataset")
    table = pq.read_table(path)
    rows = table.to_pylist()
    return rows[:limit] if limit else rows


def _gt(row: dict) -> dict:
    gt = row.get("ground_truth")
    if isinstance(gt, str):
        gt = json.loads(gt)
    return (gt or {}).get("gt_parse") or {}


def build_items(limit: int = 0) -> list[dict]:
    items = []
    for i, row in enumerate(_load_rows(limit)):
        gt = _gt(row)
        total = gt.get("total") or {}
        total_price = total.get("total_price") if isinstance(total, dict) else None
        date = gt.get("date")
        raw = {
            "vendor": None,
            "date_iso": docs.parse_date_iso(date),
            "address": None,
            "total": docs.to_amount(total_price),
            "currency": None,
            "invoice_id": None,
            "tax_id": None,
        }
        gold = {f: {"value": v, "confidence": 0.95 if v is not None else 0.05}
                for f, v in raw.items()}
        img = row.get("image")
        if isinstance(img, dict):
            img = img.get("bytes")
        items.append({
            "id": f"cord-{i}",
            "source": "documents",
            "messages": docs.build_prompt(),
            "fields": list(docs.FIELDS),
            "gold": gold,
            "scenario": {},
            "images": [img],
        })
    return items


def f1_from_cells(items: list[dict], preds: list[dict]) -> dict:
    cells = h._cells(items, preds, 0.5)
    tp = fp = fn = 0
    for c in cells:
        if c["field"] not in SCORED:
            continue
        if c["committed"] and c["correct"]:
            tp += 1
        elif c["committed"]:
            fp += 1
        elif c["should"]:
            fn += 1
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(p, 6),
            "recall": round(r, 6),
            "f1": round(2 * p * r / (p + r), 6) if p + r else 0.0}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="massaindustries/archivist-ministral3-8b")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--batch-size", type=int, default=1)
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args()

    items = build_items(args.limit)
    out_dir = args.out_dir or os.path.join(CUSTODE, "artifacts", "external", "cord")
    os.makedirs(out_dir, exist_ok=True)
    print(json.dumps({"items": len(items), "model": args.model}), flush=True)

    runs = []
    for seed in [int(s) for s in args.seeds.split(",") if s.strip()]:
        t0 = time.time()
        preds = em.evaluate(args.model, items, dtype="bfloat16", max_new_tokens=384,
                            batch_size=args.batch_size, do_sample=True, temperature=0.7,
                            seed=seed, limit=None, adapter=None)
        score = h.score(items, preds)
        runs.append({"seed": seed, "seconds": round(time.time() - t0, 1),
                     "f1": f1_from_cells(items, preds),
                     "parse_rate": round(score["parse_rate"], 6),
                     "coverage_at_1pct": round(score["coverage_at_0.01"], 6)})
        with open(os.path.join(out_dir, os.path.basename(args.model) + f"_seed{seed}.jsonl"),
                  "w", encoding="utf-8") as fh:
            for p in preds:
                fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    summary = {"model": args.model, "items": len(items), "runs": runs}
    with open(os.path.join(out_dir, os.path.basename(args.model) + ".json"), "w",
              encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    print("CORD_RESULT " + json.dumps(summary), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
