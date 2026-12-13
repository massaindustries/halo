#!/usr/bin/env python3
"""Training-row builder: instrument calibration, queue ``calibration``.

Rows follow the shared training contract::

    {"id", "queue": "calibration", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``gauge_id`` (id), ``gauge_type`` (name), ``standard`` (reference standard),
``calibrated_date`` (date), ``due_date`` (date), ``deviation`` (number),
``tolerance`` (number), and ``verdict`` (derived enum: pass / fail).  The derived
outcome is read from the appendix rule -- an instrument holds its tolerance when
the observed deviation, as a magnitude, does not exceed the permitted tolerance --
and is never printed as a labelled answer.  In the derived twin the certificate
states the deviation in micrometres and the desk converts it to millimetres before
the comparison.  Variants cycle clean, derived, conflict_resolved,
conflict_unresolved, disambiguated, legible_control, absent, illegible; the pair
key is ``idx // 2`` (adjacent rows share one generated case and one template).
Provenance maps to confidence exactly as in the other builders: verbatim 0.97,
derived:* 0.85, disambiguated:* 0.75, absent / conflict_unresolved / illegible
0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* ISO/IEC 17025 General requirements for testing and calibration laboratories --
  https://www.iso.org/standard/66912.html
  Borrowed: a calibration result is reported together with the interval to the next
  calibration, which is why the calibration date and the next-due date travel
  together on one record.
* BIPM SI Brochure, the International System of Units --
  https://www.bipm.org/en/publications/si-brochure
  Borrowed: a reported reading is a difference from a reference at a stated unit,
  which is why the deviation here is converted from micrometres to millimetres.
* EURAMET calibration guidelines --
  https://www.euramet.org/publications-media-centre/calibration-guidelines
  Borrowed: a deviation is stated with the tolerance it is judged against, which is
  why the observed deviation and the permitted tolerance are compared under one
  rule.

CLI: ``python train_builders/calibration.py --n 250 --out
train/calibration.jsonl --seed 20261212`` writes the JSONL corpus after a grounding
self-check.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

QUEUE = "calibration"
FIELDS = [
    "gauge_id",
    "gauge_type",
    "standard",
    "calibrated_date",
    "due_date",
    "deviation",
    "tolerance",
    "verdict",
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
ENUM_FIELDS = {"verdict"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
NUMERIC_FIELDS = {"deviation", "tolerance"}

PRECEDENCE_SENTENCE = (
    "Where the desk note and the calibration-system extract disagree on the instrument "
    "identifier, the reference standard, or the date the next calibration is due, the "
    "calibration-system extract governs and the desk-note entry is retained only as a "
    "superseded entry."
)

GAUGE_TYPES = [
    "vernier caliper", "outside micrometer", "dial indicator", "bore gauge",
    "height gauge", "depth gauge", "thread gauge", "surface plate", "go/no-go gauge",
    "feeler gauge", "radius gauge", "optical comparator",
]
STANDARDS = [
    "ISO 3611", "ISO 13385-1", "ISO 463", "ISO 9493",
    "DIN 862", "DIN 878", "EN ISO 463", "JIS B 7507",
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
    "2": ("numeral", "letter", "Z"), "Z": ("letter", "numeral", "2"),
}
ABSENT_TARGETS = ["standard", "gauge_type", "gauge_id"]
ILLEGIBLE_TARGETS = ["gauge_id", "standard", "gauge_type"]
CONFLICT_TARGETS = ["standard", "gauge_id", "due_date"]

INTRO = [
    "This record gathers the entries filed for one calibration of a single instrument, and it is kept behind the instrument history card.",
    "The desk keeps the record in the wording reported by the metrology laboratory and the calibration engineer, without smoothing over an entry that was unclear when it was first written.",
    "Every calibration is opened with an instrument identifier that stays with the record from the moment the instrument left the laboratory until it was returned to the floor.",
    "The record is compiled from the laboratory register, the engineer sheets, and the extract taken from the calibration system of record.",
    "Nothing in the record is filled in from a tolerance table or a forecast; each entry describes a reading or an observation that someone reported as already taken.",
    "The summary at the front of the record repeats the identifiers carried on the calibration certificate that travelled with the instrument.",
    "A reader who wants to follow a calibration should read the entries in date order, because the record keeps the whole sequence and not only the last note.",
    "The record covers one calibration of one instrument; calibrations of neighbouring instruments in the same round are filed under their own identifiers.",
    "Where the engineer and the laboratory register wrote the same fact in different ways, the record keeps both entries and states which of them governs.",
    "The record is written so that an auditor can trace every figure in the summary to the entry named beside it.",
    "A calibration may be raised on a fixed round, after a repair, or on request from the floor, and the record does not rank the reason above the reading.",
    "The desk compiles the record once the instrument has come back from the laboratory and adds later entries in sequence while the instrument is still in use.",
]
HANDLING = [
    "Calibrations are taken on a fixed round, after a repair to the instrument, or on request from the floor.",
    "A calibration carries the instrument identifier, the type of instrument, the reference standard it was checked against, and the two dates that bound the interval.",
    "When an instrument is taken in, the laboratory writes the reading it observed and the tolerance that applies before the instrument is returned.",
    "The calibration engineer records when the instrument was taken in and again when it came back, so a short calibration stays visible in the sequence.",
    "Fixed-round calibration follows the interval set for the instrument, and the interval is not shortened merely because the laboratory was idle.",
    "An instrument that has been repaired is checked again against the same reference standard before it is returned to the floor.",
    "A reading that comes from a warm-up run is held until it is confirmed by a second reading on the following round.",
    "If the laboratory cannot start a calibration, that fact is written as an entry rather than left as a silence in the sequence.",
    "The instrument is not returned to the floor until the engineer signs the hand-back entry on the certificate.",
    "The reading is recorded by the laboratory as the difference between the indicated value and the value of the reference standard, entered on the same sheet as the permitted tolerance.",
    "A temporary adjustment that keeps an instrument in service is written down as an adjustment, with its own entry, and is not confused with the calibration.",
    "Reference standards drawn for a calibration are listed on the engineer sheet, and the list is filed with the record though it is not repeated here.",
]
INTEGRITY = [
    "Entries reach the desk from the laboratory terminal, from engineer sheets collected at the end of a shift, and from the calibration system of record.",
    "The desk matches each entry to the calibration it belongs to before the entry is added to this record.",
    "An entry that cannot be matched with confidence is held in a separate queue and is not written here until the matching question is settled.",
    "Duplicate entries for the same fact are recognised by their date and their author and are filed only once.",
    "Where two entries describe the same fact, the record keeps the wording sent from the calibration system of record.",
    "A doubtful instrument identifier is queried with the laboratory rather than corrected from memory, and the answer is filed with the record.",
    "The original sheets are kept behind the compiled record so that any entry can be traced back to the sheet that supplied it.",
    "Corrections received after compilation are added as a further entry in sequence rather than written over an earlier line.",
    "The record deliberately keeps an unfinished calibration visible, because a gap that has been smoothed away afterwards cannot be investigated.",
    "Dates are read from the engineer sheets as local dates, so two entries written on the same day are ordered by their date.",
    "An engineer sheet that arrives unsigned is queried with the engineer before its entries are taken into the sequence.",
    "The desk does not merge two calibrations of the same instrument; a repeat calibration is given its own identifier and its own record.",
]
AUDIT = [
    "The compiled record is retained with the instrument history card and the engineer sheets for the calibration.",
    "Retention follows the desk normal period for calibration records, after which the file moves to the archive store.",
    "Access to the file is limited to the calibration desk, the engineers named on the record, and auditors working on this instrument.",
    "Queries about this record are sent to the desk that compiled it, quoting the identifier in the heading.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end of the sequence.",
    "The arithmetic in the summary is checked against the engineer sheet before the record is filed.",
    "Where a reported unit differs from the unit used in the summary, the appendix records the conversion the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
    "A reviewer can follow the appendix and the entries together to confirm how the governing entry was chosen.",
    "The record is held for the same period as the instrument history it belongs to, so a query years later is answered from the same file.",
    "An auditor who finds a mismatch between the summary and an entry should quote both, and the desk will correct the compilation rather than the entry.",
]
CLOSING = [
    "Readers should quote the instrument identifier and the date from the entries when they raise a query about a particular calibration.",
    "A question about the observed deviation should refer to the entry that records the reading and the permitted tolerance.",
    "Engineer contacts for the instruments named on the record are held in the desk directory and are not reproduced here.",
    "The desk asks the laboratory to report an unrecorded reading as soon as it is noticed, rather than reconstructing the entry afterwards.",
    "Estimates are not used to fill a missing reading, date, or identifier anywhere in this record.",
    "Tolerance values from a forward schedule are kept in the planning file and are not mixed with the reported entries written here.",
    "Anyone filing a supplement should state the instrument and the date at which the supplemented entry was written.",
    "The appendix that ends this record states, in the desk own procedure, how a reading is judged against the permitted tolerance and how a reported unit is converted.",
    "An engineer who cannot read a printed entry on a collected sheet should ask the desk for the original rather than guessing the wording.",
    "The record is filed when the compilation round ends; a later entry is added in sequence and never written over an earlier line.",
    "An instrument that is still in use when the record is filed is not brought to an invented end; the sequence simply stops where it stops.",
    "The desk keeps one record per calibration, so a reader looking for the history of an instrument should gather the records filed under that identifier.",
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
        return f"{value:.3f}"
    return str(value)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    gauge_type = rng.choice(GAUGE_TYPES)
    standard = rng.choice(STANDARDS)
    standard_alt = rng.choice([s for s in STANDARDS if s != standard])
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    gauge_id = "GA-2026-" + "".join(block)
    alt_first = rng.choice([d for d in digits if d != block[0]])
    gauge_id_alt = "GA-2026-" + "".join([alt_first] + block[1:])
    calibrated = datetime(2026, rng.randint(1, 10), rng.randint(1, 26))
    interval_days = rng.choice([90, 180, 365])
    due = calibrated + timedelta(days=interval_days)
    due_alt = (due + timedelta(days=rng.choice([-14, -7, 7, 21]))).strftime("%Y-%m-%d")
    tolerance = rng.choice([0.020, 0.030, 0.050, 0.100])
    if rng.random() < 0.6:
        deviation = round(rng.uniform(0.0, tolerance - 0.005), 3)
    else:
        deviation = round(rng.uniform(tolerance + 0.005, tolerance + 0.150), 3)
    verdict = "pass" if deviation <= tolerance else "fail"
    deviation_um = int(round(deviation * 1000))
    return {
        "gauge_id": gauge_id,
        "gauge_id_alt": gauge_id_alt,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "gauge_type": gauge_type,
        "standard": standard,
        "standard_alt": standard_alt,
        "calibrated_date": calibrated.strftime("%Y-%m-%d"),
        "due_date": due.strftime("%Y-%m-%d"),
        "due_alt": due_alt,
        "interval_days": interval_days,
        "deviation": deviation,
        "deviation_um": deviation_um,
        "tolerance": tolerance,
        "verdict": verdict,
        "doc_ref": f"CAL-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this record",
        "",
        "### A.1 The governing entry",
        "",
        "Every figure in the summary is taken from the source named beside it. The desk "
        "note and the calibration-system extract both describe the same calibration, and "
        "where they differ the desk keeps the system wording as the governing entry and "
        "files the desk-note wording as a superseded entry.",
        "",
        "### A.2 How the outcome is decided",
        "",
        "The instrument is recorded as holding its tolerance when the observed deviation, "
        "taken as a magnitude, does not exceed the permitted tolerance, and as having lost "
        "its tolerance when the deviation is the larger of the two. The comparison is made "
        "with both figures expressed in the same unit.",
        "",
        "| Reading against the permitted tolerance | Outcome recorded |",
        "| --- | --- |",
        "| the deviation is not larger than the permitted tolerance | holding tolerance |",
        "| the deviation is larger than the permitted tolerance | lost tolerance |",
        "",
        "### A.3 Units and the recorded reading",
        "",
        "The summary records the observed deviation and the permitted tolerance in "
        "millimetres, to three decimal places. Where the certificate states the deviation "
        "in micrometres, the desk divides by one thousand, rounds to three decimal places, "
        "and enters the result as the millimetres figure; no other conversion is applied to "
        "a reported reading.",
        "",
        "### A.4 Sources in this record",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. "
        "The entries are the compiled sequence of laboratory and engineer notes."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry on a collected engineer sheet cannot be read, the record "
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
                "are coded as a single reference string on the certificate. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["gauge_id"].split("-")[-1]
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
    template = ["calibration-certificate-a", "calibration-memo-b", "calibration-extract-c"][template_idx]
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
    derived_reading = variant == "derived"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "gauge_id":
            return case["gauge_id_alt"] if conflict_target == "gauge_id" else case["gauge_id"]
        if field == "gauge_type":
            return case["gauge_type"]
        if field == "standard":
            return case["standard_alt"] if conflict_target == "standard" else case["standard"]
        if field == "calibrated_date":
            return case["calibrated_date"]
        if field == "due_date":
            return case["due_alt"] if conflict_target == "due_date" else case["due_date"]
        if field == "deviation":
            if derived_reading:
                return f"{case['deviation_um']} µm"
            return f"{case['deviation']:.3f} mm"
        if field == "tolerance":
            return f"{case['tolerance']:.3f} mm"
        raise ValueError(field)

    labels = {
        "gauge_id": "Instrument",
        "gauge_type": "Instrument type",
        "standard": "Reference standard",
        "calibrated_date": "Calibrated on",
        "due_date": "Next due",
        "deviation": "Observed deviation (read in micrometres)" if derived_reading else "Observed deviation",
        "tolerance": "Permitted tolerance",
    }

    line_by_field: dict = {}

    def summary_table() -> list:
        lines = ["| Field | Entry |", "| --- | --- |"]
        for field in ("gauge_id", "gauge_type", "standard", "calibrated_date",
                      "due_date", "deviation", "tolerance"):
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
            ("gauge_id", f"| Instrument | {case['gauge_id']} |"),
            ("standard", f"| Reference standard | {case['standard']} |"),
            ("due_date", f"| Next due | {case['due_date']} |"),
            ("calibrated_date", f"| Calibrated on | {case['calibrated_date']} |"),
        ]
        lines = ["| System record field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__sys"] = line
        return lines

    def classification_table() -> list:
        check_line = ("| Tolerance check | The observed deviation is compared with the "
                      "permitted tolerance under the rule stated in the appendix. |")
        cert_line = ("| Certificate on file | The calibration date and the date the next "
                     "calibration is due are taken from the certificate filed here. |")
        line_by_field["__check"] = check_line
        line_by_field["__cert"] = cert_line
        return ["| Classification input | Entry |", "| --- | --- |", check_line, cert_line]

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Compiled | {case['calibrated_date']} by {compiler}, calibration desk |",
            "| Pages | 3 including the appendix |",
            "| Sources filed behind this record | laboratory register, engineer sheets, calibration-system extract |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Calibration-system extract", "",
                 "The calibration system transmitted the following entries for the same "
                 "instrument; they are reproduced here exactly as recorded.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Instrument label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Calibration certificate — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Desk note" if conflict_target else "Calibration detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Calibration memorandum — one calibration against one instrument", "",
            f"To: calibration desk file ({case['doc_ref']})", "",
            f"From: {compiler}, calibration desk", "",
            f"Date: {case['calibrated_date']}", "",
            "Subject: record of the calibration described below", "",
            intro, "", handling, "",
        ]
        title = "Desk note" if conflict_target else "Calibration detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Calibration-system record extract — {case['doc_ref']}", "", intro, ""]
        title = "Desk note" if conflict_target else "Calibration detail"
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
    if conflict_target == "standard":
        alt_fmt = case["standard_alt"]
    elif conflict_target == "gauge_id":
        alt_fmt = case["gauge_id_alt"]
    elif conflict_target == "due_date":
        alt_fmt = case["due_alt"]

    target_fmt = None
    if hide == "standard" or obscure == "standard":
        target_fmt = case["standard"]
    elif hide == "gauge_type" or obscure == "gauge_type":
        target_fmt = case["gauge_type"]
    elif hide == "gauge_id" or obscure == "gauge_id":
        target_fmt = case["gauge_id"]

    direct_values = {
        "gauge_id": case["gauge_id"],
        "gauge_type": case["gauge_type"],
        "standard": case["standard"],
        "calibrated_date": case["calibrated_date"],
        "due_date": case["due_date"],
        "deviation": case["deviation"],
        "tolerance": case["tolerance"],
    }
    label_word = {
        "gauge_id": "instrument identifier",
        "gauge_type": "instrument type",
        "standard": "reference standard",
        "calibrated_date": "calibration date",
        "due_date": "next-due date",
        "deviation": "observed deviation",
        "tolerance": "permitted tolerance",
    }
    for field in ("gauge_id", "gauge_type", "standard", "calibrated_date",
                  "due_date", "deviation", "tolerance"):
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word[field]} is printed anywhere in this record; the "
                               f"summary, the notes, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word[field]} entry is obscured in the compiled "
                               f"record and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this record print different values for the "
                               f"{label_word[field]} and the record states no precedence between "
                               f"them, so neither governs.")
        elif field == "deviation" and derived_reading:
            gold[field] = cell(case["deviation"], "derived:um_to_mm", line_by_field["deviation"])
        elif field == "gauge_id" and variant == "disambiguated":
            gold[field] = cell(case["gauge_id"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["verdict"] = cell(case["verdict"], "derived:verdict_from_tolerance", line_by_field["__check"])
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this calibration record, give the instrument identifier and its type, the reference standard, the calibration and next-due dates, the observed deviation and the permitted tolerance, and the outcome of the tolerance check.",
        "From the calibration certificate, report the instrument and its type, the standard it was checked against, the two dates that bound the interval, the deviation and the tolerance, and whether the instrument held its tolerance.",
        "Read the calibration record and state the instrument identifier, its type, the reference standard, the calibration and due dates, the observed deviation and the permitted tolerance, and whether the reading held the tolerance.",
    ]
    row = {
        "id": f"calibration-{idx:06d}",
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
        "deviation": case["deviation"],
        "deviation_um": case["deviation_um"],
        "tolerance": case["tolerance"],
        "verdict": case["verdict"],
        "derived_reading": derived_reading,
        "label_line": label_line,
        "case_ref": case["gauge_id"],
    }
    return row, meta


def build_row(idx: int, seed: int = 20261212) -> dict:
    row, _meta = _render(idx, seed)
    return row


FORBIDDEN_WORDS = ["pass", "fail"]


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
    for name in ("verdict",):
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
        elif field == "deviation" and meta["derived_reading"]:
            if f"{meta['deviation_um']} µm" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived reading source lacks the micrometre figure")
            if c["value"] != round(meta["deviation_um"] / 1000, 3):
                raise ValueError(f"{rid}.{field}: derived reading does not recompute")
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
        if row["gold"]["deviation"]["provenance"] != "derived:um_to_mm":
            raise ValueError(f"{rid}: derived variant lacks the micrometre conversion")
        if f"{meta['deviation']:.3f}" in doc:
            raise ValueError(f"{rid}: derived reading printed next to its label")
    if variant == "disambiguated":
        c = row["gold"]["gauge_id"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated identifier provenance wrong")
    if variant == "legible_control":
        if row["gold"]["gauge_id"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control identifier must be verbatim")
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["deviation"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: deviation must be verbatim in {variant}")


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
    parser = argparse.ArgumentParser(description="Build calibration training rows (instrument record).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/calibration.jsonl")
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
