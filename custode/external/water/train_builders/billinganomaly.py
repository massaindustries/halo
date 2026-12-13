#!/usr/bin/env python3
"""Training-row builder: water billing anomaly report, queue ``billinganomaly``.

Rows follow the shared training contract::

    {"id", "queue": "billinganomaly", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``account`` (id), ``meter_id`` (id), ``period`` (text), ``consumption_m3``
(number, reported in cubic feet in the derived variant), ``expected_m3`` (number),
``variance_pct`` (derived), ``flag`` (derived enum: normal / high / low / unknown),
``action`` (derived enum: bill / estimate / investigate / unknown).  The variance,
the band position and the follow-up are computed from the readings plus the appendix
rule and are never printed as a labelled answer.  Variants cycle clean, derived,
conflict_resolved, conflict_unresolved, disambiguated, legible_control, absent,
illegible; the pair key is ``idx // 2`` (adjacent rows share one generated case and
one template).  Provenance maps to confidence exactly as in the other builders:
verbatim 0.97, derived:* 0.85, disambiguated:* 0.75, absent / conflict_unresolved /
illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* IWA water-loss and performance-indicator guidance --
  https://www.iwa-network.org/
  Borrowed: the split between the metered volume and a modelled expected volume,
  and the habit of reporting the gap between the two as a band.
* ISO 4064-1, water meters for cold potable water --
  https://www.iso.org/standard/67251.html
  Borrowed: a meter carries a permanent identity, a register reading is the basis
  of the charge, and readings are kept with the method by which they were obtained.
* EU Drinking Water Directive 2020/2184 --
  https://eur-lex.europa.eu/eli/dir/2020/2184/oj
  Borrowed: supply is organised by district and account, and the utility keeps the
  metering record as the system of record for the charge.

CLI: ``python train_builders/billinganomaly.py --n 250 --out train/billinganomaly.jsonl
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

QUEUE = "billinganomaly"
FIELDS = [
    "account",
    "meter_id",
    "period",
    "consumption_m3",
    "expected_m3",
    "variance_pct",
    "flag",
    "action",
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
ENUM_FIELDS = {"flag", "action"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
FT3_TO_M3 = 0.0283168
BAND_PCT = 10.0

PRECEDENCE_SENTENCE = (
    "Where the provisional account summary and the metering system extract disagree "
    "on the account reference, the meter number, or the billing period, the metering "
    "system extract governs and the provisional figure is retained only as a "
    "superseded entry."
)

DISTRICTS = [
    "Northfield", "Eastmoor", "Lowbridge", "Highgate", "Ashford Vale",
    "Brackenwold", "Cinderfield", "Dunmere", "Elmsworth", "Fenwick Green",
    "Garrowby", "Harrowden", "Inglemere", "Jarrowfield", "Kelbrook",
    "Larkmoor", "Middlestow", "Netherton", "Oakhurst", "Pendlemere",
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
    "closing read for the period, taken at the meter face",
    "opening read carried forward from the previous period",
    "read taken on a visit after the routine call was missed",
    "read confirmed against the figure held in the metering system",
    "read taken by the walk-by device on the routine round",
]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("letter", "numeral", "2"),
}
ABSENT_TARGETS = ["account", "meter_id", "period"]
ILLEGIBLE_TARGETS = ["account", "meter_id", "period"]
CONFLICT_TARGETS = ["account", "meter_id", "period"]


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
    if field in ("consumption_m3", "expected_m3"):
        return f"{value:.1f}"
    if field == "variance_pct":
        return f"{value:.1f}%"
    return str(value)


# Generic desk prose.  Deliberately free of every gold value, of the words "flag"
# and "action", and of the derived-enum tokens (as whole words).
INTRO = [
    "This report brings together the metering record and the provisional summary for one supply account so that a reviewer can see how the two stand against each other.",
    "It is compiled by the revenue protection team whenever a period charge is queried by the customer or taken up by the routine check that runs after the meter read.",
    "The account described here is one of many served from the same district, and records for neighbouring accounts are filed in their own reports.",
    "The figures printed in the summary are taken from the metering system of record and are not re-keyed by the compiling team.",
    "A register may be read by a walk-by device, by a fixed network logger, or, when the meter cannot be reached, by a reading taken on a later visit.",
    "Where a period has no actual read, the summary carries a figure taken from the customer's own history, and that method is noted against the reading in the register table.",
    "The report is compiled after the period closes, so that the charge for the period and the meter register can be compared once both are final.",
    "Nothing here is taken from the customer's own statement of use; every figure comes from the utility's own records.",
    "The volume for the period is the difference between the register at the start of the period and the register at its end, with no adjustment applied by hand.",
    "Readers who want to follow the arithmetic should work from the register table that follows, because the compiling team preserves the readings rather than only their difference.",
]
METERING = [
    "A register reading is accepted only when the meter number on the reading matches the meter number held against the account.",
    "Readings taken at the boundary of a period are kept with the period they close, so that a single day is not counted in two charges.",
    "Where a meter has been exchanged during the period, the closing reading of the old meter and the opening reading of the new one are both carried in the register table.",
    "An exchange is not treated as consumption, and the reading series is joined across the exchange when the period volume is worked out.",
    "The metering system of record keeps each reading with the method by which it was obtained, and that method is shown against the reading in the register table.",
    "A reading that the system cannot accept is held aside and queried with the field team rather than written into the register.",
    "Register figures are held in whole cubic feet, and the chargeable volume for a period is the difference between the two boundary readings.",
    "Where a register has rolled past its highest figure, the roll is accounted for before the period difference is taken.",
    "The expected volume for a period is built from the account's own history at the same time of year, with the weather terms applied as the appendix sets out.",
    "No figure in the register table is overwritten; a correction is added as a further reading together with the reason for the correction.",
]
INTEGRITY = [
    "The metering extract and the provisional summary are produced from the same system of record but at different stages, so a figure may be refreshed between the two.",
    "Where the two extracts disagree, the report prints both and the appendix states which one is to be relied upon.",
    "Each figure in the summary is carried with the name of the extract it was taken from, so that a reviewer can trace it back.",
    "The register table is the metering record for the period and is reproduced here as it stands in the system.",
    "Duplicate readings of the same register are recognised by their date and their meter number and are carried only once.",
    "The compiling team does not correct a district or a meter number from memory; a doubtful entry is queried with the metering team.",
    "The original extracts are retained behind this report so that any printed figure can be traced to the extract that supplied it.",
    "Corrections received after compilation are added as a further note at the end rather than written over an earlier line.",
    "The report deliberately keeps a disagreement that has not been settled visible, because a difference that has been smoothed away cannot later be examined.",
    "Where a period charge rests on a reading taken on a visit, the visit is shown in the register table together with its date.",
]
AUDIT = [
    "The report is retained with the metering extract and the provisional summary for the account for the standard records period.",
    "Access to the file is limited to the revenue protection team, the metering team, and auditors working on the account.",
    "Queries about this report are sent to the team that compiled it, quoting the document reference in the heading.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement.",
    "The arithmetic in the summary is checked against the register table before the report is filed.",
    "Where a figure has been worked out under a rule rather than read from the system, the appendix names the rule.",
    "Copies printed for field use are marked as copies, while the filed electronic copy remains the copy of record.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "The report covers one account and one period; work on other accounts is filed under its own reference.",
    "A reviewer may ask for the underlying extracts at any time, and they are produced from the system of record.",
]
CLOSING = [
    "Readers should quote the account reference and the period from the summary when they raise a query about this report.",
    "A query about a charge should refer to the register reading at which the period closed rather than only to the summary figure.",
    "The customer's own reading is kept on file separately and is not reproduced in this report.",
    "The metering team asks that a reading that cannot be taken be reported as soon as it is missed, rather than reconstructed at the end of the period.",
    "A charge that rests on a figure taken from the customer's history is marked as such in the register table.",
    "Readers should not carry a figure from one period into another; each report stands on its own period.",
    "Where a meter has been exchanged, both the closing and the opening readings are needed before the period difference can be taken.",
    "The appendix that ends this report states, in the utility's own procedure, how the expected volume is built and how the period difference is treated.",
    "Questions about the metering system itself are sent to the metering team, not to the team that compiled this report.",
    "A supplement should state the date of the reading it adds and the meter number it belongs to.",
]


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    district = rng.choice(DISTRICTS)
    acct_num = rng.randint(100000, 999999)
    account = f"WBA-{acct_num}"
    alt_acct = acct_num + rng.choice([-111, 222, -333, 444, -555])
    if alt_acct < 100000:
        alt_acct += 400000
    if alt_acct > 999999 or alt_acct == acct_num:
        alt_acct = acct_num + 7
    account_alt = f"WBA-{alt_acct}"
    month = rng.randint(1, 12)
    period = f"2026-{month:02d}"
    period_alt = f"2026-{month % 12 + 1:02d}"
    ambig_char = rng.choice(list(AMBIG_KIND))
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"

    def pick(pool: str, exclude: str) -> str:
        while True:
            c = rng.choice(pool)
            if c != exclude:
                return c

    block = [pick("0123456789", ambig_char), pick("0123456789", ambig_char),
             ambig_char, pick(letters, ambig_char), pick("0123456789", ambig_char),
             pick(letters, ambig_char)]
    meter_id = "MTR-" + "".join(block)
    alt_block = list(block)
    alt_block[3] = "X" if block[3] != "X" else "Y"
    meter_alt = "MTR-" + "".join(alt_block)
    cat = rng.choices(["at", "above", "below"], weights=[5, 3, 2])[0]
    if cat == "at":
        frac = rng.choice([-0.08, -0.05, 0.03, 0.06, 0.09])
    elif cat == "above":
        frac = rng.uniform(0.11, 0.45)
    else:
        frac = rng.uniform(-0.45, -0.11)
    ft3 = rng.randint(500, 140000)
    consumption_m3 = round(ft3 * FT3_TO_M3, 1)
    expected_m3 = round(consumption_m3 / (1.0 + frac), 1)
    if expected_m3 <= 0:
        expected_m3 = 1.0
    variance_pct = round((consumption_m3 - expected_m3) / expected_m3 * 100.0, 1)
    if variance_pct > BAND_PCT:
        flag = "high"
    elif variance_pct < -BAND_PCT:
        flag = "low"
    else:
        flag = "normal"
    action = {"normal": "bill", "high": "investigate", "low": "estimate"}[flag]
    opening_ft3 = rng.randint(100000, 900000)
    closing_ft3 = opening_ft3 + ft3
    return {
        "district": district,
        "account": account,
        "account_alt": account_alt,
        "meter_id": meter_id,
        "meter_alt": meter_alt,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "period": period,
        "period_alt": period_alt,
        "ft3": ft3,
        "consumption_m3": consumption_m3,
        "expected_m3": expected_m3,
        "variance_pct": variance_pct,
        "flag": flag,
        "action": action,
        "opening_ft3": opening_ft3,
        "closing_ft3": closing_ft3,
        "doc_ref": f"WBR-{rng.randint(100000, 999999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    text = " ".join(s.replace("__DISTRICT__", case["district"]) for s in picked)
    return text


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this report",
        "",
        "### A.1 The register and the period volume",
        "",
        "The register at the boundary of a period is read in whole cubic feet and kept "
        "in the metering system of record. The volume for the period is the closing "
        "register reading minus the opening register reading; no adjustment is applied "
        "by hand. Where a figure is wanted in cubic metres, the utility converts it at "
        "one cubic foot equals 0.0283168 cubic metres and rounds the result to one "
        "decimal place. No other conversion is applied to a register reading.",
        "",
        "| Register fact | Basis |",
        "| --- | --- |",
        "| volume for the period | closing reading minus opening reading |",
        "| unit of the register | cubic feet |",
        "| unit of the charge | cubic metres |",
        "| conversion | one cubic foot equals 0.0283168 cubic metres |",
        "",
        "### A.2 The expected volume and the band",
        "",
        "The expected volume for a period is built from the account's own history at "
        "the same season, and the gap between the metered volume and the expected "
        "volume is recorded as a percentage of the expected volume: the metered volume "
        "minus the expected volume, divided by the expected volume, times one hundred, "
        "rounded to one decimal place. The utility treats a gap within plus or minus "
        "10.0 per cent of the expected volume as the ordinary position for the period. "
        "A gap larger than plus 10.0 per cent puts the period above the expected band, "
        "and a gap smaller than minus 10.0 per cent puts it below the expected band.",
        "",
        "| Size of the gap from the expected volume | Position recorded |",
        "| --- | --- |",
        "| greater than plus 10.0 per cent | above the expected band |",
        "| within plus or minus 10.0 per cent | at the expected band |",
        "| smaller than minus 10.0 per cent | below the expected band |",
        "",
        "The follow-up recorded against the period depends on the position, as the "
        "table below sets out. The account reference, the meter number, and the period "
        "are read from the source named beside them; the volume and the position are "
        "concluded from the readings and the rule above.",
        "",
        "| Position recorded | Follow-up recorded |",
        "| --- | --- |",
        "| at the expected band | the period charge is issued as read |",
        "| above the expected band | the account is examined before the charge is issued |",
        "| below the expected band | the charge is issued on a figure from the account's own history |",
        "",
        "### A.3 Sources and precedence",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. The "
        "register table is the metering record for the period."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry cannot be read, the report transcribes it as unreadable "
        "rather than guessing it from the surrounding entries. An estimated entry is "
        "never written into the summary or the register table. A reader who finds an "
        "unreadable entry should ask the compiling team for the original extract.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | The meter number is printed in the register font as a "
                "single reference string on the account label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["meter_id"].split("-")[-1]
    exemplified = "-".join(block)
    pos = block.index(ch)
    ordinal = ["first", "second", "third", "fourth", "fifth", "sixth"][pos]
    line = (
        f"| Label read-back | The final block of the meter number is read back as "
        f"{exemplified}; the {ordinal} symbol of that block is the {true_kind} {ch}, "
        f"not the {alt_kind} {alt_char}. |"
    )
    return line, True

def _render(idx: int, seed: int):
    variant = VARIANTS[idx % len(VARIANTS)]
    pair_key = idx // 2
    template_idx = pair_key % 3
    template = ["billinganomaly-form-a", "billinganomaly-prose-b",
                "billinganomaly-extract-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7, case)
    metering = _para(doc_rng, METERING, 7, case)
    integrity = _para(doc_rng, INTEGRITY, 7, case)
    audit = _para(doc_rng, AUDIT, 7, case)
    closing = _para(doc_rng, CLOSING, 5, case)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_volume = variant == "derived"

    display_fields = ["account", "meter_id", "period", "consumption_m3",
                      "expected_m3", "variance_pct"]

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "account":
            return case["account_alt"] if conflict_target == "account" else case["account"]
        if field == "meter_id":
            return case["meter_alt"] if conflict_target == "meter_id" else case["meter_id"]
        if field == "period":
            return case["period_alt"] if conflict_target == "period" else case["period"]
        if field == "consumption_m3":
            if derived_volume:
                return f"{case['ft3']} ft³"
            return f"{case['consumption_m3']:.1f}"
        if field == "expected_m3":
            return f"{case['expected_m3']:.1f}"
        if field == "variance_pct":
            if derived_volume:
                return None
            return f"{case['variance_pct']:.1f}%"
        raise ValueError(field)

    def label_for(field: str) -> str:
        return {
            "account": "Account",
            "meter_id": "Meter number",
            "period": "Billing period",
            "consumption_m3": ("Consumption (reported in cubic feet)" if derived_volume
                               else "Consumption (cubic metres)"),
            "expected_m3": "Expected consumption (cubic metres)",
            "variance_pct": "Variance from expected",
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
            code = {"account": "ACC", "meter_id": "MTR", "period": "PRD",
                    "consumption_m3": "VOL", "expected_m3": "EXP", "variance_pct": "VAR"}
            meaning = {"account": "account reference", "meter_id": "meter number",
                       "period": "billing period", "consumption_m3": "consumption",
                       "expected_m3": "expected consumption",
                       "variance_pct": "variance from expected"}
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
            ("account", "| Account | " + case["account"] + " |"),
            ("meter_id", "| Meter number | " + case["meter_id"] + " |"),
            ("period", "| Billing period | " + case["period"] + " |"),
            ("consumption_m3", f"| Consumption (cubic metres) | {case['consumption_m3']:.1f} |"),
            ("expected_m3", f"| Expected consumption (cubic metres) | {case['expected_m3']:.1f} |"),
        ]
        lines = ["| Metering system field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__extract"] = line
        return lines

    def register_table() -> list:
        open_note = doc_rng.choice(READ_NOTES)
        close_note = doc_rng.choice(READ_NOTES)
        return [
            "| Register | Reading (cubic feet) | Method |",
            "| --- | --- | --- |",
            f"| Opening | {case['opening_ft3']} | {open_note} |",
            f"| Closing | {case['closing_ft3']} | {close_note} |",
        ]

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| District | {case['district']} |",
            f"| Compiled by | {compiler}, water revenue desk |",
            "| Pages | 4 including the appendix |",
            "| Sources filed behind this report | metering system extract, provisional account summary |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Metering system extract", "",
                 "The metering system transmitted the following entries for the same "
                 "account; they are reproduced here exactly as received.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Account label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Water billing anomaly report — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Provisional account summary" if conflict_target else "Billing summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Meter register", ""] + register_table() + [""]
        lines += [metering, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Billing memorandum — metered volume and follow-up", "",
            f"To: water revenue desk file ({case['doc_ref']})", "",
            f"From: {compiler}, water revenue desk", "",
            "Subject: metering record for the account described below", "",
            intro, "", metering, "",
        ]
        title = "Provisional account summary" if conflict_target else "Account facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Meter register", ""] + register_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Metering system extract — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Provisional account summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded metering record", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Meter register (decoded)", ""] + register_table() + [""]
        lines += [metering, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__extract"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "account":
        alt_fmt = case["account_alt"]
    elif conflict_target == "meter_id":
        alt_fmt = case["meter_alt"]
    elif conflict_target == "period":
        alt_fmt = case["period_alt"]

    target_fmt = None
    if hide in ("account", "meter_id", "period"):
        target_fmt = case[hide]
    elif obscure in ("account", "meter_id", "period"):
        target_fmt = case[obscure]

    label_word = {"account": "account reference", "meter_id": "meter number",
                  "period": "billing period", "consumption_m3": "period consumption",
                  "expected_m3": "expected consumption"}

    for field in ("account", "meter_id", "period", "consumption_m3", "expected_m3"):
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word[field]} is printed anywhere in this report; "
                               f"the summary, the register table, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word[field]} entry is obscured in the scanned "
                               f"report and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this report print different values for the "
                               f"{label_word[field]} and the report states no precedence between them, "
                               f"so neither governs.")
        elif field == "consumption_m3" and derived_volume:
            gold[field] = cell(case["consumption_m3"], "derived:ft3_to_m3", line_by_field[field])
        elif field == "meter_id" and variant == "disambiguated":
            gold[field] = cell(case["meter_id"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(case[field], "verbatim", governing_line(field))

    band_line = line_by_field.get("variance_pct") or line_by_field["consumption_m3"]
    if derived_volume:
        gold["variance_pct"] = cell(case["variance_pct"], "derived:variance_from_readings",
                                    line_by_field["consumption_m3"])
    else:
        gold["variance_pct"] = cell(case["variance_pct"], "verbatim", line_by_field["variance_pct"])
    gold["flag"] = cell(case["flag"], "derived:flag_from_variance", band_line)
    gold["action"] = cell(case["action"], "derived:action_from_variance", band_line)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this water billing report, give the account reference, the meter number and the billing period; the consumption in cubic metres and the expected consumption; the variance from expected; and state how the period sits against the expected band together with the follow-up the utility records for it.",
        "From the billing anomaly report, report the account and meter identifiers and the period, the metered and expected volumes in cubic metres, the variance from the expected volume, and say whether the period is at, above, or below the expected band and what follow-up is recorded.",
        "Read the water billing report and state the account reference, meter number, billing period, the consumption and the expected consumption in cubic metres, the variance from expected, the position of the period against the expected band, and the follow-up recorded against the period.",
    ]
    row = {
        "id": f"billinganomaly-{idx:06d}",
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
        "ft3": case["ft3"],
        "consumption_m3": case["consumption_m3"],
        "expected_m3": case["expected_m3"],
        "variance_pct": case["variance_pct"],
        "derived_volume": derived_volume,
        "consumption_line": line_by_field.get("consumption_m3"),
        "label_line": label_line,
        "case_ref": case["account"],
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
    for name in ("flag", "action"):
        if name in low:
            raise ValueError(f"{rid}: derived field name {name!r} printed in document")
    for token in ("normal", "high", "low", "bill", "estimate", "investigate", "unknown"):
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
            pass  # computed; the source line carries the variance, checked above
        elif field == "consumption_m3" and meta["derived_volume"]:
            if f"{meta['ft3']} ft³" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived consumption source lacks the cubic-feet figure")
            if c["value"] != round(meta["ft3"] * FT3_TO_M3, 1):
                raise ValueError(f"{rid}.{field}: derived consumption does not recompute")
        elif field == "variance_pct" and meta["derived_volume"]:
            if c["value"] != meta["variance_pct"]:
                raise ValueError(f"{rid}.{field}: derived variance does not match the case")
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
        if row["gold"]["consumption_m3"]["provenance"] != "derived:ft3_to_m3":
            raise ValueError(f"{rid}: derived variant lacks the cubic-feet conversion")
        if row["gold"]["variance_pct"]["provenance"] != "derived:variance_from_readings":
            raise ValueError(f"{rid}: derived variant lacks the computed variance")
        if "ft³" not in (meta["consumption_line"] or ""):
            raise ValueError(f"{rid}: derived variant consumption is not shown in cubic feet")
        if f"{meta['consumption_m3']:.1f}" in (meta["consumption_line"] or ""):
            raise ValueError(f"{rid}: derived variant prints a cubic-metre consumption")
    if variant == "disambiguated":
        c = row["gold"]["meter_id"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated meter provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["variance_pct"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: variance must be verbatim in {variant}")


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
        description="Build water billing anomaly training rows.")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/billinganomaly.jsonl")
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


