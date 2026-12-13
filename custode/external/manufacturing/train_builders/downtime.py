#!/usr/bin/env python3
"""Training-row builder: downtime log, queue ``downtime``.

Rows follow the shared training contract::

    {"id", "queue": "downtime", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``event_ref`` (id), ``asset`` (name), ``cause`` (text), ``category``
(derived enum: mechanical / electrical / material / changeover / unknown),
``start`` (date-time), ``end`` (date-time), ``duration_min`` (derived number:
end minus start), ``impact`` (derived enum: none / partial / full / unknown).
The two derived enums are read from the classification wording under the appendix
rule and are never printed as a labelled answer; the derived interval is computed
from the timestamps and is never printed next to its own label.  Variants cycle
clean, derived, conflict_resolved, conflict_unresolved, disambiguated,
legible_control, absent, illegible; the pair key is ``idx // 2`` (adjacent rows
share one generated case and one template).  Provenance maps to confidence
exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* EN 15341 Maintenance key performance indicators --
  https://www.en-standard.eu/bs-en-15341-maintenance-maintenance-key-performance-indicators/
  Borrowed: an equipment stoppage is recorded as an event with a start and a
  finish, and the lost time is a headline quantity, which is why this log keeps
  the interval apart from the cause.
* ISO 22400 Automation systems and integration, KPIs for manufacturing --
  https://www.iso.org/standard/54497.html
  Borrowed: a stoppage is classified by what caused it and its production effect
  is stated separately, which is why the cause and the output effect here are
  kept in two different columns.

CLI: ``python train_builders/downtime.py --n 250 --out train/downtime.jsonl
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

QUEUE = "downtime"
FIELDS = [
    "event_ref",
    "asset",
    "cause",
    "category",
    "start",
    "end",
    "duration_min",
    "impact",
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
ENUM_FIELDS = {"category", "impact"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the desk note and the line-system extract disagree on the asset tag, "
    "the stated cause, or the event reference, the line-system extract governs and "
    "the desk-note entry is retained only as a superseded entry."
)

ASSETS = [
    "Filler F-04", "Capper C-12", "Labeller L-17", "Cartoner K-2",
    "Palletiser P-07", "Wrapper W-03", "Case Sealer S-05", "Depalletiser D-01",
    "Metal Detector M-08", "Checkweigher Q-06", "Conveyor B-17", "Air Knife A-09",
    "Pasteuriser T-02", "Mixer X-11", "Slicer Z-14", "Washer V-05",
    "Dryer Y-08", "Chiller R-06", "Infeed Table I-3", "Outfeed Table O-4",
    "Vision Station N-10", "Printer H-07", "Accumulator U-02", "Divider E-13",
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
SURFACE = {
    "mechanical": "a moving part of the drive, a bearing, or the tooling was named in the report",
    "electrical": "a supply, a motor winding, or a control device was named in the report",
    "material": "the incoming stock or the packaging was named in the report",
    "changeover": "the change of format or tooling was named in the report",
}
EFFECT = {
    "none": "the asset stopped only briefly and the output loss was negligible",
    "partial": "the line ran at a reduced rate while the event was handled",
    "full": "no output came off the line while the event was handled",
}
CAUSES = [
    "the drive coupling sheared during the morning run",
    "a bearing overheated on the outfeed side",
    "the photo-eye on the infeed misfired intermittently",
    "a tripped contactor stopped the panel",
    "the wrapping film ran out in mid-run",
    "a jam at the transfer point stopped the line",
    "the servo amplifier reported an overcurrent fault",
    "the tooling wore and the cut drifted out of place",
    "the format change ran longer than the planned window",
    "a loose terminal caused an intermittent supply",
    "the roller seized on the accumulation table",
    "the label reel ran out and the line waited",
]
ABSENT_TARGETS = ["cause", "asset", "event_ref"]
ILLEGIBLE_TARGETS = ["event_ref", "cause", "asset"]
CONFLICT_TARGETS = ["asset", "cause", "event_ref"]

INTRO = [
    "This log gathers the record of one stoppage logged against a single asset, and it is filed behind the line history sheet for that asset.",
    "The desk keeps the log in the wording reported by the operator and the line system, without smoothing over a note that was unclear when it was written.",
    "Every stoppage is opened with an event reference that stays with the log from the moment the asset stopped until it was running again.",
    "The log is compiled from the operator sheet, the shift handover, and the extract taken from the line system of record.",
    "Nothing in the log is filled in from a schedule; each entry describes a stoppage or a reading that someone reported as already observed.",
    "The summary at the front of the log repeats the identifiers carried on the operator sheet that travelled with the shift.",
    "A reader who wants to follow a stoppage should read the notes in the order they were written, because the log keeps the whole sequence and not only the last note.",
    "The log covers one stoppage on one asset; stoppages logged on neighbouring assets in the same shift are filed under their own references.",
    "Where the operator and the line system wrote the same fact in different ways, the log keeps both entries and states which of them governs.",
    "The log is written so that an auditor can trace every figure in the summary to the entry named beside it.",
    "A stoppage may be logged by an operator, by a line leader, or automatically by the control system, and the log does not rank the author above the fact reported.",
    "The desk compiles the log once a stoppage has been reported and adds later notes in sequence while the shift is still running.",
]
HANDLING = [
    "Stoppages are logged by the operator at the nearest terminal, by the line leader on a paper sheet, or automatically by the control system.",
    "A stoppage carries the asset tag, the clock reading when the asset stopped, and the clock reading when it was running again.",
    "When a stoppage is logged, the operator writes what happened and how the output was affected before the line is started again.",
    "The line leader records a handover note when the cause is not settled within the shift, so an open stoppage stays visible.",
    "The interval the asset stood still is taken from the two clock readings on the operator sheet and is not estimated from the shift length.",
    "A stoppage that repeats on the same asset is filed under its own reference so that the pattern can be seen across shifts.",
    "Where a stoppage crossed the midnight boundary, the operator writes the date against both clock readings rather than assuming the same day.",
    "If an operator cannot say what stopped the line, that fact is written as a note rather than left as a silence in the sequence.",
    "A line is not restarted until the operator has cleared the stoppage and written the clock reading for the restart.",
    "A temporary measure that keeps the line moving is written down as a measure, with its own note, and is not confused with the repair.",
    "Consumable stock used to clear a stoppage is listed on the operator sheet, and the list is filed with the log though it is not repeated here.",
    "The clock readings are taken from the same clock for both ends of the interval, so the subtraction is made in one time zone.",
]
INTEGRITY = [
    "Notes reach the desk from the operator terminal, from paper sheets collected at the end of a shift, and from the line system of record.",
    "The desk matches each note to the stoppage it belongs to before the note is added to this log.",
    "A note that cannot be matched with confidence is held in a separate queue and is not written here until the matching question is settled.",
    "Duplicate notes for the same fact are recognised by their clock reading and their author and are filed only once.",
    "Where two notes describe the same fact, the log keeps the wording sent from the line system of record.",
    "A doubtful asset tag is queried with the line leader rather than corrected from memory, and the answer is filed with the log.",
    "The original sheets are kept behind the compiled log so that any note can be traced back to the sheet that supplied it.",
    "Corrections received after compilation are added as a further note in sequence rather than written over an earlier line.",
    "The log deliberately keeps an unsettled stoppage visible, because a gap that has been smoothed away afterwards cannot be investigated.",
    "Clock readings are local to the plant, so two notes written on the same shift are ordered by their clock reading.",
    "A sheet that arrives unsigned is queried with the line leader before its notes are taken into the sequence.",
    "The desk does not merge two stoppages on the same asset; a repeat stoppage is given its own reference and its own log.",
]
AUDIT = [
    "The compiled log is retained with the line history sheet and the operator sheets for the shift.",
    "Retention follows the desk normal period for production records, after which the file passes to the archive store.",
    "Access to the file is limited to the line desk, the crews named on the shift, and auditors working on this asset.",
    "Queries about this log are sent to the desk that compiled it, quoting the reference in the heading.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "No note is removed from the filed copy after compilation; later information is added as a supplement at the end of the sequence.",
    "The figures in the summary are checked against the operator sheet before the log is filed.",
    "Where a unit differs from the unit used in the summary, the appendix records the rule the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
    "A reviewer can follow the appendix and the notes together to confirm how the governing entry was chosen.",
    "The log is held for the same period as the line history it belongs to, so a query years later is answered from the same file.",
    "An auditor who finds a mismatch between the summary and a note should quote both, and the desk will correct the compilation rather than the note.",
]
CLOSING = [
    "Readers should quote the asset tag and the clock reading from the notes when they raise a query about a particular stoppage.",
    "A question about the time the asset stood still should refer to the note that records the start and the restart.",
    "Crew contacts for the assets named on the log are held in the desk directory and are not reproduced in this log.",
    "The desk asks operators to report an unrecorded start or restart as soon as it is noticed, rather than reconstructing the note afterwards.",
    "Estimates are not used to fill a missing clock reading, asset tag, or event reference anywhere in this log.",
    "Planned stops from the production plan are kept in the planning file and are not mixed with the reported notes written here.",
    "Anyone filing a supplement should state the asset and the clock reading at which the supplemented note was written.",
    "The appendix that ends this log states, in the desk own procedure, how a stoppage is classified and how the interval is computed.",
    "An operator who cannot read a printed note should ask the desk for the original rather than guessing the wording.",
    "The log is filed when the compilation round ends; a later note is added in sequence and never written over an earlier line.",
    "A stoppage that is still live when the log is filed is not brought to an invented end; the sequence simply stops where it stops.",
    "The desk keeps one log per stoppage, so a reader looking for the history of an asset should gather the logs filed under that asset tag.",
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


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    asset = rng.choice(ASSETS)
    asset_alt = rng.choice([a for a in ASSETS if a != asset])
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    event_ref = "DWN-2026-" + "".join(block)
    alt_first = rng.choice([d for d in digits if d != block[0]])
    event_ref_alt = "DWN-2026-" + "".join([alt_first] + block[1:])
    cause = rng.choice(CAUSES)
    cause_alt = rng.choice([c for c in CAUSES if c != cause])
    category = rng.choice(["mechanical", "electrical", "material", "changeover"])
    impact = rng.choice(["none", "partial", "full"])
    overnight = (pair_key % 4) == 0  # the derived twin crosses midnight
    day = datetime(2026, rng.randint(1, 10), rng.randint(1, 27),
                   rng.choice([6, 7, 8, 13, 14, 22]), rng.choice([5, 15, 25, 35, 45, 55]))
    start = day
    if overnight:
        end = start + timedelta(hours=rng.randint(3, 9), minutes=rng.choice([10, 25, 40, 55]))
    else:
        end = start + timedelta(minutes=rng.randint(15, 300))
    duration_min = int((end - start).total_seconds() // 60)
    return {
        "event_ref": event_ref,
        "event_ref_alt": event_ref_alt,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "asset": asset,
        "asset_alt": asset_alt,
        "cause": cause,
        "cause_alt": cause_alt,
        "category": category,
        "impact": impact,
        "overnight": overnight,
        "start": start.strftime("%Y-%m-%d %H:%M"),
        "end": end.strftime("%Y-%m-%d %H:%M"),
        "duration_min": duration_min,
        "doc_ref": f"DWN-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this log",
        "",
        "### A.1 The governing entry",
        "",
        "Every figure in the summary is taken from the source named beside it. The "
        "operator sheet and the line system of record both describe the same stoppage, and "
        "where they differ the desk keeps the line-system wording as the governing entry and "
        "files the operator wording as a superseded entry.",
        "",
        "### A.2 How a stoppage is classified",
        "",
        "The class of the stoppage is read from the wording the operator used for what "
        "was found, and the effect on output is read from the wording used for how "
        "production was affected. The two tables below fix the reading.",
        "",
        "| Wording used in the report | Class recorded |",
        "| --- | --- |",
        "| a moving part of the drive, a bearing, or the tooling was named | driven by a moving part |",
        "| a supply, a motor winding, or a control device was named | driven by supply or control |",
        "| the incoming stock or the packaging was named | driven by incoming stock |",
        "| the change of format or tooling was named | driven by a format or tooling change |",
        "",
        "| Wording used in the report | Output effect recorded |",
        "| --- | --- |",
        "| the asset stopped only briefly and the output loss was negligible | negligible loss |",
        "| the line ran at a reduced rate while the event was handled | reduced rate |",
        "| no output came off the line while the event was handled | no output |",
        "",
        "### A.3 Units and the recorded interval",
        "",
        "The summary carries the two clock readings with their dates. The interval the "
        "asset stood still is the difference between the reading at which it stopped and "
        "the reading at which it was running again, expressed in minutes to the nearest "
        "whole minute. Where the second reading falls on the following date, the subtraction "
        "uses the dates carried on both readings, so a stoppage that crosses midnight is not "
        "written as a wrapped or negative interval; the clock face alone is never used.",
        "",
        "### A.4 Sources in this log",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. "
        "The notes are the compiled sequence of operator and line-system entries."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry on a collected operator sheet cannot be read, the log "
        "transcribes that entry as unreadable rather than estimating it from the rest of the "
        "sheet. An estimated entry is never written into the notes or the summary. Readers "
        "who find an unreadable entry should ask the compiling desk for the original sheet.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font and "
                "are coded as a single reference string on the operator sheet. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["event_ref"].split("-")[-1]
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
    template = ["downtime-log-a", "downtime-memo-b", "downtime-extract-c"][template_idx]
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
    derived_interval = variant == "derived"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "event_ref":
            return case["event_ref_alt"] if conflict_target == "event_ref" else case["event_ref"]
        if field == "asset":
            return case["asset_alt"] if conflict_target == "asset" else case["asset"]
        if field == "cause":
            return case["cause_alt"] if conflict_target == "cause" else case["cause"]
        if field == "start":
            return case["start"]
        if field == "end":
            return case["end"]
        if field == "duration_min":
            if derived_interval:
                return None
            return f"{case['duration_min']} min"
        raise ValueError(field)

    labels = {
        "event_ref": "Event reference",
        "asset": "Asset",
        "cause": "Stated cause",
        "start": "Stopped at",
        "end": "Running again at",
        "duration_min": "Interval recorded",
    }

    line_by_field: dict = {}

    def summary_table() -> list:
        lines = ["| Field | Entry |", "| --- | --- |"]
        for field in ("event_ref", "asset", "cause", "start", "end", "duration_min"):
            value = shown_value(field)
            if value is None:
                continue
            line = f"| {labels[field]} | {value} |"
            lines.append(line)
            if conflict_target != field and obscure != field and hide != field:
                line_by_field[field] = line
        return lines

    def extract_table() -> list:
        rows = [
            ("event_ref", f"| Event reference | {case['event_ref']} |"),
            ("asset", f"| Asset | {case['asset']} |"),
            ("cause", f"| Stated cause | {case['cause']} |"),
        ]
        lines = ["| System record field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__sys"] = line
        return lines

    def classification_table() -> list:
        surface_line = f"| Reported surface | In the operator report, {SURFACE[case['category']]}. |"
        effect_line = f"| Reported effect | When the stoppage was logged, {EFFECT[case['impact']]}. |"
        line_by_field["__surface"] = surface_line
        line_by_field["__effect"] = effect_line
        return ["| Classification input | Entry |", "| --- | --- |", surface_line, effect_line]

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Compiled | {case['start'].split(' ')[0]} by {compiler}, line desk |",
            "| Pages | 3 including the appendix |",
            "| Sources filed behind this log | operator sheet, shift handover, line-system extract |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Line-system extract", "",
                 "The line system transmitted the following entries for the same stoppage; "
                 "they are reproduced here exactly as recorded.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Sheet label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Downtime log — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Desk note" if conflict_target else "Stoppage detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Downtime memorandum — one stoppage against one asset", "",
            f"To: line desk file ({case['doc_ref']})", "",
            f"From: {compiler}, line desk", "",
            f"Date: {case['start'].split(' ')[0]}", "",
            "Subject: record of the stoppage described below", "",
            intro, "", handling, "",
        ]
        title = "Desk note" if conflict_target else "Stoppage detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Line-system downtime extract — {case['doc_ref']}", "", intro, ""]
        title = "Desk note" if conflict_target else "Stoppage detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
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
    if conflict_target == "asset":
        alt_fmt = case["asset_alt"]
    elif conflict_target == "cause":
        alt_fmt = case["cause_alt"]
    elif conflict_target == "event_ref":
        alt_fmt = case["event_ref_alt"]

    target_map = {
        "event_ref": case["event_ref"],
        "asset": case["asset"],
        "cause": case["cause"],
    }
    target_fmt = target_map.get(hide) or target_map.get(obscure)

    direct_values = {
        "event_ref": case["event_ref"],
        "asset": case["asset"],
        "cause": case["cause"],
        "start": case["start"],
        "end": case["end"],
        "duration_min": case["duration_min"],
    }
    label_word = {
        "event_ref": "event reference",
        "asset": "asset tag",
        "cause": "stated cause",
        "start": "start reading",
        "end": "restart reading",
        "duration_min": "interval",
    }
    for field in ("event_ref", "asset", "cause", "start", "end", "duration_min"):
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word[field]} is printed anywhere in this log; the "
                               f"summary, the notes, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word[field]} entry is obscured in the compiled "
                               f"log and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this log print different values for the "
                               f"{label_word[field]} and the log states no precedence between "
                               f"them, so neither governs.")
        elif field == "duration_min" and derived_interval:
            gold[field] = cell(case["duration_min"], "derived:end_minus_start",
                               line_by_field["start"] + "\n" + line_by_field["end"])
        elif field == "event_ref" and variant == "disambiguated":
            gold[field] = cell(case["event_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["category"] = cell(case["category"], "derived:category_from_surface", line_by_field["__surface"])
    gold["impact"] = cell(case["impact"], "derived:impact_from_effect", line_by_field["__effect"])
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this downtime log, give the event reference, the asset, what stopped the line, the category of the stoppage and its effect on output, the two clock readings, and the interval the asset stood still in minutes.",
        "From the downtime log, report the event reference and asset, the stated cause, how the stoppage is classified and how it affected output, when the asset stopped and was running again, and the interval in minutes.",
        "Read the downtime record and state the event reference, the asset, the cause, the category and the output effect, the start and restart readings, and the time the asset stood still in minutes.",
    ]
    row = {
        "id": f"downtime-{idx:06d}",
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
        "duration_min": case["duration_min"],
        "derived_interval": derived_interval,
        "start": case["start"],
        "end": case["end"],
        "overnight": case["overnight"],
        "label_line": label_line,
        "case_ref": case["event_ref"],
    }
    return row, meta


def build_row(idx: int, seed: int = 20261212) -> dict:
    row, _meta = _render(idx, seed)
    return row


FORBIDDEN_WORDS = [
    "category", "impact", "mechanical", "electrical", "material", "changeover",
    "partial",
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
    for name in ("category", "impact"):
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
            pass
        elif field == "duration_min" and meta["derived_interval"]:
            if meta["start"] not in c["source"] or meta["end"] not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived interval source lacks a reading")
            if c["value"] != meta["duration_min"]:
                raise ValueError(f"{rid}.{field}: derived interval does not recompute")
        else:
            if str(c["value"]) not in doc:
                raise ValueError(f"{rid}.{field}: value {str(c['value'])!r} not printed")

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
        if row["gold"]["duration_min"]["provenance"] != "derived:end_minus_start":
            raise ValueError(f"{rid}: derived variant lacks the interval computation")
        if f"{meta['duration_min']} min" in doc:
            raise ValueError(f"{rid}: derived interval printed next to its label")
        if not meta["overnight"]:
            raise ValueError(f"{rid}: derived twin should cross midnight")
    if variant == "disambiguated":
        c = row["gold"]["event_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        if row["gold"]["event_ref"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control reference must be verbatim")
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["duration_min"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: interval must be verbatim in {variant}")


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
    parser = argparse.ArgumentParser(description="Build downtime training rows (stoppage log).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/downtime.jsonl")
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
