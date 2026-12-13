#!/usr/bin/env python3
"""Run one model over the manufacturing benchmark, three seeds, one load.

Cases live as one JSON file per case under `cases/<queue>/`. Everything else —
the prompt, the gold shape, the scorer — comes from the files beside this one, so
the run and the gate cannot disagree about what a case means.

  python run_local.py --model massaindustries/archivist-ministral3-8b-v7 \
      --queues po,bom,routing,quality,trace,ship --seeds 0,1,2 --out-root /out
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, CUSTODE)

import harness  # noqa: E402
import prompt as pr  # noqa: E402

QUEUES = list(pr.SCHEMA)


def _slug(name: str) -> str:
    return name.replace("/", "_").replace(":", "__")


def load_cases(queue: str) -> list[dict[str, Any]]:
    out = []
    for p in sorted(glob.glob(os.path.join(HERE, "cases", queue, "*.json"))):
        if os.path.basename(p) == "plan.json":
            continue
        out.append(json.load(open(p, encoding="utf-8")))
    return out


def to_items(queue: str, cases: list[dict], variant: str) -> list[dict]:
    names = list(pr.SCHEMA[queue]["fields"])
    items = []
    for c in cases:
        items.append({
            "id": c["id"],
            "messages": pr.render(queue, c, variant),
            "fields": names,
            "gold": {f: {"value": c["gold"][f]["value"]} for f in names},
            "scenario": {f: c.get("scenario_tag", "") for f in names},
            "source": queue,
        })
    return items


def case_accuracy(items: list[dict], preds: list[dict]) -> float:
    """Share of cases where every field is exact — the strict, human question."""
    cells = harness._cells(items, preds, 0.5)
    by_id: dict[str, list[dict]] = {}
    for c in cells:
        by_id.setdefault(c["id"], []).append(c)
    ok = sum(1 for cs in by_id.values() if all(c["committed"] and c["correct"] for c in cs))
    return ok / max(1, len(by_id))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--queues", default=",".join(QUEUES))
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--variants", default="A")
    ap.add_argument("--out-root", default=os.path.join(HERE, "artifacts"))
    ap.add_argument("--max-new-tokens", type=int, default=768)
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--sample", action="store_true",
                    help="sample (temperature 0.7) instead of greedy. Without this the "
                         "three seeds are byte-identical: eval_model defaults to greedy, "
                         "so --seeds with no --sample buys three copies of one run.")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)

    import eval_model as em

    queues = [q for q in args.queues.split(",") if q]
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    slug = _slug(args.model)
    summary: dict[str, Any] = {"model": args.model, "queues": {}}

    for variant in variants:
        for q in queues:
            cases = load_cases(q)
            if not cases:
                print(f"[skip] {q}: no cases")
                continue
            if args.limit:
                cases = cases[:args.limit]
            items = to_items(q, cases, variant)
            entry = {"cases": len(cases), "seeds": {}}
            for seed in seeds:
                t0 = time.time()
                preds = em.evaluate(args.model, items, max_new_tokens=args.max_new_tokens,
                                    batch_size=args.batch_size, seed=seed,
                                    do_sample=args.sample, temperature=args.temperature)
                out_dir = os.path.join(args.out_root, slug,
                                       q if variant == "A" else f"{q}__{variant}")
                os.makedirs(out_dir, exist_ok=True)
                with open(os.path.join(out_dir, f"seed-{seed}.jsonl"), "w",
                          encoding="utf-8") as fh:
                    for r in preds:
                        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
                res = harness.score(items, preds)
                entry["seeds"][str(seed)] = {
                    "case_correct_rate": round(case_accuracy(items, preds), 4),
                    "coverage_at_0.01": round(res["coverage_at_0.01"], 4),
                    "silent_error_rate": round(res["silent_error_rate"], 4),
                    "seconds": round(time.time() - t0, 1),
                }
                print(f"{variant}/{q} seed {seed}: "
                      f"case {entry['seeds'][str(seed)]['case_correct_rate']:.3f}  "
                      f"cov@1% {res['coverage_at_0.01']:.4f}  "
                      f"silent {res['silent_error_rate']:.3f}", flush=True)
            summary["queues"][q if variant == "A" else f"{q}__{variant}"] = entry

    os.makedirs(os.path.join(args.out_root, slug), exist_ok=True)
    with open(os.path.join(args.out_root, slug, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    print("CUSTODE_RESULT " + json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
