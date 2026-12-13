#!/usr/bin/env python3
"""Self-test for the `pa` queue builder.

Run from this directory:  python test_pa.py

It builds every variant twice with different seeds, checks each row against
``generator.validate.check_row``, checks the document contract (900+ words, two
tables, an appendix), checks that the document does not print the answer it is asking
for, checks that every committed literal is readable while enums and computed values
carry a written justification, checks the derived count against the arithmetic the
appendix asks for, and checks that the twin pairs share a template and differ only
where the design says they do.
"""

from __future__ import annotations

import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.dirname(HERE)
ROOT = os.path.dirname(GEN)
sys.path.insert(0, ROOT)

from generator.provenance import ABSTAIN, confidence_for  # noqa: E402
from generator.queues import pa  # noqa: E402
from generator.sources import Sources  # noqa: E402
from generator.validate import TYPES, check_row, check_twins  # noqa: E402

BAD = 0
TABLE_SEP = re.compile(r"\|( --- \|)+")
ENUMS = {"decision", "auth_required"}


def expect(cond, msg):
    global BAD
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        BAD += 1


def squash(text):
    return re.sub(r"\s+", " ", str(text)).strip().lower()


def build(src, variant, idx, seed):
    return pa.build(random.Random(seed), src, variant, idx)


def audit(row, src):
    """Every per-row check the assembler makes, returned as a list of problems."""
    problems = list(check_row(row, None))
    doc = row["document"]
    low = squash(doc)
    fields = row["fields"]
    words = len(re.findall(r"\w+", doc))

    if not 900 <= words <= 2200:
        problems.append(f"words={words}")
    if len(TABLE_SEP.findall(doc)) < 2:
        problems.append("fewer than two tables")
    if "## Appendix" not in doc:
        problems.append("no appendix")
    if "CPT" in doc:
        problems.append("document writes CPT")
    if any("CPT" in str(c["value"]) for c in fields.values()):
        problems.append("gold carries CPT")
    if "criteria counted as met" in low:
        problems.append("document prints the counted total")
    for name in ("decision", "missing_criterion"):
        value = fields[name]["value"]
        if value and squash(value) in low:
            problems.append(f"document prints {name}={value}")

    for name, c in fields.items():
        if c["confidence"] != confidence_for(c["provenance"]):
            problems.append(f"{name}:confidence")
        if c["value"] is None:
            if c["provenance"] not in ABSTAIN:
                problems.append(f"{name}:null provenance")
            if len(str(c.get("source", "")).strip()) < 15:
                problems.append(f"{name}:null unjustified")
            continue
        literal = squash(c["value"]) in low
        if name in ENUMS or c["provenance"].startswith("derived"):
            if not literal and len(str(c.get("source", "")).strip()) < 12:
                problems.append(f"{name}:no justification")
        elif not literal:
            problems.append(f"{name}:not grounded")

    if fields["decision"]["value"] not in pa.DECISIONS:
        problems.append("decision outside enum")
    if fields["auth_required"]["value"] not in pa.AUTH_VALUES:
        problems.append("auth_required outside enum")
    if fields["missing_criterion"]["value"] is None:
        problems.append("missing_criterion null")

    case = pa.case_for(int(row["id"].rsplit("-", 1)[1]) // 2, src)
    if fields["criteria_total"]["value"] != len(case["criteria"]):
        problems.append("criteria_total != quoted count")
    for criterion in case["criteria"]:
        if squash(criterion) not in low:
            problems.append("criterion not verbatim")
            break
    code = fields["cpt"]["value"]
    if code is not None and code not in pa._hcpcs(src):
        problems.append(f"cpt {code} not HCPCS")
    return problems, words


def main() -> int:
    src = Sources()
    summary = src.summary()
    print(f"sources: lcd_criteria={summary['lcd_criteria']} "
          f"icd10={summary['icd10']}   queue={pa.QUEUE}")
    print(f"variants: {', '.join(pa.VARIANTS)}")
    print(f"schema types for pa: {TYPES.get('pa')}")

    print("\nevery variant, two seeds")
    for seed in (11, 29):
        for i, variant in enumerate(pa.VARIANTS):
            idx = seed * 1000 + i * 2
            row = build(src, variant, idx, seed)
            problems, words = audit(row, src)
            status = "ok  " if not problems else "FAIL"
            print(f"  {status} {variant:<20s} seed={seed:<3d} idx={idx:<6d} "
                  f"words={words:<5d} {row['template']}")
            for p in problems:
                expect(False, f"{variant}/{seed}: {p}")

    print("\nreproducible, and different cases differ")
    a = build(src, "clean", 500, 7)["document"]
    expect(a == build(src, "clean", 500, 99)["document"],
           "same idx gives the same document whatever the generator seed")
    expect(a != build(src, "clean", 502, 7)["document"],
           "a different idx gives a different document")

    print("\ntwin pairs share a template and pass check_twins")
    pairs = {
        "conflict": ("conflict_resolved", "conflict_unresolved"),
        "glyph": ("disambiguated", "legible_control"),
    }
    for base in (300, 302, 304, 700):
        for name, (left, right) in pairs.items():
            one = build(src, left, base, 5)
            two = build(src, right, base + 1, 6)
            expect(one["template"] == two["template"],
                   f"{name}/{base} template {one['template']} shared")
            problems = check_twins([one, two])
            expect(problems == [], f"{name}/{base} check_twins -> {problems or '[]'}")

    print("\nglyph twin differs by one character, nothing else")
    for base in (300, 302, 700):
        one = build(src, "disambiguated", base, 5)
        two = build(src, "legible_control", base, 6)
        d1, d2 = one["document"], two["document"]
        diffs = [(x, y) for x, y in zip(d1, d2) if x != y]
        expect(len(d1) == len(d2) and len(diffs) == 1,
               f"glyph/{base} one differing character {diffs}")
        expect(one["fields"]["policy_id"]["value"] ==
               two["fields"]["policy_id"]["value"],
               f"glyph/{base} both commit the same policy id")

    print("\nconflict twin differs by the precedence rule only")
    for base in (300, 302, 700):
        one = build(src, "conflict_resolved", base, 5)
        two = build(src, "conflict_unresolved", base + 1, 6)
        text_one = one["document"].splitlines()
        text_two = two["document"].splitlines()
        expect(any("practitioner's note governs" in ln for ln in text_one),
               f"conflict/{base} resolved states the precedence rule")
        expect(not any("practitioner's note governs" in ln for ln in text_two),
               f"conflict/{base} unresolved omits the precedence rule")
        expect(one["fields"]["criteria_met"]["value"] is not None and
               two["fields"]["criteria_met"]["value"] is None,
               f"conflict/{base} the count is committed only where the rule decides it")

    print("\nthe derived count is what the stated arithmetic gives")
    for base in range(0, 40, 2):
        row = build(src, "derived", base, 1)
        case = pa.case_for(base // 2, src)
        n = len(case["criteria"])
        gold = row["fields"]["criteria_met"]["value"]
        if case["derived_kind"] == "ratio":
            ratio = round(case["fev1"] / case["fvc"] * 100, 1)
            want = n if ratio >= 70.0 else n - 1
            expect(gold == want,
                   f"derived/{base} FEV1 {case['fev1']:.2f} / FVC "
                   f"{case['fvc']:.2f} = {ratio}% -> {gold} of {n}")
            expect(f"{case['fev1']:.2f}" in row["document"],
                   f"derived/{base} the raw FEV1 is printed")
        else:
            window = [d for d in case["doc_dates"]
                      if (case["order"] - d).days <= 60]
            expect(gold == len(window),
                   f"derived/{base} {len(window)} entries inside the 60 day window "
                   f"-> {gold} of {n}")
            expect(f"{(case['order'] - case['doc_dates'][case['derived_idx']]).days} "
                   f"days before" in row["document"],
                   f"derived/{base} the stale entry prints its age")
        expect(row["fields"]["criteria_met"]["provenance"].startswith("derived:"),
               f"derived/{base} provenance "
               f"{row['fields']['criteria_met']['provenance']}")

    print("\nthe decision follows the filing standard in Appendix B")
    for base in range(0, 24, 2):
        row = build(src, "clean", base, 3)
        case = pa.case_for(base // 2, src)
        n = len(case["criteria"])
        met = row["fields"]["criteria_met"]["value"]
        want = ("submit" if met == n else
                "submit_with_gap" if n - met == 1 else "do_not_submit")
        expect(row["fields"]["decision"]["value"] == want,
               f"clean/{base} {met} of {n} -> {row['fields']['decision']['value']}")
        expect(want not in row["document"].lower(),
               f"clean/{base} the decision label is not printed")
        gap = row["fields"]["missing_criterion"]["value"]
        expect(gap == pa.NO_GAP if met == n else gap.startswith("CRIT-"),
               f"clean/{base} gap identifier {gap}")

    print("\nabstention lands where the design says")
    absent = build(src, "absent", 10, 1)
    expect(absent["fields"]["policy_id"]["value"] is None,
           "absent withholds the policy identifier")
    expect(absent["fields"]["policy_id"]["provenance"] == "absent",
           "absent carries the absent provenance")
    expect(pa.case_for(10 // 2, src)["lcd"] not in absent["document"],
           "the withheld identifier is nowhere in the absent document")
    expect(absent["fields"]["auth_required"]["value"] == "unknown",
           "absent records the authorization question as unknown")
    unresolved = build(src, "conflict_unresolved", 10, 1)
    expect(unresolved["fields"]["criteria_met"]["value"] is None,
           "unresolved conflict abstains on the count")
    expect(unresolved["fields"]["criteria_met"]["provenance"] ==
           "conflict_unresolved", "unresolved conflict carries its provenance")
    expect(build(src, "disambiguated", 12, 1)["fields"]["policy_id"]["provenance"]
           .startswith("disambiguated:"), "disambiguated carries a 0.75 provenance")

    print("\nall eight variants over twenty seeds: no check fails and no answer is "
          "printed")
    variants = pa.VARIANTS + ["illegible"]
    checked = failures = 0
    for seed in range(20):
        for i, variant in enumerate(variants):
            row = build(src, variant, 20_000 + seed * 100 + i * 2, seed)
            checked += 1
            problems = audit(row, src)[0]
            if problems:
                failures += 1
                expect(False, f"{variant}/seed{seed}: {problems}")
    expect(failures == 0,
           f"{checked} rows ({len(variants)} variants x 20 seeds), "
           f"{failures} failures")

    print()
    print("PASS" if BAD == 0 else f"{BAD} FAILURES")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
