#!/usr/bin/env python3
"""Self-test: the gold, scored against itself, must reach STP 1.0.

If an oracle that returns the gold verbatim does not score a perfect case rate,
the normalisers or the scorer disagree with the gate about what a value is, and
every number downstream is suspect. Run this after touching fields.py, gate.py or
score.py.

  python selftest.py                       # every queue that has accepted cases
  python -m pytest selftest.py -q
"""

from __future__ import annotations

import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from score import report  # noqa: E402

QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]


def oracle_preds(cases: list[dict]) -> list[dict]:
    preds = []
    for c in cases:
        fields = {f: {"value": cell["value"], "confidence": 0.99}
                  for f, cell in c["gold"].items()}
        preds.append({"id": c["id"],
                      "output": json.dumps({"fields": fields}, ensure_ascii=False)})
    return preds


def check_queue(queue: str) -> tuple[int, list[str]]:
    path = os.path.join(HERE, queue, "accepted.jsonl")
    if not os.path.exists(path):
        return 0, []
    cases = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    if not cases:
        return 0, []
    res = report(cases, oracle_preds(cases), queue)
    bad = []
    if res["case_correct_rate"] < 1.0:
        for f in res["failures"]:
            bad.append(f"{f['id']}: wrong={f['wrong']} invented={f['invented']} "
                       f"missed={f['missed']}")
    return len(cases), bad


def test_oracle_is_perfect() -> None:
    problems = []
    for q in QUEUES:
        n, bad = check_queue(q)
        if bad:
            problems.append((q, bad))
    assert not problems, problems


if __name__ == "__main__":
    total = 0
    failed = False
    for q in QUEUES:
        n, bad = check_queue(q)
        if not n:
            continue
        total += n
        status = "OK" if not bad else f"{len(bad)} MISMATCH"
        print(f"{q:8s} {n:3d} cases  oracle={status}")
        for line in bad:
            print("   ", line)
            failed = True
    print(f"\n{total} cases checked")
    if failed:
        print("the oracle does not reproduce the gold; fix the normalisers first")
    sys.exit(1 if failed else 0)
