#!/usr/bin/env python3
"""Training-row builder: utility invoice audit, queue ``invoiceaudit``.

Rows follow the shared training contract::

    {"id", "queue": "invoiceaudit", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``invoice_ref`` (id), ``account`` (id), ``period`` (text),
``metered_kwh`` (number), ``billed_kwh`` (number), ``rate`` (number),
``amount`` (number), ``variance_kwh`` (derived number: billed_kwh less
metered_kwh), ``dispute`` (derived enum: none / query / escalated / unknown).
The difference is computed from the two quantities and the position is
concluded from the appendix tolerance rule; neither the difference nor the
position is ever printed as a labelled answer.  Variants cycle clean, derived,
conflict_resolved, conflict_unresolved, disambiguated, legible_control, absent,
illegible; the pair key is ``idx // 2`` (adjacent rows share one generated case
and one template).  Provenance maps to confidence exactly as in the other
builders: verbatim 0.97, derived:* 0.85, disambiguated:* 0.75, absent /
conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* IEC 62056 (DLMS/COSEM) -- https://webstore.iec.ch/publication/59526
  Borrowed: metered electricity travels as a register reading carrying an
  explicit unit, which is why this audit keeps the register reading beside the
  quantity it produced.
* Directive 2012/27/EU on energy efficiency --
  https://eur-lex.europa.eu/eli/dir/2012/27/oj
  Borrowed: the metered quantity is the reference for what a customer is
  charged, which is why the audit compares the billed quantity with the metered
  quantity rather than with an earlier bill.
* Ofgem billing and metering guidance --
  https://www.ofgem.gov.uk/energy-advice-households/your-energy-bill
  Borrowed: a supplier is expected to explain a charge from the metered record
  on request, which is why every figure in the summary is tied to the record
  that supplied it.

CLI: ``python train_builders/invoiceaudit.py --n 250 --out
train/invoiceaudit.jsonl --seed 20261212`` writes the JSONL corpus after a
grounding self-check.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

QUEUE = "invoiceaudit"
FIELDS = [
    "invoice_ref",
    "account",
    "period",
    "metered_kwh",
    "billed_kwh",
    "rate",
    "amount",
    "variance_kwh",
    "dispute",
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
ENUM_FIELDS = {"dispute"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
WITHIN_PCT = 1.0
QUERY_PCT = 5.0

PRECEDENCE_SENTENCE = (
    "Where the billing summary and the operator meter data extract disagree on "
    "the account number, the applied rate, or the amount payable, the operator "
    "meter data extract governs and the billing summary figure is retained only "
    "as a superseded summary entry."
)

SUPPLIERS = [
    "Northgate Energy Supply", "Aurora Power Trading", "Bluefield Utilities",
    "Caldervale Electricity", "Dunmere Power Company", "Eastmarsh Energy",
    "Fernwick Supply", "Granby Power", "Harrowmoor Utilities", "Irongate Energy",
    "Jarrowfield Supply", "Kelvin Power Trading", "Lowmoor Electricity",
    "Merrowgate Energy", "Nordan Power Company", "Oakhurst Utilities",
    "Penrhyn Energy Supply", "Quarryhill Power", "Redfen Electricity",
    "Stonebrook Energy", "Tarnfield Utilities", "Uplands Power Supply",
    "Valebrook Energy", "Westmere Electricity",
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
READ_NOTES = [
    "remote read from the meter, taken at the start of the reading day",
    "manual read at the cabinet by the field visit of the previous week",
    "read accepted from the meter's stored daily register",
    "read supplied by the customer from the display on the meter",
    "read taken after a supply interruption and checked against the log",
]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("letter", "numeral", "2"),
}
ABSENT_TARGETS = ["account", "amount", "invoice_ref"]
ILLEGIBLE_TARGETS = ["invoice_ref", "rate", "amount", "account"]
CONFLICT_TARGETS = ["rate", "amount", "account"]

INTRO = [
    "This audit brings together the supplier invoice raised for one electricity account and the operator's metered data for the same billing period, and it is filed behind the settlement record for that account.",
    "The account serves __SITE__ and the supply is invoiced by __SUPPLIER__ under a single contract held at the site.",
    "The audit is compiled when the account is settled, or when the customer asks how a charged quantity was reached.",
    "Each figure kept in the audit preserves the wording of the record that produced it, together with the period the figure belongs to.",
    "Nothing in the audit is estimated from an average or carried forward from an earlier period; every figure describes the period printed beside it.",
    "The two records are placed one above the other so that a reviewer can see, without turning a page, where a charged quantity and a metered quantity part company.",
    "A reader who wants to follow the money should read the billed quantity first and then the metered quantity, because the desk compares the two in that order.",
    "The audit covers one account only; quantities belonging to other accounts served from the same meter are filed under their own audits.",
    "The compiled copy is filed with the contract, the register download, and the payment record for the period.",
    "Where a record states a quantity in a unit other than the unit of the summary, the desk applies the conversion written in the appendix rather than rewriting the record.",
]
BILLING = [
    "The register readings in the download are cumulative totals from the meter and are kept in the order the meter produced them.",
    "A closing reading that is lower than the opening one means the register has turned over, and the desk notes this rather than treating it as an error.",
    "Charges are built from the billed quantity and the rate that applies to the account under the tariff held at the site.",
    "The tariff for this account is a single rate and does not split the day into priced periods, so one rate applies to the whole quantity.",
    "Where a meter has a second register, readings from the two registers are kept apart and are never added together.",
    "A reading taken by the customer from the display is accepted only when it agrees with the register download within the reading day.",
    "Standing charges and taxes sit outside the quantities compared here and are shown on the invoice but not in this audit.",
    "The desk does not smooth a reading to a round figure; the reading is transcribed exactly as the meter reported it.",
    "Where a reading is missing, the gap is left visible and is not filled from a neighbouring hour.",
    "The billed quantity is taken from the charge lines of the invoice and the metered quantity from the operator download, without mixing the two sources.",
]
INTEGRITY = [
    "Readings arrive from the meter over the automatic reading link and, less often, from a field visit or from the customer.",
    "The desk matches each reading to the account and the register it belongs to before the reading is added to this audit.",
    "A reading that cannot be matched with confidence is held aside and is not written into the audit until the matching question is settled.",
    "Duplicate readings of the same register at the same time are recognised and filed only once.",
    "Where two records describe the same quantity, the desk keeps the wording of the record that the appendix names as governing.",
    "Times are local to the site, so readings taken across a clock change are read with their dates rather than in clock order alone.",
    "The desk does not correct a doubtful reading from memory; the reading is queried and the answer is filed with the audit.",
    "The original records are retained behind the compiled audit so that any figure can be traced back to the record that supplied it.",
    "Corrections received after compilation are added as a further entry rather than written over an earlier line.",
    "The audit deliberately keeps an unsettled quantity visible, because a gap that has been smoothed away afterwards cannot be explained.",
]
AUDIT = [
    "The compiled audit is retained with the contract, the register download, and the payment record for the account.",
    "A reviewer can trace each figure in the summary back to the record named beside it in the tables that follow.",
    "Retention follows the desk normal period for billing records, after which the file passes to the archive store.",
    "Access to the file is limited to the billing desk, the operator's reading team, and auditors working on this account.",
    "Questions about this audit are sent to the desk that compiled it, quoting the document reference in the heading rather than a reading time.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact at the desk.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end.",
    "The arithmetic in the summary is checked against the two records before the audit is filed with the contract.",
    "Where a reported unit differs from the unit of the summary, the appendix records the conversion the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the account and the billing period from the summary when they question a charged quantity.",
    "A question about a charge should refer to the reading at which the quantity was produced, rather than only to the summary figure.",
    "Contacts for the operator's reading team are held in the desk directory and are not reproduced in this audit.",
    "The desk asks the reading team to report a missing reading as soon as the gap is noticed, rather than reconstructing it later.",
    "A charge that has been superseded by a corrected figure is marked as superseded rather than deleted from the copy of record.",
    "Estimates are not used to fill a missing quantity, rate, or period anywhere in this audit.",
    "Anyone filing a supplement should state the record and the period at which the supplemented figure was produced.",
    "The appendix that ends this audit states, in the desk own procedure, how the two quantities are compared and how a quantity in another unit is converted.",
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
    if field in ("metered_kwh", "billed_kwh", "variance_kwh"):
        return f"{value:.1f}"
    if field == "rate":
        return f"{value:.4f}"
    if field == "amount":
        return f"{value:.2f}"
    return str(value)


def _dispute(variance_kwh: float, metered_kwh: float) -> str:
    if metered_kwh <= 0:
        return "unknown"
    pct = abs(variance_kwh) / metered_kwh * 100.0
    if pct <= WITHIN_PCT:
        return "none"
    if pct <= QUERY_PCT:
        return "query"
    return "escalated"


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    supplier = rng.choice(SUPPLIERS)
    site = rng.choice(SITES)
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    invoice_ref = "INV-2026-" + "".join(block)
    account = "ACC-2026-" + "".join(rng.choice(digits) for _ in range(6))
    alt_tail = list(account[-6:])
    alt_tail[-1] = str((int(alt_tail[-1]) + 1) % 10)
    account_alt = account[:-6] + "".join(alt_tail)
    month = rng.randint(1, 12)
    last_day = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    period = f"2026-{month:02d}-01 to 2026-{month:02d}-{last_day:02d}"
    metered_kwh = round(rng.uniform(12000.0, 480000.0), 1)
    delta = rng.choice([0.004, -0.008, 0.021, -0.035, 0.081, -0.122])
    billed_kwh = round(metered_kwh * (1.0 + delta), 1)
    rate = round(rng.uniform(0.1200, 0.3400), 4)
    amount = round(billed_kwh * rate, 2)
    rate_alt = round(rate + rng.choice([0.0123, -0.0091, 0.0205]), 4)
    amount_alt = round(amount + rng.choice([-512.40, 348.75, 1020.00]), 2)
    metered_mwh = round(metered_kwh / 1000.0, 4)
    variance_kwh = round(billed_kwh - metered_kwh, 1)
    # Register readings: cumulative totals, distinct dates, chronological order.
    reg_dates = []
    day = 1
    for _ in range(4):
        reg_dates.append(datetime(2026, month, min(day, last_day)))
        day += rng.randint(3, 7)
    readings = []
    opening = round(metered_kwh * 3.0 + rng.uniform(0, 5000), 1)
    for i, d in enumerate(reg_dates):
        reading = round(opening + metered_kwh * (i + 1) / 4.0, 1)
        readings.append({
            "date": d.strftime("%Y-%m-%d"),
            "register": f"register {1 + (i % 2)} (import)",
            "reading": f"{reading:.1f}",
            "note": rng.choice(READ_NOTES),
        })
    return {
        "invoice_ref": invoice_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "account": account,
        "account_alt": account_alt,
        "period": period,
        "metered_kwh": metered_kwh,
        "metered_mwh": metered_mwh,
        "billed_kwh": billed_kwh,
        "rate": rate,
        "rate_alt": rate_alt,
        "amount": amount,
        "amount_alt": amount_alt,
        "variance_kwh": variance_kwh,
        "dispute": _dispute(variance_kwh, metered_kwh),
        "supplier": supplier,
        "site": site,
        "readings": readings,
        "doc_ref": f"AUD-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    text = " ".join(
        s.replace("__SUPPLIER__", case["supplier"]).replace("__SITE__", case["site"])
        for s in picked
    )
    return text


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — how this audit is read",
        "",
        "### A.1 Comparing the two quantities",
        "",
        "The desk places the billed quantity beside the metered quantity and works "
        "out the difference between them, taking the metered quantity as the basis "
        "for the comparison. The difference is judged as a share of the metered "
        "quantity:",
        "",
        "| Difference from the metered quantity | Action taken |",
        "| --- | --- |",
        "| no more than one per cent | the account is treated as within tolerance and the invoice passes without a question |",
        "| more than one per cent but no more than five per cent | the desk raises a question with the supplier before the account is paid |",
        "| more than five per cent | the desk refers the account to the settlement team for a formal adjustment |",
        "",
        "The share is worked out on the metered quantity, not on the billed "
        "quantity, and is not rounded before the band is chosen. A figure that "
        "cannot be compared because the metered quantity is not on file leaves the "
        "position open.",
        "",
        "### A.2 Units and money",
        "",
        "Energy is stated in kilowatt-hours in the summary. Where the register "
        "download or the invoice states a quantity in megawatt-hours, the desk "
        "converts at one megawatt-hour equals one thousand kilowatt-hours and does "
        "not alter the other figure. Money is stated in euros to two decimal "
        "places and a rate in euros per kilowatt-hour to four decimal places.",
        "",
        "### A.3 Sources in this audit",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the record named beside it. "
        "The register download is the operator's metered record for the account."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry in a scanned record cannot be read, the audit "
        "transcribes that entry as unreadable rather than estimating it from the "
        "surrounding lines. An estimated entry is never written into the summary "
        "or the register table. Readers who find an unreadable entry should ask "
        "the compiling desk for the original record.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard invoice font and are "
                "coded as a single reference string on the account label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["invoice_ref"].split("-")[-1]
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
    template = ["invoiceaudit-form-a", "invoiceaudit-memo-b", "invoiceaudit-extract-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7, case)
    billing = _para(doc_rng, BILLING, 7, case)
    integrity = _para(doc_rng, INTEGRITY, 7, case)
    audit = _para(doc_rng, AUDIT, 7, case)
    closing = _para(doc_rng, CLOSING, 5, case)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_unit = variant == "derived"

    SUMMARY_ORDER = ("invoice_ref", "account", "period", "metered_kwh", "billed_kwh", "rate", "amount")
    LABELS = {
        "invoice_ref": "Invoice reference",
        "account": "Account number",
        "period": "Billing period",
        "metered_kwh": "Metered quantity",
        "billed_kwh": "Billed quantity",
        "rate": "Applied rate",
        "amount": "Amount payable",
    }

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "invoice_ref":
            return case["invoice_ref"]
        if field == "account":
            return case["account_alt"] if conflict_target == "account" else case["account"]
        if field == "period":
            return case["period"]
        if field == "metered_kwh":
            if derived_unit:
                return f"{case['metered_mwh']:.4f} MWh"
            return f"{case['metered_kwh']:.1f} kWh"
        if field == "billed_kwh":
            return f"{case['billed_kwh']:.1f} kWh"
        if field == "rate":
            value = case["rate_alt"] if conflict_target == "rate" else case["rate"]
            return f"{value:.4f} EUR/kWh"
        if field == "amount":
            value = case["amount_alt"] if conflict_target == "amount" else case["amount"]
            return f"{value:.2f} EUR"
        raise ValueError(field)

    def label_value(field: str):
        label = LABELS[field]
        if field == "metered_kwh" and derived_unit:
            label = "Metered quantity (register download in MWh)"
        return label, shown_value(field)

    line_by_field: dict = {}

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            seg = {"invoice_ref": "Header", "account": "Header", "period": "Header",
                   "metered_kwh": "Register", "billed_kwh": "Charge",
                   "rate": "Tariff", "amount": "Charge"}
            meaning = {"invoice_ref": "invoice reference", "account": "account number",
                       "period": "billing period", "metered_kwh": "metered quantity",
                       "billed_kwh": "billed quantity", "rate": "applied rate",
                       "amount": "amount payable"}
            lines += ["| Line | Meaning | Entry |", "| --- | --- | --- |"]
            for field in SUMMARY_ORDER:
                _label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {seg[field]} | {meaning[field]} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
            lines.append(f"| — | supplying site | {case['site']} |")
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
            lines.append(f"| Supplying site | {case['site']} |")
        return lines

    def extract_table() -> list:
        rows = [
            ("invoice_ref", "| Header | invoice reference | " + case["invoice_ref"] + " |"),
            ("account", "| Header | account number | " + case["account"] + " |"),
            ("period", "| Header | billing period | " + case["period"] + " |"),
            ("metered_kwh", f"| Register | metered quantity | {case['metered_kwh']:.1f} kWh |"),
            ("billed_kwh", f"| Charge | billed quantity | {case['billed_kwh']:.1f} kWh |"),
            ("rate", f"| Tariff | applied rate | {case['rate']:.4f} EUR/kWh |"),
            ("amount", f"| Charge | amount payable | {case['amount']:.2f} EUR |"),
        ]
        lines = ["| Line | Meaning | Value in the download |", "| --- | --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__ext"] = line
        return lines

    ordered = list(reversed(case["readings"])) if derived_unit else list(case["readings"])
    register_lines = []
    for r in ordered:
        register_lines.append(f"| {r['date']} | {r['register']} | {r['reading']} | {r['note']} |")

    def register_table() -> list:
        head = ["| Reading date | Register | Reading (kWh) | Note |", "| --- | --- | --- | --- |"]
        return head + register_lines

    def control_table() -> list:
        first_date = case["readings"][0]["date"]
        compile_date = (datetime.strptime(first_date, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Compiled | {compile_date} by {compiler}, billing desk |",
            "| Pages | 4 including the appendix |",
            "| Records filed behind this audit | contract, register download, payment record |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Operator meter data extract", "",
                 "The operator download carried the following entries for the same "
                 "account and period; they are reproduced here exactly as received.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Account label", ""] + label_table() + [""]

    first_date = case["readings"][0]["date"]
    compile_date = (datetime.strptime(first_date, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    lines: list = []
    if template_idx == 0:
        lines += [f"# Utility invoice audit — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Billing summary" if conflict_target else "Invoice summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Register readings", "", register_table()[0], register_table()[1]] + register_table()[2:] + [""]
        lines += [billing, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Billing memorandum — account reconciliation", "",
            f"To: billing desk file ({case['doc_ref']})", "",
            f"From: {compiler}, billing desk", "",
            f"Date: {compile_date}", "",
            "Subject: comparison of the billed quantity with the metered quantity for the account below", "",
            intro, "", billing, "",
        ]
        title = "Billing summary" if conflict_target else "Account facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Register readings", ""] + register_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Meter data extract read against the supplier invoice — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Billing summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded invoice lines", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Register readings", ""] + register_table() + [""]
        lines += [billing, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__ext"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "account":
        alt_fmt = case["account_alt"]
    elif conflict_target == "rate":
        alt_fmt = _fmt("rate", case["rate_alt"])
    elif conflict_target == "amount":
        alt_fmt = _fmt("amount", case["amount_alt"])

    target_fmt = None
    if hide in ("account", "amount", "invoice_ref"):
        target_fmt = str(case[hide])
    if obscure in ("account", "amount", "invoice_ref", "rate"):
        target_fmt = _fmt(obscure, case[obscure])

    label_words = {
        "invoice_ref": "invoice reference",
        "account": "account number",
        "period": "billing period",
        "metered_kwh": "metered quantity",
        "billed_kwh": "billed quantity",
        "rate": "applied rate",
        "amount": "amount payable",
    }
    direct_values = {
        "invoice_ref": case["invoice_ref"],
        "account": case["account"],
        "period": case["period"],
        "metered_kwh": case["metered_kwh"],
        "billed_kwh": case["billed_kwh"],
        "rate": case["rate"],
        "amount": case["amount"],
    }
    for field in SUMMARY_ORDER:
        label_word = label_words[field]
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this audit; the summary, "
                               f"the register table, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned record "
                               f"and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two records in this audit print different values for the {label_word} "
                               f"and the audit states no precedence between them, so neither governs.")
        elif field == "metered_kwh" and derived_unit:
            gold[field] = cell(case["metered_kwh"], "derived:mwh_to_kwh", line_by_field[field])
        elif field == "invoice_ref" and variant == "disambiguated":
            gold[field] = cell(case["invoice_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    comparison_line = governing_line("billed_kwh")
    gold["variance_kwh"] = cell(case["variance_kwh"], "derived:variance", comparison_line)
    gold["dispute"] = cell(case["dispute"], "derived:dispute", comparison_line)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this utility invoice audit, give the invoice reference, the account, the billing period, the metered and billed quantities in kilowatt-hours, the applied rate, the amount payable, the difference between the two quantities in kilowatt-hours, and how the account stands after the comparison.",
        "From the invoice audit, report the invoice reference and account, the period billed, the quantity metered and the quantity billed in kilowatt-hours, the rate and the amount payable, the difference between the billed and metered quantities, and the position the desk takes on the account.",
        "Read the invoice reconciliation and state the invoice reference, account and period, the metered and billed quantities in kilowatt-hours, the rate and the amount payable, the difference between the two quantities, and how the account is treated.",
    ]
    row = {
        "id": f"invoiceaudit-{idx:06d}",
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
        "metered_mwh": case["metered_mwh"],
        "metered_kwh": case["metered_kwh"],
        "billed_kwh": case["billed_kwh"],
        "variance_kwh": case["variance_kwh"],
        "label_line": label_line,
        "case_ref": case["invoice_ref"],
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
    for banned in ("dispute", "variance", "escalat"):
        if banned in low:
            raise ValueError(f"{rid}: derived field name/token {banned!r} printed in document")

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
            pass  # computed; grounded by the appendix rule, not a literal substring
        elif field == "metered_kwh" and meta["derived_unit"]:
            if f"{meta['metered_mwh']:.4f} MWh" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived quantity source lacks the MWh figure")
            if c["value"] != round(meta["metered_mwh"] * 1000.0, 1):
                raise ValueError(f"{rid}.{field}: derived quantity does not recompute")
        elif field == "variance_kwh":
            if c["value"] != round(meta["billed_kwh"] - meta["metered_kwh"], 1):
                raise ValueError(f"{rid}.{field}: difference does not recompute")
            if _fmt(field, c["value"]) in doc:
                raise ValueError(f"{rid}.{field}: derived difference printed in document")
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
        if row["gold"]["metered_kwh"]["provenance"] != "derived:mwh_to_kwh":
            raise ValueError(f"{rid}: derived variant lacks the megawatt-hour conversion")
        dates_in_doc = re.findall(r"(?m)^\| (\d{4}-\d{2}-\d{2}) \|", doc)
        if dates_in_doc == sorted(dates_in_doc):
            raise ValueError(f"{rid}: derived variant register table is not shuffled")
    if variant == "disambiguated":
        c = row["gold"]["invoice_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        c = row["gold"]["invoice_ref"]
        if c["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control reference must be verbatim")
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["metered_kwh"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: metered quantity must be verbatim in {variant}")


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
    parser = argparse.ArgumentParser(description="Build invoiceaudit training rows (utility invoice audit).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/invoiceaudit.jsonl")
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
