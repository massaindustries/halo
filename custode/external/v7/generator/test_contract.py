#!/usr/bin/env python3
"""Contract test for the v7 data model: provenance, confidence, twins, validation.

Run:  python test_contract.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from provenance import cell, commits, confidence_for, TWIN_PAIRS  # noqa: E402

DOC = ("# Referral packet\n\n| Field | Entry |\n| --- | --- |\n"
       "| Patient | Elena Marsh |\n| MRN | 4471820 |\n| Payer | Cascade Mutual |\n\n"
       "## Appendix A\n\nWhen the dispensing record and the GP list disagree, the "
       "dispensing record governs. " + ("filler " * 400))


def good_rows():
    a = {
        "id": "v7-intake-000001", "queue": "intake", "template": "T-01",
        "variant": "conflict_resolved",
        "document": DOC, "query": "extract",
        "fields": {
            "mrn": cell("4471820", "verbatim", "| MRN | 4471820 |"),
            "payer": cell("Cascade Mutual", "verbatim", "| Payer | Cascade Mutual |"),
        },
    }
    b = {
        "id": "v7-intake-000002", "queue": "intake", "template": "T-01",
        "variant": "conflict_unresolved", "twin_of": a["id"],
        "document": DOC, "query": "extract",
        "fields": {
            "mrn": cell("4471820", "verbatim", "| MRN | 4471820 |"),
            "payer": cell(None, "conflict_unresolved",
                          "two payers printed, no precedence rule in the appendix"),
        },
    }
    return [a, b]


def expect(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    return 0 if cond else 1


def main() -> int:
    bad = 0
    print("provenance -> confidence")
    bad += expect(confidence_for("verbatim") == 0.97, "verbatim 0.97")
    bad += expect(confidence_for("derived:lb_to_kg") == 0.85, "derived 0.85")
    bad += expect(confidence_for("disambiguated:0/O") == 0.75, "disambiguated 0.75")
    bad += expect(confidence_for("absent") == 0.05, "absent 0.05")
    bad += expect(not commits("conflict_unresolved"), "conflict does not commit")
    bad += expect(commits("verbatim"), "verbatim commits")

    print("cell() refuses contradictions")
    try:
        cell(None, "verbatim")
        bad += expect(False, "verbatim with null must raise")
    except ValueError:
        bad += expect(True, "verbatim with null raises")
    try:
        cell("x", "absent")
        bad += expect(False, "absent with value must raise")
    except ValueError:
        bad += expect(True, "absent with value raises")

    print("twin map is symmetric")
    for a, b in TWIN_PAIRS.items():
        bad += expect(TWIN_PAIRS.get(b) == a, f"{a} <-> {b}")

    print("validate.py on a good pair")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "v7.jsonl")
        with open(path, "w", encoding="utf-8") as fh:
            for r in good_rows():
                fh.write(json.dumps(r) + "\n")
        r = subprocess.run([sys.executable, os.path.join(HERE, "validate.py"),
                            "--corpus", path, "--json"],
                           capture_output=True, text=True)
        out = json.loads(r.stdout) if r.stdout.strip() else {}
        bad += expect(out.get("rows") == 2, "two rows read")
        bad += expect(out.get("dropped_rows") == 0, "no row dropped")
        bad += expect(out.get("twin_problems") == 0, "twin satisfied")

    print()
    print("PASS" if bad == 0 else f"{bad} FAILURES")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
