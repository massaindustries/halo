#!/usr/bin/env python3
"""Self-test for the `trial` queue builder.

Builds every variant twice with different seeds and checks the contract the
assembler and `validate.py` rely on:

  * `validate.check_row(row, None)` returns no failures;
  * the document is 900+ words, has two tables and an appendix;
  * every committed value copied from the record is a literal substring of the
    document; a computed value and its unit instead cite the rule that produced
    them (`derived:<rule>`) and are not demanded literally;
  * every null carries a justification of 15+ characters;
  * every confidence equals `confidence_for(provenance)`;
  * twinned variants share one template id and differ by exactly the one thing
    the variant is allowed to change (a sentence, a glyph or a formula paragraph);
  * the enum fields are never null and always members of their enums.

Run:  python test_trial.py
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

from generator.queues import trial                                  # noqa: E402
from generator.queues.trial import (FIELDS, QUEUE, VARIANTS, PRECEDENCE_SENTENCE,  # noqa: E402
                                    build)
from generator.sources import Sources                               # noqa: E402
from provenance import confidence_for                              # noqa: E402
from validate import check_row                                      # noqa: E402

# Labelled forms a document must never print: the packet states facts, never the
# verdict in a label. Mirrors the spirit of validate.check_leak without importing it
# (that check is corpus-level and its vocabulary moves).
LEAK = ("assessment:", "reason code:", "verdict:", "eligibility:",
        "reason_code", "value_in_range", "not_documented")

SEEDS = [11, 2_000_011]
ASSESSMENTS = {"yes", "no", "unknown"}
REASONS = {"value_in_range", "value_out_of_range", "not_documented",
           "conflicting_documentation", "not_applicable"}
ENUMS = {"assessment", "reason_code"}

FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(("  ok    " if condition else "  FAIL  ") + message)
    if not condition:
        FAILURES.append(message)


def tables(document: str) -> int:
    return len(re.findall(r"^\|(?:\s*---\s*\|)+$", document, re.M))


def words(document: str) -> int:
    return len(re.findall(r"\w+", document))


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip().lower()


def appears(document: str, value) -> bool:
    if value is None:
        return True
    return squash(value) in squash(document)


def build_all(src) -> dict[tuple[str, int], dict]:
    """One row per (variant, seed). Pairs sit on consecutive idx values, so the
    first variant of each pair lands on an even idx and its twin on the odd one."""
    rows = {}
    paired = {"conflict_resolved": 0, "conflict_unresolved": 1,
              "disambiguated": 0, "legible_control": 1,
              "derived": 0, "verbatim_control": 1}
    for variant in VARIANTS + trial.EXTRA_VARIANTS:
        offset = paired.get(variant, 0)
        for seed in SEEDS:
            idx = 4_000 + offset
            rows[(variant, seed)] = build(random.Random(seed), src, variant, idx)
    return rows


def main() -> int:
    src = Sources()
    print(f"sources: {src.summary()}")
    print(f"queue {QUEUE}  fields {FIELDS}  variants {VARIANTS}\n")

    rows = build_all(src)

    # ---------------------------------------------------------------- per row
    for variant in VARIANTS + trial.EXTRA_VARIANTS:
        for seed in SEEDS:
            row = rows[(variant, seed)]
            label = f"{variant}/seed{seed}"
            print(f"{label}")
            check(row["queue"] == QUEUE and row["id"].startswith("v7-trial-"),
                  f"{label}: id and queue")
            check(sorted(row["fields"]) == sorted(FIELDS),
                  f"{label}: exactly the declared fields")

            failures = check_row(row, None)
            check(failures == [], f"{label}: validate.check_row -> {failures}")

            document = row["document"]
            leaked = [t for t in LEAK if t in squash(document)]
            check(leaked == [], f"{label}: document prints no answer token {leaked}")
            check(words(document) >= 900, f"{label}: {words(document)} words (>=900)")
            check(tables(document) >= 2, f"{label}: {tables(document)} tables (>=2)")
            check("Appendix" in document, f"{label}: has an Appendix section")

            for name, field in row["fields"].items():
                prov = field["provenance"]
                check(abs(float(field["confidence"]) - confidence_for(prov)) < 1e-9,
                      f"{label}: {name} confidence == confidence_for({prov})")
                if field["value"] is None:
                    check(len(str(field.get("source", "")).strip()) >= 15,
                          f"{label}: {name} null justified in 15+ chars")
                elif name in ENUMS:
                    # an enum is a label the model chooses, grounded by its
                    # justification, not by printing the answer in the document
                    check(len(str(field.get("source", "")).strip()) >= 12,
                          f"{label}: {name} enum carries a written justification")
                elif prov.startswith("derived"):
                    check(len(str(field.get("source", "")).strip()) >= 12,
                          f"{label}: {name} derived value cites its rule")
                else:
                    check(appears(document, field["value"]),
                          f"{label}: {name}={field['value']!r} printed in document")

            fields = row["fields"]
            check(fields["assessment"]["value"] in ASSESSMENTS,
                  f"{label}: assessment is a non-null enum member")
            check(fields["reason_code"]["value"] in REASONS,
                  f"{label}: reason_code is a non-null enum member")

            # the criterion id must be printed next to the verbatim quotation
            cid = fields["criterion_id"]["value"]
            check(re.search(rf"\*\*{re.escape(cid)}\*\* — “", document) is not None,
                  f"{label}: {cid} printed beside the quotation")
            quoted = _quoted(document, cid)
            check(len(quoted) >= 10 and "TBD" not in quoted,
                  f"{label}: the quotation is non-empty and not a placeholder")
            check(squash(quoted) in squash(document.replace(cid, "")),
                  f"{label}: the quotation is reproduced in the body")

            # flavour-specific invariants
            if variant == "illegible":
                check(fields["supporting_value"]["provenance"] == "illegible",
                      f"{label}: value abstains as illegible")
                check(fields["supporting_unit"]["value"] is not None,
                      f"{label}: the unit is still legible")
                check("[unclear]" in document, f"{label}: obscured field transcribed")
                committed = [f["value"] for f in fields.values() if f["value"]]
                check(not any(v == "[unclear]" for v in committed),
                      f"{label}: no unreadable surface in a gold")
            if variant == "absent":
                check(fields["supporting_value"]["provenance"] == "absent",
                      f"{label}: value abstains as absent")
                check(fields["supporting_unit"]["value"] is None,
                      f"{label}: qualitative criterion has no unit")
                check(fields["reason_code"]["value"] in ("not_documented",
                                                        "not_applicable"),
                      f"{label}: qualitative criterion carries a qualitative reason")
            if variant == "conflict_unresolved":
                check(fields["supporting_value"]["provenance"] == "conflict_unresolved",
                      f"{label}: conflicted value abstains")
                check(PRECEDENCE_SENTENCE not in document,
                      f"{label}: no precedence sentence in the document")
                check(fields["reason_code"]["value"] == "conflicting_documentation",
                      f"{label}: reason is conflicting_documentation")
            if variant == "conflict_resolved":
                check(PRECEDENCE_SENTENCE in document,
                      f"{label}: precedence sentence is in the appendix")
                check(fields["supporting_value"]["value"] is not None,
                      f"{label}: governing value committed")
            if variant == "derived":
                check(fields["supporting_value"]["provenance"].startswith("derived:"),
                      f"{label}: value is derived:<rule>")
                check(trial.DERIVED_FORMULAS[
                          fields["supporting_value"]["provenance"].split(":", 1)[1]
                      ].split(":")[0] in document,
                      f"{label}: formula stated in the appendix")
            if variant == "disambiguated":
                check(fields["supporting_value"]["provenance"].startswith("disambiguated:"),
                      f"{label}: value is disambiguated:<pair>")
            if variant == "verbatim_control":
                check(fields["supporting_value"]["provenance"] == "verbatim",
                      f"{label}: the control transcribes the value at full confidence")
            if variant == "clean":
                check(all(f["value"] is not None for f in fields.values()),
                      f"{label}: every field committed")

    # ------------------------------------------------------------ derived rules
    print("\nderived rules")
    # build_all pins idx to 4000/4001, whose key selects a single rule, so sweep the
    # three rules explicitly: the ratio's unit ("x ULN") is the unit of a computed
    # quantity and is never printed, so only the derived provenance can ground it.
    by_rule = {}
    for slot in range(3):
        row = build(random.Random(SEEDS[0]), src, "derived", 2 * slot)
        prov = row["fields"]["supporting_value"]["provenance"]
        by_rule[prov.split(":", 1)[1]] = row
    check(set(by_rule) == set(trial.DERIVED_FORMULAS),
          f"all three derived rules exercised: {sorted(by_rule)}")
    for rule, row in by_rule.items():
        label = f"derived/{rule}"
        fields = row["fields"]
        failures = check_row(row, None)
        check(failures == [], f"{label}: validate.check_row -> {failures}")
        check(fields["supporting_value"]["provenance"] == f"derived:{rule}",
              f"{label}: value is derived:{rule}")
        # The unit belongs to the computed quantity. Marking it verbatim would ask
        # the validator for a literal the packet never prints (the ratio is written
        # as "times the upper limit of normal", so "x ULN" exists nowhere).
        check(fields["supporting_unit"]["provenance"] == f"derived:{rule}",
              f"{label}: unit carries the computed value's provenance")
        check(abs(float(fields["supporting_unit"]["confidence"]) - 0.85) < 1e-9,
              f"{label}: unit confidence is the derived 0.85")
        check(len(str(fields["supporting_unit"].get("source", "")).strip()) >= 12,
              f"{label}: unit cites the rule that produced it")
        check(trial.DERIVED_FORMULAS[rule] in row["document"],
              f"{label}: formula stated in the appendix")

    # ---------------------------------------------------------------- twins
    print("\ntwins")
    pairs = [("conflict_resolved", "conflict_unresolved"),
             ("disambiguated", "legible_control"),
             ("derived", "verbatim_control")]
    for seed in SEEDS:
        for left, right in pairs:
            a, b = rows[(left, seed)], rows[(right, seed)]
            check(a["template"] == b["template"],
                  f"{left}/{right} seed{seed}: same template {a['template']}")
            check(a["id"] != b["id"], f"{left}/{right} seed{seed}: distinct ids")

    # the conflict twin differs by exactly the precedence sentence
    for seed in SEEDS:
        resolved = rows[("conflict_resolved", seed)]["document"]
        unresolved = rows[("conflict_unresolved", seed)]["document"]
        stripped = resolved.replace(PRECEDENCE_SENTENCE + "\n\n", "", 1)
        check(stripped == unresolved,
              f"conflict twin seed{seed}: differs by exactly the precedence sentence")

    # the glyph twin differs by exactly one glyph
    for seed in SEEDS:
        dis = rows[("disambiguated", seed)]
        leg = rows[("legible_control", seed)]["document"]
        surface = dis["fields"]["supporting_value"].get("corrupted_forms", ["?"])[0]
        value = dis["fields"]["supporting_value"]["value"]
        check(dis["document"].count(surface) == 1,
              f"glyph twin seed{seed}: corrupted surface printed once")
        check(dis["document"].replace(surface, value, 1) == leg,
              f"glyph twin seed{seed}: differs by exactly one glyph")

    # the derived twin shares the case: the control adds the transcribed quantity
    # and swaps the formula paragraph for the transcription sentence, nothing else
    for seed in SEEDS:
        der = rows[("derived", seed)]
        ver = rows[("verbatim_control", seed)]
        rule = der["fields"]["supporting_value"]["provenance"].split(":", 1)[1]
        check(trial.DERIVED_FORMULAS[rule] in der["document"],
              f"derived seed{seed}: formula present")
        check(trial.TRANSCRIPT_SENTENCE in ver["document"],
              f"derived twin seed{seed}: transcription sentence present")
        transcribed = [line for line in ver["document"].splitlines()
                       if line.startswith("| Derived quantity transcribed")]
        check(len(transcribed) == 1,
              f"derived twin seed{seed}: control prints the derived quantity once")
        restored = ver["document"].replace(trial.TRANSCRIPT_SENTENCE,
                                           trial.DERIVED_FORMULAS[rule], 1)
        if transcribed:
            restored = restored.replace(transcribed[0] + "\n", "", 1)
        check(restored == der["document"],
              f"derived twin seed{seed}: differs by the formula paragraph and the "
              f"transcribed row only")

    # ---------------------------------------------------------------- seeds agree
    print("\nseed independence")
    for variant in VARIANTS:
        a, b = rows[(variant, SEEDS[0])], rows[(variant, SEEDS[1])]
        check(a["document"] == b["document"] and a["template"] == b["template"]
              and a["fields"] == b["fields"],
              f"{variant}: same case for both seeds (facts keyed on idx, not rng)")

    print()
    if FAILURES:
        print(f"{len(FAILURES)} FAILURES")
        for failure in FAILURES:
            print(f"   {failure}")
        return 1
    print(f"PASS  —  {len(VARIANTS) + len(trial.EXTRA_VARIANTS)} variants x "
          f"{len(SEEDS)} seeds")
    return 0


def _quoted(document: str, cid: str) -> str:
    m = re.search(rf"\*\*{re.escape(cid)}\*\* — “(.*?)”", document, re.S)
    return m.group(1) if m else ""


if __name__ == "__main__":
    sys.exit(main())
