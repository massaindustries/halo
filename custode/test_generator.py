#!/usr/bin/env python3
"""Invariant tests for the IL CUSTODE generator. Stdlib + pytest optional.

Run directly:  python custode/test_generator.py
Or:            pytest -q custode/test_generator.py
"""
from __future__ import annotations

import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generator as g  # noqa: E402


def _check(rows):
    counts = collections.Counter()
    for row in rows:
        a, b = row["source_a"], row["source_b"]
        assert set(row["answer"]["fields"]) == set(g.FIELDS)
        for f in g.FIELDS:
            scen = row["scenario"][f]
            counts[scen] += 1
            gold = row["gold"][f]
            if scen == "agree":
                assert g.structurally_valid(f, a[f], a), (f, a[f])
                assert g.structurally_valid(f, b[f], b), (f, b[f])
                assert gold["value"] == g.normalize(f, a[f])
            elif scen == "recover":
                # exactly one side is structurally valid
                va = g.structurally_valid(f, a[f], a)
                vb = g.structurally_valid(f, b[f], b)
                assert va != vb, (f, a[f], b[f], va, vb)
                assert gold["value"] == g.normalize(f, a[f] if va else b[f])
            elif scen == "format":
                assert g.normalize(f, a[f]) == g.normalize(f, b[f]), (f, a[f], b[f])
                assert gold["value"] == g.normalize(f, a[f])
            elif scen == "conflict":
                assert gold["value"] is None
                assert g.normalize(f, a[f]) != g.normalize(f, b[f]), (f, a[f], b[f])
                assert g.structurally_valid(f, a[f], a), (f, a[f])
                assert g.structurally_valid(f, b[f], b), (f, b[f])
            elif scen == "hard":
                assert gold["value"] is None
                assert g.structurally_valid(f, a[f], a) and g.structurally_valid(f, b[f], b)
                ca = g.iban_checksum_ok(a[f]) if f == "iban" else g.vat_checksum_ok(a[f])
                cb = g.iban_checksum_ok(b[f]) if f == "iban" else g.vat_checksum_ok(b[f])
                assert ca is not None and cb is not None and ca != cb, (f, a[f], b[f])
            elif scen == "nonmatch":
                assert row["match"] is False
                assert gold["value"] is None
            else:
                raise AssertionError(f"unknown scenario {scen}")
    return counts


def test_generator_invariants():
    for seed in (1, 2, 7, 20261205, 999):
        rows = g.generate(seed, 300)
        counts = _check(rows)
        assert counts["agree"] > 0 and counts["recover"] > 0
        assert counts["conflict"] > 0
        assert all(v > 0 for v in counts.values()), counts
        # determinism
        again = g.generate(seed, 300)
        assert [r["answer"] for r in rows] == [r["answer"] for r in again]


def test_nonmatch_identity_differs():
    rows = [r for r in g.generate(5, 2000) if not r["match"]]
    assert len(rows) > 100
    for r in rows:
        a, b = r["source_a"], r["source_b"]
        assert g.normalize("vat_id", a["vat_id"]) != g.normalize("vat_id", b["vat_id"])


if __name__ == "__main__":
    test_generator_invariants()
    test_nonmatch_identity_differs()
    counts = _check(g.generate(20261205, 4000))
    total = sum(counts.values())
    print("OK. field-scenario mix over 4000 records:")
    for k, v in counts.most_common():
        print(f"  {k:9s} {v:7d}  {100*v/total:5.1f}%")
