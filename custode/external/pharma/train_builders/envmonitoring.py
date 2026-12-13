#!/usr/bin/env python3
"""Training-row builder: environmental monitoring result, queue ``envmonitoring``.

Rows follow the shared training contract::

    {"id", "queue": "envmonitoring", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``sample_id`` (id), ``location`` (text), ``grade`` (text),
``organism`` (text), ``cfu`` (count; derived from the plate count and the
dilution), ``alert_limit`` (count), ``action_limit`` (count), ``result``
(derived enum: within / near / exceeded / unknown), ``sampled_date`` (date).
The derived enum is computed from the colony count against the two stated limits
by the appendix rule and is never printed as a labelled answer.  Variants cycle
clean, derived, conflict_resolved, conflict_unresolved, disambiguated,
legible_control, absent, illegible; the pair key is ``idx // 2`` (adjacent rows
share one generated case and one template).  Provenance maps to confidence
exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* EU GMP Annex 1 (Manufacture of Sterile Medicinal Products) --
  https://health.ec.europa.eu/system/files/2022-08/20220825_gmp-an1_en_0.pdf
  Borrowed: an environmental monitoring programme sets alert and action limits
  per classified area and grades the area for the activity carried out in it.
* USP General Chapter <1116> Microbiological Control and Monitoring --
  https://www.usp.org/sites/default/files/usp/document/harmonization/documents/c1116.pdf
  Borrowed: a recovered organism and its colony count are reported per sampling
  location and date, and the count is compared with the area limits.

CLI: ``python train_builders/envmonitoring.py --n 250
--out train/envmonitoring.jsonl --seed 20261212`` writes the JSONL corpus after
a grounding self-check.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

QUEUE = "envmonitoring"
FIELDS = [
    "sample_id",
    "location",
    "grade",
    "organism",
    "cfu",
    "alert_limit",
    "action_limit",
    "result",
    "sampled_date",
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
ENUM_FIELDS = {"result"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the sampling record and the laboratory LIMS extract disagree on the "
    "organism recovered, the sampling location, or the sampling date, the "
    "laboratory LIMS extract governs and the sampling record figure is retained "
    "only as a superseded sampling entry."
)

GRADES = ["A", "B", "C", "D"]
ORGANISMS = [
    "Staphylococcus aureus", "Bacillus subtilis", "Pseudomonas aeruginosa",
    "Candida albicans", "Aspergillus niger", "Micrococcus luteus",
    "Escherichia coli", "Rhodotorula mucilaginosa", "Corynebacterium jeikeium",
    "Kocuria rhizophila", "Penicillium chrysogenum", "Burkholderia cepacia",
]
LOCATIONS = [
    "Grade A filling zone", "Grade B gowning room", "Grade C corridor",
    "Grade D storeroom", "Aseptic filling line", "Media fill area",
    "Filtered air plenum", "Personnel exit alcove", "Compounding bench",
    "Isolator glove port", "Air-lock transfer hatch", "Cleanroom return duct",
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
    "5": ("numeral", "letter", "S"), "S": ("numeral", "letter", "5"),
    "8": ("numeral", "letter", "B"), "B": ("numeral", "letter", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
ABSENT_TARGETS = ["location", "sample_id", "organism"]
ILLEGIBLE_TARGETS = ["location", "organism", "sample_id", "sampled_date"]
CONFLICT_TARGETS = ["organism", "location", "sampled_date"]

# Generic desk prose.  Deliberately free of every gold value, of the derived
# field name "result", and of any derived-enum token.
INTRO = [
    "This file gathers the microbiological monitoring samples taken in one classified area over a monitoring round, together with the laboratory reading for each sample and the notes kept by the desk that compiled it.",
    "Each sample is located by the room and the point at which the plate or swab was taken, and the grade of that area is carried with the sample.",
    "The readings are written by the laboratory that incubated the plates and are filed here unchanged, so the wording a reviewer reads is the wording the laboratory issued.",
    "Each figure in the sample summary is accompanied by the source from which the monitoring desk took it, and the tables below name that source.",
    "The limits quoted against a sample are the limits for the grade of the area in which the sample was taken, and they travel with the sample from the monitoring programme.",
    "The desk compiles this file when a monitoring round closes or when an auditor asks to see the readings behind a release decision.",
    "Nothing in this file is inferred from a nearby round or from a planned sampling point; every entry describes a sample the laboratory reported as already read.",
    "Where the sampling record and the laboratory file record different figures for the same sample, the file that governs is named in the appendix.",
    "The sample identifier is written in full on the record so that a reviewer does not have to resolve a shortened plate code.",
    "The file covers one monitoring round only; samples read at the same laboratory from other rounds are filed separately.",
]
HANDLING = [
    "Plates were incubated for the stated period and the colony count was read at the end of that period before the plate was discarded.",
    "Where a plate was too crowded to count, the sample was diluted and the count was corrected by the dilution before it was written on the record.",
    "The organism recovered was identified to the level the laboratory reports for routine monitoring, and the name is transcribed as the laboratory wrote it.",
    "Swabs and contact plates are taken at points that the monitoring programme fixes, and the points do not move between rounds without a change to the programme.",
    "The grade of the area decides the sampling frequency and the limits, and both travel with the sample into this file.",
    "A sample that a technician could not take at the planned point is reported as not taken rather than moved to an easier point.",
    "The laboratory does not round a colony count to a neat figure; the count is transcribed to the resolution the plate supports.",
    "Where an identification was confirmed by a second method, the confirmation is noted and the name on the record is not changed.",
    "The person who read the plate signs the record, and that name is carried into the file entry for the same sample.",
    "Handling and transport notes are copied from the sampling sheet and are not rewritten by the monitoring desk.",
]
INTEGRITY = [
    "Laboratory readings arrive as signed records and are added to this collection without editing by the desk.",
    "The desk matches each reading to the sample it names before the reading is filed.",
    "A reading that cannot be matched with confidence to a sample is held aside and is not written into this file until the matching question is settled.",
    "Where a laboratory issues a corrected reading, both versions are kept and the correction is noted rather than overwriting the earlier file.",
    "The sampling sheet and the laboratory reading are kept together so that any figure can be traced to the document that supplied it.",
    "A doubtful identifier is queried with the laboratory rather than silently corrected by the desk.",
    "Dates are given as the laboratory reported them, and the desk does not shift them to its own local calendar.",
    "The original signed record is retained behind the compiled copy so that any entry can be traced back to the laboratory.",
    "A missing reading is reported as missing and is not reconstructed from a nearby round.",
    "The desk keeps an incomplete monitoring record visible, because a gap that has been smoothed away cannot later be investigated.",
]
AUDIT = [
    "The compiled file is retained with the sampling sheet and the laboratory records that surround the round.",
    "A reviewer can trace every figure on a reading back to the document named beside it in the tables.",
    "Retention follows the laboratory normal period for monitoring records, after which the file moves to the archive store.",
    "Access to the file is limited to the monitoring desk, the laboratory named on the record, and auditors working on the area.",
    "Queries about this file are sent to the desk that compiled it, quoting the file reference in the heading.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end.",
    "The arithmetic in the summary is checked against the laboratory record before the file is closed.",
    "Where a reported unit differs from the unit used in the summary, the appendix records the conversion the desk applies.",
    "Copies printed for the cleanroom are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the sample identifier and the sampling date when they raise a query about a particular reading.",
    "A query about a count that sits above a limit should refer to the reading for that sample, not only to a tally sheet.",
    "Contacts for the laboratories named in this file are held in the desk directory and are not reproduced here.",
    "The desk asks the laboratory to report a missing reading as soon as the gap is noticed, rather than reconstructing the entry later.",
    "Estimates are not used to fill a missing count, date, or location anywhere in this file.",
    "Sampling points from the programme are kept in the planning file and are not mixed with the readings written here.",
    "Anyone filing a supplement should state the date and the sample to which the supplemented entry belongs.",
    "The appendix that ends this file states, in the desk own procedure, how a count is judged against the two limits and how a diluted plate is turned into a count.",
    "The sample identifier on the record is the identifier of record; a shortened code used in daily work is not carried into this file.",
    "Where the sampling record and the laboratory file differ, the reader is directed to the appendix rather than left to choose between them.",
]

SET_ASIDE_ROW = None  # unused placeholder kept out of the document

LABELS = {
    "sample_id": "Sample identifier",
    "location": "Sampling location",
    "grade": "Area grade",
    "organism": "Organism recovered",
    "cfu": "Colony count (cfu)",
    "alert_limit": "Alert limit",
    "action_limit": "Action limit",
    "sampled_date": "Sampling date",
}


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
    organism = rng.choice(ORGANISMS)
    organism_alt = rng.choice([o for o in ORGANISMS if o != organism])
    location = rng.choice(LOCATIONS)
    location_alt = rng.choice([l for l in LOCATIONS if l != location])
    grade = rng.choice(GRADES)
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    ambig_char = rng.choice(list(AMBIG_KIND))
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    sample_id = "EM-2026-" + "".join(block)
    plate_count = rng.randint(0, 60)
    dilution = rng.choice([1, 2, 5, 10])
    cfu = plate_count * dilution
    alert_limit = rng.choice([50, 100, 150, 200])
    action_limit = alert_limit + rng.choice([100, 150, 200, 250])
    if cfu <= alert_limit:
        result = "within"
    elif cfu <= action_limit:
        result = "near"
    else:
        result = "exceeded"
    sampled = datetime(2026, rng.randint(1, 11), rng.randint(1, 28),
                       rng.choice([7, 8, 9, 10, 13, 14]), rng.choice([5, 20, 35, 50]))
    sampled_alt = (sampled + timedelta(days=rng.choice([1, 2, 3, 5]))).strftime("%Y-%m-%d")
    return {
        "sample_id": sample_id,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "location": location,
        "location_alt": location_alt,
        "grade": grade,
        "organism": organism,
        "organism_alt": organism_alt,
        "plate_count": plate_count,
        "dilution": dilution,
        "cfu": cfu,
        "alert_limit": alert_limit,
        "action_limit": action_limit,
        "sampled_date": sampled.strftime("%Y-%m-%d"),
        "sampled_alt": sampled_alt,
        "result": result,
        "doc_ref": f"ENV-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    return " ".join(
        s.replace("__SAMPLE__", case["sample_id"])
         .replace("__DATE__", case["sampled_date"])
        for s in picked
    )


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix \u2014 reading this monitoring record",
        "",
        "### A.1 Judging the count against the two limits",
        "",
        "Compare the colony count with the alert limit and the action limit printed "
        "for the sample. A count at or below the alert limit sits in the normal band "
        "for the area. A count above the alert limit and at or below the action "
        "limit sits above the alert threshold and triggers a review. A count above "
        "the action limit sits above the action threshold. Where the record leaves "
        "out either the count or a limit, the sample cannot be placed in a band.",
        "",
        "| Colony count position | Band recorded |",
        "| --- | --- |",
        "| at or below the alert limit | normal band |",
        "| above the alert limit and at or below the action limit | above the alert threshold |",
        "| above the action limit | above the action threshold |",
        "| count or a limit not recorded | band not placed |",
        "",
        "### A.2 Diluted plate and colony count",
        "",
        "Where the record states a plate count and a dilution instead of a colony "
        "count, the colony count is the plate count multiplied by the dilution "
        "factor; no other arithmetic and no rounding is applied. Where the record "
        "states a colony count directly, that count is used exactly as written.",
        "",
        "### A.3 Sources in this file",
        "",
    ]
    src = ("Each figure in the sample summary is taken from the source named beside "
           "it. The laboratory LIMS extract is the reading returned for the same "
           "sample.")
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry on a scanned record cannot be read, the file "
        "transcribes that entry as unreadable rather than estimating it from the "
        "surrounding text. An estimated entry is never written into the summary or "
        "the tables. Readers who find an unreadable entry should ask the monitoring "
        "desk for the original record.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font and are "
                "coded as a single identifier string on the sample label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["sample_id"].split("-")[-1]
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
    template = ["envmonitoring-record-a", "envmonitoring-memo-b", "envmonitoring-lims-c"][template_idx]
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
    derived_cfu = variant == "derived"

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "sample_id":
            return case["sample_id"]
        if field == "location":
            return case["location_alt"] if conflict_target == "location" else case["location"]
        if field == "grade":
            return case["grade"]
        if field == "organism":
            return case["organism_alt"] if conflict_target == "organism" else case["organism"]
        if field == "cfu":
            return str(case["cfu"])
        if field == "alert_limit":
            return str(case["alert_limit"])
        if field == "action_limit":
            return str(case["action_limit"])
        if field == "sampled_date":
            return case["sampled_alt"] if conflict_target == "sampled_date" else case["sampled_date"]
        raise ValueError(field)

    def label_value(field: str):
        if field == "cfu" and derived_cfu:
            return "Plate count / dilution", f"{case['plate_count']} colonies at a dilution of {case['dilution']}"
        return LABELS[field], shown_value(field)

    line_by_field: dict = {}
    SUMMARY_FIELDS = ["sample_id", "location", "grade", "organism", "cfu",
                      "alert_limit", "action_limit", "sampled_date"]

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            lines.append("| Sample section | Meaning | Entry |")
            lines.append("| --- | --- | --- |")
            sec = {"sample_id": "1.1", "location": "1.2", "grade": "1.3",
                   "organism": "2.1", "cfu": "2.2", "alert_limit": "2.3",
                   "action_limit": "2.4", "sampled_date": "3.1"}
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

    def lims_extract_table() -> list:
        rows = [
            ("sample_id", "| Sample identifier | " + case["sample_id"] + " |"),
            ("organism", "| Organism recovered | " + case["organism"] + " |"),
            ("location", "| Sampling location | " + case["location"] + " |"),
            ("sampled_date", "| Sampling date | " + case["sampled_date"] + " |"),
            ("cfu", "| Colony count (cfu) | " + str(case["cfu"]) + " |"),
            ("alert_limit", "| Alert limit | " + str(case["alert_limit"]) + " |"),
            ("action_limit", "| Action limit | " + str(case["action_limit"]) + " |"),
        ]
        lines = ["| Laboratory field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__src"] = line
        return lines

    label_line, _is_disambig_note = _label_line(case, variant)

    def control_table() -> list:
        compile_date = (datetime.strptime(case["sampled_date"], "%Y-%m-%d")
                        + timedelta(days=2)).strftime("%Y-%m-%d")
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| File reference | {case['doc_ref']} |",
            f"| Compiled | {compile_date} by {compiler}, monitoring desk |",
            "| Sources filed behind this file | sampling sheet, laboratory reading, area plan |",
        ]

    def conflict_block() -> list:
        return (["## Laboratory LIMS extract", "",
                 "The laboratory returned the following entries for the same sample; "
                 "they are reproduced here exactly as reported.", ""]
                + lims_extract_table() + [""])

    def label_block() -> list:
        return ["## Sample label", "", "| Label check | Entry |", "| --- | --- |",
                label_line, ""]

    lines: list = []
    compile_date = (datetime.strptime(case["sampled_date"], "%Y-%m-%d")
                    + timedelta(days=2)).strftime("%Y-%m-%d")
    if template_idx == 0:
        lines += [f"# Environmental monitoring record \u2014 {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Planning summary" if conflict_target else "Sample summary"
        lines += [f"## {title}", ""] + summary_table(False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Monitoring memorandum \u2014 one sample round", "",
            f"To: monitoring desk file ({case['doc_ref']})", "",
            f"From: {compiler}, monitoring desk", "",
            f"Date: {compile_date}", "",
            "Subject: readings and sampling facts for the sample described below", "",
            intro, "", handling, "",
        ]
        title = "Planning summary" if conflict_target else "Sample facts"
        lines += [f"## {title}", ""] + summary_table(False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Laboratory LIMS extract \u2014 {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Planning summary", ""] + summary_table(False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded sample record", ""] + summary_table(True) + [""]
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
    if conflict_target == "organism":
        alt_fmt = case["organism_alt"]
    elif conflict_target == "location":
        alt_fmt = case["location_alt"]
    elif conflict_target == "sampled_date":
        alt_fmt = case["sampled_alt"]

    target_field = hide or obscure
    target_fmt = None
    if target_field in ("sample_id", "location", "organism", "sampled_date"):
        target_fmt = case[target_field]

    direct_values = {
        "sample_id": case["sample_id"],
        "location": case["location"],
        "grade": case["grade"],
        "organism": case["organism"],
        "cfu": case["cfu"],
        "alert_limit": case["alert_limit"],
        "action_limit": case["action_limit"],
        "sampled_date": case["sampled_date"],
    }

    for field in FIELDS:
        if field in ENUM_FIELDS:
            continue
        label_word = LABELS[field].lower()
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this file; the "
                               f"summary, the laboratory extract, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned "
                               f"record and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this file print different values for the {label_word} "
                               f"and the file states no precedence between them, so neither governs.")
        elif field == "cfu" and derived_cfu:
            gold[field] = cell(case["cfu"], "derived:plate_count_times_dilution", line_by_field["cfu"])
        elif field == "sample_id" and variant == "disambiguated":
            gold[field] = cell(case["sample_id"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    reading_line = line_by_field.get("cfu__src") or line_by_field["cfu"]
    gold["result"] = cell(case["result"], "derived:result_from_limits", reading_line)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this environmental monitoring record, give the sample identifier, the sampling location and area grade, the organism recovered, the colony count, the alert limit, the action limit, the band recorded for the sample, and the sampling date.",
        "From the monitoring record, report the sample identifier, where and when the sample was taken, the area grade, the organism recovered and its colony count, the alert and action limits, and the band recorded for the sample.",
        "Read the environmental monitoring record and state the sample identifier, the sampling location, the area grade, the organism recovered, the colony count against the alert and action limits, the band recorded, and the sampling date.",
    ]
    row = {
        "id": f"envmonitoring-{idx:06d}",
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
        "derived_cfu": derived_cfu,
        "plate_count": case["plate_count"],
        "dilution": case["dilution"],
        "cfu_expected": case["cfu"],
        "reading_line": reading_line,
        "label_line": label_line,
        "case_ref": case["sample_id"],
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
    if "result" in doc.lower():
        raise ValueError(f"{rid}: derived field name printed in document")
    for token in ("within", "exceeded", "status"):
        if token in doc.lower():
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
            pass  # computed; grounded by the recorded reading line, checked above
        elif field == "cfu" and meta["derived_cfu"]:
            if f"{meta['plate_count']} colonies at a dilution of {meta['dilution']}" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived count source lacks the plate count")
            if c["value"] != meta["cfu_expected"]:
                raise ValueError(f"{rid}.{field}: derived count does not recompute")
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
        if row["gold"]["cfu"]["provenance"] != "derived:plate_count_times_dilution":
            raise ValueError(f"{rid}: derived variant lacks the plate-count derivation")
        if str(meta["cfu_expected"]) not in doc:
            pass  # count may legitimately appear on the plate line
    if variant == "disambiguated":
        c = row["gold"]["sample_id"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated identifier provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["cfu"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: count must be verbatim in {variant}")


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
    parser = argparse.ArgumentParser(description="Build envmonitoring training rows (environmental monitoring result).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/envmonitoring.jsonl")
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
