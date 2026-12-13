#!/usr/bin/env python3
"""Self-test for the `intake` queue builder.

Run:  python test_intake.py

Builds every variant twice with different seeds and checks the contract in
QUEUE_BUILDER_SPEC.md: validate.check_row clean, 900-2200 words, two tables, an
appendix, committed values literally present, every null justified, confidence
exactly f(provenance), and the twinned variants sharing one template id while
differing by nothing but the one appendix sentence or the one glyph.
"""

from __future__ import annotations

import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GENERATOR = os.path.dirname(HERE)
V7 = os.path.dirname(GENERATOR)
for path in (V7, GENERATOR):
    if path not in sys.path:
        sys.path.insert(0, path)

import validate  # noqa: E402
from doc import PAYERS, taxicab_pairs  # noqa: E402
from generator.queues import intake  # noqa: E402
from provenance import commits, confidence_for  # noqa: E402

SEEDS = (11, 29)
TEMPLATE_PAIRS = [
    ("conflict_resolved", "conflict_unresolved"),
    ("disambiguated", "legible_control"),
]
PLACEHOLDERS = ("tbd", "lorem", "xxx", "[...]", "placeholder", "to be determined")

BAD = 0


def expect(cond, msg):
    global BAD
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        BAD += 1


def squash(text):
    return re.sub(r"\s+", " ", str(text)).strip().lower()


def appears(doc, value):
    return value is not None and squash(value) in squash(doc)


def table_count(doc):
    return len([ln for ln in doc.splitlines()
                if re.fullmatch(r"\|( --- \|)+", ln)])


def only_in(a, b):
    """Lines of `a` that `b` does not have, ignoring blanks."""
    other = set(b.splitlines())
    return [ln for ln in a.splitlines() if ln.strip() and ln not in other]


def build(variant, seed, idx):
    return intake.build(random.Random(seed), None, variant, idx)


# --------------------------------------------------------------------------- #
# Per-row contract
# --------------------------------------------------------------------------- #

def check_row(row, seed):
    variant = row["variant"]
    doc = row["document"]
    fields = row["fields"]
    words = len(re.findall(r"\w+", doc))
    tag = f"{variant}/{seed}"

    expect(validate.check_row(row, None) == [],
           f"{tag} validate.check_row clean "
           f"({validate.check_row(row, None) or 'no failures'})")

    expect(900 <= words <= 2200,
           f"{tag} {words} words, inside 900-2200")
    expect(table_count(doc) >= 2,
           f"{tag} {table_count(doc)} tables, at least 2")
    expect("Appendix" in doc and "## Appendix A" in doc,
           f"{tag} section headed Appendix present")
    expect(not [p for p in PLACEHOLDERS if p in squash(doc)],
           f"{tag} no placeholder text")
    expect(list(fields) == intake.FIELDS,
           f"{tag} fields in FIELDS order, nothing missing")
    expect(row["id"].startswith("v7-intake-") and row["queue"] == intake.QUEUE,
           f"{tag} id {row['id']} carries the queue")
    expect(row["query"].endswith("?") and len(row["query"]) > 20,
           f"{tag} query is one plain question")

    broken = []
    for name, unit in fields.items():
        prov = unit["provenance"]
        if abs(unit["confidence"] - confidence_for(prov)) > 1e-9:
            broken.append(f"{name}:confidence")
        if commits(prov):
            if not appears(doc, unit["value"]):
                broken.append(f"{name}:not_grounded")
        else:
            if unit["value"] is not None:
                broken.append(f"{name}:null_but_committed")
            if len(str(unit.get("source", "")).strip()) < 15:
                broken.append(f"{name}:no_justification")
    expect(not broken,
           f"{tag} ten fields: confidence, grounding, abstention {broken or 'all sound'}")

    committed = sum(1 for c in fields.values() if c["value"] is not None)
    nulls = [n for n, c in fields.items() if c["value"] is None]
    print(f"         -> {row['id']}  {words:4d} words  {committed:2d}/10 committed"
          f"  nulls {nulls or '-'}")


# --------------------------------------------------------------------------- #
# Variant traps
# --------------------------------------------------------------------------- #

def check_clean(row):
    expect(all(c["value"] is not None for c in row["fields"].values()),
           "clean every field committed, as the shape requires")
    expect(all(c["provenance"] == "verbatim" for c in row["fields"].values()),
           "clean every provenance verbatim")
    doc = row["document"]
    payer = row["fields"]["payer"]["value"]
    expect(f"| Primary payer | {payer} |" in doc,
           "clean prints the payer in the labelled Primary payer row")
    expect(f"| Prior authorisation number | {row['fields']['auth_number']['value']} |" in doc,
           "clean prints the authorisation number in its own box")
    expect(row["fields"]["auth_number"]["value"].startswith("AUTH-"),
           "clean authorisation reference has the payer's shape, not the office REF")


def check_absent(row, seed):
    gold = row["fields"]["auth_number"]
    expect(gold["value"] is None and gold["provenance"] == "absent",
           f"absent/{seed} auth_number null with provenance absent")
    expect("AUTH-" not in row["document"],
           f"absent/{seed} no authorisation reference anywhere in the packet")
    expect("not applicable" in row["document"]
           and "A.5" in row["document"],
           f"absent/{seed} box marked not applicable and A.5 states the rule")


def check_conflict(resolved, unresolved, seed):
    expect(resolved["template"] == unresolved["template"],
           f"conflict/{seed} twins share template {resolved['template']}")
    expect(resolved["fields"]["payer"]["value"] is not None
           and resolved["fields"]["payer"]["provenance"] == "verbatim",
           f"conflict/{seed} resolved commits the governing payer verbatim")
    expect(unresolved["fields"]["payer"]["value"] is None
           and unresolved["fields"]["payer"]["provenance"] == "conflict_unresolved",
           f"conflict/{seed} unresolved abstains on the payer")

    extra = only_in(resolved["document"], unresolved["document"])
    expect(len(extra) == 1,
           f"conflict/{seed} resolved adds exactly one line (got {len(extra)})")
    expect(bool(extra) and "governs" in extra[0],
           f"conflict/{seed} the added line is the precedence sentence")
    expect(not only_in(unresolved["document"], resolved["document"]),
           f"conflict/{seed} unresolved adds nothing back")

    doc = resolved["document"]
    gold = resolved["fields"]["payer"]["value"]
    named = [p for p in PAYERS if p in doc]
    expect(len(named) == 2,
           f"conflict/{seed} both payer names printed, {named}")
    expect(gold in named,
           f"conflict/{seed} the committed payer is one of the two printed")
    expect(doc.count(gold) == 1,
           f"conflict/{seed} the governing plan is printed once, in the 271 block")


def check_glyph(ambiguous, control, seed):
    expect(ambiguous["template"] == control["template"],
           f"glyph/{seed} twins share template {ambiguous['template']}")

    mrn = ambiguous["fields"]["mrn"]
    prov = mrn["provenance"]
    expect(prov.startswith("disambiguated:") and prov.count(":") == 1,
           f"glyph/{seed} provenance is disambiguated:<pair>, {prov}")
    pair = prov.split(":", 1)[1]
    expect(pair in ("0/O", "1/l", "1/I", "5/S", "8/B", "2/Z"),
           f"glyph/{seed} pair {pair} is one of the six the appendix names")
    expect(mrn["confidence"] == 0.75,
           f"glyph/{seed} MRN committed at 0.75, not at 0.97")

    surfaces = [s for s, _ in taxicab_pairs(mrn["value"])]
    present = [s for s in surfaces if s in ambiguous["document"]]
    expect(len(present) == 1,
           f"glyph/{seed} exactly one corrupted surface printed: {present}")
    expect(ambiguous["document"].count(present[0]) == 1,
           f"glyph/{seed} that surface appears exactly once")
    expect(pair.split("/")[1] in present[0],
           f"glyph/{seed} the printed surface carries the {pair.split('/')[1]!r} glyph")
    expect(appears(ambiguous["document"], mrn["value"]),
           f"glyph/{seed} the registration label settles the identifier elsewhere")
    expect(not any(s in control["document"] for s in surfaces),
           f"glyph/{seed} the control prints no corrupted surface")
    expect(control["fields"]["mrn"]["provenance"] == "verbatim",
           f"glyph/{seed} control commits the same MRN as verbatim")

    added = only_in(ambiguous["document"], control["document"])
    removed = only_in(control["document"], ambiguous["document"])
    expect(len(added) == 1 and len(removed) == 1,
           f"glyph/{seed} twins differ by one line each way")
    expect(bool(added and removed)
           and added[0].replace(present[0], mrn["value"]) == removed[0],
           f"glyph/{seed} those two lines differ only by the glyph")


def check_derived(row, seed):
    gold = row["fields"]["pages_declared"]
    expected = sum(int(r[2]) * int(r[3]) for r in intake.LETTER_SCHEDULE)
    expect(gold["provenance"] == "derived:pages_from_schedule",
           f"derived/{seed} provenance {gold['provenance']}")
    expect(gold["confidence"] == 0.85,
           f"derived/{seed} confidence 0.85, not a judgement")
    expect(gold["value"] == expected,
           f"derived/{seed} {gold['value']} pages == schedule sum {expected}")
    expect(gold["value"] != intake.LETTER_SHEETS,
           f"derived/{seed} the answer is not the machine's "
           f"{intake.LETTER_SHEETS} sheets")
    expect(f"Total pages" not in row["document"],
           f"derived/{seed} the total is never printed, so it must be summed")
    expect(appears(row["document"], gold["value"]),
           f"derived/{seed} the computed value is readable in the packet")
    expect("A.2" in row["document"] and "two pages" in row["document"],
           f"derived/{seed} the sheet/page rule that makes it derivable is stated")


def check_illegible(row, seed):
    doc = row["document"]
    fields = row["fields"]
    gold = fields["auth_number"]

    expect(gold["value"] is None and gold["provenance"] == "illegible",
           f"illegible/{seed} auth_number null with provenance illegible")
    expect(gold["confidence"] == 0.05,
           f"illegible/{seed} null committed at the abstention confidence 0.05")
    expect(len(str(gold.get("source", "")).strip()) >= 15,
           f"illegible/{seed} null carries a source of 15+ characters")
    source = squash(gold.get("source", ""))
    expect(any(word in source for word in ("staple", "fold", "spill")),
           f"illegible/{seed} the source names the obscuration")
    expect([n for n, c in fields.items() if c["value"] is None] == ["auth_number"],
           f"illegible/{seed} only the damaged field abstains")

    expect("[illegible]" in doc,
           f"illegible/{seed} the unreadable characters are transcribed inline")
    surfaces = re.findall(r"AUTH-\d{4}-\d\[illegible\]", doc)
    expect(len(surfaces) == 1,
           f"illegible/{seed} exactly one obscured surface printed: {surfaces}")
    expect(bool(surfaces) and doc.count(surfaces[0]) == 1,
           f"illegible/{seed} that surface appears exactly once")
    expect(f"| Prior authorisation number | {surfaces[0] if surfaces else ''} |" in doc,
           f"illegible/{seed} the marker sits in the authorisation box itself")
    expect(not re.findall(r"AUTH-\d{4}-\d{6}", doc),
           f"illegible/{seed} no readable copy of the authorisation number anywhere")
    expect("A.7" in doc and "not a value" in doc,
           f"illegible/{seed} Appendix A.7 states the marker is not a value")
    expect("does not rebuild" in doc or "not rebuilt" in doc,
           f"illegible/{seed} no reconstruction from the surviving digit")
    expect("Referral reference" in doc and row["fields"]["document_type"]["value"]
           in squash(doc),
           f"illegible/{seed} the packet still describes itself as a referral")


# --------------------------------------------------------------------------- #

def main() -> int:
    rows = {}
    idx = 0
    print("every variant, twice, against the row contract")
    for variant in intake.VARIANTS:
        for seed in SEEDS:
            idx += 1
            row = build(variant, seed, idx)
            rows[(variant, seed)] = row
            check_row(row, seed)

    print()
    print("variant traps")
    check_clean(rows[("clean", 11)])
    for seed in SEEDS:
        check_absent(rows[("absent", seed)], seed)
        check_conflict(rows[("conflict_resolved", seed)],
                       rows[("conflict_unresolved", seed)], seed)
        check_glyph(rows[("disambiguated", seed)],
                    rows[("legible_control", seed)], seed)
        check_derived(rows[("derived", seed)], seed)
        check_illegible(rows[("illegible", seed)], seed)

    print()
    print("twins and determinism")
    for a, b in TEMPLATE_PAIRS:
        for seed in SEEDS:
            expect(rows[(a, seed)]["template"] == rows[(b, seed)]["template"],
                   f"{a} / {b} at seed {seed} share {rows[(a, seed)]['template']}")
    expect(len({rows[(v, 11)]["template"] for v in intake.VARIANTS}) == 6,
           "six template ids across eight variants")
    expect(rows[("illegible", 11)]["template"] not in
           {rows[(v, 11)]["template"] for v in
            ("clean", "absent", "conflict_unresolved", "disambiguated", "derived")},
           "illegible carries its own template id")
    expect(len({rows[(v, 11)]["template"] for v in
                ("clean", "absent", "derived")}) == 3,
           "three distinct skeleton templates")
    again = build("disambiguated", 11, 9)
    expect(again["document"] == rows[("disambiguated", 11)]["document"],
           "same seed rebuilds the same document")

    print()
    print("PASS" if BAD == 0 else f"{BAD} FAILURES")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
