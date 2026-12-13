#!/usr/bin/env python3
"""Training-row builder: supplier claim, queue ``supplierclaim``.

Rows follow the shared training contract::

    {"id", "queue": "supplierclaim", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``claim_ref`` (id), ``supplier`` (name), ``part`` (part number),
``po_ref`` (purchase-order id), ``quantity`` (number), ``defect_class`` (derived
enum: dimensional / cosmetic / functional / documentary), ``disposition`` (derived
enum: return_to_supplier / rework / scrap / credit_note), ``claim_date`` (date), and
``value`` (number).  The two derived enums are read from the classification
wording under the appendix rule and are never printed as a labelled answer; the
claim value is the quantity times the unit price and, in the derived twin, is
computed from those two figures rather than printed.  Variants cycle clean,
derived, conflict_resolved, conflict_unresolved, disambiguated, legible_control,
absent, illegible; the pair key is ``idx // 2`` (adjacent rows share one generated
case and one template).  Provenance maps to confidence exactly as in the other
builders: verbatim 0.97, derived:* 0.85, disambiguated:* 0.75, absent /
conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* ISO 9001 Quality management systems -- https://www.iso.org/standard/62085.html
  Borrowed: a nonconforming output is recorded together with how it was dealt
  with, which is why the defect wording and the disposition here are separate
  entries on the same record.
* ISO 10007 Quality management, configuration management guidance --
  https://www.iso.org/standard/70400.html
  Borrowed: a finding travels with the identifier of the item and of the exchange
  it belongs to, which is why the claim reference and the order reference travel
  together.
* EN 10204 Metallic products, types of inspection documents --
  https://www.en-standard.eu/bs-en-10204-metallic-products-types-of-inspection-documents/
  Borrowed: the documents that accompany a lot state what was found, which is why
  the classification here is read from the accompanying paperwork wording.

CLI: ``python train_builders/supplierclaim.py --n 250 --out
train/supplierclaim.jsonl --seed 20261212`` writes the JSONL corpus after a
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

QUEUE = "supplierclaim"
FIELDS = [
    "claim_ref",
    "supplier",
    "part",
    "po_ref",
    "quantity",
    "defect_class",
    "disposition",
    "claim_date",
    "value",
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
ENUM_FIELDS = {"defect_class", "disposition"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
NUMERIC_FIELDS = {"value"}

PRECEDENCE_SENTENCE = (
    "Where the desk note and the supplier-portal extract disagree on the part "
    "number, the supplier, or the purchase-order reference, the supplier-portal "
    "extract governs and the desk-note entry is retained only as a superseded "
    "entry."
)

SUPPLIERS = [
    "Nordwerk GmbH", "Castellan Metals", "Voss Polymer AG", "Pemberton Fasteners",
    "Halden Optics BV", "Kerekes Gears Kft", "Drayton Alloys Ltd", "Merkur Werke",
    "Sobral Plastics SA", "Inverness Bearings", "Kalla Precision Oy", "Vantelli SRL",
    "Ravenna Castings", "Hokkaido Seals KK", "Larsen Hydraulics", "Orsini Forgings",
    "Pellman Coatings", "Quillon Tooling", "Rautenbach Motors", "Santon Springs",
    "Trieste Valves", "Umlaut Composites", "Vestergo Glass", "Wolfsberg Fasteners",
]
PARTS = [
    "BRK-4471", "GD-9920", "SH-2210", "FLG-3390", "RNG-1120", "PMP-7788",
    "VLV-2044", "BLT-6612", "BRG-5051", "HSG-3345", "CVR-8812", "SPR-1102",
    "PLT-4409", "SEAL-2233", "GKT-7781", "ROD-5560", "PST-3312", "CLP-9908",
    "BUSH-4411", "CRC-8823", "KEY-1190", "WASH-3305", "NUT-7720", "SCR-2298",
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
DEFECT = {
    "dimensional": "Go/no-go gauging showed the feature sitting outside the drawing limits",
    "cosmetic": "The finish on the visible face was marked and did not meet the appearance spec",
    "functional": "The assembly would not perform its task when it was fitted for trial",
    "documentary": "The paperwork or the label travelling with the lot was wrong",
}
DISPO = {
    "return_to_supplier": "The lot was set aside to go back to the supplier",
    "rework": "The lot was put right on site to bring it within limits",
    "scrap": "The lot was written off and discarded",
    "credit_note": "The supplier issued a credit against the lot",
}
ABSENT_TARGETS = ["part", "supplier", "claim_ref"]
ILLEGIBLE_TARGETS = ["claim_ref", "part", "supplier"]
CONFLICT_TARGETS = ["po_ref", "part", "supplier"]

INTRO = [
    "This record gathers the entries filed for one claim raised against a single supplied lot, and it is kept behind the part history sheet.",
    "The desk keeps the record in the wording reported by goods-in and the buyer, without smoothing over an entry that was unclear when it was first written.",
    "Every claim is opened with a claim reference that stays with the record from the moment the lot was quarantined until the claim is settled.",
    "The record is compiled from the goods-in log, the buyer notes, and the extract taken from the supplier portal of record.",
    "Nothing in the record is filled in from a price list or a forecast; each entry describes a lot or a finding that someone reported as already inspected.",
    "The summary at the front of the record repeats the identifiers carried on the goods-in sheet that travelled with the lot.",
    "A reader who wants to follow a claim should read the notes in date order, because the record keeps the whole sequence and not only the last note.",
    "The record covers one claim on one lot; claims raised on neighbouring lots in the same delivery are filed under their own references.",
    "Where the goods-in clerk and the supplier portal wrote the same fact in different ways, the record keeps both entries and states which of them governs.",
    "The record is written so that an auditor can trace every figure in the summary to the entry named beside it.",
    "A claim may be raised by goods-in, by a line inspector, or by the buyer after a production report, and the record does not rank the author above the finding.",
    "The desk compiles the record once a claim has been raised and adds later notes in sequence while the claim is still open.",
]
HANDLING = [
    "Claims are raised by goods-in at the inspection bench, by a line inspector on a paper sheet, or by the buyer from a production report.",
    "A claim carries the part number, the quantity claimed, and the purchase order the lot arrived against.",
    "When a claim is raised, goods-in writes what was found and what is to be done with the lot before the lot leaves the quarantine area.",
    "The buyer records a note when a claim is not settled with the supplier within the round, so an open claim stays visible.",
    "A lot is not taken into stock until goods-in has cleared it and written the lot showing the claim reference.",
    "The quantity is counted at the bench and is entered separately from the price, so a miscount does not hide a mispriced lot.",
    "Where a claim covers part of a delivery, only the affected quantity is claimed and the rest of the delivery is taken into stock.",
    "If goods-in cannot say what was wrong with a lot, that fact is written as a note rather than left as a silence in the sequence.",
    "A claim that repeats on the same part is filed under its own reference so that the pattern can be seen across deliveries.",
    "A temporary sort that keeps a lot in quarantine is written down as a sort, with its own note, and is not confused with the way the lot is to be dealt with.",
    "A claim raised against a substitute part is linked to the part it replaced, and the link is filed with the record.",
    "The buyer and goods-in use the same part number, so a claim is filed under the number printed on the delivery paperwork.",
]
INTEGRITY = [
    "Notes reach the desk from the goods-in bench, from paper sheets collected at the end of a shift, and from the supplier portal of record.",
    "The desk matches each note to the claim it belongs to before the note is added to this record.",
    "A note that cannot be matched with confidence is held in a separate queue and is not written here until the matching question is settled.",
    "Duplicate notes for the same finding are recognised by their date and their author and are filed only once.",
    "Where two notes describe the same fact, the record keeps the wording sent from the supplier portal of record.",
    "A doubtful part number is queried with the buyer rather than corrected from memory, and the answer is filed with the record.",
    "The original sheets are kept behind the compiled record so that any note can be traced back to the sheet that supplied it.",
    "Corrections received after compilation are added as a further note in sequence rather than written over an earlier line.",
    "The record deliberately keeps an unsettled claim visible, because a gap that has been smoothed away afterwards cannot be investigated.",
    "Dates are read from the goods-in sheets as local dates, so two notes written on the same shift are ordered by their date.",
    "A goods-in sheet that arrives unsigned is queried with the inspector before its notes are taken into the sequence.",
    "The desk does not merge two claims on the same part; a repeat claim is given its own reference and its own record.",
]
AUDIT = [
    "The compiled record is retained with the part history sheet and the goods-in sheets for the delivery.",
    "Retention follows the desk normal period for purchase records, after which the file passes to the archive store.",
    "Access to the file is limited to the goods-in desk, the buyers named on the claim, and auditors working on this supplier.",
    "Queries about this record are sent to the desk that compiled it, quoting the reference in the heading.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "No note is removed from the filed copy after compilation; later information is added as a supplement at the end of the sequence.",
    "The arithmetic in the summary is checked against the goods-in sheet before the record is filed.",
    "Where a price is quoted in a different currency, the appendix records the rule the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
    "A reviewer can follow the appendix and the notes together to confirm how the governing entry was chosen.",
    "The record is held for the same period as the part history it belongs to, so a query years later is answered from the same file.",
    "An auditor who finds a mismatch between the summary and a note should quote both, and the desk will correct compilation rather than the note.",
]
CLOSING = [
    "Readers should quote the part number and the claim date from the notes when they raise a query about a particular claim.",
    "A question about the amount claimed should refer to the note that records the quantity and the price agreed for the part.",
    "Buyer contacts for the suppliers named on the claim are held in the desk directory and are not reproduced in this record.",
    "The desk asks goods-in to report an unrecorded finding as soon as it is noticed, rather than reconstructing the note afterwards.",
    "Estimates are not used to fill a missing part number, quantity, or purchase order anywhere in this record.",
    "Quoted prices from live enquiries are kept in the buying file and are not mixed with the reported entries written here.",
    "Anyone filing a supplement should state the part and the date at which the supplemented note was written.",
    "The appendix that ends this record states, in the desk own procedure, how a claim is classified and how the amount is computed.",
    "An inspector who cannot read a printed note should ask the desk for the original rather than guessing the wording.",
    "The record is filed when the compilation round ends; a later note is added in sequence and never written over an earlier line.",
    "A claim that is still open when the record is filed is not brought to an invented settlement; the sequence simply stops where it stops.",
    "The desk keeps one record per claim, so a reader looking for the history of a part should gather the records filed under that part number.",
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
        return f"{value:.2f}"
    return str(value)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    supplier = rng.choice(SUPPLIERS)
    supplier_alt = rng.choice([s for s in SUPPLIERS if s != supplier])
    part = rng.choice(PARTS)
    part_alt = rng.choice([p for p in PARTS if p != part])
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    claim_ref = "CLM-2026-" + "".join(block)
    alt_first = rng.choice([d for d in digits if d != block[0]])
    claim_ref_alt = "CLM-2026-" + "".join([alt_first] + block[1:])
    po_ref = "PO-2026-" + "".join(rng.choice(digits) for _ in range(5))
    po_digits = list(po_ref.split("-")[-1])
    po_alt_at = rng.randrange(5)
    po_digits[po_alt_at] = rng.choice([d for d in digits if d != po_digits[po_alt_at]])
    po_ref_alt = "PO-2026-" + "".join(po_digits)
    quantity = rng.randint(1, 500)
    unit_price = round(rng.uniform(0.5, 250.0), 2)
    value = round(quantity * unit_price, 2)
    defect_class = rng.choice(["dimensional", "cosmetic", "functional", "documentary"])
    disposition = rng.choice(["return_to_supplier", "rework", "scrap", "credit_note"])
    received = datetime(2026, rng.randint(1, 10), rng.randint(1, 27))
    claim_date = received + timedelta(days=rng.randint(0, 21))
    return {
        "claim_ref": claim_ref,
        "claim_ref_alt": claim_ref_alt,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "supplier": supplier,
        "supplier_alt": supplier_alt,
        "part": part,
        "part_alt": part_alt,
        "po_ref": po_ref,
        "po_ref_alt": po_ref_alt,
        "quantity": quantity,
        "unit_price": unit_price,
        "value": value,
        "defect_class": defect_class,
        "disposition": disposition,
        "received": received.strftime("%Y-%m-%d"),
        "claim_date": claim_date.strftime("%Y-%m-%d"),
        "doc_ref": f"SCL-2026-{rng.randint(10000, 99999)}",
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
        "note and the supplier-portal extract of record both describe the same claim, and "
        "where they differ the desk keeps the portal wording as the governing entry and "
        "files the desk-note wording as a superseded entry.",
        "",
        "### A.2 How a claim is classified",
        "",
        "The class of the finding is read from the wording the inspector used for what was "
        "wrong, and the way the lot was dealt with is read from the wording used for the "
        "action taken. The two tables below fix the reading.",
        "",
        "| Wording used in the report | Class recorded |",
        "| --- | --- |",
        "| the feature sat outside the drawing limits | a size or fit finding |",
        "| the visible face was marked, against the appearance spec | an appearance finding |",
        "| the assembly would not perform its task | a performance finding |",
        "| the paperwork or the label with the lot was wrong | a paperwork finding |",
        "",
        "| Wording used in the report | Outcome recorded |",
        "| --- | --- |",
        "| the lot was set aside to go back to the supplier | sent back to the supplier |",
        "| the lot was put right on site to bring it within limits | set right on site |",
        "| the lot was written off and discarded | written off |",
        "| the supplier issued a credit against the lot | settled by a note of credit |",
        "",
        "### A.3 How the amount claimed is recorded",
        "",
        "The summary records the amount claimed as a number with two decimal places. Where "
        "the goods-in sheet states that amount directly, it is reported as stated. Where it "
        "does not, the desk multiplies the quantity claimed by the unit price agreed for the "
        "part and rounds the product to two decimal places; no other figure is used for the "
        "amount claimed.",
        "",
        "### A.4 Sources in this record",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. "
        "The notes are the compiled sequence of goods-in and buyer entries."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry on a collected goods-in sheet cannot be read, the record "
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
                "are coded as a single reference string on the goods-in sheet. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["claim_ref"].split("-")[-1]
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
    template = ["supplier-claim-a", "supplier-memo-b", "supplier-extract-c"][template_idx]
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
    derived_value = variant == "derived"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "claim_ref":
            return case["claim_ref_alt"] if conflict_target == "claim_ref" else case["claim_ref"]
        if field == "supplier":
            return case["supplier_alt"] if conflict_target == "supplier" else case["supplier"]
        if field == "part":
            return case["part_alt"] if conflict_target == "part" else case["part"]
        if field == "po_ref":
            return case["po_ref_alt"] if conflict_target == "po_ref" else case["po_ref"]
        if field == "quantity":
            return str(case["quantity"])
        if field == "claim_date":
            return case["claim_date"]
        if field == "value":
            return f"{case['value']:.2f}"
        raise ValueError(field)

    labels = {
        "claim_ref": "Claim reference",
        "supplier": "Supplier",
        "part": "Part number",
        "po_ref": "Purchase order",
        "quantity": "Quantity claimed",
        "claim_date": "Claim date",
        "value": "Amount claimed",
    }

    line_by_field: dict = {}

    def summary_table() -> list:
        lines = ["| Field | Entry |", "| --- | --- |"]
        for field in ("claim_ref", "supplier", "part", "po_ref", "quantity"):
            value = shown_value(field)
            if value is None:
                continue
            line = f"| {labels[field]} | {value} |"
            lines.append(line)
            if conflict_target != field and obscure != field and hide != field:
                line_by_field[field] = line
        if derived_value:
            unit_line = f"| Unit price agreed | {case['unit_price']:.2f} |"
            lines.append(unit_line)
            line_by_field["__unit_price"] = unit_line
        else:
            value = shown_value("value")
            if value is not None:
                line = f"| {labels['value']} | {value} |"
                lines.append(line)
                if conflict_target != "value" and obscure != "value" and hide != "value":
                    line_by_field["value"] = line
        claim_date_line = f"| {labels['claim_date']} | {case['claim_date']} |"
        lines.append(claim_date_line)
        if conflict_target != "claim_date" and obscure != "claim_date" and hide != "claim_date":
            line_by_field["claim_date"] = claim_date_line
        return lines

    def extract_table() -> list:
        rows = [
            ("claim_ref", f"| Claim reference | {case['claim_ref']} |"),
            ("supplier", f"| Supplier | {case['supplier']} |"),
            ("part", f"| Part number | {case['part']} |"),
            ("po_ref", f"| Purchase order | {case['po_ref']} |"),
        ]
        lines = ["| Portal record field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__sys"] = line
        return lines

    def classification_table() -> list:
        finding_line = f"| Reported finding | {DEFECT[case['defect_class']]}. |"
        action_line = f"| Handling agreed | {DISPO[case['disposition']]}. |"
        line_by_field["__finding"] = finding_line
        line_by_field["__action"] = action_line
        return ["| Classification input | Entry |", "| --- | --- |", finding_line, action_line]

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Compiled | {case['claim_date']} by {compiler}, goods-in desk |",
            "| Pages | 3 including the appendix |",
            "| Sources filed behind this record | goods-in log, buyer notes, supplier-portal extract |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Supplier-portal extract", "",
                 "The supplier portal transmitted the following entries for the same "
                 "claim; they are reproduced here exactly as recorded.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Goods-in label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Supplier claim — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Desk note" if conflict_target else "Claim detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Supplier claim memorandum — one claim against one lot", "",
            f"To: goods-in desk file ({case['doc_ref']})", "",
            f"From: {compiler}, goods-in desk", "",
            f"Date: {case['claim_date']}", "",
            "Subject: record of the claim described below", "",
            intro, "", handling, "",
        ]
        title = "Desk note" if conflict_target else "Claim detail"
        lines += [f"## {title}", ""] + summary_table() + [""]
        if conflict_target is not None:
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Classification inputs", ""] + classification_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Supplier-portal claim extract — {case['doc_ref']}", "", intro, ""]
        title = "Desk note" if conflict_target else "Claim detail"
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
    if conflict_target == "supplier":
        alt_fmt = case["supplier_alt"]
    elif conflict_target == "part":
        alt_fmt = case["part_alt"]
    elif conflict_target == "po_ref":
        alt_fmt = case["po_ref_alt"]

    target_fmt = None
    if hide in ("supplier",) or obscure in ("supplier",):
        target_fmt = case["supplier"]
    elif hide == "part" or obscure == "part":
        target_fmt = case["part"]
    elif hide == "claim_ref" or obscure == "claim_ref":
        target_fmt = case["claim_ref"]

    direct_values = {
        "claim_ref": case["claim_ref"],
        "supplier": case["supplier"],
        "part": case["part"],
        "po_ref": case["po_ref"],
        "quantity": case["quantity"],
        "claim_date": case["claim_date"],
        "value": case["value"],
    }
    label_word = {
        "claim_ref": "claim reference",
        "supplier": "supplier name",
        "part": "part number",
        "po_ref": "purchase-order reference",
        "quantity": "quantity",
        "claim_date": "claim date",
        "value": "amount claimed",
    }
    for field in ("claim_ref", "supplier", "part", "po_ref", "quantity", "claim_date", "value"):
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
        elif field == "value" and derived_value:
            gold[field] = cell(case["value"], "derived:qty_times_price",
                               line_by_field["quantity"] + "\n" + line_by_field["__unit_price"])
        elif field == "claim_ref" and variant == "disambiguated":
            gold[field] = cell(case["claim_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["defect_class"] = cell(case["defect_class"], "derived:class_from_finding", line_by_field["__finding"])
    gold["disposition"] = cell(case["disposition"], "derived:outcome_from_action", line_by_field["__action"])
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this supplier claim, give the claim reference, the supplier and part, the purchase-order reference, the quantity claimed and the claim date, how the finding is classified and how the lot was dealt with, and the amount claimed.",
        "From the supplier claim record, report the claim reference and the supplier, the part number and purchase order, the quantity claimed and its date, the class of the finding and the action taken, and the amount claimed.",
        "Read the supplier claim and state the claim reference, the supplier, the part, the purchase order, the quantity claimed, the class of the finding and how the lot was dealt with, the claim date, and the amount claimed.",
    ]
    row = {
        "id": f"supplierclaim-{idx:06d}",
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
        "value": case["value"],
        "derived_value": derived_value,
        "label_line": label_line,
        "case_ref": case["claim_ref"],
    }
    return row, meta


def build_row(idx: int, seed: int = 20261212) -> dict:
    row, _meta = _render(idx, seed)
    return row


FORBIDDEN_WORDS = [
    "dimensional", "cosmetic", "functional", "documentary",
    "return_to_supplier", "rework", "scrap", "credit_note",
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
    for name in ("defect_class", "disposition"):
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
        elif field == "value" and meta["derived_value"]:
            if str(meta["quantity"]) not in c["source"] or f"{meta['unit_price']:.2f}" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived amount source lacks quantity or unit price")
            if c["value"] != round(meta["quantity"] * meta["unit_price"], 2):
                raise ValueError(f"{rid}.{field}: derived amount does not recompute")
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
        if row["gold"]["value"]["provenance"] != "derived:qty_times_price":
            raise ValueError(f"{rid}: derived variant lacks the amount computation")
        if f"{meta['value']:.2f}" in doc:
            raise ValueError(f"{rid}: derived amount printed next to its label")
    if variant == "disambiguated":
        c = row["gold"]["claim_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        if row["gold"]["claim_ref"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control reference must be verbatim")
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["value"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: amount must be verbatim in {variant}")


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
    parser = argparse.ArgumentParser(description="Build supplier-claim training rows (claim record).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/supplierclaim.jsonl")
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
