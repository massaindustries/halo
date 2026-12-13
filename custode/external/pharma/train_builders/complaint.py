#!/usr/bin/env python3
"""Training-row builder: customer complaint intake, queue ``complaint``.

Rows follow the shared training contract::

    {"id", "queue": "complaint", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``complaint_ref`` (id), ``product`` (text), ``batch`` (code),
``category`` (text; read from the stated nature in the derived variant),
``severity`` (derived enum: critical / major / minor / unknown),
``reported_date`` (date), ``investigation`` (derived enum: confirmed /
unconfirmed / unknown), ``capa_ref`` (code).  The two enums are computed from
what the intake note says was affected and from the enquiry outcome by the
appendix rules and are never printed as labelled answers.  Variants cycle
clean, derived, conflict_resolved, conflict_unresolved, disambiguated,
legible_control, absent, illegible; the pair key is ``idx // 2`` (adjacent rows
share one generated case and one template).  Provenance maps to confidence
exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* ICH Q10 Pharmaceutical Quality System --
  https://database.ich.org/sites/default/files/Q10%20Guideline.pdf
  Borrowed: a complaint is handled under a documented procedure whose record
  names the product, the batch, the reported matter and the corrective action.
* EU GMP Chapter 8 (Complaints, Quality Defects and Product Recalls) --
  https://health.ec.europa.eu/system/files/2016-11/chapter_8_0.pdf
  Borrowed: a defect report is assessed for what it affects, and the assessment
  decides how the matter is followed up.

CLI: ``python train_builders/complaint.py --n 250 --out train/complaint.jsonl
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

QUEUE = "complaint"
FIELDS = [
    "complaint_ref",
    "product",
    "batch",
    "category",
    "severity",
    "reported_date",
    "investigation",
    "capa_ref",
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
ENUM_FIELDS = {"severity", "investigation"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the intake record and the quality-assurance register extract "
    "disagree on the product, the batch, or the category, the quality-assurance "
    "register extract governs and the intake figure is retained only as a "
    "superseded intake entry."
)

PRODUCTS = [
    "Amoxicillin 500 mg capsules",
    "Paracetamol 500 mg tablets",
    "Metformin 850 mg tablets",
    "Salbutamol 100 mcg inhaler",
    "Ibuprofen 400 mg tablets",
    "Omeprazole 20 mg capsules",
    "Atorvastatin 20 mg tablets",
    "Ceftriaxone 1 g powder for injection",
    "Insulin glargine 100 units/mL solution",
    "Latanoprost 50 mcg/mL eye drops",
]
CATEGORIES = [
    "product quality",
    "packaging",
    "labelling",
    "documentation",
    "clinical safety",
]
NATURE = {
    "product quality": "the report concerns the substance in the pack and whether it met its test",
    "packaging": "the report concerns the container, its closure or the carton",
    "labelling": "the report concerns wording printed on the pack",
    "documentation": "the report concerns a certificate or leaflet supplied with the pack",
    "clinical safety": "the report concerns an effect observed in a person",
}
IMPACT = [
    ("the pack reached a person before the defect was found", "critical"),
    ("the sterility of the batch was in question", "critical"),
    ("the strength of the dose was in question", "critical"),
    ("a measured quality attribute of the batch fell outside its test", "major"),
    ("a quality attribute of the batch did not meet its specification", "major"),
    ("only the appearance of the pack was affected", "minor"),
    ("only the printed text on the carton was uneven", "minor"),
    ("the intake record does not say what was affected", "unknown"),
]
OUTCOME = [
    ("the enquiry established a cause for the defect", "confirmed"),
    ("the enquiry traced the defect to a changeover on the line", "confirmed"),
    ("the enquiry examined the matter and established no cause", "unconfirmed"),
    ("the matter was not taken up", "unconfirmed"),
    ("no enquiry outcome is recorded", "unknown"),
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
ABSENT_TARGETS = ["product", "batch", "capa_ref"]
ILLEGIBLE_TARGETS = ["product", "batch", "capa_ref", "reported_date"]
CONFLICT_TARGETS = ["product", "batch", "category"]

LABELS = {
    "complaint_ref": "Complaint reference",
    "product": "Product",
    "batch": "Batch",
    "category": "Category",
    "reported_date": "Date reported",
    "capa_ref": "Corrective reference",
}

INTRO = [
    "This file gathers the intake record for one customer complaint, together with the note kept by the quality desk that handled it and the register entry raised beside it.",
    "The complaint is logged when a customer reports something about a pack they received, and the desk keeps the customer wording together with its own note.",
    "Every figure in the intake summary is accompanied by the source from which the desk took it, and the tables below name that source.",
    "The product and the batch are recorded as the customer gave them, and the desk does not correct a customer wording of a pack code.",
    "The category travels with the complaint from the intake log and is never guessed from the tone of the customer letter.",
    "The desk compiles this file when the complaint closes or when an auditor asks to see the record behind a batch decision.",
    "Nothing in this file is inferred from a similar complaint about another batch; every entry describes a report the customer actually made.",
    "Where the intake record and the register record different figures for the same complaint, the record that governs is named in the appendix.",
    "The complaint reference is written in full on the intake record so that a reviewer does not have to resolve a shortened ticket code.",
    "The file covers one complaint only; reports about other packs made on the same day are filed separately.",
]
HANDLING = [
    "The customer wording is copied into the file as received, and the note beside it records what was done next without rewriting the customer account.",
    "A pack that is returned is examined at the bench before the note is written, and the examination is described in words rather than summarised as a conclusion.",
    "The batch code on the returned pack is read from the pack itself, not from the customer letter, and any difference is written down rather than reconciled silently.",
    "The desk records the date the customer made the report, not the date the report was opened by the desk.",
    "Where the customer sent a photograph, the photograph is retained behind the file and the note says so, but the photograph is not the record of the defect.",
    "The person who examined the pack signs the note, and that name is carried into the register entry for the same complaint.",
    "The desk does not round a batch code or shorten a reference; both are transcribed to the character.",
    "Handling and transport notes are copied from the customer account and are not rewritten by the desk.",
    "Where a sample was tested to examine the report, the test record is attached and the note refers to it rather than repeating the numbers.",
    "A complaint that the desk could not match to a batch is held aside and is not written into this file until the matching question is settled.",
]
INTEGRITY = [
    "Intake records arrive as signed notes and are added to this collection without editing by the desk.",
    "The desk matches each note to the complaint it names before the note is filed.",
    "A note that cannot be matched with confidence to a complaint is held aside and is not written into this file until the matching question is settled.",
    "Where a customer sends a correction, both the original and the correction are kept and the correction is noted rather than overwriting the earlier file.",
    "The intake record and the register entry are kept together so that any figure can be traced to the document that supplied it.",
    "A doubtful batch code is queried with the customer or the warehouse rather than silently corrected by the desk.",
    "Dates are given as the customer reported them, and the desk does not shift them to its own local calendar.",
    "The original signed note is retained behind the compiled copy so that any entry can be traced back to the desk that wrote it.",
    "A missing note is reported as missing and is not reconstructed from a similar complaint.",
    "The desk keeps an incomplete record visible, because a gap that has been smoothed away cannot later be examined.",
]
AUDIT = [
    "The compiled file is retained with the intake record and the register entry that surround the complaint.",
    "A reviewer can trace every figure in the summary back to the document named beside it in the tables.",
    "Retention follows the desk normal period for quality records, after which the file moves to the archive store.",
    "Access to the file is limited to the quality desk, the warehouse that held the batch, and auditors working on the product.",
    "Queries about this file are sent to the desk that compiled it, quoting the file reference in the heading.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end.",
    "The figure in the summary is checked against the intake record before the file is closed.",
    "Where a reported unit differs from the unit used in the summary, the appendix records the conversion the desk applies.",
    "Copies printed for the warehouse are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the complaint reference and the date of the report when they raise a query about a particular pack.",
    "A query about a pack that was reported as affected should refer to the note for that complaint, not only to a register line.",
    "Contacts for the customers named in this file are held in the desk directory and are not reproduced here.",
    "The desk asks the customer to report a missing batch code as soon as the gap is noticed, rather than reconstructing the entry later.",
    "Estimates are not used to fill a missing code, date, or category anywhere in this file.",
    "Anyone filing a supplement should state the date and the complaint to which the supplemented entry belongs.",
    "The appendix that ends this file states, in the desk own procedure, how the category is read from the nature of the report and how the band is read from what was affected.",
    "The complaint reference on the intake record is the reference of record; a shortened ticket code used in daily work is not carried into this file.",
    "Where the intake record and the register differ, the reader is directed to the appendix rather than left to choose between them.",
    "A report about a pack that was never returned is handled on the customer account alone, and the note says plainly that no pack was examined.",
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
    return str(value)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    product = rng.choice(PRODUCTS)
    product_alt = rng.choice([p for p in PRODUCTS if p != product])
    digits = "0123456789"
    batch = "B" + "".join(rng.choice(digits) for _ in range(6))
    batch_alt = "B" + "".join(rng.choice(digits) for _ in range(6))
    if batch_alt == batch:
        batch_alt = "B" + "".join(rng.choice(digits) for _ in range(6))
    category = rng.choice(CATEGORIES)
    category_alt = rng.choice([c for c in CATEGORIES if c != category])
    impact_phrase, severity = rng.choice(IMPACT)
    outcome_phrase, investigation = rng.choice(OUTCOME)
    ambig_char = rng.choice(list(AMBIG_KIND))
    block = [rng.choice(digits), ambig_char, rng.choice(digits),
             rng.choice(digits), rng.choice(digits)]
    complaint_ref = "CMP-2026-" + "".join(block)
    capa_ref = "CAP-2026-" + "".join(block)
    reported = datetime(2026, rng.randint(1, 11), rng.randint(1, 28),
                        rng.choice([8, 9, 10, 11, 13, 14]), rng.choice([5, 20, 35, 50]))
    reported_alt = (reported + timedelta(days=rng.choice([1, 2, 3, 5]))).strftime("%Y-%m-%d")
    return {
        "complaint_ref": complaint_ref,
        "capa_ref": capa_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "product": product,
        "product_alt": product_alt,
        "batch": batch,
        "batch_alt": batch_alt,
        "category": category,
        "category_alt": category_alt,
        "nature": NATURE[category],
        "severity": severity,
        "impact_phrase": impact_phrase,
        "investigation": investigation,
        "outcome_phrase": outcome_phrase,
        "reported_date": reported.strftime("%Y-%m-%d"),
        "reported_alt": reported_alt,
        "doc_ref": f"QA-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    return " ".join(picked)


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix \u2014 reading this intake record",
        "",
        "### A.1 The category from the nature of the report",
        "",
        "Where the intake record gives the nature of the report instead of naming "
        "a category, the category is read from that nature as follows.",
        "",
        "| Nature described in the report | Category read |",
        "| --- | --- |",
        "| the substance in the pack and whether it met its test | product quality |",
        "| the container, its closure or the carton | packaging |",
        "| wording printed on the pack | labelling |",
        "| a certificate or leaflet supplied with the pack | documentation |",
        "| an effect observed in a person | clinical safety |",
        "| none of the above | no category given |",
        "",
        "### A.2 The band from what was affected",
        "",
        "| What the report says was affected | Band recorded |",
        "| --- | --- |",
        "| a person, or the sterility or strength of the batch | the highest band |",
        "| a measured quality attribute of the batch, with no person affected | the middle band |",
        "| the appearance of the pack only | the lowest band |",
        "| the report does not say what was affected | band not recorded |",
        "",
        "### A.3 The enquiry outcome",
        "",
        "| Outcome recorded | How the matter stands |",
        "| --- | --- |",
        "| a cause was established | concluded |",
        "| the matter was examined and no cause was established | examined, unresolved |",
        "| the matter was not taken up | examined, unresolved |",
        "| no outcome is recorded | not settled |",
        "",
        "### A.4 Sources in this file",
        "",
    ]
    src = ("Each figure in the intake summary is taken from the source named "
           "beside it. The quality-assurance register extract is the entry raised "
           "for the same complaint.")
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry on a scanned record cannot be read, the file "
        "transcribes that entry as unreadable rather than estimating it from the "
        "surrounding text. An estimated entry is never written into the summary "
        "or the tables. Readers who find an unreadable entry should ask the "
        "quality desk for the original record.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font "
                "and are coded as a single identifier string on the intake label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["complaint_ref"].split("-")[-1]
    exemplified = "-".join(block)
    pos = 1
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
    template = ["complaint-intake-a", "complaint-memo-b", "complaint-register-c"][template_idx]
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
    derived_category = variant == "derived"

    impact_row = f"| Reported impact | {case['impact_phrase']} |"
    outcome_row = f"| Enquiry outcome | {case['outcome_phrase']} |"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "complaint_ref":
            return case["complaint_ref"]
        if field == "product":
            return case["product_alt"] if conflict_target == "product" else case["product"]
        if field == "batch":
            return case["batch_alt"] if conflict_target == "batch" else case["batch"]
        if field == "category":
            return case["category_alt"] if conflict_target == "category" else case["category"]
        if field == "reported_date":
            return case["reported_alt"] if conflict_target == "reported_date" else case["reported_date"]
        if field == "capa_ref":
            return case["capa_ref"]
        raise ValueError(field)

    def label_value(field: str):
        if field == "category" and derived_category:
            return "Nature of complaint", case["nature"]
        return LABELS[field], shown_value(field)

    line_by_field: dict = {}
    SUMMARY_FIELDS = ["complaint_ref", "product", "batch", "category",
                      "reported_date", "capa_ref"]

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            lines.append("| Complaint section | Meaning | Entry |")
            lines.append("| --- | --- | --- |")
            sec = {"complaint_ref": "1.1", "product": "1.2", "batch": "1.3",
                   "category": "1.4", "reported_date": "2.1", "capa_ref": "2.2"}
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
        return lines

    def matters_table() -> list:
        return ["| Matter | Entry |", "| --- | --- |", impact_row, outcome_row]

    def register_extract_table() -> list:
        rows = [
            ("complaint_ref", "| Complaint reference | " + case["complaint_ref"] + " |"),
            ("product", "| Product | " + case["product"] + " |"),
            ("batch", "| Batch | " + case["batch"] + " |"),
            ("category", "| Category | " + case["category"] + " |"),
            ("reported_date", "| Date reported | " + case["reported_date"] + " |"),
        ]
        lines = ["| Register field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__src"] = line
        return lines

    label_line, _is_disambig_note = _label_line(case, variant)

    def control_table() -> list:
        compile_date = (datetime.strptime(case["reported_date"], "%Y-%m-%d")
                        + timedelta(days=1)).strftime("%Y-%m-%d")
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| File reference | {case['doc_ref']} |",
            f"| Compiled | {compile_date} by {compiler}, quality desk |",
            "| Sources filed behind this file | intake record, register entry, returned pack |",
        ]

    def conflict_block() -> list:
        return (["## Quality-assurance register extract", "",
                 "The register raised the following entries for the same complaint; "
                 "they are reproduced here exactly as recorded.", ""]
                + register_extract_table() + [""])

    def label_block() -> list:
        return ["## Intake label", "", "| Label check | Entry |", "| --- | --- |",
                label_line, ""]

    lines: list = []
    compile_date = (datetime.strptime(case["reported_date"], "%Y-%m-%d")
                    + timedelta(days=1)).strftime("%Y-%m-%d")
    if template_idx == 0:
        lines += [f"# Customer complaint intake \u2014 {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Planning summary" if conflict_target else "Intake summary"
        lines += [f"## {title}", ""] + summary_table(False) + [""]
        lines += ["## Reported matters", ""] + matters_table() + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Complaint memorandum \u2014 one pack",
            "",
            f"To: quality desk file ({case['doc_ref']})", "",
            f"From: {compiler}, quality desk", "",
            f"Date: {compile_date}", "",
            "Subject: intake record and register entry for the complaint below", "",
            intro, "", handling, "",
        ]
        title = "Planning summary" if conflict_target else "Intake facts"
        lines += [f"## {title}", ""] + summary_table(False) + [""]
        lines += ["## Reported matters", ""] + matters_table() + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Quality-assurance register extract \u2014 {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Planning summary", ""] + summary_table(False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded intake record", ""] + summary_table(True) + [""]
        lines += ["## Reported matters", ""] + matters_table() + [""]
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
    if conflict_target == "product":
        alt_fmt = case["product_alt"]
    elif conflict_target == "batch":
        alt_fmt = case["batch_alt"]
    elif conflict_target == "category":
        alt_fmt = case["category_alt"]
    elif conflict_target == "reported_date":
        alt_fmt = case["reported_alt"]

    target_field = hide or obscure
    target_fmt = None
    if target_field in ("product", "batch", "capa_ref", "reported_date"):
        target_fmt = case[target_field]

    direct_values = {
        "complaint_ref": case["complaint_ref"],
        "product": case["product"],
        "batch": case["batch"],
        "category": case["category"],
        "reported_date": case["reported_date"],
        "capa_ref": case["capa_ref"],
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
                               f"record and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this file print different values for the {label_word} "
                               f"and the file states no precedence between them, so neither governs.")
        elif field == "category" and derived_category:
            gold[field] = cell(case["category"], "derived:category_from_nature", line_by_field["category"])
        elif field == "complaint_ref" and variant == "disambiguated":
            gold[field] = cell(case["complaint_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["severity"] = cell(case["severity"], "derived:severity_from_impact", impact_row)
    gold["investigation"] = cell(case["investigation"], "derived:investigation_from_outcome", outcome_row)
    gold = {field: gold[field] for field in FIELDS}

    if derived_category:
        if template_idx == 2:
            verbatim_row = f"| 1.4 | category | {case['category']} |"
        else:
            verbatim_row = f"| Category | {case['category']} |"
    else:
        verbatim_row = None

    queries = [
        "Using this complaint record, give the complaint reference, the product and batch, the category, the band recorded for the report, the date reported, the outcome recorded for the enquiry, and the corrective reference.",
        "From the complaint record, report the complaint reference, the product and batch, the category, what band was recorded for the report, when the customer reported it, the outcome of the enquiry, and the corrective reference.",
        "Read the complaint record and state the complaint reference, the product and batch, the category, the band recorded for the report from what was affected, the date reported, the enquiry outcome, and the corrective reference.",
    ]
    row = {
        "id": f"complaint-{idx:06d}",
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
        "derived_category": derived_category,
        "category_expected": case["category"],
        "verbatim_category_row": verbatim_row,
        "impact_row": impact_row,
        "outcome_row": outcome_row,
        "severity_expected": case["severity"],
        "investigation_expected": case["investigation"],
        "label_line": label_line,
        "case_ref": case["complaint_ref"],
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
    separators = len(re.findall(r"(?m)^[|][ :|-]+[|]$", doc))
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
    for token in ("severity", "investigation", "critical", "major", "minor",
                  "confirmed", "unknown"):
        if token in low:
            raise ValueError(f"{rid}: derived name or enum token {token!r} printed in document")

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
            pass  # computed; grounded by the recorded impact/outcome line, checked above
        elif field == "category" and meta["derived_category"]:
            if c["value"] != meta["category_expected"]:
                raise ValueError(f"{rid}.{field}: derived category does not recompute")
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
        if row["gold"]["category"]["provenance"] != "derived:category_from_nature":
            raise ValueError(f"{rid}: derived variant lacks the nature derivation")
        if meta["verbatim_category_row"] and meta["verbatim_category_row"] in doc:
            raise ValueError(f"{rid}: derived variant prints the category next to its label")
    if variant == "disambiguated":
        c = row["gold"]["complaint_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["category"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: category must be verbatim in {variant}")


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
    parser = argparse.ArgumentParser(description="Build complaint training rows (customer complaint intake).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/complaint.jsonl")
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
