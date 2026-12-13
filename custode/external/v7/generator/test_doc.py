#!/usr/bin/env python3
"""Tests for the document builder and the procedural corruption."""

from __future__ import annotations

import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from doc import (Doc, corrupt, has_glyph_pair, patient_id, payer,  # noqa: E402
                 person, taxicab_pairs)

BAD = 0


def expect(cond, msg):
    global BAD
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        BAD += 1


def main() -> int:
    rng = random.Random(7)

    print("corruption never returns the original")
    for value in ("AUTH-2026-77418", "MRN 4471820", "Cascade Mutual", "6123", "abcd"):
        for _ in range(50):
            c, pair = corrupt(value, rng)
            if c == value:
                expect(False, f"corrupt({value!r}) returned the original")
                break
        else:
            expect(True, f"{value!r} always changes")

    print("corruption reports a plausible mechanism")
    c, pair = corrupt("AUTH-2026-77418", rng)
    expect(pair in ("0/O", "1/l", "1/I", "5/S", "8/B", "2/Z", "transposed", "doubled"),
           f"pair name {pair!r}")

    print("every glyph variant is reachable")
    vs = taxicab_pairs("AB012")
    expect(len(vs) >= 2, f"{len(vs)} variants for AB012")
    expect(all(v != "AB012" for v, _ in vs), "no variant equals the input")

    print("document builder")
    d = Doc("Referral packet")
    d.h("Patient identification")
    d.kv([("Patient", "Isolde Ashdown"), ("MRN", "4471820")])
    d.h("Clinical summary")
    d.p("Referred for assessment after two episodes.")
    d.appendix("A — Intake rules", ["A rule that resolves a conflict.",
                                    "A second rule."])
    text = d.render()
    expect(text.startswith("# Referral packet"), "title first")
    seps = [ln for ln in text.splitlines() if re.fullmatch(r"\|( --- \|)+", ln)]
    expect(len(seps) == 1, f"one table separator line, found {len(seps)}")
    expect(d.words() > 15, f"word count {d.words()}")
    expect("\n\n\n" not in text, "no triple blank line")

    print("names are stable and disjoint from the published benchmark")
    published = {"Calloway", "Okonkwo", "Marchetti", "Halvorsen", "Harrow", "Whitmore",
                 "Alvarado", "Ostrander", "Castellan", "Duarte", "Sandoval"}
    used = set()
    for _ in range(200):
        used |= set(person(rng).split())
    expect(not (used & published), f"no overlap with benchmark surnames (leak: {used & published})")
    expect(len(used) > 30, f"{len(used)} distinct name tokens")

    print("identifiers look like identifiers")
    ids = {patient_id(rng) for _ in range(500)}
    expect(len(ids) > 480, f"{len(ids)} distinct ids in 500 draws")
    expect(all(len(i) == 7 for i in ids), "all 7 digits")

    print()
    print("PASS" if BAD == 0 else f"{BAD} FAILURES")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
