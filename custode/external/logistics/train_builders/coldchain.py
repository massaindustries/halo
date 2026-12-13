#!/usr/bin/env python3
"""Training-row builder: cold-chain excursion log, queue ``coldchain``.

Rows follow the shared training contract::

    {"id", "queue": "coldchain", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``shipment_ref`` (id), ``product`` (text), ``required_range`` (text),
``min_temp_c`` (number), ``max_temp_c`` (number), ``excursion_minutes``
(number), ``excursion_degree_minutes`` (derived number), ``action`` (derived
enum: released / quarantined / destroyed / investigation / unknown),
``log_date`` (date).  The enum is concluded from the trace plus the appendix
tolerance rule, and the derived number is computed from the readings and their
interval durations; neither is ever printed next to its own field label.
Variants cycle clean, derived, conflict_resolved, conflict_unresolved,
disambiguated, legible_control, absent, illegible; the pair key is ``idx // 2``
(adjacent rows share one generated case and one template).  Provenance maps to
confidence exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* WHO, Guidelines on the international packaging and shipping of vaccines
  (WHO/IVB/05.23) --
  https://iris.who.int/handle/10665/69368
  Borrowed: a consignment is filed under one reference together with the
  storage range the manufacturer requires, and each reading is kept with the
  length of time it covers so that the load can be judged afterwards.
* EU Guidelines of 5 November 2013 on Good Distribution Practice of medicinal
  products for human use (2013/C 343/01) --
  https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52013XC1105(01)
  Borrowed: a temperature deviation is recorded with the extent of the
  deviation and the action taken, and the two are kept apart so the recorded
  extent is never rewritten to match the action.
* WHO, Temperature sensitivity of vaccines (WHO/IVB/06.10) --
  https://iris.who.int/handle/10665/69387
  Borrowed: the size of an excursion grows with both how far a reading sits
  past a bound and how long it stays there, so a short sharp reading and a long
  shallow one are not treated as equal.

CLI: ``python train_builders/coldchain.py --n 250 --out train/coldchain.jsonl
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

QUEUE = "coldchain"
FIELDS = [
    "shipment_ref",
    "product",
    "required_range",
    "min_temp_c",
    "max_temp_c",
    "excursion_minutes",
    "excursion_degree_minutes",
    "action",
    "log_date",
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
ENUM_FIELDS = {"action"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the temperature summary and the carrier datalogger feed extract "
    "disagree on the product, the required storage range, either temperature "
    "bound, or the date of the log, the carrier datalogger feed extract governs "
    "and the summary figure is retained only as a superseded working entry."
)

PRODUCTS = [
    "Influenza vaccine, multidose vial",
    "Measles vaccine, ten-dose vial",
    "Rotavirus vaccine, oral applicator",
    "Tetanus toxoid, 0.5 mL ampoule",
    "Insulin glargine, 3 mL pen",
    "Monoclonal antibody concentrate",
    "Growth hormone, lyophilised powder",
    "Varicella vaccine, single-dose vial",
    "Hepatitis B vaccine, paediatric dose",
    "Blood plasma, frozen unit",
    "Allergen extract, diluted vial",
    "Botulinum antitoxin, equine serum",
]
RANGES = [
    {"text": "2 \u00b0C to 8 \u00b0C", "lo": 2.0, "hi": 8.0},
    {"text": "-25 \u00b0C to -15 \u00b0C", "lo": -25.0, "hi": -15.0},
    {"text": "15 \u00b0C to 25 \u00b0C", "lo": 15.0, "hi": 25.0},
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
DURATIONS = [30, 60, 90, 120, 150, 180, 240]
DEVIATIONS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
# Targets are chosen so the withheld value is printed only in the summary row
# that the variant removes or obscures; a bound, a total, or a reading would
# otherwise collide with the numbers written in the trace.
ABSENT_TARGETS = ["product", "required_range", "log_date"]
ILLEGIBLE_TARGETS = ["shipment_ref", "product", "required_range", "log_date"]
CONFLICT_TARGETS = ["product", "required_range", "min_temp_c", "max_temp_c", "log_date"]

# Generic distribution-desk prose.  Deliberately free of every gold value, of
# the field name "action", and of any derived-enum token.
INTRO = [
    "This file records the temperature history of one consignment from the moment it left the despatching site until it was booked in at the receiving site.",
    "The consignment is named in the heading, and the goods it holds are named in the summary that follows.",
    "Every figure in the summary is taken from the datalogger trace named beside it, and no figure is filled in from a remembered value.",
    "The storage range written in the summary is the range the manufacturer requires for the goods in this consignment.",
    "The desk keeps the raw datalogger trace behind the file, so that a later question can be answered from the same source.",
    "The file is raised by the receiving desk when a temperature-controlled consignment is booked in and its trace is read.",
    "The goods are named by their catalogue description rather than by a trade name, so a reader does not have to interpret a marketing label.",
    "A reader who wants the length of any period outside the range should read the interval durations written in the trace rather than any rounded figure.",
    "The file deliberately keeps the raw readings visible, because a trace that has been smoothed away afterwards cannot be examined.",
    "The file covers only the consignment named in the heading, and a second parcel on the same vehicle is filed under its own heading.",
]
HANDLING = [
    "The consignment travelled in a temperature-controlled container, and the trace was recorded by a datalogger fixed inside the load space.",
    "Each entry in the trace covers one interval, and the interval duration is written in whole minutes beside the reading it covers.",
    "A reading lies outside the range when it sits above the upper bound or below the lower bound written in the summary.",
    "The length of a period outside the range is the sum of the durations of the intervals that lie outside the range.",
    "A small reading just past a bound over a short interval counts for less than a larger reading over a longer interval, so the two are never treated as equal.",
    "The trace is read in full before the desk settles anything, and no interval is dropped because it looks unimportant.",
    "Where the datalogger lost contact for a period, the gap is written in the trace as a gap rather than filled with a guessed reading.",
    "The container is checked for knocks on arrival, and any such mark is noted beside the trace.",
    "The receiving desk keeps the trace and the booking-in note together, so the two can be compared later.",
    "No interval is merged with a neighbouring interval before the totals are worked out, because merging would hide a short sharp period outside the range.",
]
INTEGRITY = [
    "The summary is taken from the datalogger trace, and the extract reproduced later is the message returned by the carrier's own system.",
    "Where the trace and the carrier extract print different entries for the same field, the desk keeps both rather than folding one into the other.",
    "The desk matches each returned message to the consignment it belongs to before the message is filed behind the file.",
    "A message that cannot be matched with confidence is held in a separate queue and is not filed until the question is settled.",
    "Duplicate copies of the same message are recognised by their reference, date, and wording and are filed once.",
    "Where two copies of the same entry disagree, the desk keeps the copy sent from the carrier's own system of record.",
    "The desk does not correct a doubtful reading from memory; a doubtful reading is queried with the carrier and the answer is filed with the file.",
    "The storage range and the desk decision are kept as separate entries, so a settlement never rewrites the trace.",
    "A correction received after the file was raised is added as a further entry rather than written over the earlier line.",
    "The file keeps a doubtful entry visible, because an entry that has been smoothed away afterwards cannot be examined.",
]
AUDIT = [
    "The file is retained with the datalogger trace, the carrier messages, and the booking-in note.",
    "A reviewer can trace each figure in the summary back to the source named beside it in the tables that follow.",
    "Retention follows the desk normal period for distribution records, after which the file passes to the archive store.",
    "Access to the file is limited to the receiving desk, the carrier named on the consignment, and auditors working on this case.",
    "Queries about the file are sent to the desk that raised it, quoting the consignment reference in the heading.",
    "The clerk who raised the file is named in the heading, so that questions about a reading have a named contact at the desk.",
    "No entry is removed from the filed copy after the file was raised; later information is added as a supplement at the end.",
    "The arithmetic in the summary is checked against the trace before the file is passed for a decision.",
    "Where a storage range in a carrier message differs from the range used in the summary, the appendix records the adjustment the desk applies.",
    "Copies printed for the despatching site are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "A reader should quote the full consignment reference and the date of the log when raising a question about a particular figure.",
    "A later question about a reading refers to the interval entry in the trace, rather than to the summary alone.",
    "Contacts for the carrier are held in the desk directory and are not reproduced in this file.",
    "The desk asks the carrier to report a doubtful reading as soon as it is noticed, rather than reconstructing the reading after the event.",
    "Estimates from a neighbouring interval are never used to fill a missing reading anywhere in this file.",
    "Storage ranges for other goods are kept in the manufacturer's literature and are not mixed with the figures written here.",
    "Anyone filing a supplement should state the entry it corrects and the source of the corrected figure.",
    "The appendix that ends this file states, in the desk own procedure, how the length of an excursion and its total are worked out.",
    "Nothing in this file is a decision on the goods; the file records the trace and the desk settles the case on the range and the rule.",
    "A carrier who wants to question the settlement should write to the desk before the case passes to the archive store.",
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
    if field in ("min_temp_c", "max_temp_c"):
        return f"{value:.1f}"
    return str(value)


def _action_for(degree: int) -> str:
    if degree <= 0:
        return "released"
    if degree <= 300:
        return "investigation"
    if degree <= 1800:
        return "quarantined"
    return "destroyed"


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    product = rng.choice(PRODUCTS)
    product_alt = rng.choice([p for p in PRODUCTS if p != product])
    limits = rng.choice(RANGES)
    lo, hi = limits["lo"], limits["hi"]
    range_alt = rng.choice([r["text"] for r in RANGES if r["text"] != limits["text"]])
    min_alt = round(lo + 1.0, 1)
    max_alt = round(hi - 1.0, 1)

    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    shipment_ref = "SHIP-2026-" + "".join(block)

    started = datetime(2026, rng.randint(1, 11), rng.randint(1, 20),
                       rng.randint(5, 8), rng.choice([0, 10, 20, 30, 40, 50]))
    log_date = started.strftime("%Y-%m-%d")
    log_alt = (started + timedelta(days=rng.randint(35, 120))).strftime("%Y-%m-%d")

    # Build a monotone in-day trace.  Durations are multiples of thirty minutes
    # and deviations are multiples of a half degree, so every excursion term is
    # a whole number of degree-minutes.
    start_min = rng.randint(0, 30)
    want_out = rng.random() < 0.85
    intervals = []
    n_int = rng.randint(5, 8)
    for _ in range(n_int):
        dur = rng.choice(DURATIONS)
        if start_min + dur > 23 * 60 + 30:
            break
        out = (rng.random() < 0.4) if want_out else False
        if out:
            above = rng.random() < 0.5
            dev = rng.choice(DEVIATIONS)
            if above:
                temp = round(hi + dev, 1)
                band = "above the upper bound"
            else:
                temp = round(lo - dev, 1)
                band = "below the lower bound"
        else:
            dev = 0.0
            temp = round(rng.uniform(lo + 0.2, hi - 0.2), 1)
            if temp <= lo:
                temp = round(lo + 0.2, 1)
            if temp >= hi:
                temp = round(hi - 0.2, 1)
            band = "inside the range"
        hh, mm = divmod(start_min, 60)
        intervals.append({
            "time": f"{hh:02d}:{mm:02d}",
            "minutes": dur,
            "temp": temp,
            "band": band,
            "out": out,
            "dev": dev,
        })
        start_min += dur

    if len(intervals) < 2:
        hh, mm = divmod(start_min, 60)
        intervals.append({"time": f"{hh:02d}:{mm:02d}", "minutes": 60,
                          "temp": round((lo + hi) / 2, 1), "band": "inside the range",
                          "out": False, "dev": 0.0})

    out_intervals = [iv for iv in intervals if iv["out"]]
    excursion_minutes = sum(iv["minutes"] for iv in out_intervals)
    excursion_degree_minutes = int(round(sum(iv["dev"] * iv["minutes"] for iv in out_intervals)))
    action = _action_for(excursion_degree_minutes)

    return {
        "shipment_ref": shipment_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "product": product,
        "product_alt": product_alt,
        "required_range": limits["text"],
        "range_alt": range_alt,
        "min_temp_c": lo,
        "min_alt": min_alt,
        "max_temp_c": hi,
        "max_alt": max_alt,
        "excursion_minutes": excursion_minutes,
        "excursion_degree_minutes": excursion_degree_minutes,
        "action": action,
        "log_date": log_date,
        "log_alt": log_alt,
        "intervals": intervals,
        "doc_ref": f"CC-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool):
    """Return (lines, tolerance_paragraph) for the appendix."""
    tol = (
        "The outcome follows from the total excursion alone, on the tolerance "
        "scale below. Nothing outside the range gives a total of nothing and the "
        "load is fit to move on to the next stage. More than nothing and up to "
        "300 degree-minutes opens the case for a closer look. More than 300 and "
        "up to 1800 degree-minutes holds the load apart from saleable stock. More "
        "than 1800 degree-minutes writes the load off for destruction. An interval "
        "inside the range adds nothing, so a trace in which every reading is inside "
        "the range has a total of nothing."
    )
    lines = [
        "## Appendix \u2014 reading this file",
        "",
        "### A.1 Temperature scale and the storage range",
        "",
        "Readings and both bounds are written in degrees Celsius, and interval "
        "durations are written in whole minutes. The storage range in the summary "
        "is closed: a reading equal to a bound is inside the range.",
        "",
        "| Quantity | Unit |",
        "| --- | --- |",
        "| reading and both bounds | degrees Celsius |",
        "| interval duration | minutes |",
        "| total excursion | degree-minutes |",
        "",
        "### A.2 Length of an excursion and the total excursion",
        "",
        "An interval is outside the range when its reading is above the upper bound "
        "or below the lower bound written in the summary. The length of an excursion "
        "is the sum of the durations of the intervals outside the range. To obtain "
        "the total excursion, take each interval outside the range, form the gap "
        "between its reading and the nearer bound, multiply that gap by the interval "
        "duration, and add the products; the result is written in degree-minutes.",
        "",
        "| Position of the reading | Bound to use | Term added |",
        "| --- | --- | --- |",
        "| above the upper bound | upper bound | (reading minus upper bound) times minutes |",
        "| below the lower bound | lower bound | (lower bound minus reading) times minutes |",
        "| inside the range | none | no term |",
        "",
        "### A.3 Deciding the outcome",
        "",
        tol,
        "",
        "| Total excursion | Outcome |",
        "| --- | --- |",
        "| nothing outside the range | the load is fit to move on to the next stage |",
        "| more than nothing, up to 300 degree-minutes | the case is opened for a closer look |",
        "| more than 300, up to 1800 degree-minutes | the load is held apart from saleable stock |",
        "| more than 1800 degree-minutes | the load is written off for destruction |",
        "",
        "### A.4 Sources in this file",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. The "
        "trace is the desk record of the readings as they were received."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry in the file cannot be read, the desk transcribes that "
        "entry as unreadable rather than estimating it from the surrounding entries. "
        "An estimated entry is never written into the summary or the trace. Readers "
        "who find an unreadable entry should ask the receiving desk for the raw trace.",
        "",
    ]
    return lines, tol


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font and are "
                "coded as a single reference string on the consignment label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["shipment_ref"].split("-")[-1]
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
    template = ["coldchain-record-a", "coldchain-memo-b", "coldchain-feed-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7)
    handling = _para(doc_rng, HANDLING, 7)
    integrity = _para(doc_rng, INTEGRITY, 7)
    audit = _para(doc_rng, AUDIT, 7)
    closing = _para(doc_rng, CLOSING, 5)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    reversed_log = variant == "derived"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "shipment_ref":
            return case["shipment_ref"]
        if field == "product":
            return case["product_alt"] if conflict_target == "product" else case["product"]
        if field == "required_range":
            return case["range_alt"] if conflict_target == "required_range" else case["required_range"]
        if field == "min_temp_c":
            v = case["min_alt"] if conflict_target == "min_temp_c" else case["min_temp_c"]
            return f"{v:.1f} \u00b0C"
        if field == "max_temp_c":
            v = case["max_alt"] if conflict_target == "max_temp_c" else case["max_temp_c"]
            return f"{v:.1f} \u00b0C"
        if field == "excursion_minutes":
            return str(case["excursion_minutes"])
        if field == "log_date":
            return case["log_alt"] if conflict_target == "log_date" else case["log_date"]
        raise ValueError(field)

    def label_value(field: str):
        label = {
            "shipment_ref": "Consignment reference",
            "product": "Product",
            "required_range": "Required range",
            "min_temp_c": "Lower bound",
            "max_temp_c": "Upper bound",
            "excursion_minutes": "Minutes outside the range",
            "log_date": "Date of the log",
        }[field]
        return label, shown_value(field)

    line_by_field: dict = {}
    captured: dict = {}

    def summary_table(segment_style: bool) -> list:
        fields = ("shipment_ref", "product", "required_range", "min_temp_c",
                  "max_temp_c", "excursion_minutes", "log_date")
        element = {"shipment_ref": "SX", "product": "PD", "required_range": "RR",
                   "min_temp_c": "LO", "max_temp_c": "HI", "excursion_minutes": "XM",
                   "log_date": "LD"}
        meaning = {"shipment_ref": "consignment reference", "product": "product",
                   "required_range": "required range", "min_temp_c": "lower bound",
                   "max_temp_c": "upper bound", "excursion_minutes": "minutes outside the range",
                   "log_date": "date of the log"}
        lines = []
        if segment_style:
            lines.append("| Element | Meaning | Entry |")
            lines.append("| --- | --- | --- |")
        else:
            lines.append("| Field | Entry |")
            lines.append("| --- | --- |")
        for field in fields:
            label, value = label_value(field)
            if value is None:
                continue
            if segment_style:
                line = f"| {element[field]} | {meaning[field]} | {value} |"
            else:
                line = f"| {label} | {value} |"
            lines.append(line)
            if conflict_target != field and obscure != field and hide != field:
                line_by_field[field] = line
        return lines

    def feed_table() -> list:
        rows = [
            ("product", "| PD product | " + case["product"] + " |"),
            ("required_range", "| RR required range | " + case["required_range"] + " |"),
            ("min_temp_c", f"| LO lower bound | {case['min_temp_c']:.1f} \u00b0C |"),
            ("max_temp_c", f"| HI upper bound | {case['max_temp_c']:.1f} \u00b0C |"),
            ("log_date", "| LD date of the log | " + case["log_date"] + " |"),
        ]
        lines = ["| Carrier datalogger feed field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__feed"] = line
        return lines

    ordered = list(reversed(case["intervals"])) if reversed_log else list(case["intervals"])
    log_lines = []
    for iv in ordered:
        log_lines.append(f"| {iv['time']} | {iv['minutes']} | {iv['temp']:.1f} | {iv['band']} |")

    def log_table() -> list:
        head = ["| Start | Minutes | Reading | Position |", "| --- | --- | --- | --- |"]
        return head + log_lines

    def control_table() -> list:
        compile_date = (datetime.strptime(case["log_date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Prepared | {compile_date} by {compiler}, distribution desk |",
            "| Pages | 4 including the appendix |",
            "| Sources filed behind this file | datalogger trace, carrier messages, booking-in note |",
        ]

    label_line, _is_note = _label_line(case, variant)

    def label_block() -> list:
        return ["## Consignment label", "",
                "| Label check | Entry |", "| --- | --- |", label_line, ""]

    def conflict_block() -> list:
        return (["## Carrier datalogger feed extract", "",
                 "The carrier's system returned the following entries for the same "
                 "consignment; they are reproduced here exactly as received.", ""]
                + feed_table() + [""])

    compile_date = (datetime.strptime(case["log_date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    lines: list = []
    if template_idx == 0:
        lines += [f"# Cold-chain excursion record \u2014 {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Temperature summary" if conflict_target else "Consignment summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Datalogger trace", ""] + log_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Cold-chain memorandum \u2014 distribution record", "",
            f"To: distribution desk file ({case['doc_ref']})", "",
            f"From: {compiler}, distribution desk", "",
            f"Date: {compile_date}", "",
            "Subject: temperature-controlled consignment booked in as described below", "",
            intro, "", handling, "",
        ]
        title = "Temperature summary" if conflict_target else "Consignment facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Datalogger trace", ""] + log_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Datalogger message extract \u2014 {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Temperature summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded consignment", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Datalogger trace (decoded)", ""] + log_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]

    appendix, tolerance_para = _appendix(with_precedence=(variant == "conflict_resolved"))
    lines += appendix
    document = "\n".join(lines).strip() + "\n"

    # Grounding lines, captured exactly as printed in this template.
    log_source = "\n".join(log_lines)
    degree_prov = "derived:excursion_degree_minutes_reversed" if reversed_log else "derived:excursion_degree_minutes"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__feed"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "product":
        alt_fmt = case["product_alt"]
    elif conflict_target == "required_range":
        alt_fmt = case["range_alt"]
    elif conflict_target == "min_temp_c":
        alt_fmt = f"{case['min_alt']:.1f} \u00b0C"
    elif conflict_target == "max_temp_c":
        alt_fmt = f"{case['max_alt']:.1f} \u00b0C"
    elif conflict_target == "log_date":
        alt_fmt = case["log_alt"]

    target_fmt = None
    if hide == "product" or obscure == "product":
        target_fmt = case["product"]
    elif hide == "required_range" or obscure == "required_range":
        target_fmt = case["required_range"]
    elif hide == "log_date" or obscure == "log_date":
        target_fmt = case["log_date"]
    elif obscure == "shipment_ref":
        target_fmt = case["shipment_ref"]

    direct_values = {
        "shipment_ref": case["shipment_ref"],
        "product": case["product"],
        "required_range": case["required_range"],
        "min_temp_c": case["min_temp_c"],
        "max_temp_c": case["max_temp_c"],
        "excursion_minutes": case["excursion_minutes"],
        "log_date": case["log_date"],
    }
    label_words = {
        "shipment_ref": "consignment reference",
        "product": "product name",
        "required_range": "required storage range",
        "min_temp_c": "lower bound",
        "max_temp_c": "upper bound",
        "excursion_minutes": "minutes outside the range",
        "log_date": "date of the log",
    }
    for field in ("shipment_ref", "product", "required_range", "min_temp_c",
                  "max_temp_c", "excursion_minutes", "log_date"):
        label_word = label_words[field]
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this file; the summary, "
                               f"the trace, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned file "
                               f"and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this file print different values for the "
                               f"{label_word} and the file states no precedence between them, "
                               f"so neither governs.")
        elif field == "shipment_ref" and variant == "disambiguated":
            gold[field] = cell(case["shipment_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["excursion_degree_minutes"] = cell(
        case["excursion_degree_minutes"], degree_prov, log_source)
    gold["action"] = cell(case["action"], "derived:action_from_degree_minutes", tolerance_para)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this cold-chain excursion log, give the consignment reference, the product, the required storage range, the lower and upper temperature bounds in degrees Celsius, the minutes spent outside the range, the excursion total in degree-minutes, the outcome of the desk review, and the date of the log.",
        "From the temperature record, report the consignment reference and product, the required range with both bounds, the minutes outside the range and the excursion total, the desk decision, and the log date.",
        "Read the datalogger record and state the consignment reference, the product, the storage range and its two bounds, the length of the excursion in minutes and in degree-minutes, the outcome, and the date of the log.",
    ]
    row = {
        "id": f"coldchain-{idx:06d}",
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
        "excursion_minutes": case["excursion_minutes"],
        "excursion_degree_minutes": case["excursion_degree_minutes"],
        "action": case["action"],
        "terms": [(iv["dev"], iv["minutes"]) for iv in case["intervals"] if iv["out"]],
        "label_line": label_line,
        "case_ref": case["shipment_ref"],
        "reversed_log": reversed_log,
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
    if "action" in doc.lower():
        raise ValueError(f"{rid}: derived field name printed in document")
    for token in ("released", "quarantined", "destroyed", "investigation", "unknown"):
        if token in doc:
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
        if field == "excursion_degree_minutes":
            want = int(round(sum(dev * mins for dev, mins in meta["terms"])))
            if c["value"] != want:
                raise ValueError(f"{rid}.{field}: excursion total does not recompute")
        elif field == "action":
            if c["value"] != _action_for(meta["excursion_degree_minutes"]):
                raise ValueError(f"{rid}.{field}: outcome does not follow the rule")
        elif _fmt(field, c["value"]) not in doc:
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
        if row["gold"]["excursion_degree_minutes"]["provenance"] != "derived:excursion_degree_minutes_reversed":
            raise ValueError(f"{rid}: derived variant lacks the reversed-trace basis")
        times = re.findall(r"(?m)^\| (\d{2}:\d{2}) \| \d+ \|", doc)
        if len(times) >= 2 and times == sorted(times):
            raise ValueError(f"{rid}: derived variant trace is not shuffled")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["excursion_degree_minutes"]["provenance"] != "derived:excursion_degree_minutes":
            raise ValueError(f"{rid}: excursion total provenance wrong in {variant}")
        if row["gold"]["excursion_minutes"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: minutes outside the range must be verbatim in {variant}")
    if variant == "disambiguated":
        c = row["gold"]["shipment_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
        if row["gold"]["shipment_ref"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control reference must be verbatim")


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
            if ma["label_line"] and ma["label_line"] in a["document"]:
                cleaned = a["document"].replace(ma["label_line"], mb["label_line"])
                if cleaned != b["document"]:
                    raise ValueError(f"{a['id']}/{b['id']}: glyph twins differ beyond the label line")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build cold-chain training rows (excursion log).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/coldchain.jsonl")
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
