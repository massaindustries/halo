#!/usr/bin/env python3
"""Training-row builder: asset inspection report, queue ``inspection``.

Rows follow the shared training contract::

    {"id", "queue": "inspection", "variant", "template", "document",
     "query", "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``inspection_ref`` (id), ``asset`` (text), ``method`` (text),
``findings`` (text), ``defect_class`` (derived enum: none / minor / major /
safety_critical / unknown), ``next_due`` (date), ``engineer`` (text).  The
condition class is concluded from the engineer's words and the next examination
date is advanced from the visit date by the stated interval; neither the class
nor the advanced date is ever printed as a labelled answer.  Variants cycle
clean, derived, conflict_resolved, conflict_unresolved, disambiguated,
legible_control, absent, illegible; the pair key is ``idx // 2`` (adjacent rows
share one generated case and one template).  Provenance maps to confidence
exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* IEC 60079-17:2023 (explosive atmospheres -- inspection and maintenance) --
  https://webstore.iec.ch/publication/63421
  Borrowed: an inspection records an examination method and the observations
  taken at named points, which is why this report keeps the method and the
  point readings beside the visit.
* API 510, Pressure Vessel Inspection Code --
  https://www.api.org/products-and-services/standards/important-standards-announcements/standard-510
  Borrowed: a vessel carries a due date for its next examination set by an
  interval, which is why the next due date is kept as a date derived from the
  visit and the interval rather than as a free text remark.
* ISO 8601-1:2019 (date and time representation) --
  https://www.iso.org/standard/70907.html
  Borrowed: dates travel in the order year, month and day, which is why every
  date in this report is written in that order.

CLI: ``python train_builders/inspection.py --n 250 --out train/inspection.jsonl
--seed 20261212`` writes the JSONL corpus after a grounding self-check.
"""

from __future__ import annotations

import argparse
import calendar
import json
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

QUEUE = "inspection"
FIELDS = [
    "inspection_ref",
    "asset",
    "method",
    "findings",
    "defect_class",
    "next_due",
    "engineer",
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
ENUM_FIELDS = {"defect_class"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the inspection report and the operator's asset register entry "
    "disagree on the asset, the method of examination, or the engineer of "
    "record, the asset register entry governs and the report figure is retained "
    "only as a superseded report entry."
)

ASSET_KINDS = [
    "Booster pump", "Circulation motor", "Isolation valve", "Extract fan",
    "Air compressor", "Storage tank", "Dosing pump", "Agitator drive",
    "Transfer screw", "Cooling coil", "Gearbox", "Feed conveyor",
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
METHODS = [
    "external visual examination",
    "internal visual examination",
    "ultrasonic wall-thickness survey",
    "thermographic survey",
    "close examination of the flameproof enclosure",
    "magnetic-particle examination of the welds",
]
POINT_NOTES = [
    "reading checked against the instrument log",
    "reading returned after a brief retry of the probe",
    "reading taken during a test of the instrument link",
    "reading taken from the instrument stored record",
    "reading checked against the site's own routine round",
]
FINDINGS = [
    ("No defect was recorded at this visit: the enclosure coating is intact, "
     "all fasteners are tight, and the earth continuity check passed.", "none"),
    ("Light surface corrosion was recorded on the mounting bracket and the "
     "paint on the base plate is scuffed; the asset remains fit to serve.",
     "minor"),
    ("Cracking was recorded along the weld seam and the gasket has hardened to "
     "the point that it must be renewed before the asset returns to service.",
     "major"),
    ("The seal protecting the enclosure was recorded as broken, so the "
     "equipment is no longer protected against the surrounding atmosphere and "
     "people could reach a live part; the asset was withdrawn from service at "
     "once.", "safety_critical"),
]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("numeral", "letter", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
ABSENT_TARGETS = ["inspection_ref", "findings", "engineer"]
ILLEGIBLE_TARGETS = ["inspection_ref", "engineer", "asset", "next_due"]
CONFLICT_TARGETS = ["asset", "method", "engineer"]

# Generic desk prose.  Deliberately free of every gold value, of the derived
# field name, and of the condition-class words.
INTRO = [
    "This report records one asset inspection carried out in the field and filed with the asset's integrity history.",
    "The installation named in the summary was examined on the date shown, and the observations taken at that visit are reproduced here.",
    "The report is compiled by the asset integrity desk from the field engineer's visit sheet and the readings returned by the instruments used.",
    "Each entry kept in the report preserves the wording of the record that produced it, together with the item it belongs to.",
    "Nothing in the report is carried over from an earlier visit or from a scheduled programme; every entry describes the visit printed above it.",
    "The engineer's visit sheet and the measurement record are placed one above the other so that a reviewer can compare the condition seen at the visit with the readings that support it.",
    "A reader following the visit should read the observations first and then the measurements, because the desk compares the two in that order.",
    "The report covers one asset at one location; inspections of other equipment are filed under their own reports.",
    "The compiled copy is filed with the visit sheet, the instrument record, and the previous certificate for the asset.",
    "Where a record states a quantity in a unit other than the unit of the summary, the desk applies the rule written in the appendix rather than rewriting the record.",
]
INSPECTION = [
    "The method used at the visit was chosen for the equipment type and the atmosphere in which it stands, and the method is reproduced with the visit it belongs to.",
    "Observations are recorded at the points at which they were taken, and the desk keeps the points in the order the engineer walked them.",
    "A reading taken at a point is transcribed exactly as the instrument reported it and is not smoothed to a round figure.",
    "Where a reading is missing, the gap is left visible and is not filled from a neighbouring point.",
    "The condition of the asset is described in the engineer's own words and is not reduced to a single figure in the report.",
    "Measurements are taken from the instrument record and the observations from the visit sheet, without mixing the two sources.",
    "The desk does not adjust an observation to match what the programme expected of the asset; the visit is written as it stands.",
    "A point that could not be reached at the visit is marked as such rather than recorded with the reading from another point.",
    "The instrument used at each point is named beside the reading so that the source of every figure can be traced.",
    "The desk does not correct a doubtful observation from memory; the observation is queried and the answer is filed with the report.",
]
INTEGRITY = [
    "Observations arrive from the engineer's visit sheet and the readings from the instrument record, and the desk matches each to the item it belongs to before it is added to the report.",
    "An observation that cannot be matched with confidence is held aside and is not written into the report until the matching question is settled.",
    "Duplicate readings of the same point at the same item are recognised and filed only once.",
    "Where two records describe the same quantity, the desk keeps the wording of the record that the appendix names as governing.",
    "Dates are written in the order year, month and day, so a visit taken across a calendar boundary is read with its parts rather than in a local habit.",
    "The desk does not correct a doubtful reading from memory; the reading is queried and the answer is filed with the report.",
    "The original records are retained behind the compiled report so that any entry can be traced back to the record that supplied it.",
    "Corrections received after compilation are added as a further entry rather than written over an earlier line.",
    "The report deliberately keeps an unsettled point visible, because a gap that has been smoothed away afterwards cannot be explained.",
    "A certificate received after the visit is filed as a supplement and does not overwrite the observations of the visit.",
]
AUDIT = [
    "The compiled report is retained with the visit sheet, the instrument record, and the previous certificate for the asset.",
    "A reviewer can trace each entry in the summary back to the record named beside it in the tables that follow.",
    "Retention follows the desk's normal period for integrity records, after which the file passes to the archive store.",
    "Access to the file is limited to the asset integrity desk, the site's maintenance team, and auditors working on this asset.",
    "Questions about this report are sent to the desk that compiled it, quoting the document reference in the heading rather than a point.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact at the desk.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end.",
    "The arithmetic and the dates in the summary are checked against the records before the report is filed with the asset history.",
    "Where a reported unit differs from the unit of the summary, the appendix records the rule the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the asset and the date of the visit from the summary when they question how the asset's condition was recorded.",
    "A question about a visit should refer to the point at which a reading was taken, rather than only to the summary entry.",
    "Contacts for the operator's integrity team are held in the desk directory and are not reproduced in this report.",
    "The desk asks the engineer to report a missing observation as soon as the gap is noticed, rather than reconstructing it later.",
    "An entry that has been superseded by a corrected entry is marked as superseded rather than deleted from the copy of record.",
    "Forecasts and scheduled programmes are not used to fill a missing reading or observation anywhere in this report.",
    "Anyone filing a supplement should state the record and the point at which the supplemented entry was produced.",
    "The appendix that ends this report states, in the desk's own procedure, how the condition class is concluded and how a date is advanced by an interval.",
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


def _fmt(field: str, value) -> str:
    return str(value)


def _add_months(d: datetime, months: int) -> datetime:
    total = d.month - 1 + months
    year = d.year + total // 12
    month = total % 12 + 1
    last = calendar.monthrange(year, month)[1]
    return datetime(year, month, min(d.day, last))


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    inspection_ref = "INS-2026-" + "".join(block)
    kind = rng.choice(ASSET_KINDS)
    tag = f"{rng.choice(['PMP', 'MTR', 'VLV', 'FAN', 'CMP', 'TNK'])}-{rng.randint(1000, 9999)}"
    asset = f"{kind} {tag}"
    tag_alt = tag[:-1] + str((int(tag[-1]) + 1) % 10)
    asset_alt = f"{kind} {tag_alt}"
    method = rng.choice(METHODS)
    method_alt = rng.choice([m for m in METHODS if m != method])
    engineer = f"{rng.choice(FIRST_NAMES)} {rng.choice(SURNAMES)}"
    engineer_alt = f"{rng.choice(FIRST_NAMES)} {rng.choice(SURNAMES)}"
    while engineer_alt == engineer:
        engineer_alt = f"{rng.choice(FIRST_NAMES)} {rng.choice(SURNAMES)}"
    month = rng.randint(1, 12)
    day = rng.randint(1, 26)
    inspection_date = datetime(2026, month, day)
    inspection_date_iso = inspection_date.strftime("%Y-%m-%d")
    interval_months = rng.choice([12, 24, 36, 60])
    next_due_dt = _add_months(inspection_date, interval_months)
    next_due = next_due_dt.strftime("%Y-%m-%d")
    findings_text, defect_class = rng.choice(FINDINGS)
    points = []
    base = rng.uniform(48.0, 96.0)
    for i in range(6):
        reading = round(base + rng.uniform(-6.0, 14.0), 1)
        points.append({
            "pid": f"P-{i + 1:02d}",
            "location": rng.choice(["drive end bearing", "non-drive end bearing",
                                    "gearbox sump", "weld seam", "base plate",
                                    "terminal enclosure", "coupling guard"]),
            "reading": f"{reading:.1f} degC",
            "note": rng.choice(POINT_NOTES),
        })
    return {
        "inspection_ref": inspection_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "asset": asset,
        "asset_alt": asset_alt,
        "method": method,
        "method_alt": method_alt,
        "findings": findings_text,
        "defect_class": defect_class,
        "engineer": engineer,
        "engineer_alt": engineer_alt,
        "inspection_date": inspection_date,
        "inspection_date_iso": inspection_date_iso,
        "interval_months": interval_months,
        "next_due": next_due,
        "points": points,
        "doc_ref": f"RPT-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — how this report is read",
        "",
        "### A.1 The condition class of the asset",
        "",
        "The desk reads the engineer's observations as a whole and records a "
        "single class for the asset, taken from the wording of the visit rather "
        "than from a figure. The wording is mapped as follows:",
        "",
        "| Wording of the visit | Class recorded |",
        "| --- | --- |",
        "| no defect of any kind was recorded | the visit closes with no class of fault |",
        "| a light fault, such as corrosion, scuffing, or a housekeeping lapse, that does not affect fitness to serve | the lower class of fault |",
        "| a fault, such as cracking or leakage, that has to be put right before the asset returns to service | the higher class of fault |",
        "| a fault that removes the protection of the equipment or puts people in danger | the class reserved for safety of the installation |",
        "| the observations cannot be read at all | the class cannot be settled |",
        "",
        "The class is taken from the wording of the visit as a whole and not "
        "from a single word in it, and it is never left empty: where the "
        "position cannot be settled from the wording, the desk records that the "
        "class cannot be settled rather than leaving the entry blank.",
        "",
        "### A.2 Dates, intervals, and units",
        "",
        "Dates are written in the order year, month and day. Where the visit "
        "states the interval at which the next examination falls due rather "
        "than the date itself, the desk advances the date of the visit by that "
        "whole number of months and writes the resulting date; where the day of "
        "the month does not exist in the resulting month, the last day of that "
        "month is taken. No other conversion is applied to a date, and a "
        "reading in another unit is converted only where a rule for it is "
        "stated.",
        "",
        "### A.3 Sources in this report",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the record named beside it. "
        "The instrument record is the operator's measured record for the asset."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry in a scanned record cannot be read, the report "
        "transcribes that entry as unreadable rather than estimating it from "
        "the surrounding lines. An estimated entry is never written into the "
        "summary or the point table. Readers who find an unreadable entry "
        "should ask the compiling desk for the original record.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard report font and are "
                "coded as a single reference string on the inspection label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["inspection_ref"].split("-")[-1]
    exemplified = "-".join(block)
    pos = block.index(ch)
    ordinal = ["first", "second", "third", "fourth", "fifth", "sixth"][pos]
    line = (
        f"| Label read-back | The final block is read back as {exemplified}; the {ordinal} "
        f"symbol of that block is the {true_kind} {ch}, not the {alt_kind} {alt_char}. |"
    )
    return line, True


def _render(idx: int, seed: int):
    variant = VARIANTS[idx % len(VARIANTS)]
    pair_key = idx // 2
    template_idx = pair_key % 3
    template = ["inspection-form-a", "inspection-memo-b", "inspection-extract-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    while compiler == case["engineer"]:
        compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7)
    inspection_para = _para(doc_rng, INSPECTION, 7)
    integrity = _para(doc_rng, INTEGRITY, 7)
    audit = _para(doc_rng, AUDIT, 7)
    closing = _para(doc_rng, CLOSING, 5)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_interval = variant == "derived"

    defect_class_value = case["defect_class"]
    if hide == "findings" or obscure == "findings":
        defect_class_value = "unknown"

    SUMMARY_ORDER = ("inspection_ref", "asset", "method", "findings",
                     "engineer", "next_due")
    LABELS = {
        "inspection_ref": "Inspection reference",
        "asset": "Asset",
        "method": "Method",
        "findings": "Findings",
        "engineer": "Engineer",
        "next_due": "Next inspection due",
    }

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "inspection_ref":
            return case["inspection_ref"]
        if field == "asset":
            return case["asset_alt"] if conflict_target == "asset" else case["asset"]
        if field == "method":
            return case["method_alt"] if conflict_target == "method" else case["method"]
        if field == "findings":
            return case["findings"]
        if field == "engineer":
            return case["engineer_alt"] if conflict_target == "engineer" else case["engineer"]
        if field == "next_due":
            if derived_interval:
                return f"{case['interval_months']} months from {case['inspection_date_iso']}"
            return case["next_due"]
        raise ValueError(field)

    def label_value(field: str):
        label = LABELS[field]
        if field == "next_due" and derived_interval:
            label = "Next inspection due (stated as an interval)"
        return label, shown_value(field)

    line_by_field: dict = {}

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            seg = {"inspection_ref": "Header", "asset": "Item", "method": "Item",
                   "findings": "Item", "engineer": "Header", "next_due": "Header"}
            meaning = {"inspection_ref": "inspection reference", "asset": "asset",
                       "method": "method", "findings": "findings",
                       "engineer": "engineer", "next_due": "next inspection due"}
            lines += ["| Line | Meaning | Entry |", "| --- | --- | --- |"]
            for field in SUMMARY_ORDER:
                _label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {seg[field]} | {meaning[field]} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
        else:
            lines += ["| Field | Entry |", "| --- | --- |"]
            for field in SUMMARY_ORDER:
                label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {label} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
        return lines

    def extract_table() -> list:
        rows = [
            ("inspection_ref", "| Header | inspection reference | " + case["inspection_ref"] + " |"),
            ("asset", "| Item | asset | " + case["asset"] + " |"),
            ("method", "| Item | method | " + case["method"] + " |"),
            ("findings", "| Item | findings | " + case["findings"] + " |"),
            ("engineer", "| Header | engineer | " + case["engineer"] + " |"),
            ("next_due", "| Header | next inspection due | " + case["next_due"] + " |"),
        ]
        lines = ["| Line | Meaning | Value in the register |", "| --- | --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__ext"] = line
        return lines

    ordered = list(reversed(case["points"])) if derived_interval else list(case["points"])
    point_lines = []
    for p in ordered:
        point_lines.append(f"| {p['pid']} | {p['location']} | {p['reading']} | {p['note']} |")

    def point_table() -> list:
        head = ["| Point | Location | Reading | Note |", "| --- | --- | --- | --- |"]
        return head + point_lines

    compile_date = (case["inspection_date"] + timedelta(days=1)).strftime("%Y-%m-%d")

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Inspection date | {case['inspection_date_iso']} |",
            f"| Compiled | {compile_date} by {compiler}, asset integrity desk |",
            "| Pages | 4 including the appendix |",
            "| Records filed behind this report | visit sheet, instrument record, previous certificate |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Operator asset register extract", "",
                 "The operator transmitted the following entries for the same "
                 "inspection; they are reproduced here exactly as received.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Inspection label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Asset inspection report — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Inspection summary" if not conflict_target else "Report summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Measurement points", ""] + point_table() + [""]
        lines += [inspection_para, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Inspection memorandum — condition and next examination", "",
            f"To: asset integrity desk file ({case['doc_ref']})", "",
            f"From: {compiler}, asset integrity desk", "",
            f"Date: {compile_date}", "",
            "Subject: the condition of the asset below and the next examination to be arranged", "",
            intro, "", inspection_para, "",
        ]
        title = "Report summary" if conflict_target else "Inspection facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Measurement points", ""] + point_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Inspection extract read against the operator asset register — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Report summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded report lines", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Measurement points", ""] + point_table() + [""]
        lines += [inspection_para, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__ext"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "asset":
        alt_fmt = case["asset_alt"]
    elif conflict_target == "method":
        alt_fmt = case["method_alt"]
    elif conflict_target == "engineer":
        alt_fmt = case["engineer_alt"]

    target_fmt = None
    if hide in ("inspection_ref", "findings", "engineer"):
        target_fmt = str(case[hide])
    if obscure in ("inspection_ref", "engineer", "asset", "next_due"):
        target_fmt = str(case[obscure])

    label_words = {
        "inspection_ref": "inspection reference",
        "asset": "asset",
        "method": "method",
        "findings": "findings",
        "engineer": "engineer",
        "next_due": "next inspection due date",
    }
    direct_values = {
        "inspection_ref": case["inspection_ref"],
        "asset": case["asset"],
        "method": case["method"],
        "findings": case["findings"],
        "engineer": case["engineer"],
        "next_due": case["next_due"],
    }
    for field in SUMMARY_ORDER:
        label_word = label_words[field]
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this report; the summary, "
                               f"the point table, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned record "
                               f"and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two records in this report print different values for the {label_word} "
                               f"and the report states no precedence between them, so neither governs.")
        elif field == "next_due" and derived_interval:
            gold[field] = cell(case["next_due"], "derived:interval_months", line_by_field[field])
        elif field == "inspection_ref" and variant == "disambiguated":
            gold[field] = cell(case["inspection_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    if hide != "findings" and obscure != "findings":
        enum_anchor = line_by_field["findings"]
    else:
        enum_anchor = line_by_field["method"]
    gold["defect_class"] = cell(defect_class_value, "derived:class_from_findings", enum_anchor)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this asset inspection report, give the inspection reference, the asset, the method, the findings, the condition class, the next inspection due date, and the engineer.",
        "From the asset inspection report, report the inspection reference and asset, the method used, the findings recorded, the condition class, the next examination due date, and the engineer of record.",
        "Read the inspection report and state the inspection reference, the asset and method, the findings, the condition class, the next inspection due date, and the engineer.",
    ]
    row = {
        "id": f"inspection-{idx:06d}",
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
        "inspection_date": case["inspection_date"],
        "inspection_date_iso": case["inspection_date_iso"],
        "interval_months": case["interval_months"],
        "next_due": case["next_due"],
        "defect_class": defect_class_value,
        "label_line": label_line,
        "case_ref": case["inspection_ref"],
        "derived_interval": derived_interval,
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
    if "defect_class" in low or "safety_critical" in low:
        raise ValueError(f"{rid}: derived field name printed in document")
    for token in ("none", "minor", "major", "critical"):
        if re.search(rf"\b{token}\b", low):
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
            if c["value"] != meta["defect_class"]:
                raise ValueError(f"{rid}.{field}: condition class does not follow from the visit")
        elif field == "next_due" and meta["derived_interval"]:
            anchor = f"{meta['interval_months']} months from {meta['inspection_date_iso']}"
            if anchor not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived date source lacks the interval figure")
            if c["value"] != _add_months(meta["inspection_date"], meta["interval_months"]).strftime("%Y-%m-%d"):
                raise ValueError(f"{rid}.{field}: derived date does not recompute")
            if _fmt(field, c["value"]) in doc:
                raise ValueError(f"{rid}.{field}: derived date printed in document")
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
        if row["gold"]["next_due"]["provenance"] != "derived:interval_months":
            raise ValueError(f"{rid}: derived variant lacks the interval conversion")
        ids = re.findall(r"(?m)^\| (P-\d\d) \|", doc)
        if ids == sorted(ids):
            raise ValueError(f"{rid}: derived variant point table is not shuffled")
    if variant == "disambiguated":
        c = row["gold"]["inspection_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        c = row["gold"]["inspection_ref"]
        if c["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control reference must be verbatim")
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["next_due"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: next inspection due must be verbatim in {variant}")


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
    parser = argparse.ArgumentParser(description="Build inspection training rows (asset inspection report).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/inspection.jsonl")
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
