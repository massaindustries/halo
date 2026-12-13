#!/usr/bin/env python3
"""Self-test for the medrec queue builder.

Run from this directory::

    python test_medrec.py

The module is imported through a package alias because the builder uses relative
imports (``from ..doc import ...``) and this file is run as a script.
"""

from __future__ import annotations

import os
import random
import re
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.dirname(HERE)
ROOT = os.path.dirname(GEN)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

_pkg = types.ModuleType("v7gen")
_pkg.__path__ = [GEN]
sys.modules.setdefault("v7gen", _pkg)

_qpkg = types.ModuleType("v7gen.queues")
_qpkg.__path__ = [HERE]
sys.modules.setdefault("v7gen.queues", _qpkg)

from v7gen.queues import medrec                                        # noqa: E402
from v7gen.provenance import TWIN_PAIRS, confidence_for                # noqa: E402
from v7gen.sources import Sources                                      # noqa: E402
from v7gen import validate                                             # noqa: E402

BAD = 0


def expect(cond, msg):
    global BAD
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        BAD += 1
    return cond


def build_block(src, base):
    """One case: every variant of the same block of eight indices."""
    rows = {}
    for variant in medrec.VARIANTS:
        idx = base + medrec.VARIANTS.index(variant)
        rows[variant] = medrec.build(random.Random(7000 + idx), src, variant, idx)
    # The derived twin is no longer in provenance.TWIN_PAIRS, but the builder still
    # accepts it; it shares the derived row's index and therefore its case.
    d_idx = base + medrec.VARIANTS.index("derived")
    rows["verbatim_control"] = medrec.build(
        random.Random(7000 + d_idx), src, "verbatim_control", d_idx)
    return rows


def tables(doc):
    return len([ln for ln in doc.splitlines() if re.fullmatch(r"\|( --- \|)+", ln)])


def check_row(row):
    """Every assertion for one row; prints one line, or the failing checks."""
    global BAD
    variant = row["variant"]
    doc = row["document"]
    fields = row["fields"]
    checks = []

    def ck(cond, msg):
        checks.append(cond)
        if not cond:
            print("  FAIL " + msg)
            BAD += 1
        return cond

    ck(validate.check_row(row, None) == [],
       f"{variant}: validate.check_row -> []")
    ck(len(doc.split()) >= 900, f"{variant}: {len(doc.split())} words")
    ck(len(doc.split()) <= 2200, f"{variant}: over 2200 words")
    ck(tables(doc) >= 2, f"{variant}: {tables(doc)} tables")
    ck("## Appendix" in doc, f"{variant}: appendix present")
    ck(not re.search(r"TBD|lorem ipsum|\[\.\.\.\]", doc),
       f"{variant}: placeholder text")
    ck(set(fields) == set(medrec.FIELDS), f"{variant}: all fields present")

    for name, c in fields.items():
        prov = c["provenance"]
        ck(abs(c["confidence"] - confidence_for(prov)) < 1e-9,
           f"{variant}: {name} confidence != f({prov})")
        if c["value"] is None:
            ck(len(str(c.get("source", "")).strip()) >= 15,
               f"{variant}: {name} null not justified")
        else:
            ck(validate._appears(doc, c["value"]), f"{variant}: {name} ungrounded")

    ck(fields["discrepancy_type"]["value"] in medrec.DISCREPANCY_TYPES,
       f"{variant}: discrepancy_type outside the enum")
    ck(fields["discrepancy_severity"]["value"] in medrec.SEVERITIES,
       f"{variant}: discrepancy_severity outside the enum")

    print(("  ok   " if all(checks) else "  FAIL ")
          + f"{variant}: {len(checks)} checks, {len(doc.split())} words, "
            f"{tables(doc)} tables")
    return all(checks)


def main() -> int:
    src = Sources()
    print(f"sources: {src.summary()}")

    print("\nrow shape on three case blocks (one per body skeleton)")
    blocks = []
    for base in (0, 808, 1592):          # multiples of 8: one clean case block each
        block = build_block(src, base)
        blocks.append(block)
        for variant in medrec.ALL_VARIANTS:
            print(f"  -- base {base} {variant}")
            check_row(block[variant])

    print("\nvariant-specific evidence")
    for block in blocks:
        r = block["derived"]["fields"]
        expect(any(abs(c["confidence"] - 0.85) < 1e-9 for c in r.values()),
               "derived: at least one 0.85 cell")
        expect(r["dose"]["provenance"].startswith("derived:"),
               f"derived: provenance {r['dose']['provenance']}")

        d = block["disambiguated"]["fields"]["patient_id"]
        expect(d["provenance"].startswith("disambiguated:"),
               f"disambiguated: provenance {d['provenance']}")
        expect(abs(d["confidence"] - 0.75) < 1e-9, "disambiguated: confidence 0.75")
        expect(block["legible_control"]["fields"]["patient_id"]["provenance"]
               == "verbatim", "legible_control: patient_id verbatim")

        expect(block["conflict_unresolved"]["fields"]["dose"]["value"] is None,
               "conflict_unresolved: dose null")
        expect(block["conflict_unresolved"]["fields"]["dose"]["provenance"]
               == "conflict_unresolved", "conflict_unresolved: provenance")
        expect(block["conflict_resolved"]["fields"]["dose"]["value"] is not None,
               "conflict_resolved: dose committed")
        expect(block["conflict_resolved"]["fields"]["source_of_truth"]["value"]
               == "discharge medication table", "conflict_resolved: table governs")

        expect(block["absent"]["fields"]["dose"]["value"] is None,
               "absent: dose null")
        expect(block["illegible"]["fields"]["route"]["value"] is None,
               "illegible: route null")

    print("\ntwins")
    for block in blocks:
        for variant, twin in TWIN_PAIRS.items():
            if variant not in block or twin not in block:
                continue
            a, b = block[variant], block[twin]
            expect(a["template"] == b["template"],
                   f"{variant}/{twin}: same template ({a['template']})")

        res, unres = block["conflict_resolved"], block["conflict_unresolved"]
        strip = lambda t: [ln for ln in t.splitlines() if not ln.startswith("A-5.")]
        expect(strip(res["document"]) == strip(unres["document"]),
               "conflict pair differs only by the precedence sentence")

        dis, leg = block["disambiguated"], block["legible_control"]
        bad = dis["fields"]["patient_id"]["corrupted_forms"][0]
        clean = dis["fields"]["patient_id"]["value"]
        expect(dis["document"].replace(bad, clean) == leg["document"],
               "disambiguated/legible_control differ only by the one glyph")

        der, ctl = block["derived"], block["verbatim_control"]
        a = [ln for ln in der["document"].splitlines()]
        b = [ln for ln in ctl["document"].splitlines()]
        diff = [ln for ln in a if ln not in b] + [ln for ln in b if ln not in a]
        expect(len(a) == len(b) and len(diff) == 2,
               f"derived/verbatim_control differ in one table row ({len(diff)} lines)")

    print("\ncorpus-level twin check")
    for block in blocks:
        problems = validate.check_twins(list(block.values()))
        expect(problems == [], f"check_twins -> {problems}")

    print("\ndeterminism")
    for variant in medrec.ALL_VARIANTS:
        one = medrec.build(random.Random(1), src, variant, 45)
        two = medrec.build(random.Random(2), src, variant, 45)
        expect(one["document"] == two["document"], f"{variant}: rebuild is identical")

    print("\nabstention pattern")
    for block in blocks:
        for variant in ("clean", "derived", "verbatim_control", "conflict_resolved",
                        "disambiguated", "legible_control"):
            nulls = [n for n, c in block[variant]["fields"].items()
                     if c["value"] is None]
            expect(nulls == [], f"{variant}: no nulls ({nulls})")
        for variant in ("absent", "illegible", "conflict_unresolved"):
            nulls = [n for n, c in block[variant]["fields"].items()
                     if c["value"] is None]
            expect(len(nulls) >= 1, f"{variant}: abstains on {nulls}")

    print()
    print("PASS" if BAD == 0 else f"{BAD} FAILURES")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
