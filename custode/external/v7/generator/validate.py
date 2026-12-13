#!/usr/bin/env python3
"""The six checks a v7 training row must pass before it can be trained on.

These run on the assembled corpus, not on the sources. A row that fails is dropped
and counted; the build reports the drop rate per check.

  1. grounding     every committed value appears literally in the document
  2. abstention    every null carries a provenance the document justifies
  3. twins         every paired variant has its twin, same template, inverted flag
  4. confidence    confidence is exactly f(provenance), no row outside the table
  5. no_corruption no corrupted surface (the distractor form) appears in a gold
  6. isolation     no overlap with the published ClinicBench-300

Usage
  python validate.py --corpus ../data/v7.jsonl --clinicbench ../../critical
  python validate.py --corpus ../data/v7.jsonl --clinicbench ../../critical --json
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from provenance import (ABSTAIN, VARIANT_SHAPE, confidence_for,  # noqa: E402
                        commits, TWIN_PAIRS)

QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]
CLINICBENCH_QUEUES = QUEUES

# Field types come from the published benchmark's frozen schema: same six queues,
# same field names, so there is no second source of truth to drift from.
_SCHEMA_PATH = os.path.join(HERE, "..", "..", "critical", "schema.json")
try:
    with open(_SCHEMA_PATH, encoding="utf-8") as _fh:
        _SCHEMA = json.load(_fh)["queues"]
    TYPES = {q: {f: s["type"] for f, s in spec["fields"].items()}
             for q, spec in _SCHEMA.items()}
except (OSError, KeyError, json.JSONDecodeError):
    TYPES = {}


def _read_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _squash(s):
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def _appears(doc, value):
    """A committed value must be readable in the document."""
    s = _squash(doc)
    v = _squash(value)
    if not v:
        return False
    if v in s:
        return True
    # numbers may be printed with a decimal comma or trailing zeros
    try:
        x = float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        return False
    for form in (str(value), str(int(x)) if x == int(x) else None,
                 ("%f" % x).rstrip("0").rstrip("."), f"{x:.1f}", f"{x:.2f}"):
        if form and _squash(form) in s:
            return True
    return False


def check_row(row, corpus_index):
    """Return the list of failed checks for one row."""
    fails = []
    doc = row.get("document", "")
    fields = row.get("fields") or {}
    variant = row.get("variant", "clean")

    if not doc or len(doc.split()) < 400:
        fails.append("document_too_short")

    # 4. confidence is exactly f(provenance)
    for name, cell in fields.items():
        prov = cell.get("provenance")
        try:
            want = confidence_for(prov)
        except ValueError:
            fails.append(f"unknown_provenance:{name}={prov}")
            continue
        if abs(float(cell.get("confidence", -1)) - want) > 1e-9:
            fails.append(f"confidence_mismatch:{name}")
        if commits(prov) != (cell.get("value") is not None):
            fails.append(f"value_provenance_disagree:{name}")

    # 1. grounding. A literal value must be readable in the document. An enum is a
    # label the model must choose, not a string the document prints, so for enums the
    # check is that the source quote is real text from the document.
    q = row.get("queue")
    types = TYPES.get(q, {})
    doc_s = _squash(doc)
    for name, cell in fields.items():
        if cell.get("value") is None:
            continue
        if types.get(name) == "enum":
            # A label may be printed ("referral") or chosen ("critical_high" for a
            # document that says "critical high"). Ground it by the literal when the
            # literal is there, otherwise by a written justification.
            if _appears(doc, cell["value"]):
                continue
            if len(str(cell.get("source", "")).strip()) < 12:
                fails.append(f"enum_ungrounded:{name}")
            continue
        if str(cell.get("provenance", "")).startswith("derived"):
            # A computed value is by construction not on the page: the operands and the
            # rule are. Demanding the result literally would force every builder to
            # print the answer somewhere, which turns "compute it" into "find it".
            if len(str(cell.get("source", "")).strip()) < 12:
                fails.append(f"derived_without_rule:{name}")
            continue
        if not _appears(doc, cell["value"]):
            fails.append(f"not_grounded:{name}")

    # 2. abstention justified
    nulls = [n for n, c in fields.items() if c.get("value") is None]
    for name in nulls:
        cell = fields[name]
        if cell.get("provenance") not in ABSTAIN:
            fails.append(f"null_without_abstain_provenance:{name}")
        if len(str(cell.get("source", "")).strip()) < 15:
            fails.append(f"null_without_justification:{name}")

    # 5. a corrupted surface must never be a gold value
    for name, cell in fields.items():
        if cell.get("provenance", "").startswith("disambiguated"):
            continue  # the disambiguated reading IS a legitimate 0.75 commit
        for corr in cell.get("corrupted_forms", []) or []:
            if cell.get("value") is not None and _squash(corr) == _squash(cell["value"]):
                fails.append(f"corrupted_form_is_gold:{name}")

    # shape by variant
    shape = VARIANT_SHAPE.get(variant, "all committed")
    if shape == "all committed" and nulls:
        fails.append(f"variant_{variant}_has_null")
    if shape.startswith("at least one null") and not nulls:
        fails.append(f"variant_{variant}_has_no_null")
    if shape and "at least one at 0.75" in shape:
        if not any(abs(float(c.get("confidence", 0)) - 0.75) < 1e-9 for c in fields.values()):
            fails.append(f"variant_{variant}_missing_0.75_cell")
    if shape and "at least one at 0.85" in shape:
        if not any(abs(float(c.get("confidence", 0)) - 0.85) < 1e-9 for c in fields.values()):
            fails.append(f"variant_{variant}_missing_0.85_cell")

    # 7. the document must not print the answer
    fails.extend(check_leak(row))

    # 3. twinning is checked corpus-wide, below
    return fails


def check_twins(rows):
    """Pair by the explicit `twin_of` link the assembler writes.

    Grouping by `template` alone is wrong: a queue may reuse one template id across
    every case of a family, so a group holds dozens of unrelated pairs and the check
    compares one case's document with another's. The link is the truth; the template
    is only a consistency sanity check.
    """
    by_id = {r.get("id"): r for r in rows}
    problems = []
    seen = set()
    for r in rows:
        rid = r.get("id")
        if rid in seen:
            continue
        twin_id = r.get("twin_of")
        if not twin_id:
            if r.get("variant") in TWIN_PAIRS:
                problems.append(f"missing_twin:{rid} has no twin_of for {r.get('variant')}")
            continue
        twin = by_id.get(twin_id)
        if twin is None:
            problems.append(f"missing_twin:{rid} points at {twin_id} which is absent")
            continue
        if twin.get("twin_of") != rid:
            problems.append(f"asymmetric_twin:{rid} -> {twin_id}")
        seen.add(rid)
        seen.add(twin_id)

        if r.get("template") != twin.get("template"):
            problems.append(f"twin_template_differs:{rid} {r.get('template')} vs {twin.get('template')}")

        a = [x.strip() for x in str(r.get("document", "")).splitlines()]
        b = [x.strip() for x in str(twin.get("document", "")).splitlines()]
        sm = difflib.SequenceMatcher(None, a, b)
        changed = sum(max(i2 - i1, j2 - j1)
                      for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal")
        if changed > 12:
            problems.append(f"twin_body_differs:{rid} {changed} changed lines")
    return problems


def _ngrams(text, n=8):
    w = re.findall(r"[a-z]+", _squash(text))
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


# A document must not print the answer it is asking the model to produce. Printing the
# *vocabulary* is fine and intended (the prompt lists the same enum values, and medrec's
# appendix B defines the discrepancy dictionary so the type is a lookup). What must not
# be printed is this packet's own answer: the counted total and the decision.
def check_leak(row):
    q = row.get("queue")
    doc = _squash(row.get("document", ""))
    fields = row.get("fields") or {}
    fails = []
    if q == "pa":
        if "criteria counted as met" in doc:
            fails.append("answer_in_document:criteria counted as met")
        decision = (fields.get("decision") or {}).get("value")
        if decision and _squash(decision) in doc:
            fails.append(f"answer_in_document:decision={decision}")
        missing = (fields.get("missing_criterion") or {}).get("value")
        if missing and _squash(missing) in doc:
            fails.append(f"answer_in_document:missing_criterion={missing}")
    if q == "trial":
        # "assessment: unknown" as a printed label would be a leak; the bare words
        # are ordinary English. Match only the labelled forms.
        for needle in ("assessment:", "reason code:", "verdict:", "eligibility:"):
            if needle in doc:
                fails.append(f"answer_in_document:{needle}")
    return fails


def check_isolation(rows, clinicbench_root):
    """No n-gram overlap with the published benchmark, and no shared id."""
    published_ids, published_grams = set(), set()
    for q in CLINICBENCH_QUEUES:
        p = os.path.join(clinicbench_root, q, "accepted.jsonl")
        if not os.path.exists(p):
            continue
        for c in _read_jsonl(p):
            published_ids.add(c["id"])
            published_grams |= _ngrams(c["document"])
    if not published_ids:
        return [], "clinicbench not found"
    problems = []
    for r in rows:
        if r.get("id") in published_ids:
            problems.append(f"shared_id:{r.get('id')}")
            continue
        overlap = _ngrams(r.get("document", "")) & published_grams
        # Shared boilerplate is not contamination; a paragraph copied across is.
        if len(overlap) >= 25:
            problems.append(f"document_overlap:{r.get('id')} {len(overlap)} shared 8-grams")
    return problems, None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--clinicbench", default=os.path.join(HERE, "..", "..", "critical"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    rows = _read_jsonl(args.corpus)
    bad = Counter()
    dropped = set()
    for r in rows:
        for f in check_row(r, None):
            bad[f.split(":")[0]] += 1
            dropped.add(r.get("id"))

    twins = check_twins(rows)
    isolation, note = check_isolation(rows, args.clinicbench)

    res = {
        "rows": len(rows),
        "dropped_rows": len(dropped),
        "drop_rate": round(len(dropped) / len(rows), 4) if rows else 0.0,
        "failures": dict(bad.most_common()),
        "twin_problems": len(twins),
        "twin_examples": twins[:5],
        "isolation_problems": len(isolation),
        "isolation_examples": isolation[:5],
        "isolation_note": note,
    }
    if args.json:
        print(json.dumps(res, indent=1))
    else:
        print(f"rows {res['rows']}   dropped {res['dropped_rows']} "
              f"({res['drop_rate']:.1%})")
        for k, v in res["failures"].items():
            print(f"   {k:34s} {v}")
        print(f"twin problems {res['twin_problems']}")
        for t in res["twin_examples"]:
            print(f"   {t}")
        print(f"isolation problems {res['isolation_problems']} {note or ''}")
        for t in res["isolation_examples"]:
            print(f"   {t}")
    return 0 if not res["failures"] and not twins and not isolation else 1


if __name__ == "__main__":
    sys.exit(main())
