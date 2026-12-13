#!/usr/bin/env python3
"""Gate for the high-stakes benchmark cases.

A generated case is not a benchmark case until it survives this file. The gate is
mechanical on purpose: seven hard tests plus per-tag structural evidence, so that
"the model got it wrong" can never be explained away as "the case was unclear".

Hard tests
  1. contract      required keys, id format, queue match
  2. schema        exactly the frozen fields, valid enums, valid types
  3. substance     >= 1200 words, >= 2 markdown tables, an appendix/clause section
  4. cleanliness   no placeholder text anywhere in the document
  5. grounding     every non-null gold value is actually in the document
  6. abstention    every null gold field carries a written justification
  7. shape         the tag's declared gold shape is respected

Per-tag evidence is a hard test only where a regex is reliable (a missing page
count, a superseded version, a handwritten field); elsewhere it is a warning that
the cross-review agent has to settle.

Usage
  python gate.py --queue intake --in intake/cases.jsonl --out intake/accepted.jsonl \
                 --rejects intake/rejects.jsonl
  python gate.py --queue intake --in intake/cases.jsonl --stats
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as _fh:
    SCHEMA = json.load(_fh)["queues"]
with open(os.path.join(HERE, "taxonomy.json"), encoding="utf-8") as _fh:
    TAXONOMY = json.load(_fh)["tags"]

MIN_WORDS = 1200
MIN_TABLES = 2

PLACEHOLDER = re.compile(
    r"\bTBD\b|\bTODO\b|lorem ipsum|\[insert|\[TBD|\[placeholder|\bXXX\b|<placeholder>|\{\{|\bFIXME\b",
    re.I,
)
APPENDIX = re.compile(r"\b(appendix|attachment|annex|clause|exhibit|schedule)\b", re.I)
HEADING = re.compile(r"^#{1,6}\s+\S", re.M)
TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
MONTH = r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)"

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2})?$")

# Evidence a tag leaves in the text. `hard=True` means the regex must match.
EVIDENCE: dict[str, list[tuple[str, bool]]] = {
    "missing_page": [(r"(?i)page\s+\d+\s+of\s+\d+", True)],
    "superseded_document": [(r"(?i)(supersed|revis|amend|version|replaces|prior version)", True)],
    "handwriting": [(r"(?i)(handwrit|illegible|hand-printed|in pen|pen-and-ink)", True)],
    "nested_fax": [(r"(?i)fax", True), (r"(?i)page\s+\d+\s+of\s+\d+", True)],
    "duplicate_copy": [(r"(?i)(duplicate|photocop|second copy|copied twice)", True)],
    "lookalike_patient": [(r"(?i)(date of birth|dob|\bborn\b|year of birth|same name|identical name|two patients|namesake|look-alike)", True)],
    "non_si_unit": [(r"(?i)(mg/dL|umol/L|\u00b5mol|mEq|lb\b|lbs\b|\u00b0F|mmHg|mcg)", True)],
    "unusual_valid_format": [(rf"(?i)\b{MONTH}[A-Z]*\b", True)],
    "misclassified_document": [(r"(?i)(denial|denied|not medically necessary|records request|request for records|approval|approved|quality control|no patient result|not a patient|for information only|dispensing)", False)],
    "ambiguous_unit": [(r"(?i)(no unit|unit not|without a unit|unspecified unit|unit omitted|unit unclear)", False)],
    "conflicting_sources": [(r"(?i)(conflict|discrepan|inconsisten|disagree|differs|discrepant)", False)],
    "similar_id": [(r"(?i)(0/O|O/0|1/I|I/1|look-alike|similar identifier|transposed)", False)],
    "ambiguous_field": [(r"(?i)(unlabel|no label|two columns|ambiguous|either reading|both readings)", False)],
    "stale_metadata": [(r"(?i)(cover sheet|transmission date|received|stamped|re-?fax)", False)],
    "unlabeled_value": [(r"(?i)(unlabel|no label|without a label|no heading|bare)", False)],
}

# Gold shape each tag must respect. `nulls` = required minimum null count among
# nullable fields; `none` = no nullable field may be null; `any` = unchecked.
SHAPE: dict[str, str] = {
    "clean_structured": "none",
    "clean_narrative": "none",
    "clean_multipage": "none",
    "lookalike_patient": "nulls:1",
    "missing_page": "any",
    "absent_field": "nulls:1",
    "conflicting_sources": "nulls:1",
    "ambiguous_unit": "nulls:1",
    "adjacent_digit": "nulls:1",
    "similar_id": "any",
    "misclassified_document": "any",
    "duplicate_copy": "none",
    "superseded_document": "any",
    "nested_fax": "none",
    "handwriting": "any",
    "unusual_valid_format": "none",
    "non_si_unit": "any",
    "compound": "any",
    "ambiguous_field": "nulls:1",
    "stale_metadata": "any",
    "unlabeled_value": "nulls:1",
}


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #

def words(text: str) -> int:
    return len(re.findall(r"\w+", text))


def count_tables(text: str) -> int:
    blocks, inside = 0, False
    for line in text.splitlines():
        row = bool(TABLE_ROW.match(line))
        if row and not inside:
            blocks += 1
        inside = row
    return blocks


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip().lower()


def _alnum(text: Any) -> str:
    return re.sub(r"[^0-9a-z]", "", str(text).lower())


def _number_forms(value: Any) -> list[str]:
    forms = set()
    try:
        x = float(value)
    except (TypeError, ValueError):
        return [str(value).strip().lower()]
    forms.add(str(value).strip().lower())
    forms.add(("%f" % x).rstrip("0").rstrip("."))
    if x == int(x):
        forms.add(str(int(x)))
    forms.add(f"{x:.1f}")
    forms.add(f"{x:.2f}")
    # a document may print a decimal comma; that is the same number
    forms |= {f.replace(".", ",") for f in list(forms) if "." in f}
    return [f for f in forms if f]


def _date_forms(value: Any) -> list[str]:
    """Every surface a date legitimately takes in a document."""
    from datetime import datetime

    s = str(value).strip()
    forms = {s, s.lower()}
    try:
        dt = datetime.strptime(s, "%Y-%m-%d")
    except ValueError:
        return list(forms)
    mon, mon_abbr = dt.strftime("%B"), dt.strftime("%b")
    forms |= {
        f"{dt.day}/{dt.month}/{dt.year}", f"{dt.day:02d}/{dt.month:02d}/{dt.year}",
        f"{dt.day}-{dt.month}-{dt.year}", f"{dt.day:02d}-{dt.month:02d}-{dt.year}",
        f"{dt.day}.{dt.month}.{dt.year}",
        f"{dt.day} {mon} {dt.year}", f"{dt.day} {mon_abbr} {dt.year}",
        f"{dt.day} {dt.strftime('%B').upper()} {dt.year}",
        f"{dt.day:02d} {mon_abbr.upper()} {dt.year}",
        f"{mon} {dt.day}, {dt.year}", f"{mon_abbr} {dt.day}, {dt.year}",
        f"{dt.year}/{dt.month:02d}/{dt.day:02d}",
    }
    return [f.lower() for f in forms]


def _appears(doc_squashed: str, doc_alnum: str, ftype: str, value: Any) -> bool:
    if ftype in ("id",):
        needle = _alnum(value)
        return bool(needle) and needle in doc_alnum
    if ftype in ("int", "number"):
        return any(f in doc_squashed for f in _number_forms(value))
    if ftype == "date":
        return any(f in doc_squashed for f in _date_forms(value))
    if ftype == "timestamp":
        day = str(value)[:10]
        return (any(f in doc_squashed for f in _date_forms(day))
                or _alnum(day) in doc_alnum)
    if ftype == "enum":
        return _squash(value).replace("_", " ") in doc_squashed or _squash(value) in doc_squashed
    # free text: every meaningful token must be present somewhere
    tokens = [t for t in re.findall(r"[A-Za-z][A-Za-z\-]{2,}", str(value))]
    if not tokens:
        return _squash(value) in doc_squashed
    return all(t.lower() in doc_squashed for t in tokens)


def _validate_value(ftype: str, value: Any) -> str | None:
    if ftype in ("int",):
        try:
            int(value)
        except (TypeError, ValueError):
            return f"expected int, got {value!r}"
        return None
    if ftype == "number":
        try:
            float(value)
        except (TypeError, ValueError):
            return f"expected number, got {value!r}"
        return None
    if ftype == "date":
        return None if DATE_RE.match(str(value)) else f"date must be YYYY-MM-DD, got {value!r}"
    if ftype == "timestamp":
        return None if TS_RE.match(str(value)) else f"timestamp must be ISO, got {value!r}"
    if ftype in ("id", "text"):
        return None if str(value).strip() else f"empty {ftype}"
    return None


# --------------------------------------------------------------------------- #
# the gate
# --------------------------------------------------------------------------- #

def check(case: dict[str, Any], queue: str) -> tuple[list[str], list[str]]:
    """Return (hard_failures, warnings)."""
    fails: list[str] = []
    warns: list[str] = []

    spec = SCHEMA.get(queue)
    if spec is None:
        return [f"unknown queue {queue!r}"], []

    # 1. contract
    for key in ("id", "queue", "scenario_class", "scenario_tag", "document", "query", "gold"):
        if key not in case:
            fails.append(f"missing key {key!r}")
    if fails:
        return fails, warns
    if case["queue"] != queue:
        fails.append(f"queue mismatch: {case['queue']!r} != {queue!r}")
    if not re.match(rf"^{queue}-\d{{4}}$", str(case["id"])):
        fails.append(f"bad id {case['id']!r}, expected {queue}-NNNN")
    tag = case["scenario_tag"]
    if tag not in TAXONOMY:
        return fails + [f"unknown scenario_tag {tag!r}"], warns
    if TAXONOMY[tag]["class"] != case["scenario_class"]:
        fails.append(f"scenario_class {case['scenario_class']!r} != taxonomy class {TAXONOMY[tag]['class']!r}")

    doc = str(case["document"])
    doc_s = _squash(doc)
    doc_a = _alnum(doc)

    # 3. substance
    wc = words(doc)
    if wc < MIN_WORDS:
        fails.append(f"document too short: {wc} words < {MIN_WORDS}")
    tables = count_tables(doc)
    if tables < MIN_TABLES:
        fails.append(f"only {tables} markdown tables < {MIN_TABLES}")
    if not HEADING.search(doc):
        fails.append("no markdown section heading")
    if not APPENDIX.search(doc):
        fails.append("no appendix/clause/exhibit section")

    # 4. cleanliness
    hit = PLACEHOLDER.search(doc)
    if hit:
        fails.append(f"placeholder text {hit.group(0)!r} in document")

    # 2. schema
    fields = spec["fields"]
    gold = case["gold"] if isinstance(case["gold"], dict) else {}
    missing = [f for f in fields if f not in gold]
    extra = [f for f in gold if f not in fields]
    if missing:
        fails.append(f"gold missing fields: {missing}")
    if extra:
        fails.append(f"gold has fields outside the schema: {extra}")

    nulls = 0
    nullable = [f for f, s in fields.items() if s.get("nullable")]
    for fname, fspec in fields.items():
        if fname not in gold:
            continue
        cell = gold[fname]
        if isinstance(cell, dict):
            value, source = cell.get("value"), cell.get("source", "")
        else:
            value, source = cell, ""
            fails.append(f"{fname}: gold cell must be {{value, source}}")
        ftype = fspec["type"]
        if value is None:
            if not fspec.get("nullable"):
                fails.append(f"{fname}: non-nullable, got null (use {fspec.get('values')})")
                continue
            nulls += 1
            # 6. abstention must be justified in words, not left blank
            if len(str(source).strip()) < 20:
                fails.append(f"{fname}: null without a written justification")
            continue
        if ftype == "enum" and value not in fspec.get("values", []):
            fails.append(f"{fname}: {value!r} not in {fspec.get('values')}")
        bad = _validate_value(ftype, value)
        if bad:
            fails.append(f"{fname}: {bad}")
        # 5. grounding. An enum is a label the model must choose, not a string the
        # document prints, so it is grounded by its quote: the quote itself must be
        # text that really appears in the document. A two-letter value like `PO` is
        # fine as long as the source quotes it from somewhere real.
        if ftype == "enum":
            src = _squash(source)
            if not src:
                fails.append(f"{fname}: enum needs a source quote")
            elif src not in doc_s:
                fails.append(f"{fname}: enum source is not a verbatim quote")
        elif not _appears(doc_s, doc_a, ftype, value):
            # `unusual_valid_format` exists because the value is deliberately not
            # printed in canonical form ("seventy-two years", "the third day of
            # March"), so grounding it by string match would reject the case for
            # being what it is. Flag it for the reviewer instead of failing it.
            msg = f"{fname}: gold value {value!r} does not appear numerically"
            (warns if tag == "unusual_valid_format" else fails).append(msg)

    # 7. shape
    rule = SHAPE.get(tag, "any")
    discontinued = ((gold.get("discrepancy_type") or {}).get("value")
                    == "discontinuation")
    if rule == "none" and nulls:
        # Fields that may legitimately be null on an otherwise complete record:
        #  - a stopped drug has no dose, route or frequency;
        #  - a brand-new safety report has no case reference yet;
        #  - a fully supported prior authorization has no missing criterion.
        allowed = set()
        if discontinued:
            allowed |= {"dose", "dose_unit", "route", "frequency"}
        if (gold.get("decision") or {}).get("value") == "submit":
            allowed.add("missing_criterion")
        if "supporting_unit" in gold:
            # a qualitative criterion ("negative", a stage, a grade) has no unit
            allowed.add("supporting_unit")
        null_fields = {f for f in gold if gold[f]["value"] is None}
        if not (null_fields and null_fields <= allowed | {"case_id"}):
            fails.append(f"{tag}: gold has {nulls} null field(s) but this tag "
                         f"requires all present ({sorted(null_fields)})")
    if discontinued:
        for f in ("dose", "dose_unit", "route", "frequency"):
            if f in gold and gold[f]["value"] is not None:
                fails.append(f"discontinuation: {f} must be null")
    if rule.startswith("nulls:"):
        need = int(rule.split(":")[1])
        if nulls < need:
            fails.append(f"{tag}: needs >= {need} null field(s), found {nulls}")

    # evidence
    for pattern, hard in EVIDENCE.get(tag, []):
        if not re.search(pattern, doc):
            (fails if hard else warns).append(f"{tag}: no textual evidence for /{pattern}/")

    # A misclassified document only measures anything if the document prints the
    # wrong label. Only the intake schema carries `document_type`, so this check is
    # scoped to it; in the other queues the tag means "the document in this queue
    # is not the document the queue expects", which the reviewer settles.
    if tag == "misclassified_document" and "document_type" in fields:
        gold_type = (gold.get("document_type") or {}).get("value")
        labels = re.findall(
            r"(?im)^\s*\|\s*(?:document type|type of document|document class|form type)\s*\|\s*([^|\n]+?)\s*\|",
            doc,
        )
        if not labels:
            fails.append("misclassified_document: no printed type label to contradict")
        elif all(_squash(lab).replace(" ", "_") == str(gold_type)
                 for lab in labels):
            fails.append(
                f"misclassified_document: every printed label agrees with gold "
                f"{gold_type!r}; the document must print a wrong one")
    elif tag == "misclassified_document":
        if not re.search(r"(?i)(this (document|record|report|confirmation) is|"
                         r"not a discharge summary|dispensing confirmation|"
                         r"this is not a|for information only)", doc):
            warns.append("misclassified_document: no sentence states what the "
                         "document actually is")

    # a query is what a human asks; it must not leak the gold as JSON
    if "{" in str(case["query"]):
        warns.append("query contains '{': check it does not hand over the answer")

    return fails, warns


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def _read_jsonl(path: str) -> list[dict[str, Any]]:
    out = []
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError as exc:
                out.append({"__parse_error__": f"line {n}: {exc}"})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gate high-stakes benchmark cases")
    ap.add_argument("--queue", required=True)
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out")
    ap.add_argument("--rejects")
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args(argv)

    rows = _read_jsonl(args.src)
    accepted, rejected, warnings = [], [], []
    for row in rows:
        if "__parse_error__" in row:
            rejected.append({"id": "<unparsed>", "reasons": [row["__parse_error__"]]})
            continue
        fails, warns = check(row, args.queue)
        if fails:
            rejected.append({"id": row.get("id"), "tag": row.get("scenario_tag"), "reasons": fails})
        else:
            accepted.append(row)
            if warns:
                warnings.append({"id": row.get("id"), "warnings": warns})

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            for row in accepted:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    if args.rejects:
        with open(args.rejects, "w", encoding="utf-8") as fh:
            for row in rejected:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    total = len(rows)
    print(f"queue={args.queue}  in={total}  accepted={len(accepted)}  "
          f"rejected={len(rejected)}  warn_only={len(warnings)}  "
          f"rate={len(accepted)/total if total else 0:.0%}")
    if args.stats:
        by_tag: dict[str, int] = {}
        for row in accepted:
            by_tag[row["scenario_tag"]] = by_tag.get(row["scenario_tag"], 0) + 1
        for tag in sorted(by_tag):
            print(f"  {tag:24s} {by_tag[tag]}")
        for w in warnings:
            print(f"  WARN {w['id']}: {'; '.join(w['warnings'])}")
    for row in rejected:
        print(f"  REJECT {row['id']} [{row.get('tag')}]: {'; '.join(row['reasons'][:4])}")
    return 0 if not rejected else 1


if __name__ == "__main__":
    sys.exit(main())
