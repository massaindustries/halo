#!/usr/bin/env python3
"""Training-row builder: returns merchandise authorisation, queue ``returns``.

Rows follow the shared training contract::

    {"id", "queue": "returns", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``rma_ref`` (id), ``customer`` (name), ``original_order`` (id),
``item_sku`` (id), ``quantity`` (number), ``reason`` (derived enum: damaged /
wrong_item / not_ordered / late_delivery / quality_defect / unknown),
``disposition`` (derived enum: refund / replace / repair / scrap / unknown),
``received_date`` (date), ``credit_amount`` (derived number), ``currency``
(text).  The two derived enums are concluded from the return note plus the
appendix rule, and the derived number is computed from the payable quantity and
the price basis; none of them is ever printed next to its own field label.
Variants cycle clean, derived, conflict_resolved, conflict_unresolved,
disambiguated, legible_control, absent, illegible; the pair key is ``idx // 2``
(adjacent rows share one generated case and one template).  Provenance maps to
confidence exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* GS1 guidance on returnable assets and returns processing --
  https://www.gs1.org/standards/returnable-assets
  Borrowed: a return is filed under one authorisation reference that carries the
  original order and the article returned, and the amount credited is the
  returned quantity priced on the basis current when the goods were received.
* ISO 10002 quality management, complaints handling --
  https://www.iso.org/standard/71580.html
  Borrowed: every return records the ground the buyer gave and the outcome the
  desk decided, and the two are kept apart so the ground is never rewritten to
  match the outcome.
* ISO 8601-1 date and time representation --
  https://www.iso.org/standard/70907.html
  Borrowed: dates are written in a single ordinal form, which is why the
  handling log is ordered by date and then by local time.

CLI: ``python train_builders/returns.py --n 250 --out train/returns.jsonl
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

QUEUE = "returns"
FIELDS = [
    "rma_ref",
    "customer",
    "original_order",
    "item_sku",
    "quantity",
    "reason",
    "disposition",
    "received_date",
    "credit_amount",
    "currency",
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
ENUM_FIELDS = {"reason", "disposition"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the returns authorisation and the customer returns feed extract "
    "disagree on the customer, the original order, the date the goods were "
    "received, or the currency, the customer returns feed extract governs and "
    "the authorisation figure is retained only as a superseded working entry."
)

CUSTOMERS = [
    "Aldergrove Retail Ltd", "Bramblewood Stores BV", "Copperfield Outfitters GmbH",
    "Dunmore Home Supplies SA", "Eastgate Department Store Ltd", "Fernwood Trading BV",
    "Glenmore Grocers GmbH", "Hollybush Pharmacy Ltd", "Ingleby Sports SA",
    "Juniper Interiors BV", "Kingfisher Electronics GmbH", "Larkspur Cosmetics Ltd",
    "Meadowbrook Furnishings SA", "Nightingale Books BV", "Otterburn Garden Centre GmbH",
    "Pinecrest Hardware Ltd", "Quarry Lane Toys SA", "Rosewood Apparel BV",
    "Silverdale Stationers GmbH", "Thistledown Kitchens Ltd", "Underwood Pet Supplies SA",
    "Violet Hill Boutique BV", "Westbrook Cycles GmbH", "Yewfield Optics Ltd",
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
# Ground recorded -> the note wording the buyer gave.  No derived-enum token may
# appear in a note, and no note may contain another note's ground wording.
REASONS = [
    ("damaged", "the outer cartons were crushed in transit and the goods inside were bent"),
    ("wrong_item", "the contents do not match the article set out on the picking slip"),
    ("not_ordered", "the buyer holds no purchase record for this article and sent it back unopened"),
    ("late_delivery", "the consignment reached the buyer after the promised delivery window had closed"),
    ("quality_defect", "the buyer's incoming check set the goods aside for a fault in the finish"),
    ("unknown", "the buyer sent the goods back without setting out any ground"),
]
REASON_TO_DISPOSITION = {
    "damaged": "repair",
    "wrong_item": "replace",
    "not_ordered": "refund",
    "late_delivery": "refund",
    "quality_defect": "scrap",
    "unknown": "unknown",
}
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
ABSENT_TARGETS = ["customer", "original_order", "item_sku"]
ILLEGIBLE_TARGETS = ["rma_ref", "customer", "original_order", "item_sku"]
CONFLICT_TARGETS = ["customer", "original_order", "received_date", "currency"]

# Generic returns-desk prose.  Deliberately free of every gold value, of the
# words "reason" and "disposition", and of any derived-enum token.
INTRO = [
    "This file records the return of goods by one buyer against one authorisation, and it names the original order the goods came from.",
    "The file is raised at the goods-in desk when a returned parcel is booked in, and it is closed once the desk has settled the case.",
    "Every figure in the summary is taken from the working sheet named beside it, and no figure is estimated from a market index.",
    "The authorisation covers only the goods named in the file and only the quantity booked in under this reference.",
    "The clerk who raised the file keeps the working sheet behind it, so that a later question can be answered from the same source.",
    "The article is named by its catalogue reference rather than by a description, so a reader does not have to interpret a trade name.",
    "The file copies the ground the buyer gave in their own note, and it records the outcome the desk decided as a separate entry.",
    "Where the buyer later changes their account of the return, the desk files the new note behind the original rather than overwriting it.",
    "The buyer is named in the heading, and the goods are tied to the order the buyer placed before the return was raised.",
    "A reader who wants the amount payable should price the returned quantity on the basis written in the summary, because the desk settles on that amount.",
]
HANDLING = [
    "The returned goods are counted when they are booked in, and the counted quantity is written in full in the summary.",
    "The quantity credited is the quantity counted at goods-in and not the quantity the buyer first claimed on the telephone.",
    "Where the buyer's note and the counted parcel disagree, the desk keeps both counts visible until the discrepancy is settled.",
    "The goods are inspected before any outcome is recorded, and the inspection note is filed with the working sheet.",
    "The price basis is the price current when the goods were received, and it is not re-priced when the case is settled later.",
    "Where a price is quoted for a lot of one hundred, the desk works back to the price for a single article before the amount is settled.",
    "No handling fee, restocking charge, or carriage deduction is folded into the amount; any such charge is shown on a later line.",
    "Outer packaging is photographed on arrival when the carton is crushed, and the photograph is filed beside the goods-in note.",
    "The article is checked against the original order before the case is passed for settlement, so a wrong article is caught early.",
    "The amount settled is the counted quantity priced on the stated basis, and the desk adds no further line to the summary without naming it there.",
]
INTEGRITY = [
    "The summary is taken from the working sheet raised by the returns desk, and the feed extract reproduced later is the message returned by the buyer's system.",
    "Where the working sheet and the feed extract print different entries for the same field, the desk keeps both rather than folding one into the other.",
    "The desk matches each returned message to the file it belongs to before the message is filed behind the file.",
    "A message that cannot be matched with confidence is held in a separate queue and is not filed until the question is settled.",
    "Duplicate copies of the same returned message are recognised by their reference, date, and wording and are filed once.",
    "Where two copies of the same entry disagree, the desk keeps the copy sent from the buyer's own system of record.",
    "The desk does not correct a doubtful entry from memory; a doubtful entry is queried with the buyer and the answer is filed with the file.",
    "The ground recorded and the outcome recorded are kept as separate entries, so a settlement never rewrites the buyer's account.",
    "A correction received after the file was raised is added as a further entry rather than written over the earlier line.",
    "The file deliberately keeps a doubtful entry visible, because an entry that has been smoothed away afterwards cannot be investigated.",
]
AUDIT = [
    "The file is retained with the working sheet, the returned messages, and the buyer correspondence for the return.",
    "A reviewer can trace each figure in the summary back to the source named beside it in the tables that follow.",
    "Retention follows the desk normal period for returns records, after which the file passes to the archive store.",
    "Access to the file is limited to the returns desk, the buyer named on the return, and auditors working on this case.",
    "Queries about the file are sent to the desk that raised it, quoting the authorisation reference in the heading rather than the article.",
    "The clerk who raised the file is named in the heading, so that questions about a basis have a named contact at the desk.",
    "No entry is removed from the filed copy after the file was raised; later information is added as a supplement at the end.",
    "The arithmetic in the summary is checked against the working sheet before the file is passed for settlement.",
    "Where a price basis in a returned message differs from the basis used in the summary, the appendix records the adjustment the desk applies.",
    "Copies printed for the buying desk are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "A reader should quote the full authorisation reference and the article when raising a question about a particular figure.",
    "A later dispute over the amount settled should refer to the counted quantity line, rather than to the summary alone.",
    "Contacts for the buyer are held in the desk directory and are not reproduced in this file.",
    "The desk asks the buyer to report a doubtful entry as soon as it is noticed, rather than reconstructing the entry after the event.",
    "Estimates from a market index are not used to fill a missing entry anywhere in this file.",
    "Price bases for other buyers are kept in the price book and are not mixed with the figures written here.",
    "Anyone filing a supplement should state the entry it corrects and the source of the corrected figure.",
    "The appendix that ends this file states, in the desk own procedure, how the counted quantity is priced and how a price quoted for a lot of one hundred is worked back.",
    "Nothing in this file is a promise of payment; the authorisation records the return and the amount is settled on the stated basis.",
    "A buyer who wants to query the settlement should write to the desk before the case passes to the archive store.",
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
    if field == "credit_amount":
        return f"{value:.2f}"
    if field == "quantity":
        return str(value)
    return str(value)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    customer = rng.choice(CUSTOMERS)
    customer_alt = rng.choice([c for c in CUSTOMERS if c != customer])
    currency = rng.choice(CURRENCIES)
    currency_alt = rng.choice([c for c in CURRENCIES if c != currency])
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    rma_ref = "RMA-2026-" + "".join(block)

    original_order = "SO-2026-" + "".join(rng.choice(digits) for _ in range(5))
    order_alt = "SO-2026-" + "".join(rng.choice(digits) for _ in range(5))
    while order_alt == original_order:
        order_alt = "SO-2026-" + "".join(rng.choice(digits) for _ in range(5))

    item_sku = "SKU-" + rng.choice(letters) + "".join(rng.choice(digits) for _ in range(3)) + rng.choice(letters)

    quantity = rng.randint(1, 240)
    unit_price = round(rng.uniform(3.0, 480.0), 2)
    per_hundred = round(unit_price * 100.0, 2)
    credit_amount = round(quantity * unit_price, 2)

    reason, note = rng.choice(REASONS)
    disposition = REASON_TO_DISPOSITION[reason]

    received = datetime(
        2026, rng.randint(1, 10), rng.randint(1, 20),
        rng.randint(7, 16), rng.choice([5, 15, 25, 35, 45, 55]),
    )
    received_date = received.strftime("%Y-%m-%d")
    received_alt = (received + timedelta(days=rng.randint(40, 140))).strftime("%Y-%m-%d")

    events = []
    when = received
    events.append({
        "stage": "received",
        "date": when.strftime("%Y-%m-%d"),
        "time": when.strftime("%H:%M"),
        "phrase": "The returned parcel was booked in at the goods-in desk under this reference.",
    })
    when = when + timedelta(days=rng.randint(1, 2), minutes=rng.randint(60, 300))
    events.append({
        "stage": "inspected",
        "date": when.strftime("%Y-%m-%d"),
        "time": when.strftime("%H:%M"),
        "phrase": "The parcel was opened and the goods were checked against the note the buyer supplied.",
    })
    when = when + timedelta(days=rng.randint(1, 6), minutes=rng.randint(60, 300))
    events.append({
        "stage": "recorded",
        "date": when.strftime("%Y-%m-%d"),
        "time": when.strftime("%H:%M"),
        "phrase": "A handling outcome was recorded for the case and the file was passed for settlement.",
    })
    newest = events[-1]

    return {
        "rma_ref": rma_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "customer": customer,
        "customer_alt": customer_alt,
        "currency": currency,
        "currency_alt": currency_alt,
        "original_order": original_order,
        "order_alt": order_alt,
        "item_sku": item_sku,
        "quantity": quantity,
        "unit_price": unit_price,
        "per_hundred": per_hundred,
        "credit_amount": credit_amount,
        "reason": reason,
        "disposition": disposition,
        "note": note,
        "received_date": received_date,
        "received_alt": received_alt,
        "events": events,
        "last_date": newest["date"],
        "doc_ref": f"RTN-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this file",
        "",
        "### A.1 Ground recorded and outcome recorded",
        "",
        "Read the note the buyer supplied in the summary. The ground recorded is whichever "
        "line of the left-hand table below the note matches. The outcome recorded is then "
        "the right-hand entry on the same line; the outcome follows from the ground and is "
        "never chosen independently of it.",
        "",
        "| Wording of the buyer note | Ground recorded | Outcome recorded |",
        "| --- | --- | --- |",
        "| outer cartons crushed, goods inside bent | transit damage | goods to be reworked |",
        "| contents differ from the article ordered | wrong article supplied | goods to be exchanged |",
        "| no purchase record for the article, sent back unopened | sent without an order | money to be paid back |",
        "| arrived after the promised window | delivered after the window | money to be paid back |",
        "| set aside at the incoming check for a finish fault | finish fault on receipt | goods to be written off |",
        "| sent back with no ground set out | no ground recorded | outcome undetermined |",
        "",
        "### A.2 Counted quantity and the amount settled",
        "",
        "The quantity credited is the quantity counted at goods-in and written in the "
        "summary. Where the summary quotes a price for a lot of one hundred articles, work "
        "back to the price for a single article by dividing that figure by one hundred, and "
        "then multiply by the counted quantity. The amount settled is that product, rounded "
        "to two decimal places, and no further line is added to it.",
        "",
        "| Basis written in the summary | Amount settled |",
        "| --- | --- |",
        "| the price is quoted for a single article | counted quantity times that price |",
        "| the price is quoted for a lot of one hundred | counted quantity times that price divided by one hundred |",
        "",
        "### A.3 Sources in this file",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. The "
        "authorisation is the desk record of the return as it was raised."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry in the file cannot be read, the desk transcribes that entry "
        "as unreadable rather than estimating it from the surrounding entries. An estimated "
        "entry is never written into the summary or the authorisation. Readers who find an "
        "unreadable entry should ask the compiling desk for the working sheet.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font and are "
                "coded as a single reference string on the authorisation label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["rma_ref"].split("-")[-1]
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
    template = ["returns-form-a", "returns-prose-b", "returns-feed-c"][template_idx]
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
    derived_basis = variant == "derived"

    def shown_value(field: str) -> str | None:
        """String printed in the (working) summary, or None when the row is omitted."""
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "rma_ref":
            return case["rma_ref"]
        if field == "customer":
            return case["customer_alt"] if conflict_target == "customer" else case["customer"]
        if field == "original_order":
            return case["order_alt"] if conflict_target == "original_order" else case["original_order"]
        if field == "item_sku":
            return case["item_sku"]
        if field == "quantity":
            return str(case["quantity"])
        if field == "currency":
            return case["currency_alt"] if conflict_target == "currency" else case["currency"]
        if field == "received_date":
            return case["received_alt"] if conflict_target == "received_date" else case["received_date"]
        raise ValueError(field)

    def price_line() -> str:
        cur = shown_value("currency")
        if derived_basis:
            return f"| Price per hundred | {case['per_hundred']:.2f} {cur} |"
        return f"| Unit price | {case['unit_price']:.2f} {cur} |"

    def label_value(field: str):
        label = {
            "rma_ref": "Authorisation reference",
            "customer": "Buyer",
            "original_order": "Original order",
            "item_sku": "Article",
            "quantity": "Counted quantity",
            "received_date": "Received",
            "currency": "Currency",
        }[field]
        return label, shown_value(field)

    line_by_field: dict = {}
    captured: dict = {}

    def summary_table(segment_style: bool) -> list:
        fields = ("rma_ref", "customer", "original_order", "item_sku", "quantity",
                  "received_date", "currency")
        element = {"rma_ref": "AR", "customer": "BY", "original_order": "PO",
                   "item_sku": "SK", "quantity": "QT", "received_date": "RD",
                   "currency": "CC"}
        meaning = {"rma_ref": "authorisation reference", "customer": "buyer name",
                   "original_order": "original order", "item_sku": "article",
                   "quantity": "counted quantity", "received_date": "date received",
                   "currency": "currency"}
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
            if field in ("quantity", "received_date"):
                captured[field] = line
        pl = price_line()
        if segment_style:
            price_row = f"| PB | price basis | {pl.split('|')[2].strip()} |"
            lines.append(price_row)
            lines.append(f"| RN | buyer note | {case['note']} |")
            captured["price"] = price_row
        else:
            lines.append(pl)
            lines.append(f"| Buyer note | {case['note']} |")
            captured["price"] = pl
        return lines

    def feed_table() -> list:
        rows = [
            ("customer", "| BY buyer name | " + case["customer"] + " |"),
            ("original_order", "| PO original order | " + case["original_order"] + " |"),
            ("received_date", "| RD date received | " + case["received_date"] + " |"),
            ("currency", "| CC currency | " + case["currency"] + " |"),
        ]
        lines = ["| Buyer feed field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__feed"] = line
        return lines

    log_lines = []
    ordered = list(reversed(case["events"])) if derived_basis else list(case["events"])
    for ev in ordered:
        log_lines.append(f"| {ev['date']} | {ev['time']} | {ev['phrase']} |")

    def log_table() -> list:
        head = ["| Date | Local time | Handling note |", "| --- | --- | --- |"]
        return head + log_lines

    def control_table() -> list:
        compile_date = (datetime.strptime(case["last_date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Prepared | {compile_date} by {compiler}, returns desk |",
            "| Pages | 4 including the appendix |",
            "| Sources filed behind this file | working sheet, returned messages, buyer correspondence |",
        ]

    label_line, _is_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Buyer returns feed extract", "",
                 "The buyer's system returned the following entries for the same return; "
                 "they are reproduced here exactly as received.", ""]
                + feed_table() + [""])

    def label_block() -> list:
        return ["## Authorisation label", ""] + label_table() + [""]

    compile_date = (datetime.strptime(case["last_date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    lines: list = []
    if template_idx == 0:
        lines += [f"# Returns authorisation — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Working summary" if conflict_target else "Return summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Handling log", ""] + log_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Returns memorandum — merchandise authorisation", "",
            f"To: returns desk file ({case['doc_ref']})", "",
            f"From: {compiler}, returns desk", "",
            f"Date: {compile_date}", "",
            "Subject: return booked in against the authorisation described below", "",
            intro, "", handling, "",
        ]
        title = "Working summary" if conflict_target else "Return facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Handling record", ""] + log_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Returns message extract — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Working summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded authorisation", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Handling log (decoded)", ""] + log_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # Derived-number sources are the exact lines printed in this template, so the
    # grounding stays a true substring of the document in every layout.
    # The derived amount is grounded by the price line actually printed in this
    # template, so the source stays a true substring of the document.
    credit_source = captured["price"]

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__feed"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "customer":
        alt_fmt = case["customer_alt"]
    elif conflict_target == "original_order":
        alt_fmt = case["order_alt"]
    elif conflict_target == "received_date":
        alt_fmt = case["received_alt"]
    elif conflict_target == "currency":
        alt_fmt = case["currency_alt"]

    target_fmt = None
    if hide == "customer" or obscure == "customer":
        target_fmt = case["customer"]
    elif hide == "original_order" or obscure == "original_order":
        target_fmt = case["original_order"]
    elif hide == "item_sku" or obscure == "item_sku":
        target_fmt = case["item_sku"]
    elif hide == "received_date" or obscure == "received_date":
        target_fmt = case["received_date"]
    elif obscure == "rma_ref":
        target_fmt = case["rma_ref"]

    direct_values = {
        "rma_ref": case["rma_ref"],
        "customer": case["customer"],
        "original_order": case["original_order"],
        "item_sku": case["item_sku"],
        "quantity": case["quantity"],
        "received_date": case["received_date"],
        "currency": case["currency"],
    }
    label_words = {
        "rma_ref": "authorisation reference",
        "customer": "buyer name",
        "original_order": "original order",
        "item_sku": "article reference",
        "quantity": "counted quantity",
        "received_date": "date received",
        "currency": "currency",
    }
    for field in ("rma_ref", "customer", "original_order", "item_sku", "quantity",
                  "received_date", "currency"):
        label_word = label_words[field]
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this file; the summary, "
                               f"the handling log, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned file "
                               f"and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this file print different values for the "
                               f"{label_word} and the file states no precedence between them, "
                               f"so neither governs.")
        elif field == "rma_ref" and variant == "disambiguated":
            gold[field] = cell(case["rma_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["reason"] = cell(case["reason"], "derived:reason_from_note", case["note"])
    gold["disposition"] = cell(case["disposition"], "derived:disposition_from_reason", case["note"])
    credit_prov = "derived:credit_from_hundred_price" if derived_basis else "derived:credit_amount"
    gold["credit_amount"] = cell(case["credit_amount"], credit_prov, credit_source)
    gold["reason"] = gold["reason"]
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this returns authorisation, give the authorisation reference, the buyer, the original order, the article, the counted quantity, the ground recorded, the outcome recorded, the date the goods were received, the amount settled and its currency.",
        "From the returns file, report the authorisation reference and buyer, the original order and article, the counted quantity, the ground and the outcome, the received date, the amount settled and its currency.",
        "Read the merchandise authorisation and state the authorisation reference, the buyer, the original order, the article, the quantity counted, the ground recorded, the outcome recorded, the received date, the amount credited and its currency.",
    ]
    row = {
        "id": f"returns-{idx:06d}",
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
        "quantity": case["quantity"],
        "unit_price": case["unit_price"],
        "per_hundred": case["per_hundred"],
        "credit_amount": case["credit_amount"],
        "label_line": label_line,
        "case_ref": case["rma_ref"],
        "derived_basis": derived_basis,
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
    if "reason" in low or "disposition" in low:
        raise ValueError(f"{rid}: derived field name printed in document")
    for token in ("damaged", "wrong_item", "not_ordered", "late_delivery",
                  "quality_defect", "refund", "replace", "repair", "scrap", "unknown"):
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
        if field in ENUM_FIELDS:
            pass  # computed; the source line is checked above
        elif field == "credit_amount":
            if c["value"] != round(meta["quantity"] * meta["unit_price"], 2):
                raise ValueError(f"{rid}.{field}: credit does not recompute")
            if meta["derived_basis"]:
                if f"{meta['per_hundred']:.2f}" not in c["source"]:
                    raise ValueError(f"{rid}.{field}: derived credit source lacks the hundred-price figure")
            else:
                if f"{meta['unit_price']:.2f}" not in c["source"]:
                    raise ValueError(f"{rid}.{field}: credit source lacks the unit price")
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
        if row["gold"]["credit_amount"]["provenance"] != "derived:credit_from_hundred_price":
            raise ValueError(f"{rid}: derived variant lacks the hundred-price basis")
        dates_in_doc = re.findall(r"(?m)^\| (\d{4}-\d{2}-\d{2}) \| \d{2}:\d{2} \|", doc)
        if dates_in_doc == sorted(dates_in_doc):
            raise ValueError(f"{rid}: derived variant handling log is not shuffled")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["credit_amount"]["provenance"] != "derived:credit_amount":
            raise ValueError(f"{rid}: credit must use the plain rule in {variant}")
        if row["gold"]["quantity"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: counted quantity must be verbatim in {variant}")
    if variant == "disambiguated":
        c = row["gold"]["rma_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
        if row["gold"]["rma_ref"]["provenance"] != "verbatim":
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
    parser = argparse.ArgumentParser(description="Build returns training rows (merchandise authorisation).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/returns.jsonl")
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
