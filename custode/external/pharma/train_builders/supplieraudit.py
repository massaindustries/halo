#!/usr/bin/env python3
"""Training-row builder: supplier audit finding, queue ``supplieraudit``.

Rows follow the shared training contract::

    {"id", "queue": "supplieraudit", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``audit_ref`` (id), ``supplier`` (text), ``site`` (text),
``audit_date`` (date), ``finding_class`` (derived enum: critical / major /
minor / observation / unknown), ``finding_area`` (text), ``capa_due`` (date;
derived from the stated window in the derived variant), ``status`` (derived
enum: open / closed / overdue / unknown).  The class is read from what the
finding affects, and the state is read from whether the record settled the
finding and from the corrective-action due date against the date the report
was issued; neither enum is ever printed as a labelled answer.  Variants cycle
clean, derived, conflict_resolved, conflict_unresolved, disambiguated,
legible_control, absent, illegible; the pair key is ``idx // 2`` (adjacent rows
share one generated case and one template).  Provenance maps to confidence
exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* WHO Technical Report Series 1019, Annex 4 --
  https://www.who.int/publications/i/item/9789240039232
  Borrowed: an audit raises findings that are graded by what they affect, and
  each finding carries a corrective action with a due date.
* EU GMP Chapter 7 (Outsourced Activities) --
  https://health.ec.europa.eu/system/files/2016-11/chapter_7_0.pdf
  Borrowed: the party that contracts a supplier keeps a record of the audit of
  that supplier and of the corrective action agreed.

CLI: ``python train_builders/supplieraudit.py --n 250 --out
train/supplieraudit.jsonl --seed 20261212`` writes the JSONL corpus after a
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

QUEUE = "supplieraudit"
FIELDS = [
    "audit_ref",
    "supplier",
    "site",
    "audit_date",
    "finding_class",
    "finding_area",
    "capa_due",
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
ENUM_FIELDS = {"finding_class", "status"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the audit report and the supplier register extract disagree on the "
    "supplier, the site, or the finding area, the supplier register extract "
    "governs and the audit report figure is retained only as a superseded audit "
    "entry."
)

SUPPLIERS = [
    "Nordwell Pharma GmbH",
    "Cantabria Excipients SA",
    "Delta Packaging Ltd",
    "Helvetia Glass AG",
    "Iberia Closures SL",
    "Orion Labels BV",
    "Pannonia Chemicals Kft",
    "Rhone Capsules SAS",
    "Tamar Pharma Services Ltd",
    "Vistula Logistics SA",
]
SITES = [
    "Zaragoza plant",
    "Leiden plant",
    "Wroclaw plant",
    "Lyon plant",
    "Munich plant",
    "Porto plant",
    "Turin plant",
    "Ghent plant",
]
AREAS = [
    "warehouse and materials",
    "production area",
    "quality control laboratory",
    "documentation and records",
    "maintenance and utilities",
]
FINDINGS = [
    ("the finding affects the identity or the safety of the material", "critical"),
    ("the finding affects a quality attribute of the finished product", "major"),
    ("the finding concerns a record that was not completed", "minor"),
    ("the finding is a remark noted for improvement only", "observation"),
    ("the audit record does not set out the finding", "unknown"),
]
NATURE = {
    "critical": "the identity or the safety of the material",
    "major": "a quality attribute of the finished product",
    "minor": "a record that was not completed",
    "observation": "a remark noted for improvement only",
    "unknown": "none of the above",
}
OUTCOME_OF = {
    "closed": "the finding was settled on the date of the report",
    "overdue": "the finding remains to be dealt with and the corrective action was due before the report",
    "open": "the finding remains to be dealt with and the corrective action falls due after the report",
    "unknown": "the record does not say whether the finding was settled",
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
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
ABSENT_TARGETS = ["supplier", "site", "finding_area"]
ILLEGIBLE_TARGETS = ["supplier", "site", "finding_area", "audit_date"]
CONFLICT_TARGETS = ["supplier", "site", "finding_area"]

LABELS = {
    "audit_ref": "Audit reference",
    "supplier": "Supplier",
    "site": "Site",
    "audit_date": "Audit date",
    "finding_area": "Finding area",
    "capa_due": "Corrective action due",
}

# Generic desk prose.  Deliberately free of every gold value, of the derived
# field names "finding_class" and "status", and of any derived-enum token.
INTRO = [
    "This file gathers the audit paperwork for one supplier, together with the report issued by the auditing team and the register entry kept beside it.",
    "The supplier is audited on a schedule because the material or the service it provides is used in a finished product.",
    "The report is written by the auditing team and is filed here unchanged, so the wording a reviewer reads is the wording the team issued.",
    "Each figure in the audit summary is accompanied by the source from which the quality desk took it, and the tables below name that source.",
    "The audit is carried out against the same clauses each time, so a finding can be set against the finding from an earlier visit.",
    "The desk compiles this file when a finding is raised or when an auditor asks to see the record behind a supplier decision.",
    "Nothing in this file is inferred from an earlier audit or from a certificate held on file; every entry describes a visit the team reported as carried out.",
    "Where the report and the register record different figures for the same finding, the record that governs is named in the appendix.",
    "The audit reference is written in full on the report so that a reviewer does not have to resolve a shortened ticket code.",
    "The file covers one finding only; other findings raised at the same visit are filed separately.",
]
HANDLING = [
    "The finding is written up at the meeting that ends the visit, and the wording agreed there is copied into this file.",
    "A sample or record examined during the audit is described in the report, and the description is carried here rather than summarised as a conclusion.",
    "The clause the finding is raised against is quoted from the audit standard, not paraphrased by the desk.",
    "The team records the date of the visit, not the date the report was typed.",
    "Where the supplier offered a corrective action during the visit, the offer is noted beside the finding but is not treated as a completed action.",
    "The person who led the audit signs the report, and that name is carried into the register entry for the same finding.",
    "The desk does not shorten an audit reference or round a date; both are transcribed to the character.",
    "Documents examined during the visit are listed in the report rather than attached to this file.",
    "Where a corrective action was verified on a later visit, the verification is noted in the register and the report is left as issued.",
    "A finding that the desk could not match to a visit is held aside and is not written into this file until the matching question is settled.",
]
INTEGRITY = [
    "Audit reports arrive from the team as signed files and are added to this collection without editing by the desk.",
    "The desk matches each report to the supplier and site it names before the report is filed.",
    "A report that cannot be matched with confidence to a visit is held aside and is not written into this file until the matching question is settled.",
    "Where a report is reissued, both versions are kept and the reissue is noted rather than overwriting the earlier file.",
    "The register entry and the report are kept together so that any figure can be traced to the document that supplied it.",
    "A doubtful supplier name is queried with the team rather than silently corrected by the desk.",
    "Dates are given as the team recorded them, and the desk does not shift them to its own local calendar.",
    "The original signed report is retained behind the compiled copy so that any entry can be traced back to the team that wrote it.",
    "A missing report is reported as missing and is not reconstructed from an earlier visit.",
    "The desk keeps an incomplete audit history visible, because a gap that has been smoothed away cannot later be examined.",
]
AUDIT = [
    "The compiled file is retained with the supplier record and the reports that surround the visit.",
    "A reviewer can trace every figure in the summary back to the document named beside it in the tables.",
    "Retention follows the desk normal period for supplier records, after which the file moves to the archive store.",
    "Access to the file is limited to the quality desk, the team that carried out the visit, and auditors working on the supplier.",
    "Queries about this file are sent to the desk that compiled it, quoting the file reference in the heading.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end.",
    "The figure in the summary is checked against the report before the file is finalised.",
    "Where a reported unit differs from the unit used in the summary, the appendix records the conversion the desk applies.",
    "Copies printed for the team are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the audit reference and the date of the visit when they raise a query about a particular finding.",
    "A query about a supplier whose finding remains live should refer to the report for that visit, not only to a register line.",
    "Contacts for the suppliers named in this file are held in the desk directory and are not reproduced here.",
    "The desk asks the team to report a missing report as soon as the gap is noticed, rather than reconstructing the entry later.",
    "Estimates are not used to fill a missing name, date, or reference anywhere in this file.",
    "Corrective-action windows from the audit standard are kept in the planning file and are not mixed with the dates written here.",
    "Anyone filing a supplement should state the date and the finding to which the supplemented entry belongs.",
    "The appendix that ends this file states, in the desk own procedure, how the nature of a finding is turned into its class and how a corrective-action due date is set against the date the report was issued.",
    "The audit reference on the report is the reference of record; a shortened ticket code used in daily work is not carried into this file.",
    "Where the report and the register differ, the reader is directed to the appendix rather than left to choose between them.",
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


def _add_months(d: datetime, months: int) -> datetime:
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    return datetime(y, m, d.day)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    supplier = rng.choice(SUPPLIERS)
    supplier_alt = rng.choice([s for s in SUPPLIERS if s != supplier])
    site = rng.choice(SITES)
    site_alt = rng.choice([s for s in SITES if s != site])
    area = rng.choice(AREAS)
    area_alt = rng.choice([a for a in AREAS if a != area])
    finding_phrase, finding_class = rng.choice(FINDINGS)
    window = rng.choice([3, 6, 12])
    digits = "0123456789"
    ambig_char = rng.choice(list(AMBIG_KIND))
    block = [rng.choice(digits), ambig_char, rng.choice(digits),
             rng.choice(digits), rng.choice(digits)]
    audit_ref = "AUD-2026-" + "".join(block)
    audit = datetime(2026, rng.randint(1, 10), rng.randint(1, 28),
                     rng.choice([8, 9, 10, 11, 13, 14, 15]), rng.choice([5, 20, 35, 50]))
    capa = _add_months(audit, window)
    span = (capa - audit).days
    state = rng.choice(["closed", "ontime", "ontime", "late", "late", "unknown"])
    if state == "ontime":
        close = audit + timedelta(days=rng.randint(3, max(4, span - 2)))
        if close >= capa:
            close = capa - timedelta(days=rng.randint(1, 5))
    elif state == "late":
        close = audit + timedelta(days=span + rng.randint(2, 30))
    elif state == "closed":
        close = audit + timedelta(days=rng.randint(3, max(4, span)))
    else:
        close = audit + timedelta(days=rng.randint(3, 40))
    if close <= audit:
        close = audit + timedelta(days=2)
    if state == "closed":
        status = "closed"
    elif state == "unknown":
        status = "unknown"
    elif capa < close:
        status = "overdue"
    else:
        status = "open"
    return {
        "audit_ref": audit_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "supplier": supplier,
        "supplier_alt": supplier_alt,
        "site": site,
        "site_alt": site_alt,
        "area": area,
        "area_alt": area_alt,
        "finding_class": finding_class,
        "finding_phrase": finding_phrase,
        "nature": NATURE[finding_class],
        "audit_date": audit.strftime("%Y-%m-%d"),
        "close_date": close.strftime("%Y-%m-%d"),
        "capa_due": capa.strftime("%Y-%m-%d"),
        "window": window,
        "status": status,
        "outcome_phrase": OUTCOME_OF[status],
        "doc_ref": f"SA-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    return " ".join(picked)


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix \u2014 reading this audit record",
        "",
        "### A.1 The class from the nature of the finding",
        "",
        "Where the audit record gives the nature of the finding instead of naming "
        "a class, the class is read from that nature as follows.",
        "",
        "| Nature of the finding | Class recorded |",
        "| --- | --- |",
        "| the identity or the safety of the material | the most serious class |",
        "| a quality attribute of the finished product | a serious class |",
        "| a record that was not completed | a lesser class |",
        "| a remark noted for improvement only | a note for improvement |",
        "| none of the above | class not recorded |",
        "",
        "### A.2 The state from the record and the due date",
        "",
        "Where the record states the finding was settled, the entry is recorded "
        "as concluded. Where the record states the finding was still to be dealt "
        "with, compare the corrective-action due date with the date the report "
        "was issued: if the due date fell before the report was issued the entry "
        "is recorded as late; otherwise it is recorded as outstanding. Where the "
        "record says nothing about whether the finding was settled, the entry is "
        "recorded as not settled.",
        "",
        "| Record wording | Recorded state |",
        "| --- | --- |",
        "| the finding was settled | concluded |",
        "| still to be dealt with, due date before the report | late |",
        "| still to be dealt with, due date on or after the report | outstanding |",
        "| nothing said about settlement | not settled |",
        "",
        "### A.3 Corrective-action window and due date",
        "",
        "Where the audit record states a corrective-action window instead of a "
        "due date, the due date is the audit date advanced by that window in "
        "whole months, keeping the day of the month; no other arithmetic and no "
        "rounding is applied. Where the record states a due date directly, that "
        "date is used exactly as written.",
        "",
        "### A.4 Sources in this file",
        "",
    ]
    src = ("Each figure in the audit summary is taken from the source named "
           "beside it. The supplier register extract is the register entry raised "
           "for the same finding.")
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.5 Unreadable entries",
        "",
        "Where a printed entry on a scanned report cannot be read, the file "
        "transcribes that entry as unreadable rather than estimating it from the "
        "surrounding text. An estimated entry is never written into the summary "
        "or the tables. Readers who find an unreadable entry should ask the "
        "quality desk for the original report.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font "
                "and are coded as a single identifier string on the report label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["audit_ref"].split("-")[-1]
    exemplified = "-".join(block)
    pos = 1  # the ambiguous glyph is the second symbol of the block by construction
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
    template = ["supplieraudit-report-a", "supplieraudit-memo-b", "supplieraudit-register-c"][template_idx]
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
    derived_capa = variant == "derived"

    finding_row = f"| Nature of the finding | {case['finding_phrase']} |"
    outcome_row = f"| Record state | {case['outcome_phrase']} |"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "audit_ref":
            return case["audit_ref"]
        if field == "supplier":
            return case["supplier_alt"] if conflict_target == "supplier" else case["supplier"]
        if field == "site":
            return case["site_alt"] if conflict_target == "site" else case["site"]
        if field == "audit_date":
            return case["audit_date"]
        if field == "finding_area":
            return case["area_alt"] if conflict_target == "finding_area" else case["area"]
        if field == "capa_due":
            return case["capa_due"]
        raise ValueError(field)

    def label_value(field: str):
        if field == "capa_due" and derived_capa:
            return "Corrective action window", f"{case['window']} months"
        return LABELS[field], shown_value(field)

    line_by_field: dict = {}
    SUMMARY_FIELDS = ["audit_ref", "supplier", "site", "audit_date",
                      "finding_area", "capa_due"]
    SEC = {"audit_ref": "1.1", "supplier": "1.2", "site": "1.3",
           "audit_date": "2.1", "finding_area": "2.2", "capa_due": "2.3"}

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            lines.append("| Audit section | Meaning | Entry |")
            lines.append("| --- | --- | --- |")
            for field in SUMMARY_FIELDS:
                label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {SEC[field]} | {label.lower()} | {value} |"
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

    def finding_table() -> list:
        return ["| Item | Entry |", "| --- | --- |", finding_row, outcome_row]

    def register_extract_table() -> list:
        rows = [
            ("audit_ref", "| Audit reference | " + case["audit_ref"] + " |"),
            ("supplier", "| Supplier | " + case["supplier"] + " |"),
            ("site", "| Site | " + case["site"] + " |"),
            ("finding_area", "| Finding area | " + case["area"] + " |"),
            ("audit_date", "| Audit date | " + case["audit_date"] + " |"),
        ]
        lines = ["| Register field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__src"] = line
        return lines

    label_line, _is_disambig_note = _label_line(case, variant)

    def control_table() -> list:
        compile_date = (datetime.strptime(case["close_date"], "%Y-%m-%d")
                        + timedelta(days=1)).strftime("%Y-%m-%d")
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| File reference | {case['doc_ref']} |",
            f"| Report issued | {case['close_date']} by the auditing team |",
            f"| Compiled | {compile_date} by {compiler}, quality desk |",
            "| Sources filed behind this file | audit report, register entry, corrective-action plan |",
        ]

    def conflict_block() -> list:
        return (["## Supplier register extract", "",
                 "The register raised the following entries for the same finding; "
                 "they are reproduced here exactly as recorded.", ""]
                + register_extract_table() + [""])

    def label_block() -> list:
        return ["## Report label", "", "| Label check | Entry |", "| --- | --- |",
                label_line, ""]

    lines: list = []
    compile_date = (datetime.strptime(case["close_date"], "%Y-%m-%d")
                    + timedelta(days=1)).strftime("%Y-%m-%d")
    if template_idx == 0:
        lines += [f"# Supplier audit report \u2014 {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Planning summary" if conflict_target else "Audit summary"
        lines += [f"## {title}", ""] + summary_table(False) + [""]
        lines += ["## The finding", ""] + finding_table() + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Supplier audit memorandum \u2014 one finding", "",
            f"To: quality desk file ({case['doc_ref']})", "",
            f"From: {compiler}, quality desk", "",
            f"Date: {compile_date}", "",
            "Subject: audit report and register entry for the finding below", "",
            intro, "", handling, "",
        ]
        title = "Planning summary" if conflict_target else "Audit facts"
        lines += [f"## {title}", ""] + summary_table(False) + [""]
        lines += ["## The finding", ""] + finding_table() + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Supplier register extract \u2014 {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Planning summary", ""] + summary_table(False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded audit record", ""] + summary_table(True) + [""]
        lines += ["## The finding", ""] + finding_table() + [""]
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
    if conflict_target == "supplier":
        alt_fmt = case["supplier_alt"]
    elif conflict_target == "site":
        alt_fmt = case["site_alt"]
    elif conflict_target == "finding_area":
        alt_fmt = case["area_alt"]

    target_field = hide or obscure
    target_fmt = None
    if target_field in ("supplier", "site", "audit_date"):
        target_fmt = case[target_field]
    elif target_field == "finding_area":
        target_fmt = case["area"]

    direct_values = {
        "audit_ref": case["audit_ref"],
        "supplier": case["supplier"],
        "site": case["site"],
        "audit_date": case["audit_date"],
        "finding_area": case["area"],
        "capa_due": case["capa_due"],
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
        elif field == "capa_due" and derived_capa:
            gold[field] = cell(case["capa_due"], "derived:capa_due_from_window", line_by_field["capa_due"])
        elif field == "audit_ref" and variant == "disambiguated":
            gold[field] = cell(case["audit_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["finding_class"] = cell(case["finding_class"], "derived:finding_class_from_nature", finding_row)
    gold["status"] = cell(case["status"], "derived:status_from_record_and_due", outcome_row)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this supplier audit record, give the audit reference, the supplier and site, the date of the audit, the finding area, the class recorded for the finding, the corrective-action due date, and the state recorded for the finding.",
        "From the supplier audit record, report the audit reference, the supplier and site, the date of the audit, the finding area, what class was recorded for the finding, the corrective-action due date, and the state recorded for the finding.",
        "Read the supplier audit record and state the audit reference, the supplier and site, the date of the audit, the finding area, the class recorded for the finding from what it affects, the corrective-action due date, and the state recorded for the finding.",
    ]
    row = {
        "id": f"supplieraudit-{idx:06d}",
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
        "derived_capa": derived_capa,
        "window": case["window"],
        "capa_expected": case["capa_due"],
        "finding_row": finding_row,
        "outcome_row": outcome_row,
        "finding_class_expected": case["finding_class"],
        "status_expected": case["status"],
        "label_line": label_line,
        "case_ref": case["audit_ref"],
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
    for token in ("finding_class", "status", "critical", "major", "minor",
                  "observation", "open", "closed", "overdue", "unknown"):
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
            expected = meta["finding_class_expected"] if field == "finding_class" else meta["status_expected"]
            if c["value"] != expected:
                raise ValueError(f"{rid}.{field}: derived class/state does not recompute")
        elif field == "capa_due" and meta["derived_capa"]:
            if c["value"] != meta["capa_expected"]:
                raise ValueError(f"{rid}.{field}: derived due date does not recompute")
            if f"{meta['window']} months" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived due date source lacks the window")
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
        if row["gold"]["capa_due"]["provenance"] != "derived:capa_due_from_window":
            raise ValueError(f"{rid}: derived variant lacks the window derivation")
        if meta["capa_expected"] in doc:
            raise ValueError(f"{rid}: derived variant prints the corrective-action due date")
    if variant == "disambiguated":
        c = row["gold"]["audit_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["capa_due"]["provenance"] != "verbatim":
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
    parser = argparse.ArgumentParser(description="Build supplieraudit training rows (supplier audit finding).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/supplieraudit.jsonl")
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
