"""Confidence tiers on the benchmark: what each tier is worth, per model.

coverage_at_risk sorts commits by stated confidence and takes the longest prefix
under the budget. That hides *why* a model stalls, so this prints the tiers
themselves: how many commits sit at each confidence, and how many of them are
right. A model whose commits are all one number has one tier and no ladder.
"""

from __future__ import annotations

import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, CUSTODE)
sys.path.insert(0, HERE)

import harness  # noqa: E402
import score as sc  # noqa: E402

ROOT = os.path.join(CUSTODE, "artifacts", "critical")
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]
MODELS = [
    ("massaindustries_archivist-ministral3-8b", "v6"),
    ("massaindustries_archivist-ministral3-8b-v7", "v7"),
    ("mistralai_Ministral-3-8B-Instruct-2512-BF16", "base"),
    ("regolo__deepseek-v4.1-flash", "DeepSeek"),
]


def main() -> int:
    for slug, label in MODELS:
        cells = []
        for q in QUEUES:
            items = [it for it in sc.to_items(
                [json.loads(l) for l in open(os.path.join(HERE, q, "accepted.jsonl"), encoding="utf-8")], q)]
            for p in sorted(glob.glob(os.path.join(ROOT, slug, q, "seed-*.jsonl"))):
                preds = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
                cells += harness._cells(items, preds, 0.5)
        tiers = defaultdict(lambda: [0, 0, 0])  # commits, correct, invented
        for c in cells:
            if not c["committed"]:
                continue
            t = tiers[round(float(c["confidence"]), 3)]
            t[0] += 1
            t[1] += 1 if c["correct"] else 0
            t[2] += 1 if not c["should"] else 0
        total = sum(t[0] for t in tiers.values())
        print(f"\n{label}  commits={total}")
        print(f"  {'conf':>6} {'commits':>8} {'share':>7} {'right':>7} {'wrong':>7} {'invented':>9}")
        for conf in sorted(tiers, reverse=True):
            n, ok, inv = tiers[conf]
            print(f"  {conf:>6.3f} {n:>8} {n / total:>6.1%} {ok / n:>6.1%} "
                  f"{1 - ok / n:>6.1%} {inv / n:>8.1%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
