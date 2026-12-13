#!/usr/bin/env python3
"""Training-row builder: freight rate quotation / rate tender, queue ``quote``.

Rows follow the shared training contract::

    {"id", "queue": "quote", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``quote_ref`` (id), ``shipper`` (name), ``lane`` (text),
``equipment`` (derived enum: dry_van / reefer / flatbed / tanker / unknown),
``chargeable_weight_kg`` (derived number), ``base_rate`` (number),
``fuel_surcharge`` (number), ``total_amount`` (derived number), ``currency``
(text), ``validity_date`` (date), ``status`` (derived enum: quoted / accepted /
expired / declined / unknown).  The two derived enums and the two derived
numbers are concluded from the tender record plus the appendix rule and are
never printed as a labelled answer.  Variants cycle clean, derived,
conflict_resolved, conflict_unresolved, disambiguated, legible_control, absent,
illegible; the pair key is ``idx // 2`` (adjacent rows share one generated case
and one template).  Provenance maps to confidence exactly as in the other
builders: verbatim 0.97, derived:* 0.85, disambiguated:* 0.75, absent /
conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* FIATA forwarding documents and the FIATA rate-tender vocabulary --
  https://fiata.org/resources/
  Borrowed: a quotation is a dated, reference-numbered offer for one lane that
  names the payable weight, the base charge and the surcharge current on the day
  of issue, and it lapses on the reply-by date printed in the summary.
* Incoterms 2020 rules --
  https://iccwbo.org/business-solutions/incoterms-rules/incoterms-2020/
  Borrowed: the carriage terms travel with the lane, and the places named are
  full named places rather than depot codes, which is why the lane here is a
  pair of full place names.
* UN/CEFACT Recommendation 20 unit codes --
  https://unece.org/trade/uncefact/codelistrecrec20
  Borrowed: weight is reported in a coded unit and a differing reported unit is
  converted by a stated factor before any comparison, which is why the appendix
  fixes the pound-to-kilogram factor.

CLI: ``python train_builders/quote.py --n 250 --out train/quote.jsonl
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

QUEUE = "quote"
FIELDS = [
    "quote_ref",
    "shipper",
    "lane",
    "equipment",
    "chargeable_weight_kg",
    "base_rate",
    "fuel_surcharge",
    "total_amount",
    "currency",
    "validity_date",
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
ENUM_FIELDS = {"equipment", "status"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
LB_TO_KG = 0.453592

PRECEDENCE_SENTENCE = (
    "Where the tender record and the carrier rate feed extract disagree on the "
    "shipper, the lane, the reply-by date, or the currency, the carrier rate feed "
    "extract governs and the tender record figure is retained only as a superseded "
    "working entry."
)

SHIPPERS = [
    "Alpine Container GmbH", "Bramwell Foods Ltd", "Cassiopeia Trading SA",
    "Delmere Engineering BV", "Eldermoor Chemicals AG", "Fairweather Produce Ltd",
    "Granby Metalworks NV", "Hartsmere Beverages SA", "Ironvale Components GmbH",
    "Jorvik Seafood Ltd", "Kestrelwood Timber AB", "Lornevale Dairy BV",
    "Marblegate Ceramics AG", "Northwind Toys Ltd", "Oakhurst Textiles SA",
    "Pemberleigh Paints NV", "Quillmark Paper GmbH", "Ravenscroft Tools Ltd",
    "Stonebridge Confectionery BV", "Thornbury Glassworks AG", "Umbria Provisions SA",
    "Vantagewood Furniture Ltd", "Westerfield Plastics NV", "Yarrowgate Pharma GmbH",
]
CITIES = [
    "Rotterdam", "Antwerp", "Duisburg", "Hamburg", "Bremen", "Hanover",
    "Leipzig", "Dresden", "Munich", "Stuttgart", "Karlsruhe", "Cologne",
    "Lyon", "Grenoble", "Turin", "Genoa", "Bologna", "Verona", "Innsbruck",
    "Salzburg", "Linz", "Graz", "Brno", "Ostrava", "Krakow", "Gdansk",
    "Poznan", "Wroclaw", "Ghent", "Bruges", "Liege", "Nancy", "Metz",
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
CURRENCIES = ["EUR", "USD", "GBP", "CHF", "PLN", "SEK"]
EQUIPMENT = [
    ("dry_van", "a general-purpose enclosed trailer is required"),
    ("reefer", "a temperature-controlled trailer is required"),
    ("flatbed", "an open platform trailer is required"),
    ("tanker", "a bulk liquid trailer is required"),
]
TENDER_STAGES = ["request", "offer", "confirmation", "refusal", "lapse"]
STATUS_OF_STAGE = {
    "offer": "quoted",
    "confirmation": "accepted",
    "refusal": "declined",
    "lapse": "expired",
}
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
ABSENT_TARGETS = ["shipper", "lane", "validity_date", "quote_ref"]
ILLEGIBLE_TARGETS = ["quote_ref", "shipper", "lane", "validity_date"]
CONFLICT_TARGETS = ["shipper", "lane", "validity_date", "currency"]

# Generic desk prose.  Deliberately free of every gold value, of the words
# "status" and "equipment", and of any derived-enum token.
INTRO = [
    "This file records the rate offered for one movement between the places named in the heading, together with the basis on which the figure was built.",
    "The lane runs from __ORIGIN__ to __DEST__, and the offer written here covers that lane and nothing beyond its two ends.",
    "The file is raised by the pricing desk when a customer asks for a rate, and it is held open until the reply-by date shown in the summary.",
    "Every figure in the summary is taken from the working sheet named beside it, and no figure is estimated from a market index.",
    "The desk builds the offer from the tariff for the lane, the weight payable for the consignment, and the surcharge current on the day of issue.",
    "The clerk who prepared the file keeps the working sheet behind it, so that a later question can be answered from the same source.",
    "The places in the heading are written as full place names rather than depot or terminal codes, so a reader does not have to look up a code.",
    "The offer covers the carriage from the place of collection to the place of delivery, and it does not cover insurance or duty.",
    "Where the customer later asks for a different basis, the desk raises a fresh offer and files it behind this one rather than editing the original.",
    "A reader who wants the figure payable should take the base charge and add the surcharge shown, because the desk bills on that sum.",
]
HANDLING = [
    "The offer is built on the weight payable for the consignment, which is the greater of the weight weighed at collection and the weight the space would carry.",
    "The weighed figure comes from the platform record made when the goods were handed over by the customer and is not recalculated in transit.",
    "The space figure is built from the dimensions of the handling units and the factor the desk applies to that class of goods.",
    "Both figures are written in full in the summary so that a reader can see for themselves which one decides the sum payable.",
    "The base charge is the tariff for the lane at the class of carriage described in the file, and it carries no discount of its own.",
    "The surcharge covers the cost of the fuel used on the movement and is set from the index current on the day the file was raised.",
    "No rebate, allowance, or loyalty term is folded into either charge; any such term is shown on a later line and is not part of this offer.",
    "Where a customer asks for a rate on a unit other than weight, the desk still converts the consignment to the payable weight before the tariff is applied.",
    "Handling marks and stacking limits printed on the outer packaging are copied into the working sheet and are not rewritten by the desk.",
    "The sum payable is the base charge plus the surcharge, and the desk does not add a further line to the summary without naming it there.",
]
INTEGRITY = [
    "The summary is taken from the working sheet raised by the pricing desk, and the feed extract reproduced later is the message returned by the carrier.",
    "Where the working sheet and the feed extract print different figures for the same entry, the desk keeps both rather than folding one into the other.",
    "The desk matches each returned message to the file it belongs to before the message is filed behind the file.",
    "A message that cannot be matched with confidence is held in a separate queue and is not filed until the question is settled.",
    "Duplicate copies of the same returned message are recognised by their reference, date, and wording and are filed once.",
    "Where two copies of the same entry disagree, the desk keeps the copy sent from the place where the offer was raised.",
    "The desk does not correct a doubtful entry from memory; a doubtful entry is queried with the carrier and the answer is filed with the file.",
    "The returned messages are retained behind the file, so that any entry in the summary can be traced back to the message that supplied it.",
    "A correction received after the file was raised is added as a further entry rather than written over the earlier line.",
    "The file deliberately keeps a doubtful entry visible, because a figure that has been smoothed away afterwards cannot be investigated.",
]
AUDIT = [
    "The file is retained with the working sheet, the returned messages, and the customer correspondence for the movement.",
    "A reviewer can trace each figure in the summary back to the source named beside it in the tables that follow.",
    "Retention follows the desk normal period for rate records, after which the file passes to the archive store.",
    "Access to the file is limited to the pricing desk, the carrier named on the movement, and auditors working on this offer.",
    "Queries about the file are sent to the desk that raised it, quoting the document reference in the heading rather than the lane.",
    "The clerk who prepared the file is named in the heading, so that questions about the basis have a named contact at the desk.",
    "No entry is removed from the filed copy after the file was raised; later information is added as a supplement at the end.",
    "The arithmetic in the summary is checked against the working sheet before the file is passed to the customer.",
    "Where a unit in a returned message differs from the unit used in the summary, the appendix records the conversion the desk applies.",
    "Copies printed for the sales desk are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "A reader should quote the full lane and the document reference from the heading when raising a question about a particular figure.",
    "A later dispute over the sum payable should refer to the weight line that decided the payable figure, rather than to the summary alone.",
    "Contacts for the places on the lane are held in the desk directory and are not reproduced in this file.",
    "The desk asks the carrier to report a doubtful figure as soon as it is noticed, rather than reconstructing the entry after the event.",
    "Estimates from a market index are not used to fill a missing figure anywhere in this file.",
    "Tariff rates for other lanes are kept in the price book and are not mixed with the figures written here.",
    "Anyone filing a supplement should state the entry it corrects and the source of the corrected figure.",
    "The appendix that ends this file states, in the desk own procedure, how the payable weight is found and how a reported weight in pounds is converted.",
    "Nothing in this file is a promise of space; the offer is for the rate only and is subject to the reply-by date in the summary.",
    "A customer who wants the movement carried should return a written instruction before the reply-by date shown in the summary.",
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
    if field == "chargeable_weight_kg":
        return f"{value:.1f}"
    if field in ("base_rate", "fuel_surcharge", "total_amount"):
        return f"{value:.2f}"
    return str(value)


def _tender_phrase(stage: str) -> str:
    if stage == "request":
        return "Rate request from the customer logged by the desk under this document reference."
    if stage == "offer":
        return "Rate offered to the customer for the lane on the tariff and basis written in the summary."
    if stage == "confirmation":
        return "Customer confirmed the offered rate and asked for the booking to be released."
    if stage == "refusal":
        return "Customer turned the offered rate down and asked for a revised basis."
    if stage == "lapse":
        return "Offered rate stood without a reply until the reply-by date had passed, and the desk closed the line."
    raise ValueError(stage)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    shipper = rng.choice(SHIPPERS)
    shippers_left = [s for s in SHIPPERS if s != shipper]
    shipper_alt = rng.choice(shippers_left)
    currency = rng.choice(CURRENCIES)
    currency_alt = rng.choice([c for c in CURRENCIES if c != currency])
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    quote_ref = "QT-2026-" + "".join(block)

    origin_city, dest_city = rng.sample(CITIES, 2)
    lane = f"{origin_city} \u2192 {dest_city}"
    other_dest = rng.choice([c for c in CITIES if c not in (origin_city, dest_city)])
    lane_alt = f"{origin_city} \u2192 {other_dest}"

    equipment, requirement = rng.choice(EQUIPMENT)

    gross_lb = rng.randint(240, 17600)
    gross_weight_kg = round(gross_lb * LB_TO_KG, 1)
    vol_lb = rng.randint(240, 17600)
    while abs(vol_lb - gross_lb) < 60:
        vol_lb = rng.randint(240, 17600)
    volumetric_weight_kg = round(vol_lb * LB_TO_KG, 1)
    chargeable_weight_kg = round(max(gross_weight_kg, volumetric_weight_kg), 1)

    base_rate = round(rng.uniform(180.0, 4200.0), 2)
    fuel_surcharge = round(rng.uniform(12.0, 640.0), 2)
    total_amount = round(base_rate + fuel_surcharge, 2)

    base_rate_alt = round(base_rate + rng.choice([-140.0, 95.0, 210.0]), 2)
    while base_rate_alt <= 0:
        base_rate_alt = round(base_rate + 80.0, 2)
    fuel_surcharge_alt = round(fuel_surcharge + rng.choice([-38.0, 22.0, 61.0]), 2)
    while fuel_surcharge_alt <= 0:
        fuel_surcharge_alt = round(fuel_surcharge + 17.0, 2)

    issued = datetime(
        2026, rng.randint(1, 9), rng.randint(1, 20),
        rng.randint(6, 15), rng.choice([5, 15, 25, 35, 45, 55]),
    )
    validity_date = (issued + timedelta(days=rng.randint(18, 90))).strftime("%Y-%m-%d")
    validity_alt = (issued + timedelta(days=rng.randint(120, 200))).strftime("%Y-%m-%d")

    entries = []
    when = issued
    entries.append({
        "stage": "request",
        "date": when.strftime("%Y-%m-%d"),
        "time": when.strftime("%H:%M"),
        "phrase": _tender_phrase("request"),
    })
    when = when + timedelta(days=rng.randint(1, 2), minutes=rng.randint(90, 400))
    entries.append({
        "stage": "offer",
        "date": when.strftime("%Y-%m-%d"),
        "time": when.strftime("%H:%M"),
        "phrase": _tender_phrase("offer"),
    })
    outcome = rng.choices(["confirmation", "refusal", "lapse", None], weights=[4, 2, 2, 3])[0]
    if outcome is not None:
        when = when + timedelta(days=rng.randint(1, 12), minutes=rng.randint(90, 500))
        entries.append({
            "stage": outcome,
            "date": when.strftime("%Y-%m-%d"),
            "time": when.strftime("%H:%M"),
            "phrase": _tender_phrase(outcome),
        })
    newest = entries[-1]
    status = STATUS_OF_STAGE[newest["stage"]]
    return {
        "quote_ref": quote_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "shipper": shipper,
        "shipper_alt": shipper_alt,
        "lane": lane,
        "lane_alt": lane_alt,
        "equipment": equipment,
        "requirement": requirement,
        "gross_lb": gross_lb,
        "gross_weight_kg": gross_weight_kg,
        "vol_lb": vol_lb,
        "volumetric_weight_kg": volumetric_weight_kg,
        "chargeable_weight_kg": chargeable_weight_kg,
        "base_rate": base_rate,
        "base_rate_alt": base_rate_alt,
        "fuel_surcharge": fuel_surcharge,
        "fuel_surcharge_alt": fuel_surcharge_alt,
        "total_amount": total_amount,
        "currency": currency,
        "currency_alt": currency_alt,
        "validity_date": validity_date,
        "validity_alt": validity_alt,
        "entries": entries,
        "status": status,
        "last_date": newest["date"],
        "doc_ref": f"RFQ-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    text = " ".join(
        s.replace("__ORIGIN__", case["lane"].split(" \u2192 ")[0])
         .replace("__DEST__", case["lane"].split(" \u2192 ")[1])
        for s in picked
    )
    return text


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this file",
        "",
        "### A.1 Payable weight and the sum payable",
        "",
        "Take the weighed figure and the space figure written in the summary. The weight "
        "payable for the consignment is the greater of the two; the tariff is applied to the "
        "greater figure and never to the smaller one. Where a returned message states a weight "
        "in pounds, convert it at one pound equals 0.453592 kilograms and round the result to "
        "one decimal place before the greater of the two is taken. The sum payable is the base "
        "charge plus the fuel surcharge, and no further line is added to that sum.",
        "",
        "| Basis written in the summary | Figure used for the tariff |",
        "| --- | --- |",
        "| the weighed figure is the greater | the weighed figure |",
        "| the space figure is the greater | the space figure |",
        "",
        "### A.2 Standing of the offer",
        "",
        "Order every entry in the tender record by its date and then by its local time. The "
        "newest entry in that order decides the standing of the offer; earlier entries are the "
        "history of the tender and do not override the newest one.",
        "",
        "| Newest entry wording | Standing recorded |",
        "| --- | --- |",
        "| rate offered for the lane | stands as offered |",
        "| customer confirmed the offered rate | stands as confirmed |",
        "| customer turned the offered rate down | stands as refused |",
        "| offered rate stood without a reply past its reply-by date | stands as lapsed |",
        "",
        "### A.3 Trailer class",
        "",
        "The trailer class is taken from the carriage requirement written in the summary, by the "
        "table below. The requirement governs; a comment elsewhere in the file does not change "
        "the class.",
        "",
        "| Requirement written in the file | Trailer class |",
        "| --- | --- |",
        "| general-purpose enclosed trailer required | enclosed dry class |",
        "| temperature-controlled trailer required | refrigerated class |",
        "| open platform trailer required | flat platform class |",
        "| bulk liquid trailer required | tank class |",
        "",
        "### A.4 Sources in this file",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. The tender "
        "record is the desk record of the offer as it was raised."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry in the file cannot be read, the desk transcribes that entry as "
        "unreadable rather than estimating it from the surrounding entries. An estimated entry "
        "is never written into the summary or the tender record. Readers who find an unreadable "
        "entry should ask the compiling desk for the working sheet.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font and are "
                "coded as a single reference string on the quotation label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["quote_ref"].split("-")[-1]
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
    template = ["quote-form-a", "quote-tender-b", "quote-feed-c"][template_idx]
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
    derived_units = variant == "derived"

    def shown_value(field: str) -> str | None:
        """String printed in the (working) summary, or None when the row is omitted."""
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "quote_ref":
            return case["quote_ref"]
        if field == "shipper":
            return case["shipper_alt"] if conflict_target == "shipper" else case["shipper"]
        if field == "lane":
            return case["lane_alt"] if conflict_target == "lane" else case["lane"]
        if field == "currency":
            return case["currency_alt"] if conflict_target == "currency" else case["currency"]
        if field == "validity_date":
            return case["validity_alt"] if conflict_target == "validity_date" else case["validity_date"]
        if field == "base_rate":
            return f"{case['base_rate']:.2f} {shown_value('currency')}"
        if field == "fuel_surcharge":
            return f"{case['fuel_surcharge']:.2f} {shown_value('currency')}"
        raise ValueError(field)

    def label_value(field: str):
        label = {
            "quote_ref": "Quotation reference",
            "shipper": "Shipper",
            "lane": "Lane",
            "currency": "Currency",
            "validity_date": "Reply by",
            "base_rate": "Base charge",
            "fuel_surcharge": "Fuel surcharge",
        }[field]
        return label, shown_value(field)

    def weight_lines() -> list:
        if derived_units:
            return [
                f"| Weighed figure (recorded in pounds) | {case['gross_lb']} lb |",
                f"| Space figure (recorded in pounds) | {case['vol_lb']} lb |",
            ]
        return [
            f"| Weighed figure | {case['gross_weight_kg']:.1f} kg |",
            f"| Space figure | {case['volumetric_weight_kg']:.1f} kg |",
        ]

    requirement_line = f"| Carriage requirement | {case['requirement']} for this movement |"

    line_by_field: dict = {}
    captured: dict = {}

    def summary_table(segment_style: bool) -> list:
        fields = ("quote_ref", "shipper", "lane", "currency", "validity_date",
                  "base_rate", "fuel_surcharge")
        element = {"quote_ref": "QA", "shipper": "CN", "lane": "LL", "currency": "CC",
                   "validity_date": "VD", "base_rate": "RB", "fuel_surcharge": "FS"}
        meaning = {"quote_ref": "quotation reference", "shipper": "shipper name",
                   "lane": "lane", "currency": "currency", "validity_date": "reply-by date",
                   "base_rate": "base charge", "fuel_surcharge": "fuel surcharge"}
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
        weight_block = weight_lines()
        if segment_style:
            lines.append(f"| EQ | carriage requirement | {case['requirement']} |")
            lines.extend(weight_block)
        else:
            lines.append(requirement_line)
            lines.extend(weight_block)
        captured["weight"] = "\n".join(weight_block)
        lines.append(f"| Request logged | {case['doc_ref']} on {case['entries'][0]['date']} |"
                     if not segment_style else
                     f"| DR | document reference | {case['doc_ref']} |")
        return lines

    def feed_table() -> list:
        rows = [
            ("shipper", "| CN shipper name | " + case["shipper"] + " |"),
            ("lane", "| LL lane | " + case["lane"] + " |"),
            ("currency", "| CC currency | " + case["currency"] + " |"),
            ("validity_date", "| VD reply-by date | " + case["validity_date"] + " |"),
        ]
        lines = ["| Carrier feed field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__feed"] = line
        return lines

    newest = case["entries"][-1]
    newest_line = None
    tender_lines = []
    ordered = list(reversed(case["entries"])) if derived_units else list(case["entries"])
    for ev in ordered:
        line = f"| {ev['date']} | {ev['time']} | {ev['phrase']} |"
        tender_lines.append(line)
        if ev is newest:
            newest_line = line
    assert newest_line is not None

    def tender_table() -> list:
        head = ["| Date | Local time | Tender note |", "| --- | --- | --- |"]
        return head + tender_lines

    def control_table() -> list:
        compile_date = (datetime.strptime(case["last_date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Prepared | {compile_date} by {compiler}, pricing desk |",
            "| Pages | 4 including the appendix |",
            "| Sources filed behind this file | working sheet, returned messages, correspondence |",
        ]

    label_line, _is_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Carrier rate feed extract", "",
                 "The carrier returned the following entries for the same offer; they are "
                 "reproduced here exactly as received.", ""]
                + feed_table() + [""])

    def label_block() -> list:
        return ["## Quotation label", ""] + label_table() + [""]

    compile_date = (datetime.strptime(case["last_date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    lines: list = []
    if template_idx == 0:
        lines += [f"# Freight rate quotation — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Working summary" if conflict_target else "Rate summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Tender record", ""] + tender_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Quotation memorandum — rate offer", "",
            f"To: pricing desk file ({case['doc_ref']})", "",
            f"From: {compiler}, pricing desk", "",
            f"Date: {compile_date}", "",
            "Subject: rate offer for the movement described below", "",
            intro, "", handling, "",
        ]
        title = "Working summary" if conflict_target else "Rate facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Tender record", ""] + tender_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Rate tender extract — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Working summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded tender record", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Tender record (decoded)", ""] + tender_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # Derived-number sources are the exact lines printed in this template, so the
    # grounding stays a true substring of the document in every layout.
    weight_source = captured["weight"]
    rate_source = line_by_field["base_rate"] + "\n" + line_by_field["fuel_surcharge"]

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__feed"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "shipper":
        alt_fmt = case["shipper_alt"]
    elif conflict_target == "lane":
        alt_fmt = case["lane_alt"]
    elif conflict_target == "validity_date":
        alt_fmt = case["validity_alt"]
    elif conflict_target == "currency":
        alt_fmt = case["currency_alt"]

    target_fmt = None
    if hide == "shipper" or obscure == "shipper":
        target_fmt = case["shipper"]
    elif hide == "lane" or obscure == "lane":
        target_fmt = case["lane"]
    elif hide == "validity_date" or obscure == "validity_date":
        target_fmt = case["validity_date"]
    elif hide == "quote_ref" or obscure == "quote_ref":
        target_fmt = case["quote_ref"]

    direct_values = {
        "quote_ref": case["quote_ref"],
        "shipper": case["shipper"],
        "lane": case["lane"],
        "base_rate": case["base_rate"],
        "fuel_surcharge": case["fuel_surcharge"],
        "currency": case["currency"],
        "validity_date": case["validity_date"],
    }
    label_words = {
        "quote_ref": "quotation reference",
        "shipper": "shipper name",
        "lane": "lane",
        "base_rate": "base charge",
        "fuel_surcharge": "fuel surcharge",
        "currency": "currency",
        "validity_date": "reply-by date",
    }
    for field in ("quote_ref", "shipper", "lane", "base_rate", "fuel_surcharge",
                  "currency", "validity_date"):
        label_word = label_words[field]
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this file; the summary, "
                               f"the tender record, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned file "
                               f"and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this file print different values for the "
                               f"{label_word} and the file states no precedence between them, "
                               f"so neither governs.")
        elif field == "quote_ref" and variant == "disambiguated":
            gold[field] = cell(case["quote_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["equipment"] = cell(case["equipment"], "derived:equipment_from_requirement", case["requirement"])
    charge_prov = "derived:chargeable_max_lb" if derived_units else "derived:chargeable_max"
    gold["chargeable_weight_kg"] = cell(case["chargeable_weight_kg"], charge_prov, weight_source)
    gold["total_amount"] = cell(case["total_amount"], "derived:base_plus_fuel", rate_source)
    gold["status"] = cell(case["status"], "derived:status_from_newest_entry", newest_line)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this freight rate quotation, give the quotation reference, the shipper, the lane, the trailer class required, the chargeable weight in kilograms, the base charge, the fuel surcharge, the total amount and its currency, the reply-by date, and the standing of the offer.",
        "From the rate file, report the quotation reference and shipper, the lane, the kind of trailer the movement needs, the weight the tariff is applied to, the base charge and surcharge with the total and currency, the validity date, and how the offer currently stands.",
        "Read the rate quotation and state the quotation reference, the shipper, the lane, the trailer class, the chargeable weight in kilograms, the base charge, the fuel surcharge, the sum payable and its currency, the reply-by date, and the standing of the offer.",
    ]
    row = {
        "id": f"quote-{idx:06d}",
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
        "gross_lb": case["gross_lb"],
        "vol_lb": case["vol_lb"],
        "gross_weight_kg": case["gross_weight_kg"],
        "volumetric_weight_kg": case["volumetric_weight_kg"],
        "chargeable_weight_kg": case["chargeable_weight_kg"],
        "base_rate": case["base_rate"],
        "fuel_surcharge": case["fuel_surcharge"],
        "total_amount": case["total_amount"],
        "newest_line": newest_line,
        "label_line": label_line,
        "case_ref": case["quote_ref"],
        "derived_units": derived_units,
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
    if "status" in doc.lower() or "equipment" in doc.lower():
        raise ValueError(f"{rid}: derived field name printed in document")
    for token in ("dry_van", "dry van", "reefer", "flatbed", "tanker",
                  "quoted", "accepted", "expired", "declined", "unknown"):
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
        # Grounding for committed values.
        if field in ENUM_FIELDS:
            pass  # computed; the source line is checked above
        elif field == "chargeable_weight_kg":
            expected = round(max(meta["gross_weight_kg"], meta["volumetric_weight_kg"]), 1)
            if c["value"] != expected:
                raise ValueError(f"{rid}.{field}: chargeable weight does not recompute")
            if meta["derived_units"]:
                if f"{meta['gross_lb']} lb" not in c["source"] or f"{meta['vol_lb']} lb" not in c["source"]:
                    raise ValueError(f"{rid}.{field}: derived chargeable source lacks the pound figures")
        elif field == "total_amount":
            if c["value"] != round(meta["base_rate"] + meta["fuel_surcharge"], 2):
                raise ValueError(f"{rid}.{field}: total does not recompute")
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
        if row["gold"]["chargeable_weight_kg"]["provenance"] != "derived:chargeable_max_lb":
            raise ValueError(f"{rid}: derived variant lacks the pound conversion")
        dates_in_doc = re.findall(r"(?m)^\| (\d{4}-\d{2}-\d{2}) \| \d{2}:\d{2} \|", doc)
        if dates_in_doc == sorted(dates_in_doc):
            raise ValueError(f"{rid}: derived variant tender record is not shuffled")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["chargeable_weight_kg"]["provenance"] != "derived:chargeable_max":
            raise ValueError(f"{rid}: chargeable weight must use the plain rule in {variant}")
        if row["gold"]["base_rate"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: base charge must be verbatim in {variant}")
    if variant == "disambiguated":
        c = row["gold"]["quote_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
        if row["gold"]["quote_ref"]["provenance"] != "verbatim":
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
    parser = argparse.ArgumentParser(description="Build quote training rows (freight rate quotation).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/quote.jsonl")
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
