#!/usr/bin/env python3
"""What the benchmark still needs, per queue, per scenario tag.

The plan is an intention; `accepted.jsonl` is the truth. This reports the deficit
against the quota so the next batch is chosen by what is actually missing rather
than by the id order.

  python deficit.py            # every queue
  python deficit.py --queue lab
"""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]

QUOTA_COMMON = {
    "clean_narrative": 5, "clean_structured": 5, "clean_multipage": 5,
    "misclassified_document": 3, "lookalike_patient": 3, "missing_page": 2,
    "duplicate_copy": 2, "superseded_document": 2, "nested_fax": 2,
    "handwriting": 2, "unusual_valid_format": 2, "compound": 5,
}
QUOTA_NUMERIC = {
    "ambiguous_unit": 2, "adjacent_digit": 2, "conflicting_sources": 2,
    "absent_field": 2, "similar_id": 2, "non_si_unit": 2,
}
QUOTA_DOCUMENT = {
    "similar_id": 2, "conflicting_sources": 2, "absent_field": 2,
    "ambiguous_field": 2, "stale_metadata": 2, "unlabeled_value": 2,
}

with open(os.path.join(HERE, "taxonomy.json"), encoding="utf-8") as fh:
    CLASS = {k: v["class"] for k, v in json.load(fh)["tags"].items()}


def quota_for(queue: str) -> dict[str, int]:
    extra = QUOTA_DOCUMENT if queue == "intake" else QUOTA_NUMERIC
    return {**QUOTA_COMMON, **extra}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", action="append")
    args = ap.parse_args(argv)

    for q in (args.queue or QUEUES):
        path = os.path.join(HERE, q, "accepted.jsonl")
        have = Counter()
        if os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                if line.strip():
                    have[json.loads(line)["scenario_tag"]] += 1
        quota = quota_for(q)
        total_have, total_quota = sum(have.values()), sum(quota.values())
        print(f"\n== {q}: {total_have}/{total_quota}")
        for tag, need in quota.items():
            got = have.get(tag, 0)
            if got < need:
                print(f"   {tag:24s} {CLASS[tag]:11s} need {need-got:2d}  ({got}/{need})")
        extra = [t for t in have if t not in quota]
        if extra:
            print(f"   !! tags outside the quota: {extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
