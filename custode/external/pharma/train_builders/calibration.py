#!/usr/bin/env python3
"""Training-row builder: instrument calibration record, queue ``calibration``.

Rows follow the shared training contract::

    {"id", "queue": "calibration", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``asset_id`` (id), ``instrument`` (name), ``standard`` (text),
``calibration_date`` (date), ``due_date`` (date; derived from the stated
interval), ``as_found_error`` (number), ``tolerance`` (number), ``result``
(derived enum: pass / fail / inconclusive / unknown), ``technician`` (name).
The derived enum is computed from the as-found error against the stated
tolerance by the appendix rule and is never printed as a labelled answer.
Variants cycle clean, derived, conflict_resolved, conflict_unresolved,
disambiguated, legible_control, absent, illegible; the pair key is ``idx // 2``
(adjacent rows share one generated case and one template).  Provenance maps to
confidence exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* USP General Chapter <1058> Analytical Instrument Qualification --
  https://www.usp.org/sites/default/files/usp/document/our-work/chemical-medicines/key-issues/c1058.pdf
  Borrowed: an instrument is judged fit for a measurement against a stated
  tolerance rather than by assertion, and the judgement is recorded per visit.
* ISO/IEC 17025 -- https://www.iso.org/standard/66912.html
  Borrowed: a calibration certificate names the reference used, the reading
  found, the stated tolerance and the operator who signed it.

CLI: ``python train_builders/calibration.py --n 250 --out train/calibration.jsonl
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

QUEUE = "calibration"
FIELDS = [
    "asset_id",
    "instrument",
    "standard",
    "calibration_date",
    "due_date",
    "as_found_error",
    "tolerance",
    "result",
    "technician",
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
ENUM_FIELDS = {"result"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the calibration certificate and the instrument logbook extract "
    "disagree on the instrument, the recorded as-found error, or the stated "
    "tolerance, the instrument logbook extract governs and the certificate "
    "figure is retained only as a superseded certificate entry."
)

INSTRUMENTS = [
    ("Analytical balance", "mg"),
    ("Bench-top pH meter", "pH"),
    ("Reference thermometer", "\u00b0C"),
    ("Pressure gauge", "kPa"),
    ("Conductivity meter", "\u00b5S/cm"),
    ("Auto-titrator", "mL"),
    ("Refrigerator data logger", "\u00b0C"),
    ("Humidity probe", "%RH"),
    ("UV spectrophotometer", "AU"),
    ("Centrifuge tachometer", "rpm"),
]
STANDARDS = [
    ("certified mass set, class E2", 12),
    ("certified mass set, class F1", 24),
    ("national standard buffer set", 6),
    ("reference thermometer, class A", 12),
    ("deadweight tester, class 0.05", 24),
    ("certified conductivity standard", 6),
    ("reference humidity salt set", 12),
    ("traceable tachometer reference", 12),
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
ABSENT_TARGETS = ["technician", "standard", "asset_id"]
ILLEGIBLE_TARGETS = ["standard", "instrument", "asset_id", "due_date"]
CONFLICT_TARGETS = ["as_found_error", "tolerance", "instrument"]

# Generic desk prose.  Deliberately free of every gold value, of the derived
# field name "result", and of any derived-enum token.
INTRO = [
    "This file gathers the metrology paperwork for one instrument, together with the certificate issued after the most recent service visit and the notes kept by the laboratory that performed it.",
    "The instrument is kept on the metrology schedule because it produces readings on which a release decision is taken for the material tested with it.",
    "The certificate is written by the calibration laboratory and is filed here unchanged, so the wording a reviewer reads is the wording the laboratory issued.",
    "Each figure in the certificate is accompanied by the source from which the metrology desk took it, and the tables below name that source.",
    "The reference used for the service visit is identified by its class and its own traceable chain, not only by an internal label.",
    "The desk compiles this file when a work order is raised for the instrument or when an auditor asks to see the metrology history behind a measurement.",
    "Nothing in this file is inferred from a service interval or from a calibration sticker; every entry describes work the laboratory reported as completed.",
    "Where the laboratory and the metrology register record different figures for the same visit, the register that governs is named in the appendix.",
    "The instrument identifier is written in full on the certificate so that a reviewer does not have to resolve a shortened asset code.",
    "The file covers one instrument only; paperwork for other instruments serviced at the same laboratory on the same days is filed separately.",
]
HANDLING = [
    "The instrument was checked against the reference at the start of the visit, before any reading was taken, and the as-found reading was written on the certificate.",
    "Reference weights and solutions are themselves serviced on a schedule, and the chain back to a national standard is quoted on the certificate.",
    "Ambient conditions in the laboratory during the visit are noted because a reading taken outside the stated conditions would have to be repeated.",
    "Where an adjustment was made, the as-found reading is kept on the certificate and the adjustment is noted beside it rather than replacing it.",
    "The laboratory does not round an instrument reading to a neat figure; the reading is transcribed to the resolution the instrument displays.",
    "The reference class quoted on the certificate states the uncertainty the laboratory accepts, and the same class is carried in the metrology register.",
    "If a reading fell outside the condition the laboratory could test, the visit was set aside and the certificate says so in plain words.",
    "Any sticker applied to the instrument repeats the identifier from the certificate and is not a substitute for the certificate itself.",
    "The person who performed the visit signs the certificate, and that name is carried into the register entry for the same visit.",
    "Handling marks and transport notes are copied from the work order and are not rewritten by the metrology desk.",
]
INTEGRITY = [
    "Certificates arrive from the laboratory as signed files and are added to this collection without editing by the desk.",
    "The desk matches each certificate to the instrument it names before the certificate is filed.",
    "A certificate that cannot be matched with confidence to an instrument is held aside and is not written into this file until the matching question is settled.",
    "Where a laboratory issues a corrected certificate, both versions are kept and the correction is noted rather than overwriting the earlier file.",
    "The register entry and the certificate are kept together so that any figure can be traced to the document that supplied it.",
    "A doubtful identifier is queried with the laboratory rather than silently corrected by the desk.",
    "Times and places are given as the laboratory reported them, and the desk does not shift them to its own local time.",
    "The original signed file is retained behind the compiled copy so that any entry can be traced back to the laboratory.",
    "A missing certificate is reported as missing and is not reconstructed from a service interval.",
    "The desk keeps an incomplete metrology history visible, because a gap that has been smoothed away cannot later be investigated.",
]
AUDIT = [
    "The compiled file is retained with the instrument record and the work orders that surround the visit.",
    "A reviewer can trace every figure on the certificate back to the document named beside it in the tables.",
    "Retention follows the laboratory normal period for metrology records, after which the file moves to the archive store.",
    "Access to the file is limited to the metrology desk, the laboratory named on the certificate, and auditors working on the instrument.",
    "Queries about this file are sent to the desk that compiled it, quoting the file reference in the heading.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end.",
    "The arithmetic in the summary is checked against the certificate before the file is closed.",
    "Where a reported unit differs from the unit used in the summary, the appendix records the conversion the desk applies.",
    "Copies printed for the workshop are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the instrument identifier and the date of the visit when they raise a query about a particular reading.",
    "A query about an instrument that reads outside its stated condition should refer to the certificate for that visit, not only to a sticker.",
    "Contacts for the laboratories named in this file are held in the desk directory and are not reproduced here.",
    "The desk asks the laboratory to report a missing certificate as soon as the gap is noticed, rather than reconstructing the entry later.",
    "Estimates are not used to fill a missing reading, date, or identifier anywhere in this file.",
    "Service intervals from the schedule are kept in the planning file and are not mixed with the readings written here.",
    "Anyone filing a supplement should state the date and the instrument to which the supplemented entry belongs.",
    "The appendix that ends this file states, in the desk own procedure, how a reading is judged against its stated tolerance and how a stated interval is turned into the next due date.",
    "The instrument identifier on the certificate is the identifier of record; a shortened code used in daily work is not carried into this file.",
    "Where the laboratory and the register differ, the reader is directed to the appendix rather than left to choose between them.",
]

SET_ASIDE_ROW = ("| Reference verification | the reference could not be verified and the "
                 "visit was set aside |")

LABELS = {
    "asset_id": "Instrument identifier",
    "instrument": "Instrument",
    "standard": "Reference standard",
    "calibration_date": "Calibration date",
    "due_date": "Next due date",
    "as_found_error": "As-found error",
    "tolerance": "Stated tolerance",
    "technician": "Certifying technician",
}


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
    if field == "as_found_error":
        return f"{value:+.2f}"
    if field == "tolerance":
        return f"{value:.2f}"
    return str(value)


def _add_months(d: datetime, months: int) -> datetime:
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    return datetime(y, m, d.day)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    instrument, unit = rng.choice(INSTRUMENTS)
    instrument_alt = rng.choice([i for i, _ in INSTRUMENTS if i != instrument])
    standard, interval = rng.choice(STANDARDS)
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    ambig_char = rng.choice(list(AMBIG_KIND))
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    asset_id = "INS-2026-" + "".join(block)
    err = round(rng.uniform(-1.6, 1.6), 2)
    if err == 0.0:
        err = 0.05
    tol = round(abs(err) * rng.choice([0.4, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0]), 2)
    if tol == 0.0:
        tol = 0.05
    err_alt = round(err + rng.choice([-0.5, -0.25, 0.25, 0.5]), 2)
    if err_alt == err or err_alt == 0.0:
        err_alt = round(err + 0.13, 2)
    tol_alt = round(tol + rng.choice([0.05, 0.1, 0.2, 0.3]), 2)
    cal = datetime(2026, rng.randint(1, 10), rng.randint(1, 28),
                   rng.choice([8, 9, 10, 11, 13, 14, 15]), rng.choice([5, 20, 35, 50]))
    due = _add_months(cal, interval)
    technician = f"{rng.choice(FIRST_NAMES)} {rng.choice(SURNAMES)}"
    set_aside = rng.random() < 0.18
    if set_aside:
        result = "inconclusive"
    elif abs(err) <= tol:
        result = "pass"
    else:
        result = "fail"
    return {
        "asset_id": asset_id,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "instrument": instrument,
        "instrument_alt": instrument_alt,
        "unit": unit,
        "standard": standard,
        "interval": interval,
        "calibration_date": cal.strftime("%Y-%m-%d"),
        "due_date": due.strftime("%Y-%m-%d"),
        "as_found_error": err,
        "tolerance": tol,
        "err_alt": err_alt,
        "tol_alt": tol_alt,
        "technician": technician,
        "result": result,
        "set_aside": set_aside,
        "doc_ref": f"CAL-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    return " ".join(
        s.replace("__ASSET__", case["asset_id"])
         .replace("__DATE__", case["calibration_date"])
        for s in picked
    )


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix \u2014 reading this certificate",
        "",
        "### A.1 Judging the visit",
        "",
        "Compare the recorded as-found error with the stated tolerance on the "
        "certificate. A visit whose recorded error is no larger in magnitude than "
        "the tolerance is an acceptable visit. A visit whose recorded error is "
        "larger in magnitude than the tolerance is a non-conforming visit. A visit "
        "that the certificate sets aside because the reference could not be "
        "verified is an undetermined visit, whatever the recorded error. Where the "
        "certificate records neither an error nor a tolerance, the visit is left "
        "undetermined.",
        "",
        "| Certificate wording | Recorded judgement |",
        "| --- | --- |",
        "| error no larger in magnitude than the tolerance | acceptable visit |",
        "| error larger in magnitude than the tolerance | non-conforming visit |",
        "| reference could not be verified, visit set aside | undetermined visit |",
        "| no error or no tolerance recorded | undetermined visit |",
        "",
        "### A.2 Interval and next due date",
        "",
        "Where the certificate states a calibration interval instead of a next due "
        "date, the next due date is the calibration date advanced by that interval "
        "in whole months, keeping the day of the month; no other arithmetic and no "
        "rounding is applied. Where the certificate states a next due date "
        "directly, that date is used exactly as written.",
        "",
        "### A.3 Sources in this file",
        "",
    ]
    src = ("Each figure in the certificate summary is taken from the source named "
           "beside it. The instrument logbook extract is the metrology register "
           "entry for the same visit.")
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry on a scanned certificate cannot be read, the file "
        "transcribes that entry as unreadable rather than estimating it from the "
        "surrounding text. An estimated entry is never written into the summary or "
        "the tables. Readers who find an unreadable entry should ask the metrology "
        "desk for the original certificate.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font and are "
                "coded as a single identifier string on the instrument label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["asset_id"].split("-")[-1]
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
    template = ["calibration-certificate-a", "calibration-memo-b", "calibration-register-c"][template_idx]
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
    derived_due = variant == "derived"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "asset_id":
            return case["asset_id"]
        if field == "instrument":
            return case["instrument_alt"] if conflict_target == "instrument" else case["instrument"]
        if field == "standard":
            return case["standard"]
        if field == "calibration_date":
            return case["calibration_date"]
        if field == "due_date":
            return case["due_date"]
        if field == "as_found_error":
            v = case["err_alt"] if conflict_target == "as_found_error" else case["as_found_error"]
            return f"{v:+.2f} {case['unit']}"
        if field == "tolerance":
            v = case["tol_alt"] if conflict_target == "tolerance" else case["tolerance"]
            return f"{v:.2f} {case['unit']}"
        if field == "technician":
            return case["technician"]
        raise ValueError(field)

    def label_value(field: str):
        if field == "due_date" and derived_due:
            return "Calibration interval", f"{case['interval']} months"
        return LABELS[field], shown_value(field)

    line_by_field: dict = {}
    SUMMARY_FIELDS = ["asset_id", "instrument", "standard", "calibration_date",
                      "due_date", "as_found_error", "tolerance", "technician"]

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            lines.append("| Certificate section | Meaning | Entry |")
            lines.append("| --- | --- | --- |")
            sec = {"asset_id": "1.1", "instrument": "1.2", "standard": "1.3",
                   "calibration_date": "2.1", "due_date": "2.2",
                   "as_found_error": "3.1", "tolerance": "3.2", "technician": "4.1"}
            for field in SUMMARY_FIELDS:
                label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {sec[field]} | {label.lower()} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
        else:
            lines.append("| Field | Entry |")
            lines.append("| --- | --- |")
            for field in SUMMARY_FIELDS:
                label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {label} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
        if case["set_aside"]:
            lines.append(SET_ASIDE_ROW)
        return lines

    def register_extract_table() -> list:
        rows = [
            ("asset_id", "| Instrument identifier | " + case["asset_id"] + " |"),
            ("instrument", "| Instrument | " + case["instrument"] + " |"),
            ("as_found_error", f"| As-found error | {case['as_found_error']:+.2f} {case['unit']} |"),
            ("tolerance", f"| Stated tolerance | {case['tolerance']:.2f} {case['unit']} |"),
        ]
        lines = ["| Register field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__src"] = line
        return lines

    label_line, _is_disambig_note = _label_line(case, variant)

    def control_table() -> list:
        compile_date = (datetime.strptime(case["calibration_date"], "%Y-%m-%d")
                        + timedelta(days=1)).strftime("%Y-%m-%d")
        rows = [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| File reference | {case['doc_ref']} |",
            f"| Compiled | {compile_date} by {compiler}, metrology desk |",
            "| Sources filed behind this file | certificate, instrument logbook extract, work order |",
        ]
        return rows

    def conflict_block() -> list:
        return (["## Instrument logbook extract", "",
                 "The register transmitted the following entries for the same visit; they "
                 "are reproduced here exactly as recorded.", ""]
                + register_extract_table() + [""])

    def label_block() -> list:
        return ["## Instrument label", "", "| Label check | Entry |", "| --- | --- |",
                label_line, ""]

    def set_aside_line() -> str:
        return SET_ASIDE_ROW

    lines: list = []
    compile_date = (datetime.strptime(case["calibration_date"], "%Y-%m-%d")
                    + timedelta(days=1)).strftime("%Y-%m-%d")
    if template_idx == 0:
        lines += [f"# Instrument calibration certificate \u2014 {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Planning summary" if conflict_target else "Certificate summary"
        lines += [f"## {title}", ""] + summary_table(False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Calibration memorandum \u2014 one instrument visit", "",
            f"To: metrology desk file ({case['doc_ref']})", "",
            f"From: {compiler}, metrology desk", "",
            f"Date: {compile_date}", "",
            "Subject: certificate and register entry for the visit described below", "",
            intro, "", handling, "",
        ]
        title = "Planning summary" if conflict_target else "Certificate facts"
        lines += [f"## {title}", ""] + summary_table(False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Metrology register extract \u2014 {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Planning summary", ""] + summary_table(False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded certificate", ""] + summary_table(True) + [""]
        if label_line:
            lines += label_block()
        lines += [handling, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__src"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "instrument":
        alt_fmt = case["instrument_alt"]
    elif conflict_target == "as_found_error":
        alt_fmt = _fmt("as_found_error", case["err_alt"])
    elif conflict_target == "tolerance":
        alt_fmt = _fmt("tolerance", case["tol_alt"])

    target_field = hide or obscure
    target_fmt = None
    if target_field == "asset_id":
        target_fmt = case["asset_id"]
    elif target_field == "instrument":
        target_fmt = case["instrument"]
    elif target_field == "standard":
        target_fmt = case["standard"]
    elif target_field == "technician":
        target_fmt = case["technician"]
    elif target_field == "due_date":
        target_fmt = case["due_date"]

    direct_values = {
        "asset_id": case["asset_id"],
        "instrument": case["instrument"],
        "standard": case["standard"],
        "calibration_date": case["calibration_date"],
        "due_date": case["due_date"],
        "as_found_error": case["as_found_error"],
        "tolerance": case["tolerance"],
        "technician": case["technician"],
    }

    for field in FIELDS:
        if field in ENUM_FIELDS:
            continue
        label_word = LABELS[field].lower()
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this file; the "
                               f"summary, the register extract, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned "
                               f"certificate and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this file print different values for the {label_word} "
                               f"and the file states no precedence between them, so neither governs.")
        elif field == "due_date" and derived_due:
            gold[field] = cell(case["due_date"], "derived:due_date_from_interval", line_by_field["due_date"])
        elif field == "asset_id" and variant == "disambiguated":
            gold[field] = cell(case["asset_id"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    reading_line = line_by_field.get("as_found_error__src", line_by_field.get("as_found_error"))
    if conflict_target in ("as_found_error", "tolerance"):
        reading_line = line_by_field["as_found_error__src"]
    result_source = set_aside_line() if case["set_aside"] else reading_line
    gold["result"] = cell(case["result"], "derived:result_from_tolerance", result_source)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this calibration file, give the instrument identifier, the instrument, the reference standard, the calibration date, the next due date, the as-found error, the stated tolerance, the recorded judgement, and the technician who signed the certificate.",
        "From the calibration file, report the instrument identifier and instrument, the reference standard, when the visit was made and when the next visit falls due, the as-found error and the stated tolerance, the judgement recorded for the visit, and the certifying technician.",
        "Read the calibration file and state the instrument identifier, the instrument, the reference standard, the calibration date and next due date, the as-found error against the stated tolerance, the judgement for the visit, and the technician named on the certificate.",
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
        "derived_due": derived_due,
        "interval": case["interval"],
        "due_expected": case["due_date"],
        "reading_line": reading_line,
        "label_line": label_line,
        "case_ref": case["asset_id"],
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
    if "result" in doc.lower():
        raise ValueError(f"{rid}: derived field name printed in document")
    for token in ("pass", "fail", "inconclusive", "status"):
        if token in doc.lower():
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
            pass  # computed; grounded by the recorded reading line, checked above
        elif field == "due_date" and meta["derived_due"]:
            if f"{meta['interval']} months" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived due-date source lacks the interval")
            if c["value"] != meta["due_expected"]:
                raise ValueError(f"{rid}.{field}: derived due date does not recompute")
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
        if row["gold"]["due_date"]["provenance"] != "derived:due_date_from_interval":
            raise ValueError(f"{rid}: derived variant lacks the interval derivation")
        if meta["due_expected"] in doc:
            raise ValueError(f"{rid}: derived variant prints the derived due date")
    if variant == "disambiguated":
        c = row["gold"]["asset_id"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated identifier provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["due_date"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: due date must be verbatim in {variant}")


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
            dis_line = ma["label_line"]
            if dis_line and mb["label_line"] and dis_line in a["document"]:
                cleaned = a["document"].replace(dis_line, mb["label_line"])
                if cleaned != b["document"]:
                    raise ValueError(f"{a['id']}/{b['id']}: glyph twins differ beyond the label line")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build calibration training rows (instrument calibration record).")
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
