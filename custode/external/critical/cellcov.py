"""Cell-level coverage@1% on the 300-case benchmark, pooled over queues and seeds.

This is the deployment number the writeup quotes: of the cells whose gold carries
a value, the fraction the model can auto-resolve while at most 1% of its commits
are wrong or invented. `harness.coverage_at_risk` defines it; this script just
pools every (queue, seed) of one model into one cell list so the number is over
all 900 case-runs, not averaged per queue.

Writes clinicbench_cellcov.json next to this file.
"""

from __future__ import annotations

import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, CUSTODE)
sys.path.insert(0, HERE)

import harness  # noqa: E402
import score as sc  # noqa: E402

ROOT = os.path.join(CUSTODE, "artifacts", "critical")
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]
DEFAULT_MODELS = [
    ("massaindustries_archivist-ministral3-8b", "Archivist"),
    ("massaindustries_archivist-ministral3-8b-v7", "Archivist v7"),
    ("mistralai_Ministral-3-8B-Instruct-2512-BF16", "base Ministral-3-8B"),
    ("regolo__deepseek-v4.1-flash", "DeepSeek V4.1 Flash"),
]


def models_from(arg: str) -> list[tuple[str, str]]:
    if not arg:
        return DEFAULT_MODELS
    out = []
    for part in arg.split(","):
        slug, _, label = part.partition(":")
        out.append((slug.strip(), (label or slug).strip()))
    return out


def cases_for(q: str) -> list[dict]:
    p = os.path.join(HERE, q, "accepted.jsonl")
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="",
                    help="comma-separated slug[:label]; empty means the fixed list")
    ap.add_argument("--out", default=os.path.join(HERE, "clinicbench_cellcov.json"))
    args = ap.parse_args(argv)

    out = {}
    for slug, label in models_from(args.models):
        if not glob.glob(os.path.join(ROOT, slug, "*", "seed-*.jsonl")):
            print(f"{label:22s} no predictions under {slug}, skipped")
            continue
        cells = []
        seeds = 0
        for q in QUEUES:
            items = {it["id"]: it for it in sc.to_items(cases_for(q), q)}
            for p in sorted(glob.glob(os.path.join(ROOT, slug, q, "seed-*.jsonl"))):
                seeds += 1
                preds = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
                cells += harness._cells(list(items.values()), preds, 0.5)
        pct = harness.coverage_at_risk(cells, 0.01)
        decidable = sum(1 for c in cells if c["should"])
        commits = sum(1 for c in cells if c["committed"])
        wrong = sum(1 for c in cells if c["committed"] and not c["correct"])
        out[label] = {
            "cases": len(cases_for("intake")) * len(QUEUES),
            "case_runs": seeds,
            "cells": len(cells),
            "decidable_cells": decidable,
            "commits": commits,
            "commit_rate": round(commits / decidable, 4),
            "wrong_or_invented_of_commits": round(wrong / commits, 4),
            "coverage_at_0.005": round(harness.coverage_at_risk(cells, 0.005), 4),
            "coverage_at_0.01": round(pct, 4),
            "coverage_at_0.02": round(harness.coverage_at_risk(cells, 0.02), 4),
            "coverage_at_0.05": round(harness.coverage_at_risk(cells, 0.05), 4),
        }
        print(f"{label:22s} cov@1%={pct:.4f}  cells={len(cells)}  "
              f"commits={commits}  wrong/commit={wrong / commits:.4f}")

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
