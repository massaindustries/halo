#!/usr/bin/env python3
"""Training-row builder: sludge handling record, queue ``sludge``.

Rows follow the shared training contract::

    {"id", "queue": "sludge", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``batch_ref`` (id), ``plant`` (name), ``sludge_type`` (name),
``dry_solids_pct`` (number, per cent of the wet mass), ``quantity_t`` (number,
reported in kilograms in the derived variant), ``dry_tonnes`` (number, withheld
and computed in the derived variant), ``destination`` (derived enum:
land_application / incineration / landfill / unknown), ``disposal_date``.  The
recorded route is computed from the solids content and the appendix rule and is
never printed as a labelled answer.  Variants cycle clean, derived,
conflict_resolved, conflict_unresolved, disambiguated, legible_control, absent,
illegible; the pair key is ``idx // 2``.  Provenance maps to confidence exactly
as in the other builders: verbatim 0.97, derived:* 0.85, disambiguated:* 0.75,
absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* EU Sewage Sludge Directive 86/278/EEC --
  https://eur-lex.europa.eu/eli/dir/1986/278/oj
  Borrowed: sludge is tracked consignment by consignment, with the solids
  content recorded and the agricultural use of the material limited by rule.
* EU Urban Waste Water Treatment Directive 91/271/EEC --
  https://eur-lex.europa.eu/eli/dir/1991/271/oj
  Borrowed: sludge handling is recorded at the works and the route taken by
  each batch is documented against the batch reference.
* EU Drinking Water Directive 2020/2184 (shared utility records practice) --
  https://eur-lex.europa.eu/eli/dir/2020/2184/oj
  Borrowed: the instrument record is the system of record and each figure is
  carried with the source it came from.

CLI: ``python train_builders/sludge.py --n 250 --out train/sludge.jsonl
--seed 20261212`` writes the JSONL corpus after a grounding self-check.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

QUEUE = "sludge"
FIELDS = [
    "batch_ref",
    "plant",
    "sludge_type",
    "dry_solids_pct",
    "quantity_t",
    "dry_tonnes",
    "destination",
    "disposal_date",
]
VARIANTS = [
    "clean",
    "derived",
    "conflict_resolved",
    "conflict_unresolved",
    "disambiguated",
    "legible_control",
    "absent",
    "illegible",
]
ENUM_FIELDS = {"destination"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
KG_PER_TONNE = 1000.0
DEST_INCIN_PCT = 22.0
DEST_LAND_PCT = 8.0

PRECEDENCE_SENTENCE = (
    "Where the provisional handling summary and the works system extract "
    "disagree on the batch reference, the dry tonnage, or the day of "
    "consignment, the works system extract governs and the provisional figure "
    "is retained only as a superseded entry."
)

PLANTS = [
    "Riverside Wastewater Treatment Works",
    "Eastfield Water Reclamation Works",
    "Marlow Wastewater Works",
    "Kingsbridge Treatment Works",
    "Northgate Sludge Treatment Centre",
    "Holmwood Wastewater Works",
]
SLUDGE_TYPES = [
    "waste activated sludge",
    "digested sludge",
    "primary sludge",
    "dewatered cake",
    "thermally dried sludge",
    "mixed primary and surplus sludge",
]
FIRST_NAMES = [
    "Alden", "Berta", "Caspar", "Dalia", "Emil", "Freya", "Gustav", "Hana",
    "Ivo", "Johanna", "Kilian", "Lena", "Milan", "Nadia", "Oren", "Petra",
    "Ruben", "Saskia", "Tomas", "Ute", "Viktor", "Wren", "Yara", "Zoltan",
]
SURNAMES = [
    "Almers", "Bruckner", "Castell", "Dvorak", "Eberhardt", "Falkner",
    "Grimaldi", "Hartwig", "Iversen", "Janssens", "Kovacs", "Lindqvist",
    "Marchetti", "Nowak", "Ostermann", "Pellizzari", "Quentin", "Rinaldi",
    "Sorensen", "Thalbach", "Urbanek", "Vogel", "Wendland", "Zielinski",
]
READ_NOTES = [
    "sample taken at the dispatch point by the works operator",
    "figure taken from the works system at the point of consignment",
    "sample taken on the morning round and logged the same day",
    "figure confirmed against the works record before dispatch",
    "sample taken after the dewatering stage and logged at the works",
]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("letter", "numeral", "2"),
}
ABSENT_TARGETS = ["batch_ref", "sludge_type", "disposal_date"]
ILLEGIBLE_TARGETS = ["batch_ref", "sludge_type", "disposal_date"]
CONFLICT_TARGETS = ["dry_tonnes", "disposal_date", "batch_ref"]

# Generic desk prose.  Deliberately free of every gold value, of the word
# "destination", and of any derived-enum token (as whole words).
INTRO = [
    "This record brings together the treatment and handling entries for one batch of sludge so that the route taken by the batch can be followed from the works to its final handling.",
    "It is compiled by the operations desk whenever a batch leaves the works, and it carries the figures recorded at the point of consignment.",
    "The batch described here is one of many produced at the same works, and the records for neighbouring batches are filed under their own references.",
    "The figures printed in the summary are taken from the works system and are not re-keyed by the compiling desk.",
    "The quantity is recorded as received at the works, and the solids content is shown as a percentage of the wet mass.",
    "Where a batch is dewatered before it leaves the site, the recorded solids content reflects the state of the batch at the moment of consignment.",
    "The record is compiled after the batch closes, so that the quantity, the solids content and the handling figures are all final.",
    "Nothing here is taken from a customer account; every figure comes from the works instruments and the consignment sheet.",
    "Readers who want to follow the arithmetic should work from the entries below, because the desk keeps the recorded figures rather than only the tonnage that follows from them.",
    "A batch may be held on site between treatment stages, and the record notes only the state at the point the batch was consigned.",
]
HANDLING = [
    "A batch is accepted into the record only when the works and the batch reference on the consignment sheet agree.",
    "Batches are kept apart by works and by the day they close, so that one consignment is not counted in two records.",
    "Where a batch is split before consignment, each part is carried as its own line and the works reference is repeated against each.",
    "The quantity is recorded in metric tonnes of wet material as consigned, and any dry figure follows from it and the solids content.",
    "The works system of record keeps each consignment with the method by which its handling was set, and that setting is not shown here.",
    "A batch the system cannot accept is held aside and queried with the works rather than written into the record.",
    "Where a batch has been treated after this record was opened, the later treatment is added as a supplement rather than written over the original line.",
    "The solids content is measured on a sample taken at consignment and is shown to one decimal place.",
    "No figure in the entries below is overwritten; a correction is added as a further line with the reason for it.",
    "Where a sample cannot be taken, the batch is held at the works until a figure can be recorded.",
]
INTEGRITY = [
    "The works extract and the provisional summary are produced from the same system of record but at different stages, so a figure may be refreshed between the two.",
    "Where the two extracts disagree, the record prints both and the appendix states which is to be relied upon.",
    "Each figure in the summary is carried with the name of the extract it came from, so a reviewer can trace it back.",
    "The consignment entries are the works record for the batch and are reproduced here as they stand in the system.",
    "Duplicate lines for the same consignment are recognised by their batch reference and their day and are carried only once.",
    "The desk does not correct a works or a batch reference from memory; a doubtful entry is queried with the operations team.",
    "The original extracts are retained behind this record so that any printed figure can be traced to the extract that supplied it.",
    "Corrections received after compilation are added as a note at the end rather than written over an earlier line.",
    "The record deliberately keeps a disagreement that has not been settled visible, because a difference that has been smoothed away cannot later be examined.",
    "Where a figure follows from a rule rather than being read from the system, the appendix names the rule.",
]
AUDIT = [
    "The record is retained with the works extract and the provisional summary for the standard records period.",
    "Access to the file is limited to the operations team, the works team, and auditors working on the site.",
    "Queries about this record are sent to the desk that compiled it, quoting the document reference in the heading.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement.",
    "The tonnage in the summary is checked against the recorded quantity and solids content before the record is filed.",
    "Where a figure has been worked out under a rule rather than read from the system, the appendix names the rule.",
    "Copies printed for the works are marked as copies, while the filed electronic copy remains the copy of record.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "The record covers one batch; work on other batches is filed under its own reference.",
    "A reviewer may ask for the underlying extracts at any time, and they are produced from the system of record.",
]
CLOSING = [
    "Readers should quote the batch reference and the day from the summary when they raise a query about this record.",
    "A query about a consignment should refer to the consignment as it left the works rather than only to the summary figure.",
    "A report from the receiving site is kept on file separately and is not reproduced in this record.",
    "The operations desk asks that a batch whose figure cannot be taken be reported as soon as it is held, rather than reconstructed at the end of the month.",
    "A tonnage that rests on a figure taken from the works history is marked as such in the entries below.",
    "Readers should not carry a figure from one batch into another; each record stands on its own batch.",
    "Where a batch has been split, both parts are needed before the total tonnage can be taken.",
    "The appendix that ends this record states, in the utility own procedure, how the handling of the batch is to be read.",
    "Questions about the instruments themselves are sent to the works team, not to the desk that compiled this record.",
    "A supplement should state the day of the consignment it adds and the batch it belongs to.",
]


def confidence_for(provenance: str) -> float:
    if provenance in ("verbatim", "verbatim_number"):
        return 0.97
    if provenance.startswith("derived"):
        return 0.85
    if provenance.startswith("disambiguated"):
        return 0.75
    if provenance in ABSTAIN:
        return 0.05
    raise ValueError(f"unknown provenance {provenance!r}")


def cell(value, provenance: str, source: str) -> dict:
    conf = confidence_for(provenance)
    if provenance in ABSTAIN and value is not None:
        raise ValueError(f"{provenance!r} must be null, got {value!r}")
    if provenance not in ABSTAIN and value is None:
        raise ValueError(f"{provenance!r} must carry a value")
    return {"value": value, "source": source, "confidence": conf, "provenance": provenance}


def _word_in(token: str, text: str) -> bool:
    return re.search(r"(?<![A-Za-z0-9_])" + re.escape(token) + r"(?![A-Za-z0-9_])", text) is not None


def _fmt(field: str, value) -> str:
    if field in ("dry_solids_pct", "quantity_t", "dry_tonnes"):
        return f"{value:.1f}"
    return str(value)


def _destination(pct: float) -> str:
    if pct >= DEST_INCIN_PCT:
        return "incineration"
    if pct >= DEST_LAND_PCT:
        return "land_application"
    return "landfill"


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    plant = rng.choice(PLANTS)
    sludge_type = rng.choice(SLUDGE_TYPES)
    category = rng.choices(
        ["incineration", "land_application", "landfill"], weights=[3, 5, 2])[0]
    if category == "incineration":
        dry_solids_pct = round(rng.uniform(22.6, 34.8), 1)
    elif category == "land_application":
        dry_solids_pct = round(rng.uniform(8.2, 21.8), 1)
    else:
        dry_solids_pct = round(rng.uniform(2.0, 7.8), 1)
    destination = _destination(dry_solids_pct)
    quantity_t = round(rng.uniform(4.5, 480.0), 1)
    kg = int(round(quantity_t * KG_PER_TONNE))
    dry_tonnes = round(quantity_t * dry_solids_pct / 100.0, 1)
    dry_tonnes_alt = round(dry_tonnes + rng.choice([-2.5, -1.4, 3.1, 4.7, 6.2]), 1)
    if dry_tonnes_alt <= 0 or dry_tonnes_alt == dry_tonnes:
        dry_tonnes_alt = round(dry_tonnes + 5.5, 1)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    disposal_date = f"2026-{month:02d}-{day:02d}"
    shift = rng.choice([-3, -2, -1, 1, 2, 3])
    disposal_date_alt = (datetime(2026, month, day) + timedelta(days=shift)).strftime("%Y-%m-%d")
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"

    def pick(pool: str, exclude: str) -> str:
        while True:
            c = rng.choice(pool)
            if c != exclude:
                return c

    block = [pick(digits, ambig_char), pick(digits, ambig_char), ambig_char,
             pick(letters, ambig_char), ambig_char, pick(letters, ambig_char)]
    batch_ref = "SLB-2026-" + "".join(block)
    alt_block = list(block)
    alt_block[0] = "9" if block[0] != "9" else "8"
    batch_ref_alt = "SLB-2026-" + "".join(alt_block)
    return {
        "plant": plant,
        "sludge_type": sludge_type,
        "batch_ref": batch_ref,
        "batch_ref_alt": batch_ref_alt,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "dry_solids_pct": dry_solids_pct,
        "quantity_t": quantity_t,
        "kg": kg,
        "dry_tonnes": dry_tonnes,
        "dry_tonnes_alt": dry_tonnes_alt,
        "destination": destination,
        "disposal_date": disposal_date,
        "disposal_date_alt": disposal_date_alt,
        "doc_ref": f"SDG-{rng.randint(100000, 999999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    text = " ".join(
        s.replace("__PLANT__", case["plant"]).replace("__TYPE__", case["sludge_type"])
        for s in picked
    )
    return text


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this record",
        "",
        "### A.1 The dry tonnage",
        "",
        "The summary gives the quantity of wet material consigned and its solids "
        "content as a percentage of the wet mass. The dry tonnage follows from the "
        "two: the recorded quantity is multiplied by the solids content divided by "
        "one hundred, and the result is rounded to one decimal place. No dry figure "
        "is taken from anywhere else in this record.",
        "",
        "### A.2 The handling recorded for the batch",
        "",
        "The handling is set from the solids content alone, using the utility "
        "procedure in the table below. A batch whose solids content falls at or "
        "over the upper step is sent for thermal destruction; at or over the lower "
        "step and under the upper step it is spread on agricultural land; under the "
        "lower step it is tipped at a waste cell. The handling is never read from a "
        "label in the body of this record.",
        "",
        "| Dry solids (per cent of wet mass) | Handling recorded |",
        "| --- | --- |",
        "| 22.0 or more | sent for thermal destruction |",
        "| 8.0 or more and under 22.0 | spread on agricultural land |",
        "| under 8.0 | tipped at a waste cell |",
        "",
        "### A.3 Units and conversion",
        "",
        "Quantity is reported in metric tonnes in the summary. Where a quantity is "
        "reported in kilograms, the utility converts it at one thousand kilograms "
        "to the tonne and rounds the result to one decimal place; no other "
        "conversion is applied to a reported quantity.",
        "",
        "### A.4 Sources and precedence",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. "
        "The consignment entries are the works record for the batch."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry cannot be read, the record transcribes it as "
        "unreadable rather than guessing it from the surrounding entries. An "
        "estimated entry is never written into the summary or the consignment "
        "table. A reader who finds an unreadable entry should ask the compiling "
        "desk for the original extract.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | The batch reference is printed in the register font as a "
                "single string on the consignment label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["batch_ref"].split("-")[-1]
    exemplified = "-".join(block)
    pos = block.index(ch)
    ordinal = ["first", "second", "third", "fourth", "fifth", "sixth"][pos]
    line = (
        f"| Label read-back | The final block of the batch reference is read back as "
        f"{exemplified}; the {ordinal} symbol of that block is the {true_kind} {ch}, "
        f"not the {alt_kind} {alt_char}. |"
    )
    return line, True


def _render(idx: int, seed: int):
    variant = VARIANTS[idx % len(VARIANTS)]
    pair_key = idx // 2
    template_idx = pair_key % 3
    template = ["sludge-form-a", "sludge-prose-b", "sludge-extract-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7, case)
    handling = _para(doc_rng, HANDLING, 7, case)
    integrity = _para(doc_rng, INTEGRITY, 7, case)
    audit = _para(doc_rng, AUDIT, 7, case)
    closing = _para(doc_rng, CLOSING, 5, case)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_quantity = variant == "derived"

    display_fields = ["batch_ref", "plant", "sludge_type", "dry_solids_pct",
                      "quantity_t", "dry_tonnes", "disposal_date"]

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "batch_ref":
            return case["batch_ref_alt"] if conflict_target == "batch_ref" else case["batch_ref"]
        if field == "plant":
            return case["plant"]
        if field == "sludge_type":
            return case["sludge_type"]
        if field == "dry_solids_pct":
            return f"{case['dry_solids_pct']:.1f}"
        if field == "quantity_t":
            if derived_quantity:
                return f"{case['kg']} kg"
            return f"{case['quantity_t']:.1f}"
        if field == "dry_tonnes":
            if derived_quantity:
                return None
            return str(case["dry_tonnes_alt"]) if conflict_target == "dry_tonnes" else f"{case['dry_tonnes']:.1f}"
        if field == "disposal_date":
            return case["disposal_date_alt"] if conflict_target == "disposal_date" else case["disposal_date"]
        raise ValueError(field)

    def label_for(field: str) -> str:
        return {
            "batch_ref": "Batch reference",
            "plant": "Works",
            "sludge_type": "Sludge type",
            "dry_solids_pct": "Dry solids (% of wet mass)",
            "quantity_t": ("Quantity (reported in kilograms)" if derived_quantity
                           else "Quantity (tonnes)"),
            "dry_tonnes": "Dry tonnage (tonnes)",
            "disposal_date": "Day of consignment",
        }[field]

    line_by_field: dict = {}

    def record(field: str, line: str) -> None:
        if conflict_target != field and obscure != field and hide != field:
            line_by_field[field] = line

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            lines.append("| Code | Meaning | Entry |")
            lines.append("| --- | --- | --- |")
            code = {"batch_ref": "BAT", "plant": "WKS", "sludge_type": "TYP",
                    "dry_solids_pct": "SOL", "quantity_t": "QTY",
                    "dry_tonnes": "DRY", "disposal_date": "DAT"}
            meaning = {"batch_ref": "batch reference", "plant": "works",
                       "sludge_type": "sludge type", "dry_solids_pct": "solids content",
                       "quantity_t": "quantity", "dry_tonnes": "dry tonnage",
                       "disposal_date": "day of consignment"}
            for field in display_fields:
                value = shown_value(field)
                if value is None:
                    continue
                line = f"| {code[field]} | {meaning[field]} | {value} |"
                lines.append(line)
                record(field, line)
        else:
            lines.append("| Field | Entry |")
            lines.append("| --- | --- |")
            for field in display_fields:
                value = shown_value(field)
                if value is None:
                    continue
                line = f"| {label_for(field)} | {value} |"
                lines.append(line)
                record(field, line)
        return lines

    def extract_table() -> list:
        rows = [
            ("batch_ref", "| Batch reference | " + case["batch_ref"] + " |"),
            ("plant", "| Works | " + case["plant"] + " |"),
            ("sludge_type", "| Sludge type | " + case["sludge_type"] + " |"),
            ("dry_solids_pct", f"| Dry solids (% of wet mass) | {case['dry_solids_pct']:.1f} |"),
            ("quantity_t", f"| Quantity (tonnes) | {case['quantity_t']:.1f} |"),
            ("dry_tonnes", f"| Dry tonnage (tonnes) | {case['dry_tonnes']:.1f} |"),
            ("disposal_date", "| Day of consignment | " + case["disposal_date"] + " |"),
        ]
        lines = ["| Works system field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__extract"] = line
        return lines

    def consignment_table() -> list:
        note_a = doc_rng.choice(READ_NOTES)
        note_b = doc_rng.choice(READ_NOTES)
        if derived_quantity:
            qty_label = "Quantity (reported in kilograms)"
            qty_value = f"{case['kg']} kg"
        else:
            qty_label = "Quantity (tonnes)"
            qty_value = f"{case['quantity_t']:.1f}"
        return [
            "| Consignment entry | Value | Method |",
            "| --- | --- | --- |",
            f"| {qty_label} | {qty_value} | {note_a} |",
            f"| Dry solids (% of wet mass) | {case['dry_solids_pct']:.1f} | {note_b} |",
        ]

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Works | {case['plant']} |",
            f"| Compiled by | {compiler}, operations desk |",
            "| Pages | 4 including the appendix |",
            "| Sources filed behind this record | works system extract, provisional handling summary |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Works system extract", "",
                 "The works system transmitted the following entries for the same "
                 "batch; they are reproduced here exactly as received.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Consignment label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Sludge handling record — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Provisional handling summary" if conflict_target else "Handling summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Consignment record", ""] + consignment_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Sludge memorandum — consignment and handling", "",
            f"To: operations desk file ({case['doc_ref']})", "",
            f"From: {compiler}, operations desk", "",
            "Subject: handling record for the batch described below", "",
            intro, "", handling, "",
        ]
        title = "Provisional handling summary" if conflict_target else "Batch facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Consignment record", ""] + consignment_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Works system extract — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Provisional handling summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded consignment record", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Consignment record (decoded)", ""] + consignment_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__extract"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "batch_ref":
        alt_fmt = case["batch_ref_alt"]
    elif conflict_target == "dry_tonnes":
        alt_fmt = f"{case['dry_tonnes_alt']:.1f}"
    elif conflict_target == "disposal_date":
        alt_fmt = case["disposal_date_alt"]

    target_fmt = None
    if hide in ("batch_ref", "sludge_type", "disposal_date"):
        target_fmt = case[hide]
    elif obscure in ("batch_ref", "sludge_type", "disposal_date"):
        target_fmt = case[obscure]

    label_word = {"batch_ref": "batch reference", "plant": "works",
                  "sludge_type": "sludge type", "dry_solids_pct": "solids content",
                  "quantity_t": "quantity", "dry_tonnes": "dry tonnage",
                  "disposal_date": "day of consignment"}

    for field in ("batch_ref", "plant", "sludge_type", "dry_solids_pct",
                  "quantity_t", "dry_tonnes", "disposal_date"):
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word[field]} is printed anywhere in this record; "
                               f"the summary, the consignment table, and the appendix carry "
                               f"no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word[field]} entry is obscured in the "
                               f"scanned record and transcribed only as unreadable, so it "
                               f"cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this record print different values for the "
                               f"{label_word[field]} and the record states no precedence "
                               f"between them, so neither governs.")
        elif field == "quantity_t" and derived_quantity:
            gold[field] = cell(case["quantity_t"], "derived:kg_to_t", line_by_field[field])
        elif field == "dry_tonnes" and derived_quantity:
            gold[field] = cell(case["dry_tonnes"], "derived:dry_tonnes_from_quantity",
                               line_by_field["quantity_t"])
        elif field == "batch_ref" and variant == "disambiguated":
            gold[field] = cell(case["batch_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(case[field], "verbatim", governing_line(field))

    gold["destination"] = cell(case["destination"], "derived:destination_from_solids",
                               line_by_field["dry_solids_pct"])
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this sludge handling record, give the batch reference, the works and the sludge type; the solids content and the quantity consigned; the dry tonnage; the handling recorded for the batch; and the day it was consigned.",
        "From the sludge record, report the batch reference, the works, the sludge type, the solids content, the quantity consigned, the dry tonnage, the handling recorded for the batch, and the day of consignment.",
        "Read the sludge handling record and state the batch reference, the works, the sludge type, the solids content and quantity consigned, the dry tonnage, the handling recorded for the batch, and the day it was consigned.",
    ]
    row = {
        "id": f"sludge-{idx:06d}",
        "queue": QUEUE,
        "variant": variant,
        "template": template,
        "document": document,
        "query": queries[pair_key % len(queries)],
        "gold": gold,
    }
    meta = {
        "idx": idx,
        "pair_key": pair_key,
        "template_idx": template_idx,
        "hide": hide,
        "obscure": obscure,
        "conflict_target": conflict_target,
        "alt_fmt": alt_fmt,
        "target_fmt": target_fmt,
        "kg": case["kg"],
        "quantity_t": case["quantity_t"],
        "dry_solids_pct": case["dry_solids_pct"],
        "dry_tonnes": case["dry_tonnes"],
        "destination": case["destination"],
        "derived_quantity": derived_quantity,
        "quantity_line": line_by_field.get("quantity_t"),
        "label_line": label_line,
        "case_ref": case["batch_ref"],
    }
    return row, meta


def build_row(idx: int, seed: int = 20261212) -> dict:
    row, _meta = _render(idx, seed)
    return row


def _check_row(row: dict, meta: dict) -> None:
    doc = row["document"]
    rid = row["id"]
    words = len(doc.split())
    if not (900 <= words <= 1600):
        raise ValueError(f"{rid}: document word count {words} outside 900-1600")
    separators = len(re.findall(r"(?m)^\|[\s:\-|]+\|$", doc))
    if separators < 2:
        raise ValueError(f"{rid}: fewer than two tables ({separators})")
    if "## Appendix" not in doc:
        raise ValueError(f"{rid}: appendix heading missing")
    if list(row.keys()) != ["id", "queue", "variant", "template", "document", "query", "gold"]:
        raise ValueError(f"{rid}: row keys {list(row.keys())}")
    if row["queue"] != QUEUE or row["variant"] not in VARIANTS:
        raise ValueError(f"{rid}: bad queue/variant")
    if list(row["gold"].keys()) != FIELDS:
        raise ValueError(f"{rid}: gold fields {list(row['gold'].keys())}")
    low = doc.lower()
    if "destination" in low:
        raise ValueError(f"{rid}: derived field name 'destination' printed in document")
    for token in ("land_application", "incineration", "landfill", "unknown"):
        if _word_in(token, low):
            raise ValueError(f"{rid}: derived enum token {token!r} printed in document")

    nulls = []
    for field in FIELDS:
        c = row["gold"][field]
        if list(c.keys()) != ["value", "source", "confidence", "provenance"]:
            raise ValueError(f"{rid}.{field}: cell keys {list(c.keys())}")
        if c["confidence"] != confidence_for(c["provenance"]):
            raise ValueError(f"{rid}.{field}: confidence/provenance mismatch")
        if c["provenance"] in ABSTAIN:
            nulls.append(field)
            if c["value"] is not None:
                raise ValueError(f"{rid}.{field}: abstention provenance with a value")
            if len(c["source"]) < 15:
                raise ValueError(f"{rid}.{field}: null source too short")
            if field in ENUM_FIELDS:
                raise ValueError(f"{rid}.{field}: enum field must never be null")
            continue
        if c["value"] is None:
            raise ValueError(f"{rid}.{field}: committed provenance with null value")
        if len(c["source"]) < 8 or c["source"] not in doc:
            raise ValueError(f"{rid}.{field}: source is not a document substring")
        if field in ENUM_FIELDS:
            pass  # computed; the source line carries the solids content
        elif field == "quantity_t" and meta["derived_quantity"]:
            if f"{meta['kg']} kg" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived quantity source lacks the kilogram figure")
            if c["value"] != round(meta["kg"] / KG_PER_TONNE, 1):
                raise ValueError(f"{rid}.{field}: derived quantity does not recompute")
        elif field == "dry_tonnes" and meta["derived_quantity"]:
            if c["value"] != meta["dry_tonnes"]:
                raise ValueError(f"{rid}.{field}: derived dry tonnage does not match the case")
            if c["value"] != round(meta["quantity_t"] * meta["dry_solids_pct"] / 100.0, 1):
                raise ValueError(f"{rid}.{field}: derived dry tonnage does not recompute")
        else:
            if _fmt(field, c["value"]) not in doc:
                raise ValueError(f"{rid}.{field}: value {_fmt(field, c['value'])!r} not printed")

    variant = row["variant"]
    expected_nulls = {
        "clean": 0, "derived": 0, "conflict_resolved": 0, "disambiguated": 0,
        "legible_control": 0, "absent": 1, "illegible": 1, "conflict_unresolved": 1,
    }[variant]
    if len(nulls) != expected_nulls:
        raise ValueError(f"{rid}: variant {variant} has nulls {nulls}, expected {expected_nulls}")
    if variant == "absent":
        if row["gold"][meta["hide"]]["provenance"] != "absent":
            raise ValueError(f"{rid}: absent target provenance wrong")
        if meta["target_fmt"] and meta["target_fmt"] in doc:
            raise ValueError(f"{rid}: absent value {meta['target_fmt']!r} leaks into document")
    if variant == "illegible":
        target = meta["obscure"]
        if row["gold"][target]["provenance"] != "illegible":
            raise ValueError(f"{rid}: illegible target provenance wrong")
        if "[illegible]" not in doc:
            raise ValueError(f"{rid}: illegible marker missing")
        if meta["target_fmt"] and meta["target_fmt"] in doc:
            raise ValueError(f"{rid}: illegible value {meta['target_fmt']!r} leaks into document")
    if variant.startswith("conflict"):
        if meta["alt_fmt"] not in doc:
            raise ValueError(f"{rid}: conflicting alternative value missing from document")
        if variant == "conflict_resolved":
            if PRECEDENCE_SENTENCE not in doc:
                raise ValueError(f"{rid}: precedence sentence missing")
            if row["gold"][meta["conflict_target"]]["provenance"] != "verbatim":
                raise ValueError(f"{rid}: resolved conflict target must be verbatim")
        else:
            if PRECEDENCE_SENTENCE in doc:
                raise ValueError(f"{rid}: precedence sentence present in unresolved twin")
            if row["gold"][meta["conflict_target"]]["provenance"] != "conflict_unresolved":
                raise ValueError(f"{rid}: unresolved conflict target provenance wrong")
    if variant == "derived":
        if row["gold"]["quantity_t"]["provenance"] != "derived:kg_to_t":
            raise ValueError(f"{rid}: derived variant lacks the kilogram conversion")
        if row["gold"]["dry_tonnes"]["provenance"] != "derived:dry_tonnes_from_quantity":
            raise ValueError(f"{rid}: derived variant lacks the computed dry tonnage")
        line = meta["quantity_line"] or ""
        if "kg" not in line:
            raise ValueError(f"{rid}: derived variant quantity is not shown in kilograms")
        if "tonnes" in line.lower():
            raise ValueError(f"{rid}: derived variant prints a tonne quantity")
    if variant == "disambiguated":
        c = row["gold"]["batch_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated batch provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["dry_tonnes"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: dry tonnage must be verbatim in {variant}")


def _check_pairs(rows: list, metas: list) -> None:
    for start in range(0, len(rows) - 1, 2):
        a, b = rows[start], rows[start + 1]
        ma, mb = metas[start], metas[start + 1]
        if ma["pair_key"] != mb["pair_key"]:
            raise ValueError(f"{a['id']}/{b['id']}: pair key mismatch")
        if a["template"] != b["template"]:
            raise ValueError(f"{a['id']}/{b['id']}: twin template mismatch")
        if ma["case_ref"] != mb["case_ref"]:
            raise ValueError(f"{a['id']}/{b['id']}: twin case mismatch")
        pair = (a["variant"], b["variant"])
        if pair == ("conflict_resolved", "conflict_unresolved"):
            cleaned = a["document"].replace(" " + PRECEDENCE_SENTENCE, "")
            if cleaned != b["document"]:
                raise ValueError(f"{a['id']}/{b['id']}: conflict twins differ beyond the precedence sentence")
        if pair == ("disambiguated", "legible_control"):
            if ma["label_line"] and mb["label_line"] and ma["label_line"] in a["document"]:
                cleaned = a["document"].replace(ma["label_line"], mb["label_line"])
                if cleaned != b["document"]:
                    raise ValueError(f"{a['id']}/{b['id']}: glyph twins differ beyond the label line")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Build sludge handling training rows.")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/sludge.jsonl")
    parser.add_argument("--seed", type=int, default=20261212)
    args = parser.parse_args(argv)
    if args.n <= 0:
        parser.error("--n must be positive")

    rows, metas = [], []
    for idx in range(args.n):
        row, meta = _render(idx, args.seed)
        _check_row(row, meta)
        rows.append(row)
        metas.append(meta)
    _check_pairs(rows, metas)

    out_path = Path(args.out)
    if str(out_path.parent) not in ("", "."):
        out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} rows to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
