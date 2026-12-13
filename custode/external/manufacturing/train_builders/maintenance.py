#!/usr/bin/env python3
"""Training-row builder: maintenance work order, queue ``maintenance``.

Rows follow the shared training contract::

    {"id", "queue": "maintenance", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``work_order`` (id), ``asset`` (name), ``type`` (derived enum: preventive
/ corrective / predictive / unknown), ``priority`` (derived enum: low / medium /
high / emergency / unknown), ``opened_date`` (date), ``due_date`` (date),
``status`` (derived enum: open / in_progress / closed / overdue / unknown), and
``downtime_h`` (number).  The three derived enums are read from the classification
wording and the newest activity entry under the appendix rule and are never
printed as a labelled answer.  Variants cycle clean, derived, conflict_resolved,
conflict_unresolved, disambiguated, legible_control, absent, illegible; the pair
key is ``idx // 2`` (adjacent rows share one generated case and one template).
Provenance maps to confidence exactly as in the other builders: verbatim 0.97,
derived:* 0.85, disambiguated:* 0.75, absent / conflict_unresolved / illegible
0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* EN 13306 Maintenance terminology --
  https://www.en-standard.eu/bs-en-13306-maintenance-terminology/
  Borrowed: maintenance is split into work raised ahead of a failure and work
  raised in response to one, which is why the origin wording here decides the
  work kind.
* ISO 14224 Collection and exchange of reliability and maintenance data --
  https://www.iso.org/standard/64076.html
  Borrowed: an event is dated by when it was raised, an asset tag travels with
  the record, and the time an asset stood still is kept apart from the repair.
* EN 15341 Maintenance key performance indicators --
  https://www.en-standard.eu/bs-en-15341-maintenance-maintenance-key-performance-indicators/
  Borrowed: downtime is reported as a measured interval in hours, converted from
  whatever unit the crew sheet used.

CLI: ``python train_builders/maintenance.py --n 250 --out train/maintenance.jsonl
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

QUEUE = "maintenance"
FIELDS = [
    "work_order",
    "asset",
    "type",
    "priority",
    "opened_date",
    "due_date",
    "status",
    "downtime_h",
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
ENUM_FIELDS = {"type", "priority", "status"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
NUMERIC_FIELDS = {"downtime_h"}

PRECEDENCE_SENTENCE = (
    "Where the desk note and the maintenance-system extract disagree on the asset "
    "tag, the recorded downtime, or the date the work was raised, the "
    "maintenance-system extract governs and the desk-note entry is retained only "
    "as a superseded entry."
)

ASSETS = [
    "CNC Lathe 04", "Hydraulic Press 12", "Conveyor B-17", "Cooling Tower 2",
    "Air Compressor 7", "Steam Boiler 3", "Robot Cell 5", "Paint Booth 1",
    "Extruder 02", "Filling Line 3", "Packaging Unit 8", "Process Chiller 6",
    "Palletiser 4", "Welding Cell 9", "Surface Grinder 11", "Dough Mixer 2",
    "Assembly Station 14", "Dust Collector 3", "Bottle Filler 5",
    "Label Applicator 2", "Injection Moulder 6", "Blow Moulder 3",
    "Tension Roller 9", "Drive Cabinet 22",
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
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
ORIGIN = {
    "preventive": "the periodic servicing schedule for the asset",
    "corrective": "a failure in service reported from production",
    "predictive": "a condition reading and a rising trend on the asset",
}
URGENCY = {
    "low": "the asset ran without restriction and the call went to the end of the round",
    "medium": "the asset kept running on a temporary measure and the call went into the normal round",
    "high": "the line could not run at its rated output and the call was given the next available crew",
    "emergency": "the asset was released while production stood still and the call was handled without delay",
}
ABSENT_TARGETS = ["asset", "downtime_h", "work_order"]
ILLEGIBLE_TARGETS = ["work_order", "asset", "downtime_h"]
CONFLICT_TARGETS = ["downtime_h", "asset", "opened_date"]

INTRO = [
    "This record gathers the entries filed for one maintenance call raised against a single asset, and it is kept behind the asset history sheet.",
    "The desk keeps the record in the wording reported by the crew and the planner, without smoothing over an entry that was unclear when it was first written.",
    "Every call is opened with a work-order reference that stays with the record from the moment it is raised until the asset is handed back.",
    "The record is compiled from the planner log, the crew sheets, and the extract taken from the maintenance system of record.",
    "Nothing in the record is filled in from a forecast; each entry describes work or observation that someone reported as already done.",
    "The summary at the front of the record repeats the identifiers carried on the work-order sheet that travelled with the crew.",
    "A reader who wants to follow the call should read the activity entries in date order, because the record keeps the whole sequence and not only the last note.",
    "The record covers one call on one asset; work raised on neighbouring assets in the same week is filed under its own reference.",
    "Where the crew and the planner wrote the same fact in different ways, the record keeps both entries and states which of them governs.",
    "The record is written so that an auditor can trace every figure in the summary to the entry named beside it.",
    "A call may be raised by any of several people, and the record does not rank the author of an entry above the fact the entry reports.",
    "The desk compiles the record once a call has been raised and, if the call is still live, adds later entries in sequence as they arrive.",
]
HANDLING = [
    "Calls are raised by the shift planner, by a crew leader, or automatically from a condition reading taken on the asset.",
    "A call carries the asset tag, the date it was raised, and the date by which the work is to be finished.",
    "When a call is taken, the planner writes the origin of the call and the urgency that was reported before any crew is assigned.",
    "A crew leader records when work begins and again when the asset is handed back, so a short call stays visible in the sequence.",
    "Planned servicing follows the interval set for the asset, and the interval is not shortened merely because a crew was idle.",
    "Repairs that follow a failure are raised against the same asset history so that repeat failures can be seen together.",
    "Work that arises from a condition reading is held until the reading is confirmed by a second measurement on the following round.",
    "If a crew cannot start a call, that fact is written as an entry rather than left as a silence in the sequence.",
    "The asset is not returned to production until the crew leader signs the hand-back entry on the work-order sheet.",
    "The time an asset stood still is recorded by the crew as the interval the asset was out of service, and it is entered on the same sheet as the start and the finish.",
    "A temporary measure that keeps an asset running is written down as a measure, with its own entry, and not confused with the repair.",
    "Spare parts drawn for a call are listed on the crew sheet, and the list is filed with the record though it is not repeated here.",
]
INTEGRITY = [
    "Entries reach the desk from the planner terminal, from crew sheets collected at the end of a shift, and from the maintenance system of record.",
    "The desk matches each entry to the call it belongs to before the entry is added to this record.",
    "An entry that cannot be matched with confidence is held in a separate queue and is not written here until the matching question is settled.",
    "Duplicate entries for the same fact are recognised by their date and their author and are filed only once.",
    "Where two entries describe the same fact, the record keeps the wording sent from the maintenance system of record.",
    "A doubtful asset tag is queried with the planner rather than corrected from memory, and the answer is filed with the record.",
    "The original sheets are kept behind the compiled record so that any entry can be traced back to the sheet that supplied it.",
    "Corrections received after compilation are added as a further entry in sequence rather than written over an earlier line.",
    "The record deliberately keeps an unfinished call visible, because a gap that has been smoothed away afterwards cannot be investigated.",
    "Times are read from the crew sheets as local times, so two entries written on the same day are ordered by their clock reading.",
    "A crew sheet that arrives unsigned is queried with the crew leader before its entries are taken into the sequence.",
    "The desk does not merge two calls on the same asset; a repeat call is given its own reference and its own record.",
]
AUDIT = [
    "The compiled record is retained with the asset history sheet and the work-order sheets for the call.",
    "Retention follows the desk normal period for maintenance records, after which the file passes to the archive store.",
    "Access to the file is limited to the maintenance desk, the crews named on the call, and auditors working on this asset.",
    "Queries about this record are sent to the desk that compiled it, quoting the reference in the heading.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end of the sequence.",
    "The arithmetic in the summary is checked against the work-order sheet before the record is filed.",
    "Where a reported unit differs from the unit used in the summary, the appendix records the conversion the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
    "A reviewer can follow the appendix and the activity entries together to confirm how the governing entry was chosen.",
    "The record is held for the same period as the asset history it belongs to, so a query years later is answered from the same file.",
    "An auditor who finds a mismatch between the summary and an entry should quote both, and the desk will correct the compilation rather than the entry.",
]
CLOSING = [
    "Readers should quote the asset tag and the date from the activity entries when they raise a query about a particular call.",
    "A question about the time the asset stood still should refer to the entry that records the start and the finish of the work.",
    "Crew contacts for the assets named on the call are held in the desk directory and are not reproduced in this record.",
    "The desk asks crews to report an unrecorded start or finish as soon as it is noticed, rather than reconstructing the entry at the end of the call.",
    "Estimates are not used to fill a missing date, time, or asset tag anywhere in this record.",
    "Forecast dates from the servicing calendar are kept in the planning file and are not mixed with the reported entries written here.",
    "Anyone filing a supplement should state the asset and the local time at which the supplemented entry was written.",
    "The appendix that ends this record states, in the desk own procedure, how the governing entry is chosen and how a reported interval is converted.",
    "A crew leader who cannot read a printed entry on a collected sheet should ask the desk for the original rather than guessing the wording.",
    "The record is filed when the compilation round ends; a later entry is added in sequence and never written over an earlier line.",
    "A call that is still live when the record is filed is not brought to an invented end; the sequence simply stops where it stops.",
    "The desk keeps one record per call, so a reader looking for the history of an asset should gather the records filed under that asset tag.",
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
    if field in NUMERIC_FIELDS:
        return f"{value:.1f}"
    return str(value)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    asset = rng.choice(ASSETS)
    asset_alt = rng.choice([a for a in ASSETS if a != asset])
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    work_order = "WO-2026-" + "".join(block)
    opened = datetime(2026, rng.randint(1, 10), rng.randint(1, 26),
                      rng.choice([6, 7, 8, 13, 14, 22]))
    interval_days = rng.choice([7, 14, 21, 28, 42, 56])
    due = opened + timedelta(days=interval_days)
    kind = rng.choice(["preventive", "corrective", "predictive"])
    urgency = rng.choice(["low", "medium", "high", "emergency"])
    outcome = rng.choices(["open", "in_progress", "closed", "overdue"],
                          weights=[3, 3, 4, 2])[0]
    raise_phrase = {
        "preventive": "Raised from the periodic servicing schedule for the asset, ahead of any failure in service.",
        "corrective": "Raised after the asset failed in service and production reported the breakdown to the desk.",
        "predictive": "Raised from a condition reading and a rising trend on the asset, before any failure in service.",
    }[kind]
    entries = [(opened.strftime("%Y-%m-%d"), raise_phrase)]
    if outcome == "in_progress":
        started = opened + timedelta(hours=rng.randint(3, 20))
        entries.append((started.strftime("%Y-%m-%d"),
                        "The crew has released the asset and work is under way; the asset is not yet handed back to production."))
    elif outcome == "closed":
        done = opened + timedelta(days=rng.randint(1, min(6, interval_days)), hours=rng.randint(1, 6))
        entries.append((done.strftime("%Y-%m-%d"),
                        "Work was completed and signed off by the crew leader; the asset was handed back to production."))
    if outcome == "overdue":
        ref = due + timedelta(days=rng.randint(1, 10))
    elif outcome == "open":
        ref = opened + timedelta(days=rng.randint(0, interval_days))
    else:
        ref = opened + timedelta(days=max(interval_days, rng.randint(1, 4)))
    ref_date = ref.strftime("%Y-%m-%d")
    if outcome in ("closed", "in_progress"):
        downtime_h = round(rng.uniform(0.5, 12.0), 1)
    else:
        downtime_h = 0.0
    downtime_minutes = int(round(downtime_h * 60))
    downtime_alt = round(downtime_h + rng.choice([-2.5, -1.0, 1.5, 3.0]), 1)
    if downtime_alt <= 0 or downtime_alt == downtime_h:
        downtime_alt = round(downtime_h + 4.5, 1)
    opened_alt = (opened + timedelta(days=rng.choice([-3, -1, 2, 5]))).strftime("%Y-%m-%d")
    entries = [(d, p) for d, p in entries]
    return {
        "work_order": work_order,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "asset": asset,
        "asset_alt": asset_alt,
        "opened_date": opened.strftime("%Y-%m-%d"),
        "opened_alt": opened_alt,
        "due_date": due.strftime("%Y-%m-%d"),
        "interval_days": interval_days,
        "kind": kind,
        "urgency": urgency,
        "outcome": outcome,
        "ref_date": ref_date,
        "downtime_h": downtime_h,
        "downtime_minutes": downtime_minutes,
        "downtime_alt": downtime_alt,
        "entries": entries,
        "doc_ref": f"MNT-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this record",
        "",
        "### A.1 The governing entry and the standing",
        "",
        "Order the activity entries by their date and read the newest one. That newest "
        "entry decides how the call stands. An entry that records the asset being handed "
        "back after the crew leader sign-off is the finished wording. An entry that records "
        "work under way, with the crew holding the asset, is the under-way wording. An entry "
        "that only raises the call, with no start recorded, stands as follows: if the report "
        "reference date in the summary is after the due date, the call has passed its due "
        "date; otherwise it is still pending. Where no entry can be read to decide the "
        "standing, the desk records no standing rather than guessing one.",
        "",
        "| Newest activity wording | Standing recorded |",
        "| --- | --- |",
        "| completion and sign-off recorded, asset handed back | finished |",
        "| work under way, crew holding the asset | under way |",
        "| raised call, no start, reference date on or before the due date | still pending |",
        "| raised call, no start, reference date after the due date | past its due date |",
        "",
        "### A.2 Work kind and urgency",
        "",
        "The work kind is read from the origin wording entered when the call was taken, and "
        "the urgency band is read from the urgency wording entered at the same time. The two "
        "tables below fix the reading.",
        "",
        "| Origin wording | Work kind recorded |",
        "| --- | --- |",
        "| the periodic servicing schedule for the asset | scheduled servicing |",
        "| a failure in service reported from production | response to a breakdown |",
        "| a condition reading and a rising trend on the asset | forecast from a condition reading |",
        "",
        "| Urgency wording | Urgency band recorded |",
        "| --- | --- |",
        "| the asset ran without restriction, call at the end of the round | lowest band |",
        "| the asset kept running on a temporary measure, call into the normal round | ordinary band |",
        "| the line not at rated output, call given the next available crew | raised band |",
        "| the asset released while production stood still, call handled without delay | top band |",
        "",
        "### A.3 Units and the recorded interval",
        "",
        "The summary records the time the asset stood still in hours, to one decimal place. "
        "Where the crew sheet records that time in minutes, the desk converts it at sixty "
        "minutes to the hour, rounded to one decimal place, and enters the result as the "
        "hours figure; no other conversion is applied to a reported interval.",
        "",
        "### A.4 Sources in this record",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. "
        "The activity list is the compiled sequence of planner and crew entries."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry on a collected crew sheet cannot be read, the record "
        "transcribes that entry as unreadable rather than estimating it from the rest of the "
        "sheet. An estimated entry is never written into the activity list or the summary. "
        "Readers who find an unreadable entry should ask the compiling desk for the original "
        "sheet.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font and "
                "are coded as a single reference string on the work-order sheet. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["work_order"].split("-")[-1]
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
    template = ["maintenance-workorder-a", "maintenance-memo-b", "maintenance-extract-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7, case)
    handling = _para(doc_rng, HANDLING, 6, case)
    integrity = _para(doc_rng, INTEGRITY, 6, case)
    audit = _para(doc_rng, AUDIT, 6, case)
    closing = _para(doc_rng, CLOSING, 4, case)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_downtime = variant == "derived"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "work_order":
            return case["work_order"]
        if field == "asset":
            return case["asset_alt"] if conflict_target == "asset" else case["asset"]
        if field == "opened_date":
            return case["opened_alt"] if conflict_target == "opened_date" else case["opened_date"]
        if field == "due_date":
            return case["due_date"]
        if field == "downtime_h":
            if derived_downtime:
                return f"{case['downtime_minutes']} min"
            value = case["downtime_alt"] if conflict_target == "downtime_h" else case["downtime_h"]
            return f"{value:.1f} h"
        raise ValueError(field)

    labels = {
        "work_order": "Work order",
        "asset": "Asset",
        "opened_date": "Raised on",
        "due_date": "Due",
        "downtime_h": "Downtime recorded (read in minutes)" if derived_downtime else "Downtime recorded",
    }

    line_by_field: dict = {}

    def summary_table() -> list:
        lines = ["| Field | Entry |", "| --- | --- |"]
        for field in ("work_order", "asset", "opened_date", "due_date", "downtime_h"):
            value = shown_value(field)
            if value is None:
                continue
            line = f"| {labels[field]} | {value} |"
            lines.append(line)
            if conflict_target != field and obscure != field and hide != field:
                line_by_field[field] = line
        lines.append(f"| Report reference date | {case['ref_date']} |")
        return lines

    def extract_table() -> list:
        rows = [
            ("work_order", f"| Work order | {case['work_order']} |"),
            ("asset", f"| Asset | {case['asset']} |"),
            ("opened_date", f"| Raised on | {case['opened_date']} |"),
            ("due_date", f"| Due | {case['due_date']} |"),
            ("downtime_h", f"| Downtime recorded | {case['downtime_h']:.1f} h |"),
        ]
        lines = ["| System record field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__sys"] = line
        return lines

    def classification_table() -> list:
        origin_line = f"| Work origin | The call came from {ORIGIN[case['kind']]} rather than from a chance observation. |"
        urgency_line = f"| Reported urgency | When the call was taken, {URGENCY[case['urgency']]}. |"
        line_by_field["__origin"] = origin_line
        line_by_field["__urgency"] = urgency_line
        return ["| Classification input | Entry |", "| --- | --- |", origin_line, urgency_line]

    activity_lines = []
    newest_line = None
    for d, phrase in case["entries"]:
        line = f"| {d} | {phrase} |"
        activity_lines.append(line)
        newest_line = line
    assert newest_line is not None

    def activity_table() -> list:
        return ["| Date | Entry |", "| --- | --- |"] + activity_lines

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Compiled | {case['ref_date']} by {compiler}, maintenance desk |",
            "| Pages | 4 including the appendix |",
            "| Sources filed behind this record | planner log, crew sheets, maintenance-system extract |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Maintenance-system extract", "",
                 "The maintenance system transmitted the following entries for the same "
                 "call; they are reproduced here exactly as recorded.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Work-order label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Maintenance work order — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Desk note" if conflict_target else "Work order detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += ["## Activity", ""] + activity_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Maintenance memorandum — work raised against one asset", "",
            f"To: maintenance desk file ({case['doc_ref']})", "",
            f"From: {compiler}, maintenance desk", "",
            f"Date: {case['ref_date']}", "",
            "Subject: record of the call described below", "",
            intro, "", handling, "",
        ]
        title = "Desk note" if conflict_target else "Work order detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += ["## Activity", ""] + activity_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Maintenance-system work order extract — {case['doc_ref']}", "", intro, ""]
        title = "Desk note" if conflict_target else "Work order detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += ["## Activity", ""] + activity_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__sys"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "downtime_h":
        alt_fmt = f"{case['downtime_alt']:.1f}"
    elif conflict_target == "asset":
        alt_fmt = case["asset_alt"]
    elif conflict_target == "opened_date":
        alt_fmt = case["opened_alt"]

    target_fmt = None
    if hide in ("asset",) or obscure in ("asset",):
        target_fmt = case["asset"]
    elif hide == "downtime_h" or obscure == "downtime_h":
        target_fmt = f"{case['downtime_h']:.1f}"
    elif hide == "work_order" or obscure == "work_order":
        target_fmt = case["work_order"]

    direct_values = {
        "work_order": case["work_order"],
        "asset": case["asset"],
        "opened_date": case["opened_date"],
        "due_date": case["due_date"],
        "downtime_h": case["downtime_h"],
    }
    label_word = {
        "work_order": "work order",
        "asset": "asset",
        "opened_date": "date the work was raised",
        "due_date": "due date",
        "downtime_h": "downtime",
    }
    for field in ("work_order", "asset", "opened_date", "due_date", "downtime_h"):
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word[field]} is printed anywhere in this record; the "
                               f"summary, the activity list, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word[field]} entry is obscured in the compiled "
                               f"record and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this record print different values for the "
                               f"{label_word[field]} and the record states no precedence between "
                               f"them, so neither governs.")
        elif field == "downtime_h" and derived_downtime:
            gold[field] = cell(case["downtime_h"], "derived:min_to_hours", line_by_field[field])
        elif field == "work_order" and variant == "disambiguated":
            gold[field] = cell(case["work_order"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["type"] = cell(case["kind"], "derived:kind_from_origin", line_by_field["__origin"])
    gold["priority"] = cell(case["urgency"], "derived:urgency_from_input", line_by_field["__urgency"])
    gold["status"] = cell(case["outcome"], "derived:standing_from_timeline", newest_line)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this maintenance record, give the work order reference, the asset, the kind of work and the urgency reported, the dates the work was raised and is due, how the call currently stands, and the recorded downtime in hours.",
        "From the maintenance work order, report the work order reference and asset, how the work arose and how urgent it was called, when it was raised and when it is due, the standing of the call, and the downtime in hours.",
        "Read the maintenance record and state the work order reference, the asset, the origin and urgency of the call, the raised and due dates, the current standing, and the time the asset stood still in hours.",
    ]
    row = {
        "id": f"maintenance-{idx:06d}",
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
        "downtime_minutes": case["downtime_minutes"],
        "derived_downtime": derived_downtime,
        "newest_line": newest_line,
        "label_line": label_line,
        "case_ref": case["work_order"],
    }
    return row, meta


def build_row(idx: int, seed: int = 20261212) -> dict:
    row, _meta = _render(idx, seed)
    return row


FORBIDDEN_WORDS = [
    "preventive", "corrective", "predictive", "in_progress", "overdue",
    "emergency", "low", "medium", "high", "open", "closed", "unknown",
]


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
    lowered = doc.lower()
    for name in ("type", "priority", "status"):
        if name in lowered:
            raise ValueError(f"{rid}: derived field name {name!r} printed in document")
    for token in FORBIDDEN_WORDS:
        if re.search(rf"\b{re.escape(token)}\b", lowered):
            raise ValueError(f"{rid}: derived enum token {token!r} printed in document")

    nulls = []
    variant = row["variant"]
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
            pass  # computed; the source line is checked above
        elif field == "downtime_h" and meta["derived_downtime"]:
            if f"{meta['downtime_minutes']} min" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived downtime source lacks the minute figure")
            if c["value"] != round(meta["downtime_minutes"] / 60, 1):
                raise ValueError(f"{rid}.{field}: derived downtime does not recompute")
        else:
            if _fmt(field, c["value"]) not in doc:
                raise ValueError(f"{rid}.{field}: value {_fmt(field, c['value'])!r} not printed")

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
        if row["gold"][meta["obscure"]]["provenance"] != "illegible":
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
        if row["gold"]["downtime_h"]["provenance"] != "derived:min_to_hours":
            raise ValueError(f"{rid}: derived variant lacks the minute conversion")
    if variant == "disambiguated":
        c = row["gold"]["work_order"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        if row["gold"]["work_order"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control reference must be verbatim")
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["downtime_h"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: downtime must be verbatim in {variant}")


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
            if ma["label_line"] and mb["label_line"]:
                cleaned = a["document"].replace(ma["label_line"], mb["label_line"])
                if cleaned != b["document"]:
                    raise ValueError(f"{a['id']}/{b['id']}: glyph twins differ beyond the label line")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build maintenance training rows (work order record).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/maintenance.jsonl")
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
