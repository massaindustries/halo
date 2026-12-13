#!/usr/bin/env python3
"""Near-duplicate check across the accepted corpus.

Agents writing from the same brief tend to converge: same skeleton, same numbers,
same appendix. This measures 10-shingle containment between every pair of accepted
cases and reports pairs above a threshold, so a corpus that is secretly ten
documents repeated fifty times is visible before it reaches a model.

  python dedup.py --artifacts . --threshold 0.25
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
N = 10


def grams(text: str) -> set[str]:
    w = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(w[i:i + N]) for i in range(max(0, len(w) - N + 1))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--threshold", type=float, default=0.25)
    args = ap.parse_args(argv)

    docs = []
    for p in sorted(glob.glob(os.path.join(HERE, "cases", "*", "*.json"))):
        if os.path.basename(p) == "plan.json":
            continue
        c = json.load(open(p, encoding="utf-8"))
        docs.append((c["id"], c["queue"], grams(c["document"])))

    pairs = []
    for (a, qa, ga), (b, qb, gb) in combinations(docs, 2):
        if not ga or not gb:
            continue
        shared = len(ga & gb)
        cont = shared / min(len(ga), len(gb))
        if cont >= args.threshold:
            pairs.append((cont, a, b, qa, qb))

    pairs.sort(reverse=True)
    print(f"cases {len(docs)}  pairs over {args.threshold}: {len(pairs)}")
    for cont, a, b, qa, qb in pairs[:20]:
        print(f"  {cont:.3f}  {a} ~ {b}  ({qa}/{qb})")
    if not pairs:
        print("  none: every pair is below the threshold")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
