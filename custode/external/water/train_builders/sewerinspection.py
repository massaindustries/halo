#!/usr/bin/env python3
"""Training-row builder: sewer closed-circuit television inspection report,
queue ``sewerinspection``.

Rows follow the shared training contract::

    {"id", "queue": "sewerinspection", "variant", "template", "document",
     "query", "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``inspection_ref`` (id), ``section`` (name), ``material`` (derived
enum: vitrified_clay / concrete / pvc / cast_iron / unknown), ``defect_code``
(text), ``structural_grade`` (derived enum: 1 / 2 / 3 / 4 / 5),
``service_grade`` (derived enum: 1 / 2 / 3 / 4 / 5), ``inspected_date``.  The
class of pipe is read from the wall code and the two condition steps are read
from the observation codes, both through the appendix rule; none of the three
is ever printed as a labelled answer.  Variants cycle clean, derived,
conflict_resolved, conflict_unresolved, disambiguated, legible_control, absent,
illegible; the pair key is ``idx // 2``.  Provenance maps to confidence exactly
as in the other builders: verbatim 0.97, derived:* 0.85, disambiguated:* 0.75,
absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* BS EN 13508-2, condition of drain and sewer systems outside buildings, with
  the WRc Manual of Sewer Condition Classification --
  https://wrcgroup.com/services/operational-standards-and-guidance/sewer-condition-classification-mscc-manual
  Borrowed: each observation of the camera run carries a code, the codes are
  read against a published table, and the condition of the run is recorded as
  a small ordinal step rather than as prose.
* WRc Sewerage Rehabilitation Manual --
  https://wrcgroup.com/services/operational-standards-and-guidance/sewerage-risk-management-srm
  Borrowed: a sewer run is identified by the chamber at each end, and the
  observations are kept with the distance along the run at which each was seen.
* EU Urban Waste Water Treatment Directive 91/271/EEC (shared utility records
  practice) --
  https://eur-lex.europa.eu/eli/dir/1991/271/oj
  Borrowed: the instrument record is the system of record and each figure is
  carried with the source it came from.

CLI: ``python train_builders/sewerinspection.py --n 250
--out train/sewerinspection.jsonl --seed 20261212`` writes the JSONL corpus
after a grounding self-check.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

QUEUE = "sewerinspection"
FIELDS = [
    "inspection_ref",
    "section",
    "material",
    "defect_code",
    "structural_grade",
    "service_grade",
    "inspected_date",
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
ENUM_FIELDS = {"material", "structural_grade", "service_grade"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}

PRECEDENCE_SENTENCE = (
    "Where the provisional field summary and the survey system extract "
    "disagree on the inspection reference, the length of the run, or the day "
    "of the pass, the survey system extract governs and the provisional figure "
    "is retained only as a superseded entry."
)

# Wall code -> (plain class of pipe, controlled enum term).  The plain class is
# what the appendix prints; the controlled term is the gold value.
MATERIAL_CODES = {
    "VC": ("fired clay pipe", "vitrified_clay"),
    "PC": ("cement-based pipe", "concrete"),
    "UP": ("plastic pipe", "pvc"),
    "CI": ("ferrous pipe", "cast_iron"),
    "ZZ": ("a pipe whose fabric is not recognised", "unknown"),
}

# Observation code -> (plain wording, step recorded for the wall, step recorded
# for the flow).  The steps run one (least serious) to five (most serious).
DEFECTS = {
    "CL": ("a crack along the pipe wall", 3, 2),
    "CJ": ("a crack running around the pipe at a joint", 3, 3),
    "FL": ("a fracture in which the wall is broken through", 4, 4),
    "CO": ("a length in which the wall has fallen in", 5, 5),
    "DS": ("a joint displaced out of line", 2, 3),
    "SB": ("settled brickwork in the chamber wall", 4, 3),
    "RT": ("roots entering through an open joint", 1, 3),
    "DE": ("debris settled on the invert", 1, 2),
    "SA": ("abrasion of the pipe lining", 2, 1),
    "SE": ("groundwater seeping through the wall", 2, 4),
}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth"}

PROGRAMMES = [
    "the Severn Valley trunk sewer survey",
    "the Eastern interceptor renewal programme",
    "the borough drainage survey round",
    "the riverside collector inspection programme",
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
    "position taken from the camera odometer",
    "step read from the survey system against the code",
    "entry confirmed against the field sheet before filing",
    "observation logged by the survey team the same day",
    "position measured from the upstream chamber",
]

# Only pairs whose two members are outside the grade vocabulary (1-5) are used,
# so the read-back line cannot print a step digit.
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"),
    "0": ("numeral", "letter", "O"),
    "B": ("letter", "numeral", "8"),
    "8": ("numeral", "letter", "B"),
}
ABSENT_TARGETS = ["inspection_ref", "section", "inspected_date"]
ILLEGIBLE_TARGETS = ["inspection_ref", "section", "inspected_date"]
CONFLICT_TARGETS = ["inspected_date", "inspection_ref", "section"]

DISPLAY_FIELDS = ["inspection_ref", "section", "defect_code", "inspected_date"]

# Generic desk prose.  Deliberately free of every gold value, of the words
# "material" and "grade", and of every derived-enum token (as whole words).
INTRO = [
    "This report sets out the findings of a closed-circuit television survey of one length of sewer, so that the condition of the run can be reviewed against the record held for the network.",
    "It is compiled by the survey desk after the camera run has been reviewed, and it carries the coding entered against each observation.",
    "The length described here is one of many surveyed in the same programme, and the reports for other lengths are filed under their own references.",
    "The entries in the schedule are taken from the survey system and are not re-keyed by the desk.",
    "The pipe is identified by the chamber at each end of the run, and the survey covers the whole of the length between them.",
    "Where the run has been cleaned or repaired before the survey, the report notes only the state of the run at the time of the camera pass.",
    "The report is compiled after the survey closes, so that the coding and the day of the pass are both final.",
    "Nothing here is taken from a customer account; every entry comes from the survey system and the field sheet.",
    "Readers who need the recorded condition should work from the coding below, because the desk keeps the observations rather than only the single figure that follows from them.",
    "A run may carry more than one observation, and each is entered as its own line against the run.",
]
SURVEY = [
    "A run is entered into the report only when the chamber references on the field sheet and the survey system agree.",
    "Runs are kept apart by the chamber at each end and by the day of the pass, so that one length is not counted twice.",
    "The coding is entered against each observation with the position along the run, given as a distance from the upstream chamber.",
    "The desk records what the camera saw at the time of the pass and does not infer an entry that the camera did not capture.",
    "Where the camera could not pass an obstruction, the run is recorded as surveyed up to that point and the remainder is noted as unsurveyed.",
    "A run the system cannot accept is held aside and queried with the field team rather than written into the report.",
    "Where a run has been surveyed again after the first pass, the later pass is added as a supplement rather than written over the original entry.",
    "The day of the pass is taken from the survey system and is shown as the day the camera entered the run.",
    "No entry in the schedule below is overwritten; a correction is added as a further line with the reason for it.",
    "Where a chamber reference cannot be read from the field sheet, the run is held until the reference can be confirmed.",
]
INTEGRITY = [
    "The survey system and the field sheet are produced from the same record but at different stages, so an entry may be refreshed between the two.",
    "Where the two sources disagree, the report prints both and the appendix states which is to be relied upon.",
    "Each entry in the schedule is carried with the name of the source it came from, so a reviewer can trace it back.",
    "The observations are the survey record for the run and are reproduced here as they stand in the system.",
    "Duplicate lines for the same observation are recognised by their code and their position and are carried only once.",
    "The desk does not correct a chamber reference from memory; a doubtful entry is queried with the field team.",
    "The original records are retained behind this report so that any entry can be traced to the source that supplied it.",
    "Corrections received after compilation are added as a note at the end rather than written over an earlier line.",
    "The report deliberately keeps a disagreement that has not been settled visible, because a difference that has been smoothed away cannot later be examined.",
    "Where a figure follows from a rule rather than being read from the system, the appendix names the rule.",
]
AUDIT = [
    "The report is retained with the survey system and the field sheet for the standard records period.",
    "Access to the file is limited to the survey team, the network team, and auditors working on the programme.",
    "Queries about this report are sent to the desk that compiled it, quoting the document reference in the heading.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement.",
    "The coding in the schedule is checked against the appendix before the report is filed.",
    "Where a step has been worked out under a rule rather than read from the system, the appendix names the rule.",
    "Copies printed for the field team are marked as copies, while the filed electronic copy remains the copy of record.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact.",
    "The report covers one run; work on other runs is filed under its own reference.",
    "A reviewer may ask for the underlying records at any time, and they are produced from the survey system.",
]
CLOSING = [
    "Readers should quote the inspection reference and the day of the pass from the schedule when they raise a query about this report.",
    "A query about an observation should refer to the position along the run as well as the code.",
    "A report from a repair crew is kept on file separately and is not reproduced here.",
    "The survey desk asks that a run whose chamber reference cannot be read be reported as soon as it is found, rather than reconstructed at the end of the programme.",
    "A step that rests on the coding taken from the survey system is marked as such in the schedule below.",
    "Readers should not carry an entry from one run into another; each report stands on its own length.",
    "Where a run carries more than one observation, all of them are needed before the recorded condition can be taken.",
    "The appendix that ends this report states, in the utility own procedure, how the condition of the run is to be read.",
    "Questions about the camera or the survey equipment are sent to the field team, not to the desk that compiled this report.",
    "A supplement should state the day of the pass it adds and the run it belongs to.",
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
    return str(value)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    mat_code = rng.choices(["VC", "PC", "UP", "CI", "ZZ"], weights=[4, 3, 3, 2, 1])[0]
    a = rng.randint(10, 240)
    b = a + rng.randint(2, 45)
    section = f"MH-{a:03d} to MH-{b:03d}"
    section_alt = f"MH-{a:03d} to MH-{b + 1:03d}"

    picks = rng.sample(list(DEFECTS), 3)
    picks.sort(key=lambda c: (-DEFECTS[c][1], -DEFECTS[c][2], c))
    positions = {
        c: f"{rng.randint(3, 118)}.{rng.randint(0, 9)} m from the upstream chamber"
        for c in picks
    }

    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    inspected_date = f"2026-{month:02d}-{day:02d}"
    shift = rng.choice([-3, -2, -1, 1, 2, 3])
    inspected_date_alt = (datetime(2026, month, day) + timedelta(days=shift)).strftime("%Y-%m-%d")

    ambig_char = rng.choice(list(AMBIG_KIND))
    true_kind, alt_kind, alt_char = AMBIG_KIND[ambig_char]

    def pick(pool: str, exclude: str) -> str:
        while True:
            c = rng.choice(pool)
            if c != exclude:
                return c

    digits_pool = "06789"
    letters_pool = "ACDEFGHJKLMNPQRSTUVWX"
    block = [pick(digits_pool, ambig_char), pick(digits_pool, ambig_char), ambig_char,
             pick(letters_pool, ambig_char), ambig_char, pick(letters_pool, ambig_char)]
    inspection_ref = "SWI-2026-" + "".join(block)
    alt_block = list(block)
    alt_block[0] = "9" if block[0] != "9" else "8"
    inspection_ref_alt = "SWI-2026-" + "".join(alt_block)
    return {
        "mat_code": mat_code,
        "section": section,
        "section_alt": section_alt,
        "pool": picks,
        "defect_code": picks[0],
        "positions": positions,
        "inspection_ref": inspection_ref,
        "inspection_ref_alt": inspection_ref_alt,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{alt_char}",
        "inspected_date": inspected_date,
        "inspected_date_alt": inspected_date_alt,
        "programme": rng.choice(PROGRAMMES),
        "doc_ref": f"SWR-{rng.randint(100000, 999999)}",
    }


def _para(rng: random.Random, bank: list, n: int) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — how this report is read",
        "",
        "### A. The wall code of the run",
        "",
        "The run is described by a wall code printed in the record. The desk reads "
        "the code from the table below and records the class of pipe it stands for. "
        "The class is never read from a label in the body of this report.",
        "",
        "| Wall code | Class of pipe |",
        "| --- | --- |",
        "| VC | fired clay pipe |",
        "| PC | cement-based pipe |",
        "| UP | plastic pipe |",
        "| CI | ferrous pipe |",
        "| ZZ | a pipe whose fabric is not recognised |",
        "",
        "### B. The condition steps",
        "",
        "Each observation carries a code. The code is looked up in the table below, "
        "which names the step to be recorded for the wall of the pipe and the step "
        "to be recorded for the flow. The five steps run from the least serious, "
        "written one, to the most serious, written five. Where a run carries more "
        "than one observation, the desk records the most serious step named for the "
        "wall and, separately, the most serious step named for the flow; the step is "
        "never read from a label in the body of this report.",
        "",
        "| Code | Observation | Step for the wall | Step for the flow |",
        "| --- | --- | --- | --- |",
    ]
    for code, (wording, wall_step, flow_step) in DEFECTS.items():
        lines.append(
            f"| {code} | {wording} | the {ORD[wall_step]} step | the {ORD[flow_step]} step |"
        )
    lines += [
        "",
        "### C. Sources and precedence",
        "",
    ]
    src = (
        "Each entry in the record is taken from the source named beside it. "
        "The observations are the survey system record for the run."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### D. Unreadable entries",
        "",
        "Where a printed entry cannot be read, the report transcribes it as "
        "unreadable rather than guessing it from the surrounding entries. An "
        "estimated entry is never written into the record. A reader who finds an "
        "unreadable entry should ask the compiling desk for the original sheet.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | The inspection reference is printed in the register "
                "font as a single string on the survey label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["inspection_ref"].split("-")[-1]
    exemplified = "-".join(block)
    pos = block.index(ch)
    ordinal = ["first", "second", "third", "fourth", "fifth", "sixth"][pos]
    line = (
        f"| Label read-back | The final block of the inspection reference is read back "
        f"as {exemplified}; the {ordinal} symbol of that block is the {true_kind} {ch}, "
        f"not the {alt_kind} {alt_char}. |"
    )
    return line, True


def _render(idx: int, seed: int):
    variant = VARIANTS[idx % len(VARIANTS)]
    pair_key = idx // 2
    template_idx = pair_key % 3
    template = ["sewer-form-a", "sewer-prose-b", "sewer-extract-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7)
    survey = _para(doc_rng, SURVEY, 7)
    integrity = _para(doc_rng, INTEGRITY, 7)
    audit = _para(doc_rng, AUDIT, 7)
    closing = _para(doc_rng, CLOSING, 5)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_variant = variant == "derived"

    principal = case["pool"][0]
    shown_codes = case["pool"] if derived_variant else case["pool"][:1]
    struct_grade = max(DEFECTS[c][1] for c in shown_codes)
    serv_grade = max(DEFECTS[c][2] for c in shown_codes)
    serv_code = max(shown_codes, key=lambda c: DEFECTS[c][2])
    material = MATERIAL_CODES[case["mat_code"]][1]

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "inspection_ref":
            return case["inspection_ref_alt"] if conflict_target == "inspection_ref" else case["inspection_ref"]
        if field == "section":
            return case["section_alt"] if conflict_target == "section" else case["section"]
        if field == "defect_code":
            return principal
        if field == "inspected_date":
            return case["inspected_date_alt"] if conflict_target == "inspected_date" else case["inspected_date"]
        raise ValueError(field)

    def label_for(field: str) -> str:
        return {
            "inspection_ref": "Inspection reference",
            "section": "Length of run",
            "defect_code": "Principal defect",
            "inspected_date": "Day of pass",
        }[field]

    line_by_field: dict = {}
    state = {"wall_line": None}

    def record(field: str, line: str) -> None:
        if conflict_target != field and obscure != field and hide != field:
            line_by_field[field] = line

    def section_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            code = {"inspection_ref": "REF", "section": "LEN",
                    "defect_code": "DEF", "inspected_date": "DAT"}
            meaning = {"inspection_ref": "inspection reference", "section": "length of run",
                       "defect_code": "principal defect", "inspected_date": "day of pass"}
            lines += ["| Code | Meaning | Entry |", "| --- | --- | --- |"]
            for field in DISPLAY_FIELDS:
                value = shown_value(field)
                if value is None:
                    continue
                line = f"| {code[field]} | {meaning[field]} | {value} |"
                lines.append(line)
                record(field, line)
            wall_line = f"| WAL | wall code | {case['mat_code']} |"
            lines.append(wall_line)
            state["wall_line"] = wall_line
        else:
            lines += ["| Item | Entry |", "| --- | --- |"]
            for field in DISPLAY_FIELDS:
                value = shown_value(field)
                if value is None:
                    continue
                line = f"| {label_for(field)} | {value} |"
                lines.append(line)
                record(field, line)
            wall_line = f"| Wall code | {case['mat_code']} |"
            lines.append(wall_line)
            state["wall_line"] = wall_line
        return lines

    defect_lines: dict = {}

    def defect_table() -> list:
        lines = ["| Code | Observation | Position |", "| --- | --- | --- |"]
        for code in shown_codes:
            line = f"| {code} | {DEFECTS[code][0]} | {case['positions'][code]} |"
            lines.append(line)
            defect_lines[code] = line
        return lines

    def extract_table() -> list:
        rows = [
            ("inspection_ref", "| Inspection reference | " + case["inspection_ref"] + " |"),
            ("section", "| Length of run | " + case["section"] + " |"),
            ("defect_code", "| Principal defect | " + principal + " |"),
            ("inspected_date", "| Day of pass | " + case["inspected_date"] + " |"),
        ]
        lines = ["| Survey system field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__extract"] = line
        return lines

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Survey programme | {case['programme']} |",
            f"| Compiled by | {compiler}, survey desk |",
            "| Pages | seven including the appendix |",
            "| Sources filed behind this report | survey system extract, provisional field summary |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_block() -> list:
        return ["## Survey label", "", "| Label check | Entry |", "| --- | --- |", label_line, ""]

    def conflict_block() -> list:
        return (["## Survey system extract", "",
                 "The survey system transmitted the following entries for the same "
                 "run; they are reproduced here exactly as received.", ""]
                + extract_table() + [""])

    lines: list = []
    if template_idx == 0:
        lines += [f"# Sewer inspection report — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Provisional field summary" if conflict_target else "Section record"
        lines += [f"## {title}", ""] + section_table(segment_style=False) + [""]
        lines += ["## Defect observations", ""] + defect_table() + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [survey, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Sewer inspection memorandum — field and condition", "",
            f"To: survey desk file ({case['doc_ref']})", "",
            f"From: {compiler}, survey desk", "",
            "Subject: condition record for the run described below", "",
            intro, "", survey, "",
        ]
        title = "Provisional field summary" if conflict_target else "Findings"
        lines += [f"## {title}", ""] + section_table(segment_style=False) + [""]
        lines += ["## Defect observations", ""] + defect_table() + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Survey system extract — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Provisional field summary", ""] + section_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded section record", ""] + section_table(segment_style=True) + [""]
        lines += ["## Defect observations (decoded)", ""] + defect_table() + [""]
        if label_line:
            lines += label_block()
        lines += [survey, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__extract"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "inspection_ref":
        alt_fmt = case["inspection_ref_alt"]
    elif conflict_target == "section":
        alt_fmt = case["section_alt"]
    elif conflict_target == "inspected_date":
        alt_fmt = case["inspected_date_alt"]

    target_fmt = None
    if hide in ("inspection_ref", "section", "inspected_date"):
        target_fmt = case[hide]
    elif obscure in ("inspection_ref", "section", "inspected_date"):
        target_fmt = case[obscure]

    label_word = {
        "inspection_ref": "inspection reference",
        "section": "length of run",
        "defect_code": "principal defect",
        "inspected_date": "day of pass",
    }

    for field in ("inspection_ref", "section", "defect_code", "inspected_date"):
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word[field]} is printed anywhere in this report; "
                               f"the schedule, the defect table, and the appendix carry no "
                               f"such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word[field]} entry is obscured in the "
                               f"scanned report and transcribed only as unreadable, so it "
                               f"cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this report print different values for the "
                               f"{label_word[field]} and the report states no precedence "
                               f"between them, so neither governs.")
        elif field == "inspection_ref" and variant == "disambiguated":
            gold[field] = cell(case["inspection_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(case[field], "verbatim", governing_line(field))

    gold["material"] = cell(material, "derived:material_from_code", state["wall_line"])
    gold["structural_grade"] = cell(str(struct_grade), "derived:structural_grade_from_code",
                                    defect_lines[principal])
    gold["service_grade"] = cell(str(serv_grade), "derived:service_grade_from_code",
                                 defect_lines[serv_code])
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this sewer inspection report, give the inspection reference, the length of the run and the pipe wall code; the principal defect code; the condition step recorded for the wall and the step recorded for the flow; and the day of the pass.",
        "From the sewer inspection report, report the inspection reference, the length of run, the wall code, the principal defect, the wall step, the flow step, and the day of the pass.",
        "Read the sewer inspection report and state the inspection reference, the length of the run, the pipe wall code, the principal defect code, the condition step for the wall, the condition step for the flow, and the day of the pass.",
    ]
    row = {
        "id": f"sewerinspection-{idx:06d}",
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
        "principal": principal,
        "struct_grade": struct_grade,
        "serv_grade": serv_grade,
        "material": material,
        "derived_variant": derived_variant,
        "n_obs": len(shown_codes),
        "label_line": label_line,
        "case_ref": case["inspection_ref"],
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
    for name in ("material", "structural_grade", "service_grade"):
        if name in low:
            raise ValueError(f"{rid}: derived field name {name!r} printed in document")
    if "grade" in low:
        raise ValueError(f"{rid}: the word 'grade' is printed; a derived step leaks")
    for token in ("vitrified_clay", "concrete", "pvc", "cast_iron", "unknown"):
        if _word_in(token.lower(), low):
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
            pass  # computed; the source line carries the wall code or the defect code
        else:
            if _fmt(field, c["value"]) not in doc:
                raise ValueError(f"{rid}.{field}: value {_fmt(field, c['value'])!r} not printed")

    if row["gold"]["material"]["provenance"] != "derived:material_from_code":
        raise ValueError(f"{rid}: material must be derived from the wall code")
    if row["gold"]["structural_grade"]["provenance"] != "derived:structural_grade_from_code":
        raise ValueError(f"{rid}: structural step must be derived from the code")
    if row["gold"]["service_grade"]["provenance"] != "derived:service_grade_from_code":
        raise ValueError(f"{rid}: flow step must be derived from the code")
    if row["gold"]["material"]["value"] != meta["material"]:
        raise ValueError(f"{rid}: material does not match the case")
    if row["gold"]["structural_grade"]["value"] != str(meta["struct_grade"]):
        raise ValueError(f"{rid}: structural step does not match the case")
    if row["gold"]["service_grade"]["value"] != str(meta["serv_grade"]):
        raise ValueError(f"{rid}: flow step does not match the case")
    for grade in (meta["struct_grade"], meta["serv_grade"]):
        if grade not in (1, 2, 3, 4, 5):
            raise ValueError(f"{rid}: step {grade} outside one to five")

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
        if meta["n_obs"] != 1:
            raise ValueError(f"{rid}: absent variant should carry one observation")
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
        if meta["n_obs"] < 2:
            raise ValueError(f"{rid}: derived variant must list several observations")
    else:
        if meta["n_obs"] != 1:
            raise ValueError(f"{rid}: non-derived variant should carry one observation")
    if variant == "disambiguated":
        c = row["gold"]["inspection_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated inspection reference provenance wrong")
    if variant == "legible_control":
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")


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
        description="Build sewer inspection training rows.")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/sewerinspection.jsonl")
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
