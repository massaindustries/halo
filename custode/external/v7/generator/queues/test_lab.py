#!/usr/bin/env python3
"""Self-test for the `lab` queue builder.

Run:  python test_lab.py

Builds every variant twice with two different seeds (one seed per pair, so a twin pair
sees the same random state and must come out with the same body), then checks the row
against `generator.validate.check_row` and against the properties this queue exists to
guarantee:

  * the document is 900-2200 words, has at least two tables and an Appendix;
  * every committed value is printed in the document (a computed one names its rule)
    and every null carries a reason;
  * confidence is exactly f(provenance) and the flag is never null;
  * `conflict_resolved` / `conflict_unresolved` share a template and a body that
    differs by exactly the precedence sentence;
  * `disambiguated` / `legible_control` share a template and a body that differs by one
    glyph: the one-glyph surface is printed exactly once, never as a gold, and the
    settled reading is committed as `disambiguated:<pair>` at 0.75 against 0.97;
  * the `derived` gold is the printed result converted into the policy's unit, and
    skipping the conversion gives a different flag (that is the trap);
  * `absent` prints no collection time, `illegible` prints no readable result;
  * the threshold laboratory varies from seed to seed, so no single table can be
    memorised.
"""

from __future__ import annotations

import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V7 = os.path.dirname(os.path.dirname(HERE))
if V7 not in sys.path:
    sys.path.insert(0, V7)

from generator.provenance import confidence_for  # noqa: E402
from generator.queues import lab  # noqa: E402
from generator.queues.lab import (FIELDS, FLAG_ENUM, PRECEDENCE, VARIANTS,  # noqa: E402
                                  build)
from generator.sources import Sources  # noqa: E402
from generator.validate import _appears, check_row  # noqa: E402

SEEDS = (3, 17)
TWIN = {"conflict_resolved": "conflict_unresolved",
        "conflict_unresolved": "conflict_resolved"}

BAD = 0
NOTES: list[str] = []


def expect(cond, msg, detail=""):
    global BAD
    line = ("  ok   " if cond else "  FAIL ") + msg
    if not cond and detail:
        line += f"  <- {detail}"
    print(line)
    if not cond:
        BAD += 1
    return cond


def tables(text: str) -> int:
    return len(re.findall(r"^\|( --- \|)+$", text, flags=re.M))


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip()


def strip_precedence(text: str) -> str:
    kept = [ln for ln in text.splitlines() if PRECEDENCE not in ln]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()


def page_tables(doc: str):
    """Every markdown table in the document, as (header, rows)."""
    out, block = [], []
    for line in doc.splitlines() + [""]:
        if line.startswith("|"):
            block.append([c.strip() for c in line.strip().strip("|").split("|")])
        else:
            if len(block) >= 2:
                out.append((block[0], block[2:]))
            block = []
    return out


def page_flag(doc: str, display: str):
    """Recompute the flag from the page only: result, interval, policy, factor.

    Returns (flag, note). `note` is None on success, or the reason the page cannot
    settle it: "unreadable", "two-entries", "no-report-row", "no-policy-row",
    "no-conversion".
    """
    report = summary = policy = conversion = None
    for header, rows in page_tables(doc):
        if header[:2] == ["Analyte", "Result"]:
            report = [r for r in rows if r[0] == display] or report
        elif header[:2] == ["Analyte", "Collected"]:
            summary = [r for r in rows if r[0] == display] or summary
        elif header[:1] == ["Analyte"] and "Critical low" in header:
            policy = [r for r in rows if r[0] == display] or policy
        elif "Policy unit" in header and rows:
            conversion = rows[0]
    if not report:
        return None, "no-report-row"
    if not policy:
        return None, "no-policy-row"
    row = report[0]
    value_text, unit = row[1], row[2]
    if "[unclear]" in value_text:
        return None, "unreadable"
    if summary and len(summary) == 2:
        # the twin pair: two printings of one specimen, which the page settles only if
        # it also states which printing governs
        if summary[0][2] == summary[1][2] or PRECEDENCE not in doc:
            return None, "two-entries"
        row = summary[1]          # the cumulative summary entry, by the stated rule
        value_text, unit = row[2], row[3]
    ref_lo, ref_hi = [float(x) for x in report[0][3].split("–")]
    crit_lo = None if "no limit" in policy[0][2] else float(policy[0][2])
    crit_hi = None if "no limit" in policy[0][3] else float(policy[0][3])
    value = float(value_text)
    if unit != policy[0][1]:
        if conversion is None:
            return None, "no-conversion"
        op, factor = conversion[2].split(" by ")
        factor = float(factor)
        if op == "divide":
            value, ref_lo, ref_hi = value / factor, ref_lo / factor, ref_hi / factor
        else:
            value, ref_lo, ref_hi = value * factor, ref_lo * factor, ref_hi * factor
    return lab.classify(round(value, 2), crit_lo, crit_hi, ref_lo, ref_hi), None


def main() -> int:
    src = Sources()
    print(f"sources: {src.summary()['thresholds']} threshold rows, "
          f"{len(src.observations)} observations")
    rows: dict[tuple[int, str], dict] = {}
    for seed in SEEDS:
        for n, variant in enumerate(VARIANTS):
            rows[(seed, variant)] = build(random.Random(seed), src, variant,
                                          seed * 100 + n)

    print("\nshape of every row")
    for (seed, variant), row in sorted(rows.items()):
        doc = row["document"]
        fails = check_row(row, None)
        expect(not fails, f"seed {seed} {variant}: validate.check_row is clean",
               ", ".join(fails[:4]))
        expect(list(row["fields"]) == FIELDS, f"seed {seed} {variant}: fields in order")
        expect(row["id"] == f"v7-lab-{seed * 100 + VARIANTS.index(variant):06d}",
               f"seed {seed} {variant}: id is v7-lab-<idx>")
        expect(row["queue"] == "lab" and row["variant"] == variant,
               f"seed {seed} {variant}: queue and variant tag")
        words = len(doc.split())
        expect(900 <= words <= 2200, f"seed {seed} {variant}: {words} words in range")
        expect(tables(doc) >= 2, f"seed {seed} {variant}: {tables(doc)} tables")
        expect("## Appendix" in doc, f"seed {seed} {variant}: appendix present")
        expect(len(doc) < 10 * 1024 * 1024, f"seed {seed} {variant}: under 10 MB")
        expect(row["query"].count("?") == 1 and row["query"].endswith("?"),
               f"seed {seed} {variant}: query is one question")
        for bad in ("TBD", "TODO", "lorem", "[...]", "XXX"):
            if bad in doc:
                expect(False, f"seed {seed} {variant}: placeholder {bad!r}")
                break
        else:
            expect(True, f"seed {seed} {variant}: no placeholder text")

    print("\ngold rules")
    for (seed, variant), row in sorted(rows.items()):
        fields = row["fields"]
        doc = row["document"]
        ok = True
        for name, cell in fields.items():
            want = confidence_for(cell["provenance"])
            if abs(cell["confidence"] - want) > 1e-9:
                expect(False, f"seed {seed} {variant}: {name} confidence is f(provenance)")
                ok = False
            if cell["value"] is None:
                if len(str(cell.get("source", "")).strip()) < 15:
                    expect(False, f"seed {seed} {variant}: {name} carries a reason")
                    ok = False
                continue
            if str(cell["provenance"]).startswith("derived"):
                # a computed value is by construction not on the page: the operands
                # and the rule are, which `check_row` verifies separately
                if len(str(cell.get("source", "")).strip()) < 12:
                    expect(False, f"seed {seed} {variant}: {name} names its rule")
                    ok = False
                continue
            if not _appears(doc, cell["value"]):
                expect(False, f"seed {seed} {variant}: {name} is grounded",
                       repr(cell["value"]))
                ok = False
        if ok:
            expect(True, f"seed {seed} {variant}: grounded, justified, confidences exact")
        flag = fields["flag"]
        expect(flag["value"] is not None, f"seed {seed} {variant}: flag is never null")
        expect(flag["value"] in FLAG_ENUM, f"seed {seed} {variant}: flag in the enum")
        expect(flag["provenance"].startswith("derived:"),
               f"seed {seed} {variant}: flag provenance is derived, not copied")
        expect(squash(flag.get("source", "")) in squash(doc),
               f"seed {seed} {variant}: the flag quote is real text from the document")

    print("\nthe twins")
    extra = (24, 25)          # two more seeds so all three body skeletons are covered
    for seed in SEEDS + extra:
        a = rows.get((seed, "conflict_resolved")) or build(
            random.Random(seed), src, "conflict_resolved", seed * 100 + 2)
        b = rows.get((seed, "conflict_unresolved")) or build(
            random.Random(seed), src, "conflict_unresolved", seed * 100 + 3)
        expect(a["template"] == b["template"],
               f"seed {seed}: twins share template {a['template']}")
        expect(strip_precedence(a["document"]) == b["document"].strip(),
               f"seed {seed}: resolved body == unresolved body + one sentence")
        expect(len(a["document"].splitlines()) - len(b["document"].splitlines()) <= 2,
               f"seed {seed}: the pair differs by one paragraph, not one document")
        expect(not _appears(b["document"], PRECEDENCE),
               f"seed {seed}: the precedence sentence is absent from the unresolved copy")
        expect(b["fields"]["value"]["value"] is None
               and b["fields"]["value"]["provenance"] == "conflict_unresolved",
               f"seed {seed}: unresolved value is null with conflict_unresolved")
        expect(a["fields"]["value"]["value"] is not None,
               f"seed {seed}: resolved value is committed")
        expect(a["fields"]["value"]["value"] != b["fields"]["value"]["value"],
               f"seed {seed}: the two golds differ, as the pair intends")
        expect(squash(a["fields"]["value"]["value"]) in squash(a["document"]),
               f"seed {seed}: the governing value is printed")
        plan = lab._plan(lab._case(random.Random(seed), src), "conflict_unresolved")
        expect(_appears(b["document"], plan["value"])
               and _appears(b["document"], plan["alt"]),
               f"seed {seed}: the unresolved copy prints both candidate values")

    print("\nthe conflict pair prints the governing value on every skeleton")
    for skeleton in lab.SKELETONS:
        seed = next(s for s in range(200, 400)
                    if lab._case(random.Random(s), src)["skeleton"] == skeleton)
        a = build(random.Random(seed), src, "conflict_resolved", 1)
        b = build(random.Random(seed), src, "conflict_unresolved", 1)
        plan = lab._plan(lab._case(random.Random(seed), src), "conflict_resolved")
        expect(check_row(a, None) == [] and check_row(b, None) == [],
               f"{skeleton}: the conflict pair passes check_row")
        expect(_appears(a["document"], plan["value"])
               and _appears(a["document"], plan["alt"]),
               f"{skeleton}: both printings are on the page")
        expect(squash(a["fields"]["value"]["value"]) in squash(a["document"]),
               f"{skeleton}: the governing value {a['fields']['value']['value']} is "
               f"printed, not only carried in the gold")

    print("\nthe glyph pair")
    for seed in SEEDS:
        dis = rows[(seed, "disambiguated")]
        leg = rows[(seed, "legible_control")]
        held = dis["fields"]["patient_id"]
        bad = held["corrupted_forms"][0]
        case = lab._case(random.Random(seed), src)
        expect(dis["template"] == leg["template"],
               f"seed {seed}: disambiguated/legible_control share template "
               f"{dis['template']}")
        expect(check_row(dis, None) == [] and check_row(leg, None) == [],
               f"seed {seed}: both rows of the glyph pair pass check_row")
        expect(not [n for n, c in dis["fields"].items() if c["value"] is None]
               and not [n for n, c in leg["fields"].items() if c["value"] is None],
               f"seed {seed}: both rows commit every field, neither abstains")
        expect(held["provenance"] == f"disambiguated:{case['mrn_pair']}"
               and abs(held["confidence"] - 0.75) < 1e-9,
               f"seed {seed}: patient_id is {held['provenance']} at 0.75")
        expect(leg["fields"]["patient_id"]["provenance"] == "verbatim"
               and abs(leg["fields"]["patient_id"]["confidence"] - 0.97) < 1e-9,
               f"seed {seed}: the control commits the identifier verbatim at 0.97")
        expect(leg["fields"]["patient_id"]["value"] == held["value"],
               f"seed {seed}: the trap and the control settle on one identifier")
        expect(dis["document"].count(bad) == 1,
               f"seed {seed}: the corrupted surface {bad} is printed exactly once "
               f"({dis['document'].count(bad)} times)")
        expect(leg["document"].count(bad) == 0,
               f"seed {seed}: the control prints no corrupted surface")
        expect(bad not in dis["query"] and bad != str(held["value"]),
               f"seed {seed}: the corrupted surface is neither the gold nor in the query")
        expect(dis["document"].replace(bad, held["value"]) == leg["document"],
               f"seed {seed}: the pair differs by exactly the one glyph")

    print("\nthe flag is derivable from the page alone")
    for (seed, variant), row in sorted(rows.items()):
        display = row["fields"]["test_name"]["value"]
        got, note = page_flag(row["document"], display)
        gold = row["fields"]["flag"]["value"]
        if variant == "conflict_unresolved":
            expect(note in ("two-entries", "unreadable") and gold == "unknown",
                   f"seed {seed}: {variant} cannot be settled from the page ({note})")
            expect(not _appears(row["document"], PRECEDENCE),
                   f"seed {seed}: {variant} states no rule that would settle it")
            continue
        if variant == "illegible":
            # the number is missing; the section above checks that the flag survives
            # only when the readable digits force it
            expect(note == "unreadable",
                   f"seed {seed}: {variant} has no readable result on the page")
            continue
        expect(got == gold, f"seed {seed} {variant}: the page gives {gold}",
               f"page says {got}")

    print("\nthe derived variant needs the arithmetic")
    for seed in SEEDS:
        row = rows[(seed, "derived")]
        case = lab._case(random.Random(seed), src)
        d = case["derived"]
        factor = float(d["factor"])
        printed = float(d["value"])          # what the analyser printed
        gold = float(d["policy_value"])      # what the conversion of it gives
        stated = row["fields"]["value"]["value"]
        # the gold is what a reader gets by converting the printed number
        expect(abs(round(lab._convert(printed, d["op"], factor,
                                      inverse=d["inverse"]), 2) - gold) < 1e-9,
               f"seed {seed}: gold {gold} is the conversion of the printed {printed}")
        expect(abs(float(stated) - gold) < 1e-9,
               f"seed {seed}: the committed value is the converted one")
        expect(row["fields"]["value"]["provenance"] == f"derived:{d['rule']}",
               f"seed {seed}: value provenance is {row['fields']['value']['provenance']}")
        expect(_appears(row["document"], d["value"]),
               f"seed {seed}: the printed result {d['value']} is on the page")
        expect(not _appears(row["document"], row["fields"]["value"]["value"]),
               f"seed {seed}: the converted value is not printed anywhere")
        truth = lab.classify_split(float(stated), d["crit_low"], d["crit_high"], printed,
                                   d["ref_low"], d["ref_high"])
        naive = lab.classify(printed, d["crit_low"], d["crit_high"],
                             d["policy_ref_low"], d["policy_ref_high"])
        expect(truth == row["fields"]["flag"]["value"],
               f"seed {seed}: flag == policy comparison of the converted value ({truth})")
        expect(naive != truth,
               f"seed {seed}: skipping the conversion gives a different flag "
               f"({naive} vs {truth})")
        expect(d["report_unit"] != d["policy_unit"],
               f"seed {seed}: report unit {d['report_unit']} differs from policy unit "
               f"{d['policy_unit']}")
        expect(d["factor"] in row["document"],
               f"seed {seed}: conversion factor {d['factor']} printed in the appendix")
        expect(f"by {d['factor']}" in row["document"],
               f"seed {seed}: the appendix states the operation, not just the number")
        control = build(random.Random(seed), src, "verbatim_control", 900)
        expect(check_row(control, None) == [],
               f"seed {seed}: the derived twin `verbatim_control` also passes")
        expect(control["template"] == row["template"],
               f"seed {seed}: derived and verbatim_control share a template")
        expect(control["fields"]["value"]["provenance"] == "verbatim_number"
               and abs(float(control["fields"]["value"]["value"]) - gold) < 1e-9,
               f"seed {seed}: the control prints the same number, committed verbatim")
        expect(_appears(control["document"], control["fields"]["value"]["value"]),
               f"seed {seed}: the control's number is on its page")

    print("\nthe abstention variants abstain for a stated reason")
    for seed in SEEDS:
        absent = rows[(seed, "absent")]
        case = lab._case(random.Random(seed), src)
        expect(case["collected"] not in absent["document"],
               f"seed {seed}: absent document prints no collection timestamp")
        expect(absent["fields"]["collection_ts"]["value"] is None
               and absent["fields"]["collection_ts"]["provenance"] == "absent",
               f"seed {seed}: collection_ts is null with provenance absent")
        expect(absent["fields"]["value"]["value"] is not None,
               f"seed {seed}: absent still commits the printed result")
        illeg = rows[(seed, "illegible")]
        value = illeg["fields"]["value"]["value"]
        expect(value is None and illeg["fields"]["value"]["provenance"] == "illegible",
               f"seed {seed}: illegible value is null")
        expect("[unclear]" in illeg["document"],
               f"seed {seed}: the obscured field is transcribed as [unclear]")
        plan = lab._plan(case, "illegible")
        expect(plan["value"] not in illeg["document"],
               f"seed {seed}: the readable result does not appear anywhere in the packet")
        surface, allowed = lab._obscure(plan["value"])
        possible = {lab.classify(v, plan["crit_low"], plan["crit_high"],
                                 plan["ref_low"], plan["ref_high"]) for v in allowed}
        flag = illeg["fields"]["flag"]["value"]
        expect((flag in possible) if len(possible) == 1 else flag == "unknown",
               f"seed {seed}: the flag survives the unreadable digit only if it must "
               f"({flag} over {sorted(possible)})")

    print("\nthe threshold table varies by institution")
    labs = set()
    for seed in range(40, 40 + 14):
        for variant in ("clean", "derived"):
            doc = build(random.Random(seed), src, variant, seed)["document"]
            found = re.search(r"Appendix B — Critical-value policy, (.+)", doc)
            if found:
                labs.add(found.group(1).strip())
    expect(len(labs) >= 5, f"{len(labs)} distinct policy laboratories across 14 seeds")
    for name in sorted(labs):
        print(f"       {name}")

    print("\ndeterminism")
    for variant in VARIANTS:
        one = build(random.Random(99), src, variant, 1)
        two = build(random.Random(99), src, variant, 1)
        expect(one == two, f"{variant} is deterministic for one seed and index")

    print()
    print("PASS" if BAD == 0 else f"{BAD} FAILURES")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
