#!/usr/bin/env python3
"""Find cases whose gold answers are the same, per queue.

Two documents that ask for the same values are not two measurements: they are one
measurement counted twice, and they distort every per-tag rate. This compares the
normalised gold signature of every accepted case and reports collisions.

  python dedup.py
  python dedup.py --queue medrec
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
sys.path.insert(0, HERE)

import fields as fld  # noqa: E402

QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]


def signature(case: dict) -> tuple:
    return tuple(sorted(
        (f, fld.normalize(f, cell["value"])) for f, cell in case["gold"].items()))


def loose(case: dict) -> tuple:
    """The non-null values only: catches near-duplicates the full signature misses."""
    return tuple(sorted(
        (f, fld.normalize(f, cell["value"])) for f, cell in case["gold"].items()
        if cell["value"] is not None))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", action="append")
    ap.add_argument("--allow-same-values", action="store_true",
                    help="also report signatures that differ only in the null pattern")
    args = ap.parse_args(argv)

    total = 0
    for q in (args.queue or QUEUES):
        path = os.path.join(HERE, q, "accepted.jsonl")
        if not os.path.exists(path):
            continue
        groups: dict[tuple, list[str]] = defaultdict(list)
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            c = json.loads(line)
            groups[signature(c)].append(f"{c['id']} [{c['scenario_tag']}]")
        dupes = {k: v for k, v in groups.items() if len(v) > 1}
        total += len(dupes)
        print(f"== {q}: {sum(len(v) for v in groups.values())} cases, "
              f"{len(dupes)} duplicate gold signature(s)")
        for sig, ids in dupes.items():
            print("   " + "  ==  ".join(ids))
            print("      " + ", ".join(f"{f}={v}" for f, v in sig))

        loose_groups: dict[tuple, list[str]] = defaultdict(list)
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            c = json.loads(line)
            loose_groups[loose(c)].append(f"{c['id']} [{c['scenario_tag']}]")
        near = {k: v for k, v in loose_groups.items() if len(v) > 1}
        total += len(near)
        print(f"   {len(near)} near-duplicate(s) on non-null values")
        for sig, ids in near.items():
            print("   NEAR " + "  ==  ".join(ids))
            print("        " + ", ".join(f"{f}={v}" for f, v in sig))
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
