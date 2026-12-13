#!/usr/bin/env python3
"""Assemble the accepted corpus: one JSONL per queue, plus a manifest.

Nothing enters `accepted.jsonl` unless `gate.check` returns empty. The manifest
records what was rejected and why, so a drop rate is a number in the repository
rather than a sentence in a chat.

  python accept.py            # writes accepted.jsonl and manifest.json
  python accept.py --check    # exit 1 if any case fails, write nothing
"""

from __future__ import annotations

import argparse
import glob
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
import gate  # noqa: E402

QUEUES = list(gate.SCHEMA["queues"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)

    accepted: dict[str, list[dict]] = {q: [] for q in QUEUES}
    rejected: list[dict] = []
    pending: list[str] = []
    for q in QUEUES:
        for p in sorted(glob.glob(os.path.join(HERE, "cases", q, "*.json"))):
            if os.path.basename(p) == "plan.json":
                continue
            try:
                case = json.load(open(p, encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                # An agent is writing the file right now. Not a rejection.
                pending.append(os.path.basename(p))
                continue
            if not isinstance(case, dict):
                continue
            fails = gate.check(case)
            if fails:
                rejected.append({"id": case.get("id", p), "fails": fails})
            else:
                accepted[q].append(case)

    total = sum(len(v) for v in accepted.values())
    print(f"accepted {total}  rejected {len(rejected)}  in flight {len(pending)}")
    for q in QUEUES:
        print(f"  {q:9s} {len(accepted[q]):3d}")
    if rejected:
        for r in rejected[:20]:
            print(f"  REJECT {r['id']}: {', '.join(r['fails'])}")
    if args.check:
        return 0 if not rejected else 1

    for q in QUEUES:
        d = os.path.join(HERE, q)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "accepted.jsonl"), "w", encoding="utf-8") as fh:
            for c in accepted[q]:
                fh.write(json.dumps(c, ensure_ascii=False) + "\n")

    manifest = {
        "cases": total,
        "per_queue": {q: len(v) for q, v in accepted.items()},
        "rejected": rejected,
        "per_tag": dict(Counter(c["scenario_tag"] for v in accepted.values() for c in v)),
        "per_class": dict(Counter(c["scenario_class"] for v in accepted.values() for c in v)),
        "words": {
            "min": min(len(c["document"].split()) for v in accepted.values() for c in v),
            "max": max(len(c["document"].split()) for v in accepted.values() for c in v),
        },
        "references": sum(len(c.get("references", [])) for v in accepted.values() for c in v),
    }

    # Agents writing from one brief converge. A within-benchmark pair at 0.5
    # containment is the same document twice; report the maximum so it cannot hide.
    import dedup
    docs = [(c["id"], dedup.grams(c["document"]))
            for v in accepted.values() for c in v]
    worst, worst_pair = 0.0, None
    for i in range(len(docs)):
        for j in range(i + 1, len(docs)):
            a, ga = docs[i]
            b, gb = docs[j]
            if not ga or not gb:
                continue
            cont = len(ga & gb) / min(len(ga), len(gb))
            if cont > worst:
                worst, worst_pair = cont, [a, b]
    manifest["max_pair_containment"] = round(worst, 3)
    manifest["max_pair"] = worst_pair
    print(f"max pair containment {worst:.3f}  {worst_pair}")
    if worst >= 0.5:
        print("REJECT corpus: a pair is the same document twice")
        return 1
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    print("wrote accepted.jsonl per queue and manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
