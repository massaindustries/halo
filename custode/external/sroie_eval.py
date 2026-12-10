"""SROIE test-split eval: field-F1 + coverage@1%, clean scans, no occlusion.

Reuses the submission's document loader, prompt, scorer and normaliser. The
only change from the training task is that the scan is not blacked out: the
public benchmark asks what the model reads, not whether it refuses.

Run (inside the Halo image, from the repo root):
    python custode/external/sroie_eval.py --model massaindustries/archivist-ministral3-8b --limit 4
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
from mix import _png  # noqa: E402

SCORED = ("vendor", "date_iso", "address", "total")


def build_items(limit: int = 0) -> list[dict]:
    rows = docs.load_rows("test", with_images=True)
    if limit:
        rows = rows[:limit]
    items = []
    for i, row in enumerate(rows):
        gold, causes = docs.gold_for(row.get("words") or [], row.get("entities") or {}, None)
        canvas = docs.render_image(row, [])[0]
        items.append({
            "id": f"sroie-{row['key']}",
            "source": "documents",
            "messages": docs.build_prompt(),
            "fields": list(docs.FIELDS),
            "gold": gold,
            "scenario": causes,
            "images": [_png(canvas)],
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
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(precision, 6),
            "recall": round(recall, 6), "f1": round(f1, 6)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="massaindustries/archivist-ministral3-8b")
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args()

    items = build_items(args.limit)
    out_dir = args.out_dir or os.path.join(CUSTODE, "artifacts", "external", "sroie")
    os.makedirs(out_dir, exist_ok=True)
    print(json.dumps({"items": len(items), "model": args.model}), flush=True)

    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    runs = []
    for seed in seeds:
        t0 = time.time()
        preds = em.evaluate(args.model, items, dtype="bfloat16", max_new_tokens=384,
                            batch_size=16, do_sample=True, temperature=0.7,
                            seed=seed, limit=None, adapter=args.adapter)
        score = h.score(items, preds)
        f1 = f1_from_cells(items, preds)
        runs.append({"seed": seed, "seconds": round(time.time() - t0, 1),
                     "f1": f1, "parse_rate": round(score["parse_rate"], 6),
                     "coverage_at_1pct": round(score["coverage_at_0.01"], 6),
                     "silent_error": round(score["silent_error_rate"], 6)})
        tag = os.path.basename(args.model)
        with open(os.path.join(out_dir, f"{tag}_seed{seed}.jsonl"), "w", encoding="utf-8") as fh:
            for p in preds:
                fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    summary = {"model": args.model, "items": len(items), "runs": runs}
    with open(os.path.join(out_dir, f"{os.path.basename(args.model)}.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    print("SROIE_RESULT " + json.dumps(summary), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
