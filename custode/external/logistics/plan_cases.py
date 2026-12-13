#!/usr/bin/env python3
"""Assign the 300 cases: queue x tag x ordinal, with stable ids.

The order interleaves the tags, so a partial run (a pilot of six, or ten waves)
covers the scenario space instead of producing fifty clean cases first.

  python plan_cases.py            # writes cases/plan.json
"""

from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = json.load(open(os.path.join(HERE, "schema.json"), encoding="utf-8"))
TAXONOMY = json.load(open(os.path.join(HERE, "taxonomy.json"), encoding="utf-8"))

QUEUES = list(SCHEMA["queues"])


def interleave(counts: dict[str, int]) -> list[str]:
    """Round-robin over tags so the first N cover every tag at least once."""
    left = dict(counts)
    out = []
    while sum(left.values()):
        for tag in counts:
            if left[tag] > 0:
                out.append(tag)
                left[tag] -= 1
    return out


def main() -> int:
    plan = []
    for q in QUEUES:
        counts, klass_of = {}, {}
        for klass, spec in TAXONOMY["classes"].items():
            for tag, tspec in spec["tags"].items():
                counts[tag] = tspec["count"]
                klass_of[tag] = klass
        order = interleave(counts)
        assert len(order) == 50, (q, len(order))
        for i, tag in enumerate(order, start=1):
            plan.append({
                "id": f"{q}-{i:04d}",
                "queue": q,
                "scenario_class": klass_of[tag],
                "scenario_tag": tag,
                "path": f"cases/{q}/{q}-{i:04d}.json",
            })
    os.makedirs(os.path.join(HERE, "cases"), exist_ok=True)
    out = os.path.join(HERE, "cases", "plan.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(plan, fh, indent=1)
    print(f"wrote {len(plan)} assignments to {out}")
    by_tag = {}
    for p in plan:
        by_tag[p["scenario_tag"]] = by_tag.get(p["scenario_tag"], 0) + 1
    print("per tag:", by_tag)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
