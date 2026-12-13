#!/usr/bin/env python3
"""Training-row builder: water distribution pressure log, queue ``pressure``.

Rows follow the shared training contract::

    {"id", "queue": "pressure", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``log_ref`` (id), ``zone`` (name), ``log_date`` (date),
``min_pressure_bar`` (number, reported in psi in the derived variant),
``max_pressure_bar`` (number, likewise), ``breaks`` (number of pipe breaks),
``assessment`` (derived enum: acceptable / low / high / unknown).  The band
position is computed from the recorded span and the zone target edges plus the
appendix rule and is never printed as a labelled answer.  Variants cycle clean,
derived, conflict_resolved, conflict_unresolved, disambiguated, legible_control,
absent, illegible; the pair key is ``idx // 2``.  Provenance maps to confidence
exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* AWWA M36, Water Audits and Loss Control Programs --
  https://www.awwa.org/
  Borrowed: pressure management is a leak-control measure and each zone is
  watched against a target range of pressure rather than a single figure.
* EU Drinking Water Directive 2020/2184 --
  https://eur-lex.europa.eu/eli/dir/2020/2184/oj
  Borrowed: supply is organised by district and zone, and the utility keeps the
  instrument record as the system of record for the zone.
* AWWA pressure-management guidance --
  https://www.awwa.org/resources-tools/water-knowledge/distribution-systems/
  Borrowed: the span between the least and the greatest recorded pressure is
  summarised for the day and compared with the zone band.

CLI: ``python train_builders/pressure.py --n 250 --out train/pressure.jsonl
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

QUEUE = "pressure"
FIELDS = [
    "log_ref",
    "zone",
    "log_date",
    "min_pressure_bar",
    "max_pressure_bar",
    "breaks",
    "assessment",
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
ENUM_FIELDS = {"assessment"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
PSI_TO_BAR = 0.0689476

PRECEDENCE_SENTENCE = (
    "Where the provisional zone summary and the logger system extract disagree "
    "on the log reference, the pipe-break count, or the day, the logger system "
    "extract governs and the provisional figure is retained only as a "
    "superseded entry."
)

ZONE_BANDS = {
    "Northfield": (2.1, 4.2),
    "Eastmoor": (2.4, 4.6),
    "Ashford Vale": (1.9, 3.8),
    "Brackenwold": (2.6, 4.9),
    "Cinderfield": (2.0, 4.0),
    "Dunmere": (2.2, 4.4),
    "Elmsworth": (1.8, 3.6),
    "Fenwick Green": (2.5, 4.7),
    "Garrowby": (2.3, 4.5),
    "Harrowden": (2.7, 5.0),
    "Inglemere": (2.0, 4.1),
    "Kelbrook": (2.4, 4.8),
}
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
    "trace taken by the fixed logger at the zone entry point",
    "spot reading taken by the mobile device on the routine round",
    "trace confirmed against the figure held in the distribution system",
    "reading taken on a visit after the logger was serviced",
    "trace taken during the overnight period when demand is steadier",
]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("letter", "numeral", "2"),
}
ABSENT_TARGETS = ["log_ref", "log_date"]
ILLEGIBLE_TARGETS = ["log_ref", "log_date"]
CONFLICT_TARGETS = ["breaks", "log_date", "log_ref"]

# Generic desk prose.  Deliberately free of every gold value, of the word
# "assessment", and of any derived-enum token (as whole words).
INTRO = [
    "This log brings together the pressure readings taken at the zone entry point for one day so that a reviewer can see how the zone behaved against its target band.",
    "It is compiled by the distribution team whenever a supply complaint is raised for the zone or when the routine daily check follows the logger download.",
    "The zone described here is one of many supplied from the same treatment works, and records for neighbouring zones are filed in their own logs.",
    "The figures printed in the summary are taken from the logger mounted at the zone entry and are not re-keyed by the compiling team.",
    "A reading may be taken continuously by a fixed logger or, when the logger has been serviced, by a mobile device carried to the site.",
    "Where a day has no continuous trace, the log carries the spot readings that were taken and notes the method against the reading in the summary table.",
    "The log is compiled after the day closes, so that the recorded span and the band set for the zone can be compared once both are final.",
    "Nothing here is taken from a customer account of supply; every figure comes from the utility instruments.",
    "The span for the day is the difference between the greatest and the least pressure the logger recorded, with no adjustment applied by hand.",
    "Readers who want to follow the arithmetic should work from the reading table that follows, because the compiling team preserves the readings rather than only their span.",
]
OPERATIONS = [
    "A reading is accepted only when the logger identity on the reading matches the logger held against the zone.",
    "Readings taken at the boundary of a day are kept with the day they close, so that a single hour is not counted in two logs.",
    "Where a logger has been exchanged during the day, the closing trace of the old logger and the opening trace of the new one are both carried in the reading table.",
    "An exchange is not treated as a recorded span, and the trace series is joined across the exchange when the day span is worked out.",
    "The distribution system of record keeps each reading with the method by which it was obtained, and that method is shown against the reading in the summary table.",
    "A reading that the system cannot accept is held aside and queried with the field team rather than written into the log.",
    "Readings are held in bar, and the recorded span for a day is the difference between the greatest and the least trace value.",
    "Where a logger has drifted past its calibration, the drift is accounted for before the day span is taken.",
    "The band for a zone is set from its own history at the same season, with the terms applied as the appendix sets out.",
    "No figure in the reading table is overwritten; a correction is added as a further reading together with the reason for the correction.",
]
INTEGRITY = [
    "The logger extract and the provisional summary are produced from the same system of record but at different stages, so a figure may be refreshed between the two.",
    "Where the two extracts disagree, the log prints both and the appendix states which one is to be relied upon.",
    "Each figure in the summary is carried with the name of the extract it was taken from, so that a reviewer can trace it back.",
    "The reading table is the distribution record for the day and is reproduced here as it stands in the system.",
    "Duplicate readings of the same trace are recognised by their time and their logger identity and are carried only once.",
    "The compiling team does not correct a zone or a logger number from memory; a doubtful entry is queried with the distribution team.",
    "The original extracts are retained behind this log so that any printed figure can be traced to the extract that supplied it.",
    "Corrections received after compilation are added as a further note at the end rather than written over an earlier line.",
    "The log deliberately keeps a disagreement that has not been settled visible, because a difference that has been smoothed away cannot later be examined.",
    "Where a reading rests on a trace taken on a visit, the visit is shown in the reading table together with its method.",
]
AUDIT = [
    "The log is retained with the logger extract and the provisional summary for the zone for the standard records period.",
    "Access to the file is limited to the distribution team, the zone team, and auditors working on the zone.",
    "Queries about this log are sent to the team that compiled it, quoting the document reference in the heading.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement.",
    "The span in the summary is checked against the reading table before the log is filed.",
    "Where a figure has been worked out under a rule rather than read from the system, the appendix names the rule.",
    "Copies printed for field use are marked as copies, while the filed electronic copy remains the copy of record.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "The log covers one zone and one day; work on other zones is filed under its own reference.",
    "A reviewer may ask for the underlying extracts at any time, and they are produced from the system of record.",
]
CLOSING = [
    "Readers should quote the zone and the day from the summary when they raise a query about this log.",
    "A query about a supply complaint should refer to the reading at which the day closed rather than only to the summary figure.",
    "A customer report of pressure is kept on file separately and is not reproduced in this log.",
    "The distribution team asks that a reading that cannot be taken be reported as soon as it is missed, rather than reconstructed at the end of the day.",
    "A span that rests on a figure taken from the zone history is marked as such in the reading table.",
    "Readers should not carry a figure from one day into another; each log stands on its own day.",
    "Where a logger has been exchanged, both the closing and the opening traces are needed before the day span can be taken.",
    "The appendix that ends this log states, in the utility own procedure, how the position of the day against its target band is to be read.",
    "Questions about the instruments themselves are sent to the distribution team, not to the team that compiled this log.",
    "A supplement should state the time of the reading it adds and the logger it belongs to.",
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
    if field in ("min_pressure_bar", "max_pressure_bar"):
        return f"{value:.1f}"
    return str(value)


def _classify(bar_min: float, bar_max: float, lo: float, hi: float) -> str:
    if bar_min < lo:
        return "low"
    if bar_max > hi:
        return "high"
    return "acceptable"


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    zone = rng.choice(list(ZONE_BANDS))
    lo, hi = ZONE_BANDS[zone]
    category = rng.choices(["acceptable", "low", "high"], weights=[6, 2, 2])[0]
    psi_min = psi_max = 40
    for _ in range(500):
        if category == "acceptable":
            a = int(lo / PSI_TO_BAR)
            b = int(hi / PSI_TO_BAR)
            psi_min = rng.randint(a, b)
            psi_max = rng.randint(psi_min, b)
        elif category == "low":
            a = int(max(0.2, lo - 2.0) / PSI_TO_BAR)
            b = int((lo - 0.2) / PSI_TO_BAR)
            if b <= a:
                b = a + 1
            psi_min = rng.randint(a, b)
            psi_max = rng.randint(psi_min, int(hi / PSI_TO_BAR))
        else:
            a = int((hi + 0.2) / PSI_TO_BAR)
            b = int((hi + 2.0) / PSI_TO_BAR)
            psi_max = rng.randint(a, b)
            psi_min = rng.randint(int(lo / PSI_TO_BAR), psi_max)
        if psi_max - psi_min < 3:
            continue
        bar_min = round(psi_min * PSI_TO_BAR, 1)
        bar_max = round(psi_max * PSI_TO_BAR, 1)
        if bar_min < lo and bar_max > hi:
            continue
        if _classify(bar_min, bar_max, lo, hi) == category:
            break
    bar_min = round(psi_min * PSI_TO_BAR, 1)
    bar_max = round(psi_max * PSI_TO_BAR, 1)
    assessment = _classify(bar_min, bar_max, lo, hi)
    breaks = rng.randint(0, 6)
    breaks_alt = breaks + rng.choice([1, 2, 3, 4])
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    log_date = f"2026-{month:02d}-{day:02d}"
    shift = rng.choice([-3, -2, -1, 1, 2, 3])
    log_date_alt = (datetime(2026, month, day) + timedelta(days=shift)).strftime("%Y-%m-%d")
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
    log_ref = "PRS-2026-" + "".join(block)
    alt_block = list(block)
    alt_block[0] = "9" if block[0] != "9" else "8"
    log_ref_alt = "PRS-2026-" + "".join(alt_block)
    return {
        "zone": zone,
        "zone_lo": lo,
        "zone_hi": hi,
        "log_ref": log_ref,
        "log_ref_alt": log_ref_alt,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "log_date": log_date,
        "log_date_alt": log_date_alt,
        "psi_min": psi_min,
        "psi_max": psi_max,
        "min_pressure_bar": bar_min,
        "max_pressure_bar": bar_max,
        "breaks": breaks,
        "breaks_alt": breaks_alt,
        "assessment": assessment,
        "doc_ref": f"PRL-{rng.randint(100000, 999999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    text = " ".join(s.replace("__ZONE__", case["zone"]) for s in picked)
    return text


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this log",
        "",
        "### A.1 The recorded span and the zone band",
        "",
        "The reading table gives the pressure recorded at the zone entry over the "
        "day. Each zone has a target band, printed with its lower and upper edge in "
        "bar. A day is recorded as below the band when the least pressure recorded "
        "falls under the lower edge. A day is recorded as above the band when the "
        "greatest pressure recorded rises over the upper edge. A day whose least "
        "pressure is at or over the lower edge and whose greatest pressure is at or "
        "under the upper edge is recorded as within the band.",
        "",
        "| Position of the day against the band | Condition |",
        "| --- | --- |",
        "| below the band | least pressure falls under the lower edge |",
        "| within the band | least at or over the lower edge and greatest at or under the upper edge |",
        "| above the band | greatest pressure rises over the upper edge |",
        "",
        "### A.2 Units and pressure conversion",
        "",
        "Pressure is reported in bar in the summary. Where a trace is reported in "
        "pounds per square inch, the utility converts it at one pound per square "
        "inch equals 0.0689476 bar and rounds the result to one decimal place; no "
        "other conversion is applied to a reported pressure.",
        "",
        "### A.3 Sources and precedence",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. "
        "The reading table is the logger record for the day."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry cannot be read, the log transcribes it as unreadable "
        "rather than guessing it from the surrounding entries. An estimated entry is "
        "never written into the summary or the reading table. A reader who finds an "
        "unreadable entry should ask the compiling team for the original extract.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | The log reference is printed in the register font as a "
                "single string on the zone label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["log_ref"].split("-")[-1]
    exemplified = "-".join(block)
    pos = block.index(ch)
    ordinal = ["first", "second", "third", "fourth", "fifth", "sixth"][pos]
    line = (
        f"| Label read-back | The final block of the log reference is read back as "
        f"{exemplified}; the {ordinal} symbol of that block is the {true_kind} {ch}, "
        f"not the {alt_kind} {alt_char}. |"
    )
    return line, True


def _render(idx: int, seed: int):
    variant = VARIANTS[idx % len(VARIANTS)]
    pair_key = idx // 2
    template_idx = pair_key % 3
    template = ["pressure-form-a", "pressure-prose-b", "pressure-logger-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7, case)
    operations = _para(doc_rng, OPERATIONS, 7, case)
    integrity = _para(doc_rng, INTEGRITY, 7, case)
    audit = _para(doc_rng, AUDIT, 7, case)
    closing = _para(doc_rng, CLOSING, 5, case)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_pressure = variant == "derived"

    display_fields = ["log_ref", "zone", "log_date", "min_pressure_bar",
                      "max_pressure_bar", "breaks"]

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "log_ref":
            return case["log_ref_alt"] if conflict_target == "log_ref" else case["log_ref"]
        if field == "zone":
            return case["zone"]
        if field == "log_date":
            return case["log_date_alt"] if conflict_target == "log_date" else case["log_date"]
        if field == "min_pressure_bar":
            return f"{case['psi_min']} psi" if derived_pressure else f"{case['min_pressure_bar']:.1f}"
        if field == "max_pressure_bar":
            return f"{case['psi_max']} psi" if derived_pressure else f"{case['max_pressure_bar']:.1f}"
        if field == "breaks":
            return str(case["breaks_alt"] if conflict_target == "breaks" else case["breaks"])
        raise ValueError(field)

    def label_for(field: str) -> str:
        if field == "log_ref":
            return "Log reference"
        if field == "zone":
            return "Zone"
        if field == "log_date":
            return "Day"
        if field == "min_pressure_bar":
            return ("Least pressure (reported in pounds per square inch)" if derived_pressure
                    else "Least pressure (bar)")
        if field == "max_pressure_bar":
            return ("Greatest pressure (reported in pounds per square inch)" if derived_pressure
                    else "Greatest pressure (bar)")
        if field == "breaks":
            return "Pipe breaks"
        raise ValueError(field)

    line_by_field: dict = {}

    def record(field: str, line: str) -> None:
        if conflict_target != field and obscure != field and hide != field:
            line_by_field[field] = line

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            lines.append("| Code | Meaning | Entry |")
            lines.append("| --- | --- | --- |")
            code = {"log_ref": "LRF", "zone": "ZON", "log_date": "DAT",
                    "min_pressure_bar": "MIN", "max_pressure_bar": "MAX", "breaks": "BRK"}
            meaning = {"log_ref": "log reference", "zone": "zone", "log_date": "day",
                       "min_pressure_bar": "least pressure", "max_pressure_bar": "greatest pressure",
                       "breaks": "pipe breaks"}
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

    def targets_table() -> list:
        return [
            "| Zone | Lower edge (bar) | Upper edge (bar) |",
            "| --- | --- | --- |",
            f"| {case['zone']} | {case['zone_lo']:.1f} | {case['zone_hi']:.1f} |",
        ]

    def extract_table() -> list:
        rows = [
            ("log_ref", "| Log reference | " + case["log_ref"] + " |"),
            ("zone", "| Zone | " + case["zone"] + " |"),
            ("log_date", "| Day | " + case["log_date"] + " |"),
            ("min_pressure_bar", f"| Least pressure (bar) | {case['min_pressure_bar']:.1f} |"),
            ("max_pressure_bar", f"| Greatest pressure (bar) | {case['max_pressure_bar']:.1f} |"),
            ("breaks", f"| Pipe breaks | {case['breaks']} |"),
        ]
        lines = ["| Logger system field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__extract"] = line
        return lines

    def reading_table() -> list:
        note_a = doc_rng.choice(READ_NOTES)
        note_b = doc_rng.choice(READ_NOTES)
        return [
            "| Reading | Value (bar) | Method |",
            "| --- | --- | --- |",
            f"| Least recorded | {case['min_pressure_bar']:.1f} | {note_a} |",
            f"| Greatest recorded | {case['max_pressure_bar']:.1f} | {note_b} |",
        ]

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Zone | {case['zone']} |",
            f"| Compiled by | {compiler}, distribution team |",
            "| Pages | 4 including the appendix |",
            "| Sources filed behind this log | logger system extract, provisional zone summary |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Logger system extract", "",
                 "The logger system transmitted the following entries for the same zone; "
                 "they are reproduced here exactly as received.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Zone label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Water pressure log — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Provisional zone summary" if conflict_target else "Zone summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Zone targets", ""] + targets_table() + [""]
        lines += ["## Reading record", ""] + reading_table() + [""]
        lines += [operations, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Pressure memorandum — zone span and position", "",
            f"To: distribution team file ({case['doc_ref']})", "",
            f"From: {compiler}, distribution team", "",
            "Subject: pressure record for the zone described below", "",
            intro, "", operations, "",
        ]
        title = "Provisional zone summary" if conflict_target else "Zone facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Zone targets", ""] + targets_table() + [""]
        lines += ["## Reading record", ""] + reading_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Logger system extract — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Provisional zone summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded logger record", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Zone targets", ""] + targets_table() + [""]
        lines += ["## Reading record (decoded)", ""] + reading_table() + [""]
        lines += [operations, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__extract"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "log_ref":
        alt_fmt = case["log_ref_alt"]
    elif conflict_target == "breaks":
        alt_fmt = str(case["breaks_alt"])
    elif conflict_target == "log_date":
        alt_fmt = case["log_date_alt"]

    target_fmt = None
    if hide in ("log_ref", "breaks", "log_date"):
        target_fmt = case[hide] if hide != "breaks" else str(case["breaks"])
    elif obscure in ("log_ref", "breaks", "log_date"):
        target_fmt = case[obscure] if obscure != "breaks" else str(case["breaks"])

    label_word = {"log_ref": "log reference", "zone": "zone", "log_date": "day",
                  "min_pressure_bar": "least pressure", "max_pressure_bar": "greatest pressure",
                  "breaks": "pipe-break count"}

    for field in ("log_ref", "zone", "log_date", "min_pressure_bar", "max_pressure_bar", "breaks"):
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word[field]} is printed anywhere in this log; the "
                               f"summary, the reading table, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word[field]} entry is obscured in the scanned "
                               f"log and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this log print different values for the "
                               f"{label_word[field]} and the log states no precedence between them, "
                               f"so neither governs.")
        elif field in ("min_pressure_bar", "max_pressure_bar") and derived_pressure:
            gold[field] = cell(case[field], "derived:psi_to_bar", line_by_field[field])
        elif field == "log_ref" and variant == "disambiguated":
            gold[field] = cell(case["log_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(case[field], "verbatim", governing_line(field))

    gold["assessment"] = cell(case["assessment"], "derived:assessment_from_band",
                              line_by_field["min_pressure_bar"])
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this water pressure log, give the log reference, the zone and the day; the least and greatest recorded pressure in bar; the number of pipe breaks; and state how the day sits against the zone target band.",
        "From the pressure log, report the log reference, the zone and the day, the span of recorded pressure in bar, the pipe-break count, and say whether the day is below, within, or above the zone band.",
        "Read the water pressure log and state the log reference, the zone, the day, the least and greatest recorded pressure in bar, the number of pipe breaks, and the position of the day against the zone target band.",
    ]
    row = {
        "id": f"pressure-{idx:06d}",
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
        "psi_min": case["psi_min"],
        "psi_max": case["psi_max"],
        "min_pressure_bar": case["min_pressure_bar"],
        "max_pressure_bar": case["max_pressure_bar"],
        "derived_pressure": derived_pressure,
        "pressure_line": line_by_field.get("min_pressure_bar"),
        "label_line": label_line,
        "case_ref": case["log_ref"],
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
    if "assessment" in low:
        raise ValueError(f"{rid}: derived field name 'assessment' printed in document")
    for token in ("acceptable", "low", "high", "unknown"):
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
            pass  # computed; the source line carries the extremes
        elif field in ("min_pressure_bar", "max_pressure_bar") and meta["derived_pressure"]:
            psi = meta["psi_min"] if field == "min_pressure_bar" else meta["psi_max"]
            if f"{psi} psi" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived pressure source lacks the psi figure")
            if c["value"] != round(psi * PSI_TO_BAR, 1):
                raise ValueError(f"{rid}.{field}: derived pressure does not recompute")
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
        if row["gold"]["min_pressure_bar"]["provenance"] != "derived:psi_to_bar":
            raise ValueError(f"{rid}: derived variant lacks the psi conversion")
        if "psi" not in (meta["pressure_line"] or ""):
            raise ValueError(f"{rid}: derived variant pressure is not shown in psi")
        if f"{meta['min_pressure_bar']:.1f}" in (meta["pressure_line"] or ""):
            raise ValueError(f"{rid}: derived variant prints a bar pressure")
    if variant == "disambiguated":
        c = row["gold"]["log_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated log reference provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["min_pressure_bar"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: pressure must be verbatim in {variant}")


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
        description="Build water pressure log training rows.")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/pressure.jsonl")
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
