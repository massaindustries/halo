#!/usr/bin/env python3
"""Training-row builder: new-connection application, queue ``connection``.

Rows follow the shared training contract::

    {"id", "queue": "connection", "variant", "template", "document",
     "query", "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``application_ref`` (id), ``applicant`` (text), ``site`` (text),
``capacity_kw`` (number), ``voltage`` (number), ``connection_type`` (derived
enum: single_phase / three_phase / lv / hv / unknown), ``offer_date`` (date),
``status`` (derived enum: offered / accepted / declined / pending / unknown).
The class of the supply is concluded from the number of live conductors and the
nominal voltage, and the position of the application from the applicant's
recorded reply; neither is ever printed as a labelled answer.  Variants cycle
clean, derived, conflict_resolved, conflict_unresolved, disambiguated,
legible_control, absent, illegible; the pair key is ``idx // 2`` (adjacent rows
share one generated case and one template).  Provenance maps to confidence
exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* IEC 60364-1:2025, Low-voltage electrical installations --
  https://webstore.iec.ch/en/publication/63699
  Borrowed: an installation is described by the number of live conductors and
  the nominal voltage of the supply, which is why this report keeps the phase
  arrangement and the voltage beside the point of connection rather than beside
  the applicant's own equipment.
* IEC 60038:2009, IEC standard voltages --
  https://webstore.iec.ch/en/publication/153
  Borrowed: a supply system has a low-voltage limit above which a supply is a
  high-voltage supply, which is why the voltage here is kept as a figure to be
  compared with a stated limit.
* Commission Regulation (EU) 2016/631, network code on grid connection --
  https://eur-lex.europa.eu/eli/reg/2016/631/oj
  Borrowed: a connection request is answered with a dated offer and a recorded
  reply, which is why the offer date is kept beside the applicant's reply
  rather than folded into a single narrative.

CLI: ``python train_builders/connection.py --n 250 --out train/connection.jsonl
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

QUEUE = "connection"
FIELDS = [
    "application_ref",
    "applicant",
    "site",
    "capacity_kw",
    "voltage",
    "connection_type",
    "offer_date",
    "status",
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
ENUM_FIELDS = {"connection_type", "status"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
POWER_FACTOR = 0.90
LV_LIMIT_V = 1000

PRECEDENCE_SENTENCE = (
    "Where the new-connection application and the operator's connection register "
    "disagree on the applicant, the site, or the offer date, the connection "
    "register governs and the application figure is retained only as a "
    "superseded application entry."
)

APPLICANTS = [
    "Ashcroft Organics Ltd", "Brambleford Textiles plc", "Cawdor Cold Storage",
    "Denby Toolworks", "Elmsworth Dairies", "Fenwick Fabrication",
    "Garrick Metalworks", "Harleston Packaging", "Ingleby Foods",
    "Kestrelmoor Bakery", "Larkfield Joinery", "Mardenhall Chemicals",
    "Netherby Laundry", "Osterley Printworks", "Pennyfield Motors",
    "Quarrymoor Aggregates", "Rothbury Brewery", "Selbyford Plastics",
    "Thornton Glassworks", "Uldale Timber", "Verwood Motors", "Wansbeck Bakery",
    "Yarnfield Nurseries", "Zetland Finishers",
]
SITES = [
    "Ashfield Works", "Brambleford Depot", "Campden Mill", "Denby Foundry",
    "Elmsworth Plant", "Fenwick Yard", "Garrowby Store", "Harleston Works",
    "Ingleby Depot", "Kestrelmoor Mill", "Larkfield Foundry", "Mardenhall Plant",
    "Netherby Yard", "Osterley Store", "Pennyfield Works", "Quarrymoor Depot",
    "Rothbury Mill", "Selbyford Foundry", "Thornton Plant", "Uldale Yard",
    "Verwood Store", "Wansbeck Works", "Yarnfield Depot", "Zetland Mill",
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
VOLTAGES = [230, 400, 415, 690, 11000, 20000, 33000]
KVA_RATINGS = [63.0, 100.0, 125.0, 160.0, 200.0, 250.0, 315.0, 400.0, 500.0, 630.0, 800.0, 1000.0]
PHASES_TEXT = {1: "one live conductor", 3: "three live conductors", None: "not stated"}
HISTORY_NOTES = [
    "peak read from the existing maximum-demand indicator at the site",
    "peak taken from the operator's half-hourly record for the site",
    "peak returned after a brief metering retry",
    "peak read during a test of the existing metering",
    "peak checked against the site's own sub-meter",
]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("numeral", "letter", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
ABSENT_TARGETS = ["application_ref", "capacity_kw", "applicant"]
ILLEGIBLE_TARGETS = ["application_ref", "capacity_kw", "applicant", "site"]
CONFLICT_TARGETS = ["applicant", "site", "offer_date"]

# Generic desk prose.  Deliberately free of every gold value, of the derived
# field names, and of the class and position words.
INTRO = [
    "This report brings together one new-connection application with the operator's own record of the point of connection, and it is filed with the applicant's correspondence for that request.",
    "The site named in the summary is seeking a new supply from the distribution network operator, and the request was lodged under the reference shown above.",
    "The report is compiled by the connections desk from the application form, the point-of-connection record, and the correspondence exchanged while the request is handled.",
    "Each entry kept in the report preserves the wording of the record that produced it, together with the item it belongs to.",
    "Nothing in the report is projected from an earlier application or from a design study; every entry describes the request printed beside it.",
    "The application form and the operator's record are placed one above the other so that a reviewer can compare what was asked for with what the operator entered.",
    "A reader following the request should read the applicant's particulars first and then the details of the point of connection, because the desk compares the two in that order.",
    "The report covers one applicant at one site; requests from other applicants or other sites are filed under their own reports.",
    "The compiled copy is filed with the application form, the point-of-connection record, and the correspondence for the request.",
    "Where a record states a capacity in a unit other than the unit of the summary, the desk applies the rule written in the appendix rather than rewriting the record.",
]
APPLICATION = [
    "The application states the capacity the applicant wants to draw at the site, and the form is reproduced with the capacity it stated.",
    "The point of connection is described by the operator by the number of live conductors and the nominal voltage at which the supply would be delivered.",
    "A supply at or below the low-voltage limit is a low-voltage supply; above that limit it is a high-voltage supply, and the operator records which applies at the site.",
    "The offer made to the applicant is dated, and the date is carried with the offer it belongs to.",
    "The applicant's reply to the offer is recorded in the correspondence and is kept apart from the operator's own entries.",
    "The desk does not round a capacity or a voltage to a convenient figure; each entry is transcribed as the record reports it.",
    "Where an entry is missing, the gap is left visible and is not filled from a neighbouring line.",
    "The capacity is taken from the application form and the point of connection from the operator's record, without mixing the two sources.",
    "The desk does not adjust a stated capacity to match what the site is expected to draw; the request is written as it stands.",
    "A site whose existing load is recorded has that history carried beside the request, so the reviewer can see the load the new supply would join.",
]
INTEGRITY = [
    "Entries arrive from the applicant's form and from the operator's point-of-connection record, and the desk matches each to the item it belongs to before it is added to the report.",
    "An entry that cannot be matched with confidence is held aside and is not written into the report until the matching question is settled.",
    "Where two records describe the same item, the desk keeps the wording of the record that the appendix names as governing.",
    "Dates are written in the order year, month and day, so an offer made across a calendar boundary is read with its parts rather than in a local habit.",
    "The desk does not correct a doubtful entry from memory; the entry is queried and the answer is filed with the report.",
    "The original records are retained behind the compiled report so that any entry can be traced back to the record that supplied it.",
    "Corrections received after compilation are added as a further entry rather than written over an earlier line.",
    "The report deliberately keeps an unsettled item visible, because a gap that has been smoothed away afterwards cannot be explained.",
    "The capacity applied for and the details of the point of connection are kept as two separate records and are not blended into one figure.",
    "A revised offer received after the first is filed as a supplement and does not overwrite the terms of the first.",
]
AUDIT = [
    "The compiled report is retained with the application form, the point-of-connection record, and the correspondence for the request.",
    "A reviewer can trace each entry in the summary back to the record named beside it in the tables that follow.",
    "Retention follows the desk's normal period for connection records, after which the file passes to the archive store.",
    "Access to the file is limited to the connections desk, the operator's network planning team, and auditors working on this request.",
    "Questions about this report are sent to the desk that compiled it, quoting the document reference in the heading rather than an item.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact at the desk.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end.",
    "The arithmetic and the dates in the summary are checked against the records before the report is filed with the request.",
    "Where a reported unit differs from the unit of the summary, the appendix records the rule the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the applicant and the site from the summary when they question how a new-connection request was handled.",
    "A question about a request should refer to the item at which an entry was recorded, rather than only to the summary line.",
    "Contacts for the operator's connections team are held in the desk directory and are not reproduced in this report.",
    "The desk asks the applicant to report a missing entry as soon as the gap is noticed, rather than reconstructing it later.",
    "An entry that has been superseded by a corrected entry is marked as superseded rather than deleted from the copy of record.",
    "Design studies and forecasts are not used to fill a missing entry anywhere in this report.",
    "Anyone filing a supplement should state the record and the item at which the supplemented entry was produced.",
    "The appendix that ends this report states, in the desk's own procedure, how the class of the supply and the position of the application are settled and how a capacity in another unit is converted.",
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
    if field == "capacity_kw":
        return f"{value:.1f}"
    return str(value)


def _connection_type(voltage_v, phases) -> str:
    if voltage_v is None:
        return "unknown"
    if voltage_v > LV_LIMIT_V:
        return "hv"
    if phases == 1:
        return "single_phase"
    if phases == 3:
        return "three_phase"
    return "lv"


def _status(reply) -> str:
    if reply == "accepted":
        return "accepted"
    if reply == "declined":
        return "declined"
    if reply is None:
        return "offered"
    return "unknown"


def _reply_text(reply, reply_date: str | None) -> str:
    if reply == "accepted":
        return f"the applicant signed an acceptance, dated {reply_date}"
    if reply == "declined":
        return f"the applicant sent a written withdrawal, dated {reply_date}"
    return "no reply had been received when this report was compiled"


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    applicant = rng.choice(APPLICANTS)
    applicant_alt = rng.choice([a for a in APPLICANTS if a != applicant])
    site = rng.choice(SITES)
    site_alt = rng.choice([s for s in SITES if s != site])
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    application_ref = "NC-2026-" + "".join(block)
    kva = rng.choice(KVA_RATINGS)
    capacity_kw = round(kva * POWER_FACTOR, 1)
    voltage = rng.choice(VOLTAGES)
    phases = rng.choice([1, 3, None])
    month = rng.randint(1, 12)
    day = rng.randint(1, 24)
    offer = datetime(2026, month, day)
    offer_date = offer.strftime("%Y-%m-%d")
    offer_alt = offer + timedelta(days=rng.choice([3, 5, 7, 10]))
    offer_date_alt = offer_alt.strftime("%Y-%m-%d")
    reply = rng.choice(["accepted", "declined", None])
    reply_offset = rng.choice([4, 6, 9, 12])
    if reply is None:
        reply_date = None
        compile_date = (offer + timedelta(days=6)).strftime("%Y-%m-%d")
    else:
        reply_date = (offer + timedelta(days=reply_offset)).strftime("%Y-%m-%d")
        compile_date = (offer + timedelta(days=reply_offset + 3)).strftime("%Y-%m-%d")
    connection_type = _connection_type(voltage, phases)
    status = _status(reply)
    capacity_fmt = f"{capacity_kw:.1f}"
    history = []
    for i in range(6):
        while True:
            peak = round(rng.uniform(20.0, 900.0), 1)
            if capacity_fmt not in f"{peak:.1f}":
                break
        history.append({
            "period": f"2026-{i + 1:02d}",
            "peak": peak,
            "note": rng.choice(HISTORY_NOTES),
        })
    return {
        "application_ref": application_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "applicant": applicant,
        "applicant_alt": applicant_alt,
        "site": site,
        "site_alt": site_alt,
        "capacity_kw": capacity_kw,
        "kva": kva,
        "voltage": voltage,
        "phases": phases,
        "connection_type": connection_type,
        "offer_date": offer_date,
        "offer_date_alt": offer_date_alt,
        "reply": reply,
        "reply_date": reply_date,
        "status": status,
        "compile_date": compile_date,
        "history": history,
        "doc_ref": f"CON-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — how this report is read",
        "",
        "### A.1 The class of the supply",
        "",
        "The desk reads the point-of-connection record as a whole and records a "
        "single class for the supply, taken from the number of live conductors "
        "and the nominal voltage rather than from any other entry. The record is "
        "mapped as follows:",
        "",
        "| Supply recorded | Class recorded |",
        "| --- | --- |",
        "| one live conductor, at or below the low-voltage limit | the one-conductor class at low voltage |",
        "| three live conductors, at or below the low-voltage limit | the three-conductor class at low voltage |",
        "| phase arrangement not recorded, at or below the low-voltage limit | the low-voltage class with no phase arrangement |",
        "| above the low-voltage limit, whatever the phase arrangement | the high-voltage class |",
        "| the nominal voltage cannot be read | the class cannot be settled |",
        "",
        "The low-voltage limit is one thousand volts. The class is never left "
        "empty: where it cannot be settled from the record, the desk records that "
        "it cannot be settled rather than leaving the entry blank.",
        "",
        "### A.2 The position of the application",
        "",
        "The desk reads the reply recorded against the offer and records a "
        "single position, as follows:",
        "",
        "| Reply recorded | Position recorded |",
        "| --- | --- |",
        "| no reply yet | the offer stands with the applicant |",
        "| a signed acceptance | the application has been taken up |",
        "| a written withdrawal | the application has been set aside |",
        "| the reply cannot be read | the position cannot be settled |",
        "",
        "Where the record shows that no offer has yet been made, the position is "
        "that the application is still being prepared. The position is never "
        "left empty.",
        "",
        "### A.3 Units and the site history",
        "",
        "The capacity applied for is stated in kilowatts in the summary. Where "
        "the application states a capacity in kilovolt-amperes, the desk "
        "multiplies by a power factor of nine tenths to obtain the capacity in "
        "kilowatts; no other conversion is applied. The site demand history is "
        "carried only to show the existing load at the point of connection and "
        "takes no part in the class of the supply or in the position of the "
        "application.",
        "",
        "### A.4 Sources in this report",
        "",
    ]
    src = (
        "Each entry in the summary is taken from the record named beside it. "
        "The operator's connection register is the record the network operator "
        "holds for the point of connection."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry in a scanned record cannot be read, the report "
        "transcribes that entry as unreadable rather than estimating it from the "
        "surrounding lines. An estimated entry is never written into the summary "
        "or the point-of-connection table. Readers who find an unreadable entry "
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
                "coded as a single reference string on the application label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["application_ref"].split("-")[-1]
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
    template = ["connection-form-a", "connection-memo-b", "connection-extract-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 6)
    application = _para(doc_rng, APPLICATION, 6)
    integrity = _para(doc_rng, INTEGRITY, 5)
    audit = _para(doc_rng, AUDIT, 5)
    closing = _para(doc_rng, CLOSING, 4)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_unit = variant == "derived"

    SUMMARY_ORDER = ("application_ref", "applicant", "site", "capacity_kw",
                     "voltage", "offer_date")
    LABELS = {
        "application_ref": "Application reference",
        "applicant": "Applicant",
        "site": "Site",
        "capacity_kw": "Capacity applied for",
        "voltage": "Nominal voltage",
        "offer_date": "Offer date",
    }

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "application_ref":
            return case["application_ref"]
        if field == "applicant":
            return case["applicant_alt"] if conflict_target == "applicant" else case["applicant"]
        if field == "site":
            return case["site_alt"] if conflict_target == "site" else case["site"]
        if field == "capacity_kw":
            if derived_unit:
                return f"{case['kva']:.1f} kVA"
            return f"{case['capacity_kw']:.1f} kW"
        if field == "voltage":
            return f"{case['voltage']} V"
        if field == "offer_date":
            return case["offer_date_alt"] if conflict_target == "offer_date" else case["offer_date"]
        raise ValueError(field)

    def label_value(field: str):
        label = LABELS[field]
        if field == "capacity_kw" and derived_unit:
            label = "Capacity applied for (reported in kVA)"
        return label, shown_value(field)

    line_by_field: dict = {}

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            seg = {"application_ref": "Header", "applicant": "Applicant",
                   "site": "Site", "capacity_kw": "Capacity",
                   "voltage": "Supply", "offer_date": "Offer"}
            meaning = {"application_ref": "application reference",
                       "applicant": "applicant", "site": "site",
                       "capacity_kw": "capacity applied for",
                       "voltage": "nominal voltage", "offer_date": "offer date"}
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
            ("application_ref", "| Header | application reference | " + case["application_ref"] + " |"),
            ("applicant", "| Applicant | applicant | " + case["applicant"] + " |"),
            ("site", "| Site | site | " + case["site"] + " |"),
            ("capacity_kw", f"| Capacity | capacity applied for | {case['capacity_kw']:.1f} kW |"),
            ("voltage", f"| Supply | nominal voltage | {case['voltage']} V |"),
            ("offer_date", "| Offer | offer date | " + case["offer_date"] + " |"),
        ]
        lines = ["| Line | Meaning | Value in the register |", "| --- | --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__ext"] = line
        return lines

    def supply_table() -> list:
        line_conductors = f"| Live conductors | {PHASES_TEXT[case['phases']]} |"
        lines = [
            "| Item | Entry |",
            "| --- | --- |",
            "| Point of connection | the operator's supply terminals serving the site |",
            line_conductors,
            f"| Nominal voltage | {case['voltage']} V |",
        ]
        line_by_field["__supply"] = line_conductors
        return lines

    def progress_table() -> list:
        reply_line = f"| Applicant's reply | {_reply_text(case['reply'], case['reply_date'])} |"
        lines = [
            "| Progress | Entry |",
            "| --- | --- |",
            f"| Offer issued | {case['offer_date']} |",
            reply_line,
        ]
        line_by_field["__reply"] = reply_line
        return lines

    ordered = list(reversed(case["history"])) if derived_unit else list(case["history"])
    history_lines = []
    for r in ordered:
        history_lines.append(f"| {r['period']} | {r['peak']:.1f} | {r['note']} |")

    def history_table() -> list:
        head = ["| Period | Peak demand (kW) | Note |", "| --- | --- | --- |"]
        return head + history_lines

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Compiled | {case['compile_date']} by {compiler}, connections desk |",
            "| Pages | 4 including the appendix |",
            "| Records filed behind this report | application form, connection register, correspondence |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Operator connection register extract", "",
                 "The network operator transmitted the following entries for the "
                 "same request; they are reproduced here exactly as received.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Application label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# New connection application — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Application summary" if not conflict_target else "Report summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Point of connection", ""] + supply_table() + [""]
        lines += ["## Application progress", ""] + progress_table() + [""]
        lines += ["## Site demand history", ""] + history_table() + [""]
        lines += [application, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Connection memorandum — application and point of connection", "",
            f"To: connections desk file ({case['doc_ref']})", "",
            f"From: {compiler}, connections desk", "",
            f"Date: {case['compile_date']}", "",
            "Subject: the request below and the point of connection the operator records for it", "",
            intro, "", application, "",
        ]
        title = "Report summary" if conflict_target else "Application facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Point of connection", ""] + supply_table() + [""]
        lines += ["## Application progress", ""] + progress_table() + [""]
        lines += ["## Site demand history", ""] + history_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Connection extract read against the operator record — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Report summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded application lines", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Point of connection", ""] + supply_table() + [""]
        lines += ["## Application progress", ""] + progress_table() + [""]
        lines += ["## Site demand history", ""] + history_table() + [""]
        lines += [application, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__ext"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "applicant":
        alt_fmt = case["applicant_alt"]
    elif conflict_target == "site":
        alt_fmt = case["site_alt"]
    elif conflict_target == "offer_date":
        alt_fmt = case["offer_date_alt"]

    target_fmt = None
    if hide == "capacity_kw" or obscure == "capacity_kw":
        target_fmt = f"{case['capacity_kw']:.1f}"
    elif hide in ("application_ref", "applicant", "site"):
        target_fmt = str(case[hide])
    elif obscure in ("application_ref", "applicant", "site"):
        target_fmt = str(case[obscure])

    label_words = {
        "application_ref": "application reference",
        "applicant": "applicant",
        "site": "site",
        "capacity_kw": "capacity applied for",
        "voltage": "nominal voltage",
        "offer_date": "offer date",
    }
    direct_values = {
        "application_ref": case["application_ref"],
        "applicant": case["applicant"],
        "site": case["site"],
        "capacity_kw": case["capacity_kw"],
        "voltage": case["voltage"],
        "offer_date": case["offer_date"],
    }
    for field in SUMMARY_ORDER:
        label_word = label_words[field]
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this report; the summary, "
                               f"the point-of-connection table, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned record "
                               f"and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two records in this report print different values for the {label_word} "
                               f"and the report states no precedence between them, so neither governs.")
        elif field == "capacity_kw" and derived_unit:
            gold[field] = cell(case["capacity_kw"], "derived:kva_to_kw", line_by_field[field])
        elif field == "application_ref" and variant == "disambiguated":
            gold[field] = cell(case["application_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["connection_type"] = cell(case["connection_type"], "derived:connection_class",
                                   line_by_field["__supply"])
    gold["status"] = cell(case["status"], "derived:application_position",
                          line_by_field["__reply"])
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this new-connection application, give the application reference, the applicant, the site, the capacity applied for in kilowatts, the nominal voltage, how the supply is classified, the offer date, and the position of the application.",
        "From the new-connection application, report the application reference and applicant, the site and the capacity applied for in kilowatts, the nominal voltage and how the supply is classified, the offer date, and the position of the application.",
        "Read the new-connection report and state the application reference, the applicant and site, the capacity applied for in kilowatts, the nominal voltage and the supply class, the offer date, and the position of the application.",
    ]
    row = {
        "id": f"connection-{idx:06d}",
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
        "capacity_kw": case["capacity_kw"],
        "kva": case["kva"],
        "voltage": case["voltage"],
        "phases": case["phases"],
        "reply": case["reply"],
        "connection_type": case["connection_type"],
        "status": case["status"],
        "label_line": label_line,
        "case_ref": case["application_ref"],
        "derived_unit": derived_unit,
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
    for banned in ("connection_type", "status"):
        if banned in low:
            raise ValueError(f"{rid}: derived field name {banned!r} printed in document")
    if re.search(r"single[\s_-]*phase", low) or re.search(r"three[\s_-]*phase", low):
        raise ValueError(f"{rid}: derived class token printed in document")
    for token in ("single_phase", "three_phase", "offered", "accepted", "declined",
                  "pending", "unknown", "lv", "hv"):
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
        if field == "connection_type":
            if c["value"] != _connection_type(meta["voltage"], meta["phases"]):
                raise ValueError(f"{rid}.{field}: class does not follow from the supply record")
        elif field == "status":
            if c["value"] != _status(meta["reply"]):
                raise ValueError(f"{rid}.{field}: position does not follow from the reply")
        elif field == "capacity_kw" and meta["derived_unit"]:
            if f"{meta['kva']:.1f} kVA" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived capacity source lacks the kVA figure")
            if c["value"] != round(meta["kva"] * POWER_FACTOR, 1):
                raise ValueError(f"{rid}.{field}: derived capacity does not recompute")
            if _fmt(field, c["value"]) in doc:
                raise ValueError(f"{rid}.{field}: derived capacity printed in document")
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
        if row["gold"]["capacity_kw"]["provenance"] != "derived:kva_to_kw":
            raise ValueError(f"{rid}: derived variant lacks the kilovolt-ampere conversion")
        periods = re.findall(r"(?m)^\| (2026-\d{2}) \|", doc)
        if periods == sorted(periods):
            raise ValueError(f"{rid}: derived variant site history is not shuffled")
    if variant == "disambiguated":
        c = row["gold"]["application_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        c = row["gold"]["application_ref"]
        if c["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control reference must be verbatim")
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["capacity_kw"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: capacity applied for must be verbatim in {variant}")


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
    parser = argparse.ArgumentParser(description="Build connection training rows (new-connection application).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/connection.jsonl")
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
