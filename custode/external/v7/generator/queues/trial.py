#!/usr/bin/env python3
"""Queue builder: `trial` — one protocol criterion against one patient record.

The document is a screening packet: the criterion is reproduced **verbatim** from
`src.trial_criteria` (the harvested ClinicalTrials.gov text, backslash escapes and
all), given a packet-local identifier (INC-xx / EXC-xx) that is printed next to the
quote, and assessed against the record built from `src.patients` and
`src.observations`. The gold says whether the criterion is satisfied, which number
decided it, and why.

Two conventions are load-bearing and both are stated in the document, never assumed:

* **assessment** answers "is the quoted criterion satisfied as written", so for an
  exclusion criterion `yes` means the subject *is* excluded.
* **reason_code** names the *kind of comparison* that produced the answer:
  `value_in_range` / `value_out_of_range` when a number settles it (for a window or
  an exclusion, "in range" means inside the range that satisfies the criterion),
  `not_documented` when the record is silent, `conflicting_documentation` when two
  sources disagree and the protocol states no precedence, and `not_applicable` when
  the criterion is qualitative (a stage, a class, "no prior therapy") or does not
  apply to the subject — in that case `supporting_unit` is null because there is no
  unit to report, and that is correct, not missing data.

Twinning is a property of the *case*, not the row: a twin pair is emitted on two
consecutive `idx` values and every fact is keyed on `idx // 2`, so the two documents
are byte-identical except for the one appendix sentence (`conflict_resolved` /
`conflict_unresolved`), the one glyph (`disambiguated` / `legible_control`) or the
formula paragraph plus the transcribed row (`derived` / `verbatim_control`). Each
member carries `twin_of`, the id of its partner on the other index of the same case,
because `validate.check_twins` pairs by that link and uses the template only as a
sanity check. The template id carries the case too, so no two cases share one. The
`rng` argument is accepted for the contract, but the case is deliberately
seed-independent: a caller may shard rows across workers without the facts changing.

`verbatim_control` is not part of `VARIANTS`, but `build` accepts it because
`provenance.TWIN_PAIRS` pairs it with `derived`; the assembler must emit it if it
emits `derived`, or `validate.check_twins` reports a missing twin.

The `derived` variant makes the record settle the criterion only after arithmetic —
a ratio to the institutional upper limit of normal, an age in complete years
computed from the date of birth, or an interval in days against a four-week window.
The formula, the rounding rule and the unit conversion live in Appendix B, and the
document prints the operands but **not** the computed result: printing it would turn
"compute the ratio" into "find the ratio". `verbatim_control` is the same case with
the result written on the worksheet instead of the formula, so the pair teaches the
difference between computing and transcribing.

The unit travels with the computed quantity: in `derived`, `supporting_unit` carries
the same `derived:<rule>` provenance as `supporting_value`, because "x ULN", "years"
and "days" are part of the arithmetic that produced the answer and are not strings
the packet copies from a printed result. Demanding them literally would make the
gold depend on a sentence nobody needs to read. `verbatim_control` is the exception
that proves the rule: it prints the quantity on the worksheet, so there both cells
are `verbatim`.

Sources are optional. If `src.trial_criteria`, `src.patients` or `src.observations`
come back empty the module falls back to the small embedded lists below and says so
in the rendered Appendix C, so a build never crashes on a bare checkout.
"""

from __future__ import annotations

import datetime as _dt
import random
import re

from ..doc import Doc, corrupt, patient_id, person
from ..provenance import cell

QUEUE = "trial"
FIELDS = ["criterion_id", "assessment", "supporting_value", "supporting_unit",
          "reason_code"]

VARIANTS = ["clean", "derived", "absent", "illegible", "conflict_resolved",
            "conflict_unresolved", "disambiguated", "legible_control"]

# Variants that come in pairs. The assembler emits the pair on two consecutive `idx`
# values, so each member can name its twin without being told about it.
TWIN_VARIANT = {
    "conflict_resolved": "conflict_unresolved",
    "conflict_unresolved": "conflict_resolved",
    "disambiguated": "legible_control",
    "legible_control": "disambiguated",
    "derived": "verbatim_control",
    "verbatim_control": "derived",
}

# The twin of `derived` per provenance.TWIN_PAIRS. Accepted by build(), not listed
# in VARIANTS because the assembler asks for it explicitly.
EXTRA_VARIANTS = ["verbatim_control"]

# One sentence, one paragraph, added for conflict_resolved only. The unresolved
# twin is the same document with this paragraph removed and nothing else changed.
PRECEDENCE_SENTENCE = (
    "Where the institutional laboratory report and the screening worksheet "
    "transcription of the same specimen disagree, the laboratory report governs "
    "and the transcription is corrected from it; no other document in this packet "
    "may be used to settle a disagreement about a laboratory result."
)

# --------------------------------------------------------------------------- #
# Embedded fallbacks (only used when a source list is empty)
# --------------------------------------------------------------------------- #

CRITERION_FALLBACK = [
    {"nct": "NCT06486025", "phase": "NA", "condition": "Pre-eclampsia",
     "criterion_type": "exclusion",
     "criterion_text": "Serum creatinine levels greater than 1.1 mg/dL."},
    {"nct": "NCT01716208", "phase": "2", "condition": "B-cell chronic lymphocytic leukaemia",
     "criterion_type": "inclusion",
     "criterion_text": "Creatinine \\< 2.0 times the institutional upper limit of normal"},
    {"nct": "NCT01716208", "phase": "2", "condition": "B-cell chronic lymphocytic leukaemia",
     "criterion_type": "inclusion",
     "criterion_text": "Patients must be at least 18 years of age."},
    {"nct": "NCT01716208", "phase": "2", "condition": "B-cell chronic lymphocytic leukaemia",
     "criterion_type": "exclusion",
     "criterion_text": ("Treatment with any known therapeutic or experimental therapy "
                        "within 4 weeks prior to enrollment, or currently participating "
                        "in any other interventional clinical study.")},
    {"nct": "NCT04752150", "phase": "NA", "condition": "Breast Cancer",
     "criterion_type": "inclusion",
     "criterion_text": "American Society of Anesthesiologists (ASA) classification I-II"},
    {"nct": "NCT04752150", "phase": "NA", "condition": "Breast Cancer",
     "criterion_type": "exclusion", "criterion_text": "pregnancy or lactation,"},
]

PATIENT_FALLBACK = [
    {"patient_id": "0000000a-0000-0000-0000-000000000001", "dob": "1957-11-25",
     "sex": "M", "city": "Falmouth"},
    {"patient_id": "0000000a-0000-0000-0000-000000000002", "dob": "1987-10-02",
     "sex": "M", "city": "Harwich"},
    {"patient_id": "0000000a-0000-0000-0000-000000000003", "dob": "2006-10-04",
     "sex": "F", "city": "Woburn"},
]

OBSERVATION_FALLBACK = [
    {"patient_id": "0000000a-0000-0000-0000-000000000001", "date": "2026-08-10T09:00:00Z",
     "name": "Creatinine [Mass/volume] in Blood", "value": "1.0", "unit": "mg/dL"},
    {"patient_id": "0000000a-0000-0000-0000-000000000001", "date": "2026-08-10T09:00:00Z",
     "name": "Glomerular filtration rate [Volume Rate/Area] in Serum or Plasma by CKD-EPI",
     "value": "96.0", "unit": "mL/min/{1.73_m2}"},
]

MEDICATION_FALLBACK = [
    {"patient_id": "0000000a-0000-0000-0000-000000000001", "start": "2026-12-04T10:00:00Z",
     "name": "4 ML bevacizumab 25 MG/ML Injection"},
]

# Institutional reference interval for serum creatinine, printed in Appendix B.
INSTITUTIONAL_ULN = 1.2

# The three formulas, one per derived rule. The rule that applies is appended to
# Appendix B for `derived` only; `verbatim_control` carries the transcription
# sentence instead.
DERIVED_FORMULAS = {
    "ratio_to_uln": (
        "Formula for the ratio to the upper limit of normal: ratio = measured "
        "creatinine in mg/dL / institutional upper limit of normal in mg/dL. "
        "The institutional upper limit of normal for serum creatinine is 1.2 mg/dL "
        "and the ratio is reported to two decimal places as a multiple of that "
        "limit. The threshold comparison is applied to the reported ratio, not to "
        "the measured concentration."
    ),
    "age_years": (
        "Formula for age in complete years: age = calendar year of the screening "
        "date - calendar year of birth, less one year when the month and day of the "
        "screening date fall before the month and day of birth. Age is a whole "
        "number of years; fractions of a year are discarded and never rounded up."
    ),
    "window_days": (
        "Formula for the interval against a weeks-based window: days = date of day 1 "
        "- date of the last recorded administration, counted as the difference in "
        "calendar days. One week is taken as 7 days, so a four-week window is 28 "
        "days and the window is closed: 28 days is inside it, 29 days is outside it."
    ),
}

TRANSCRIPT_SENTENCE = (
    "The site recorded the derived quantity directly on the screening worksheet and "
    "the packet carries that transcription as the value of record, so the reader "
    "transcribes it rather than recomputing it from the source dates."
)


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #

def _rowline(row: list[str]) -> str:
    return "| " + " | ".join(str(c) for c in row) + " |"


def _date(value: str) -> _dt.date:
    return _dt.date.fromisoformat(str(value)[:10])


def _clean_text(text: str) -> str:
    """Collapse line breaks only: the quoted criterion is otherwise untouched."""
    return re.sub(r"\s*\n\s*", " ", str(text)).strip()


def _age(born: _dt.date, on: _dt.date) -> int:
    years = on.year - born.year
    if (on.month, on.day) < (born.month, born.day):
        years -= 1
    return years


def _number(text: str, pattern: str, default: float) -> float:
    m = re.search(pattern, text, re.I)
    if not m:
        return default
    try:
        return float(m.group(1))
    except (TypeError, ValueError):
        return default


def _patients(src) -> list[dict]:
    return list(src.patients) or list(PATIENT_FALLBACK)


def _observations(src) -> list[dict]:
    return list(src.observations) or list(OBSERVATION_FALLBACK)


def _medications(src) -> list[dict]:
    return list(src.medications) or list(MEDICATION_FALLBACK)


def _creatinine_patient(src) -> dict:
    with_creat = {o["patient_id"] for o in _observations(src)
                  if str(o.get("name", "")).startswith("Creatinine")}
    for patient in _patients(src):
        if patient["patient_id"] in with_creat:
            return patient
    return _patients(src)[0]


def _creatinine_series(src, pid: str) -> list[dict]:
    rows = [o for o in _observations(src)
            if o["patient_id"] == pid
            and str(o.get("name", "")).startswith("Creatinine")
            and o.get("value") not in (None, "")]
    rows.sort(key=lambda o: str(o["date"]))
    return rows or [o for o in OBSERVATION_FALLBACK
                    if str(o["name"]).startswith("Creatinine")]


def _panel(src, pid: str, when: str, limit: int = 4) -> list[dict]:
    """Other real *laboratory* results drawn on the same day, as distractors.

    Survey answers ("Address", "Housing status") sit in the same Synthea stream;
    they are not laboratory results and must not be printed as if they were.
    """
    lab_ish = ("[Mass/volume]", "[Moles/volume]", "[Volume Fraction]",
               "[#/volume]", "[Entitic", "[Ratio]", "[Volume Rate/Area]")
    out = [o for o in _observations(src)
           if o["patient_id"] == pid
           and str(o["date"])[:10] == when
           and o.get("value") not in (None, "")
           and not str(o["name"]).startswith("Creatinine")
           and any(tag in str(o["name"]) for tag in lab_ish)]
    out.sort(key=lambda o: str(o["name"]))
    return out[:limit]


def _vitals(src, pid: str, limit: int = 3) -> tuple[list[list[str]], str]:
    """The patient's most recent vital signs or haemoglobin, as record rows."""
    keep = ("Body mass index (BMI) [Ratio]", "Systolic Blood Pressure",
            "Diastolic Blood Pressure", "Heart rate", "Body Weight",
            "Hemoglobin [Mass/volume]")
    rows = [o for o in _observations(src)
            if o["patient_id"] == pid and o.get("value") not in (None, "")
            and any(str(o["name"]).startswith(k) for k in keep)]
    rows.sort(key=lambda o: (str(o["date"]), str(o["name"])))
    if not rows:
        return [], ""
    when = str(rows[-1]["date"])[:10]
    today = [o for o in rows if str(o["date"])[:10] == when][:limit]
    out = []
    for o in today:
        name = str(o["name"])
        name = name.split(" [")[0] if name.startswith("Body mass index") else name
        name = name.split(" [")[0] if name.startswith("Hemoglobin") else name
        out.append([name, str(o["value"]), str(o.get("unit") or ""), when])
    return out, when


def _criteria(src) -> list[dict]:
    pool = [c for c in (list(src.trial_criteria) or CRITERION_FALLBACK)
            if len(_clean_text(c.get("criterion_text", ""))) > 3]
    return pool or CRITERION_FALLBACK


def _pick(pool: list[dict], key: int, fragments: tuple[str, ...] = (),
          pattern: str | None = None) -> dict | None:
    """Deterministic criterion lookup: every fragment present and the pattern too."""
    wanted = []
    for c in pool:
        text = _clean_text(c.get("criterion_text", ""))
        if not all(f.lower() in text.lower() for f in fragments):
            continue
        if pattern is not None and not re.search(pattern, text, re.I):
            continue
        wanted.append(c)
    wanted.sort(key=lambda c: (str(c.get("nct", "")),
                               str(c.get("criterion_type", "")),
                               str(c.get("criterion_text", ""))))
    if not wanted:
        return None
    return wanted[key % len(wanted)]


# comparison vocabulary: the phrase the document prints and the test it applies
_OPS = {
    ">": ("greater than", lambda v, t: v > t),
    ">=": ("at least", lambda v, t: v >= t),
    "<": ("below", lambda v, t: v < t),
    "<=": ("at or below", lambda v, t: v <= t),
}


def _in_region(value: float, op: str, threshold: float) -> bool:
    return bool(_OPS[op][1](value, threshold))


def _op_phrase(op: str) -> str:
    return _OPS[op][0]


# Named threshold criteria whose deciding limb is a serum creatinine in mg/dL.
# Each entry names the criterion, the comparator the text uses and the pattern
# that pulls the number out of it, so the document never states a rule that the
# quotation does not support.
_CREATININE_TARGETS = [
    (("serum creatinine", "mg/dl"), r"=\\?<\s*([0-9.]+)\s*mg/dl", "<=",
     "the creatinine limb of the quoted criterion"),
    (("renal impairment",), r"\\?>\s*([0-9.]+)\s*mg/dl", ">",
     "the quoted criterion"),
    (("baseline creatinine",), r"≥\s*([0-9.]+)\s*mg/dl", ">=",
     "the quoted criterion"),
]


def _creatinine_target(src, key: int) -> tuple[dict, str, float, str]:
    """(criterion, comparator, threshold, limb phrase) for the creatinine families."""
    pool = _criteria(src)
    found = []
    for fragments, pattern, op, limb in _CREATININE_TARGETS:
        crit = _pick(pool, key, fragments, pattern)
        if crit is None:
            continue
        threshold = _number(crit["criterion_text"], pattern, -1.0)
        if threshold > 0:
            found.append((crit, op, threshold, limb))
    if not found:
        crit = _pick(pool, key, ("creatinine", "mg/dl")) or _criteria(src)[0]
        return crit, ">", 1.1, "the quoted criterion"
    return found[key % len(found)]


def _criteria_block(src, target: dict, key: int) -> tuple[list[dict], str]:
    """The target plus two distractors from the same trial, each with an id."""
    pool = _criteria(src)
    siblings = [c for c in pool
                if c.get("nct") == target.get("nct")
                and c.get("criterion_text") != target.get("criterion_text")]
    siblings.sort(key=lambda c: (str(c.get("criterion_type", "")),
                                 str(c.get("criterion_text", ""))))
    chosen = [target]
    if siblings:
        start = key % len(siblings)
        for i in range(min(2, len(siblings))):
            chosen.append(siblings[(start + i) % len(siblings)])
    else:
        for c in pool:
            if c.get("criterion_text") != target.get("criterion_text"):
                chosen.append(c)
            if len(chosen) == 3:
                break

    # Ids are handed out in the order the extract prints the criteria, so the
    # target is not always the first of its type.
    chosen.sort(key=lambda c: (str(c.get("criterion_type", "")),
                               str(c.get("criterion_text", ""))))
    identified, inc, exc = [], 0, 0
    target_cid = None
    for c in chosen:
        if str(c.get("criterion_type", "")).lower() == "exclusion":
            exc += 1
            cid = f"EXC-{exc:02d}"
        else:
            inc += 1
            cid = f"INC-{inc:02d}"
        row = {**c, "cid": cid, "is_target": c is target}
        identified.append(row)
        if c is target:
            target_cid = cid
    return identified, target_cid


# --------------------------------------------------------------------------- #
# Case builders — every fact is a function of `key`, never of `rng`
# --------------------------------------------------------------------------- #

def _base_case(kind: str) -> dict:
    return {"family": kind, "calc": [], "cumulative": [], "policy": [],
            "record_rows": []}


def _case_numeric(src, key: int) -> dict:
    case = _base_case("numeric_value")
    patient = _creatinine_patient(src)
    series = _creatinine_series(src, patient["patient_id"])
    obs = series[key % len(series)]
    value = str(obs["value"])
    unit = str(obs.get("unit") or "mg/dL")
    when = str(obs["date"])[:10]
    screen = _date(when) + _dt.timedelta(days=3)

    target, op, threshold, limb = _creatinine_target(src, key)
    met = _in_region(float(value), op, threshold)

    crit_list, cid = _criteria_block(src, target, key)
    lab_row = [f"Serum creatinine ({patient['city']} laboratory)", value, unit, when]
    rows = [lab_row]
    for other in _panel(src, patient["patient_id"], when):
        rows.append([str(other["name"])[:62], str(other["value"]),
                     str(other.get("unit") or ""), str(other["date"])[:10]])

    cum = [["Specimen date", "Creatinine", "Unit"]]
    for o in [r for r in series if str(r["date"])[:10] <= when][-4:]:
        cum.append([str(o["date"])[:10], str(o["value"]), str(o.get("unit") or "mg/dL")])

    case.update({
        "patient": patient, "screen": screen, "record_rows": rows,
        "cumulative": cum, "lab_row": lab_row, "crit_list": crit_list, "crit_id": cid,
        "threshold": threshold, "unit": unit,
        "policy": [
            (f"{limb.capitalize()} is satisfied when the serum creatinine is "
             f"{_op_phrase(op)} {threshold:g} {unit}. The comparison is applied to the "
             f"result on the specimen date printed in the results table, in mg/dL as "
             f"reported, and no value is recalculated or rounded to fit the threshold."),
            ("Where a criterion names a laboratory value without naming a laboratory, "
             "the institutional laboratory of the screening site is used, and the "
             "unit printed is the unit that laboratory reports."),
        ],
        "gold": {
            "assessment": "yes" if met else "no",
            "reason": "value_in_range" if met else "value_out_of_range",
            "value": value, "unit": unit, "value_prov": "verbatim",
            "unit_prov": "verbatim",
            "value_source": _rowline(lab_row),
            "unit_source": _rowline(lab_row),
        },
    })
    return case


def _case_glyph(src, key: int, crng: random.Random, obscure: bool = True) -> dict:
    case = _case_numeric(src, key)
    value = case["gold"]["value"]
    case["family"] = "glyph"
    lab_row = list(case["lab_row"])
    if obscure:
        surface, pair = corrupt(value, crng)
        if surface == value:  # corrupt() never returns the original, but be explicit
            surface, pair = value[:-1] + "0", "0/O"
        case["corrupted"] = (surface, pair)
        # The laboratory report prints the ambiguous glyph; the cumulative table,
        # which is set from the analyser export, disambiguates it.
        lab_row[1] = surface
    case["record_rows"][0] = lab_row
    case["lab_row"] = lab_row
    case["policy"] = case["policy"] + [(
        "Numeric fields in this packet are set from the analyser export and contain "
        "digits only: the letter O is never printed in a numeric field, and the "
        "cumulative results table is the authoritative rendering of the same result."
    )]
    if obscure:
        case["gold"]["value_prov"] = f"disambiguated:{pair}"
        # The gold cites the cumulative extract, which is where the clean value is
        # printed; the corrupted surface stays in the report table only.
        case["gold"]["value_source"] = _rowline(
            [str(lab_row[3]), value, str(case["unit"])])
        case["gold"]["corrupted"] = (surface, pair)
    case["gold"]["unit_source"] = _rowline(lab_row)
    return case


def _case_conflict(src, key: int) -> dict:
    case = _base_case("conflict")
    patient = _creatinine_patient(src)
    series = _creatinine_series(src, patient["patient_id"])
    obs = series[key % len(series)]
    value = str(obs["value"])
    unit = str(obs.get("unit") or "mg/dL")
    when = str(obs["date"])[:10]
    screen = _date(when) + _dt.timedelta(days=3)

    alt = f"{float(value) + 0.3:.1f}"
    if alt == value:
        alt = f"{float(value) - 0.3:.1f}"

    target, op, threshold, limb = _creatinine_target(src, key)
    met = _in_region(float(value), op, threshold)
    crit_list, cid = _criteria_block(src, target, key)

    lab_row = [f"Serum creatinine ({patient['city']} laboratory report)", value, unit, when]
    sheet_row = ["Serum creatinine (screening worksheet transcription)", alt, unit, when]

    case.update({
        "patient": patient, "screen": screen, "crit_list": crit_list, "crit_id": cid,
        "threshold": threshold, "unit": unit,
        "record_rows": [lab_row, sheet_row],
        "cumulative": [["Specimen date", "Creatinine", "Unit"],
                       [when, value, unit]],
        "lab_row": lab_row, "sheet_row": sheet_row,
        "policy": [
            (f"{limb.capitalize()} is satisfied when the serum creatinine is "
             f"{_op_phrase(op)} {threshold:g} {unit}. Two documents in this packet "
             f"carry a creatinine for the same specimen and they do not agree: the "
             f"laboratory report prints {value} {unit} and the screening worksheet "
             f"transcribes {alt} {unit}. A precedence rule stated in this appendix "
             f"decides between them where one exists; the assessment is made on the "
             "governing document only."),
        ],
        "gold": {
            "assessment": "yes" if met else "no",
            "reason": "value_in_range" if met else "value_out_of_range",
            "value": value, "unit": unit, "value_prov": "verbatim",
            "unit_prov": "verbatim",
            "value_source": _rowline(lab_row),
            "unit_source": _rowline(lab_row),
        },
    })
    return case


def _case_derived(src, key: int) -> dict:
    case = _base_case("derived")
    rule = ["ratio_to_uln", "age_years", "window_days"][key % 3]

    if rule == "ratio_to_uln":
        patient = _creatinine_patient(src)
        series = _creatinine_series(src, patient["patient_id"])
        obs = series[key % len(series)]
        measured = float(obs["value"])
        when = str(obs["date"])[:10]
        screen = _date(when) + _dt.timedelta(days=3)
        ratio = round(measured / INSTITUTIONAL_ULN, 2)
        value, unit = f"{ratio:.2f}", "x ULN"
        target = _pick(_criteria(src), key,
                       ("creatinine", "times the institutional upper limit"),
                       r"\\?<\s*([0-9.]+)\s*times the institutional")
        if target is None:
            target = _criteria(src)[0]
        limit = _number(target["criterion_text"],
                        r"\\?<\s*([0-9.]+)\s*times the institutional", 2.0)
        met = ratio < limit
        record_rows = [["Serum creatinine", f"{measured:g}", "mg/dL", when]]
        # The result is never printed: the two operands and the rule are.
        calc = (f"Working note: the comparison turns on the measured creatinine of "
                f"{measured:g} mg/dL reported on {when} and on the institutional "
                f"upper limit of normal of {INSTITUTIONAL_ULN:g} mg/dL printed in "
                f"Appendix B. The worksheet records the operands and leaves the "
                f"arithmetic to the rule.")
        transcript_row = ["Derived quantity transcribed from the site worksheet",
                          value, unit, when]
        threshold_line = (f"The quoted criterion is satisfied when the ratio of the "
                          f"measured serum creatinine to the institutional upper limit "
                          f"of normal is below {limit:g}. The institutional upper limit "
                          f"of normal is {INSTITUTIONAL_ULN:g} mg/dL for serum "
                          f"creatinine at this laboratory.")

    elif rule == "age_years":
        patient = _patients(src)[key % len(_patients(src))]
        born = _date(patient["dob"])
        screen = _dt.date(2026, 9, 14) + _dt.timedelta(days=key % 61)
        years = _age(born, screen)
        value, unit = str(years), "years"
        target = _pick(_criteria(src), key, (),
                       r"at least\s+([0-9]+)\s+years of age")
        if target is None:
            target = _criteria(src)[0]
        limit = _number(target["criterion_text"],
                        r"at least\s+([0-9]+)\s+years of age", 18)
        met = years >= limit
        record_rows = [["Date of birth", born.isoformat(), "", ""],
                       ["Screening date", screen.isoformat(), "", ""],
                       ["Sex recorded in the source record", patient.get("sex", ""), "", ""]]
        calc = (f"Working note: the comparison turns on the date of birth "
                f"{born.isoformat()} and the screening date {screen.isoformat()}. The "
                f"worksheet records the two dates and leaves the arithmetic to the "
                f"rule in Appendix B.")
        transcript_row = ["Derived quantity transcribed from the site worksheet",
                          value, unit, screen.isoformat()]
        threshold_line = (f"The quoted criterion is satisfied when age at the "
                          f"screening date is at least {limit:g} complete years. Age "
                          f"is counted in whole years from the date of birth; a "
                          f"subject who has not reached the birthday is not yet a year "
                          f"older.")

    else:  # window_days
        patient = _creatinine_patient(src)
        meds = [m for m in _medications(src)
                if m.get("patient_id") == patient["patient_id"] and m.get("start")
                and not any(t in str(m.get("name", ""))
                            for t in ("Ophthalmic", "topical", "Spray", "ACTUAT"))]
        meds.sort(key=lambda m: str(m["start"]))
        med = (meds or _medications(src))[key % len(meds or _medications(src))]
        last = _date(med["start"])
        enroll = last + _dt.timedelta(days=(key * 7 + 12) % 61)
        days = (enroll - last).days
        screen = enroll
        value, unit = str(days), "days"
        target = _pick(_criteria(src), key,
                       ("therapeutic or experimental therapy",
                        "within 4 weeks prior to enrollment"),
                       r"within\s+([0-9]+)\s+weeks prior to enrollment")
        if target is None:
            target = _criteria(src)[0]
        weeks = _number(target["criterion_text"],
                        r"within\s+([0-9]+)\s+weeks prior to enrollment", 4)
        limit = int(weeks) * 7
        met = days <= limit
        record_rows = [["Last recorded administration (systemic therapy)",
                        last.isoformat(), "", ""],
                       ["Day 1 (enrolment)", enroll.isoformat(), "", ""],
                       ["Agent recorded at that administration",
                        str(med.get("name", ""))[:46], "", ""]]
        calc = (f"Working note: the comparison turns on the last recorded "
                f"administration on {last.isoformat()} and day 1 on "
                f"{enroll.isoformat()}. The worksheet records the two dates and "
                f"leaves the arithmetic to the rule in Appendix B.")
        transcript_row = ["Derived quantity transcribed from the site worksheet",
                          value, unit, enroll.isoformat()]
        threshold_line = (f"The quoted criterion is satisfied when the interval "
                          f"between the last recorded administration and day 1 is "
                          f"{limit} days or fewer.")

    crit_list, cid = _criteria_block(src, target, key)
    case.update({
        "patient": patient, "screen": screen, "crit_list": crit_list, "crit_id": cid,
        "unit": unit, "rule": rule, "record_rows": record_rows,
        "cumulative": [],
        "calc": [calc],
        "transcript_row": transcript_row,
        "policy": [threshold_line],
        "gold": {
            "assessment": "yes" if met else "no",
            "reason": "value_in_range" if met else "value_out_of_range",
            "value": value, "unit": unit, "value_prov": f"derived:{rule}",
            # The unit belongs to the computed quantity: the packet never prints the
            # ratio's unit, so it carries the same provenance as the value.
            "unit_prov": f"derived:{rule}",
            "value_source": (f"computed by the {rule} rule in Appendix B from the "
                             f"quantities printed in the results table"),
            "unit_source": (f"the unit of the {rule} quantity computed by that rule "
                            f"in Appendix B, carried by the computed value rather "
                            f"than copied from a printed result"),
        },
    })
    return case


def _case_qualitative(src, key: int) -> dict:
    """Two traps: the record is silent, or the criterion does not apply."""
    case = _base_case("qualitative")
    flavour = key % 2
    patients = _patients(src)

    if flavour == 0:
        # A pre-anaesthetic classification belongs with a surgical subject.
        women = [p for p in patients if str(p.get("sex", "")).upper().startswith("F")]
        patient = (women or patients)[key % len(women or patients)]
        target = _pick(_criteria(src), key, (), r"\bASA\b")
        if target is None:
            target = _criteria(src)[0]
        when = "2026-08-10"
        rows, seen = _vitals(src, patient["patient_id"])
        if not rows:
            when = "2026-08-10"
            rows = [["Body mass index", "27.4", "kg/m2", when],
                    ["Systolic blood pressure", "138", "mm[Hg]", when],
                    ["Diastolic blood pressure", "84", "mm[Hg]", when]]
        else:
            when = seen
        case.update({
            "patient": patient, "screen": _date(when) + _dt.timedelta(days=22),
            "record_rows": rows,
            "cumulative": [["Item", "Value", "Unit"],
                           ["Anaesthesia pre-assessment class", "not recorded", ""]],
            "gold_qual": {"assessment": "unknown", "reason": "not_documented",
                          "value": None, "unit": None,
                          "value_prov": "absent", "unit_prov": "absent",
                          "value_source": ("the pre-anaesthetic assessment in the "
                                           "source record carries vital signs but no "
                                           "anaesthesia risk classification, so no "
                                           "class can be read from it"),
                          "unit_source": ("a classification carries no unit and the "
                                          "record states no class to report")},
            "policy": [("The quoted criterion is qualitative: it asks for a risk "
                        "classification, not a number. The record is searched for a "
                        "documented class and nothing else will do; a normal "
                        "examination, a body mass index or a blood pressure does not "
                        "stand in for a class, so when the class is absent the "
                        "assessment is unknown and the supporting unit is null.")],
        })
    else:
        males = [p for p in patients if str(p.get("sex", "")).upper().startswith("M")]
        patient = (males or patients)[key % len(males or patients)]
        sex = str(patient.get("sex", "")).upper()
        recorded = ("male" if sex.startswith("M")
                    else "female" if sex.startswith("F") else "unrecorded")
        applies = recorded == "male"  # the criterion cannot apply to this subject
        target = _pick(_criteria(src), key, (), r"pregnancy or lactation")
        if target is None:
            target = _pick(_criteria(src), key, ("pregnan",)) or _criteria(src)[0]
        when = "2026-07-22"
        rows, seen = _vitals(src, patient["patient_id"])
        rows = [["Sex recorded in the source record",
                 str(patient.get("sex", "")), "", ""]] + rows
        if not seen:
            when = "2026-07-22"
            rows += [["Haemoglobin", "14.2", "g/dL", when],
                     ["Body mass index", "24.9", "kg/m2", when]]
        else:
            when = seen
        case.update({
            "patient": patient, "screen": _date(when) + _dt.timedelta(days=14),
            "record_rows": rows,
            "cumulative": [["Item", "Value", "Unit"],
                           ["Pregnancy test",
                            "not applicable" if applies else "not recorded", ""]],
            "gold_qual": {"assessment": "no" if applies else "unknown",
                          "reason": "not_applicable" if applies else "not_documented",
                          "value": None, "unit": None,
                          "value_prov": "absent", "unit_prov": "absent",
                          "value_source": (f"the quoted criterion concerns pregnancy "
                                           f"and lactation and the source record "
                                           f"documents a subject recorded as "
                                           f"{recorded}, so no value exists to report"),
                          "unit_source": ("a criterion that cannot apply to this "
                                          "subject yields no numeric unit")},
            "policy": [(f"The quoted criterion is qualitative and, for this subject, "
                        f"inapplicable: it concerns pregnancy and lactation and the "
                        f"record documents a subject recorded as {recorded}. The "
                        f"criterion is therefore not satisfied, no supporting value "
                        f"exists, and the supporting unit is null because a "
                        f"qualitative criterion carries no unit."
                        if applies else
                        f"The quoted criterion is qualitative: it asks whether the "
                        f"subject is pregnant or lactating, not for a number, and the "
                        f"record carries no such entry. The assessment is unknown, the "
                        f"supporting value is null and the supporting unit is null "
                        f"because a qualitative criterion carries no unit.")],
        })

    crit_list, cid = _criteria_block(src, target, key)
    case.update({"crit_list": crit_list, "crit_id": cid, "family": "qualitative"})
    case["gold"] = case.pop("gold_qual")
    return case


def _make_case(src, variant: str, key: int, crng: random.Random) -> dict:
    if variant in ("clean", "illegible"):
        case = _case_numeric(src, key)
    elif variant == "disambiguated":
        case = _case_glyph(src, key, crng, obscure=True)
    elif variant == "legible_control":
        case = _case_glyph(src, key, crng, obscure=False)
    elif variant in ("conflict_resolved", "conflict_unresolved"):
        case = _case_conflict(src, key)
    elif variant in ("derived", "verbatim_control"):
        case = _case_derived(src, key)
    elif variant == "absent":
        case = _case_qualitative(src, key)
    else:
        raise ValueError(f"unknown variant {variant!r}")
    return case


# --------------------------------------------------------------------------- #
# Gold
# --------------------------------------------------------------------------- #

def _gold(case: dict, variant: str) -> dict:
    gold = dict(case["gold"])
    crit = next(c for c in case["crit_list"] if c.get("is_target"))
    quote = f"**{case['crit_id']}** — “{_clean_text(crit['criterion_text'])}”"

    criterion_cell = cell(case["crit_id"], "verbatim", quote)
    value_cell = cell(gold["value"], gold["value_prov"], gold["value_source"])
    unit_cell = cell(gold["unit"], gold["unit_prov"], gold["unit_source"])
    assessment = gold["assessment"]
    reason = gold["reason"]

    if variant == "conflict_unresolved":
        value_cell = cell(
            None, "conflict_unresolved",
            (f"the laboratory report prints {gold['value']} and the worksheet "
             f"transcription prints {case['sheet_row'][1]}, and this packet carries "
             f"no precedence rule to settle which governs"))
        assessment, reason = "unknown", "conflicting_documentation"

    elif variant == "absent":
        # qualitative case: the builder already decided assessment and reason
        pass

    elif variant == "illegible":
        surface = case.get("illegible_surface") or "the obscured field"
        value_cell = cell(
            None, "illegible",
            (f"the numeric field is printed as {surface} and the obscured digits "
             f"cannot be read from any other table in this packet; the packet "
             f"forbids reconstruction, so no value is transcribed"))
        assessment, reason = "unknown", "not_documented"

    if gold.get("corrupted"):
        value_cell["corrupted_forms"] = [gold["corrupted"][0]]

    return {
        "criterion_id": criterion_cell,
        "assessment": cell(assessment, "verbatim",
                           "Appendix A defines the three members of the assessment"),
        "supporting_value": value_cell,
        "supporting_unit": unit_cell,
        "reason_code": cell(reason, "verbatim",
                            "Appendix A states which ground for withholding an "
                            "answer applies to this record"),
    }


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #

_PROSE = {
    "site": ("Whitbourne General Hospital screens for sponsor-initiated oncology and "
             "obstetric studies under a standing site agreement. The screening "
             "coordinator assembles this packet before the eligibility discussion and "
             "the investigator of record signs it after the discussion, so that the "
             "decision can be audited against the documents that existed on the day "
             "it was taken."),
    "retrieval": ("The source documents were retrieved from the electronic health "
                  "record in the order in which they were filed: the laboratory "
                  "report first, then the cumulative results extract, then the "
                  "screening worksheet completed by the coordinator. Where the "
                  "packet quotes a protocol criterion, the quotation was copied from "
                  "the current protocol version and not from a summary, a slide deck "
                  "or a previous packet for the same study."),
    "reading": ("Nothing in this packet interprets the record. Each table reports a "
                "value exactly as the document that carries it prints it, with the "
                "unit that document uses, and the assessment is made afterwards "
                "against the quoted criterion. A reader who disagrees with the "
                "assessment can therefore redo it from the tables without asking for "
                "the source record."),
    "audit": ("The packet is retained with the subject's screening file. The "
              "coordinator's arithmetic, where the packet records any, is written out "
              "rather than left implicit, because an unsupported number in a "
              "screening file cannot be defended at a monitoring visit."),
    "limits": ("This packet is not a medical record. It reports the documents that "
               "were available at the screening date and nothing else: a value that "
               "was not filed on or before that date is not used, even where the "
               "treating team remembers it, and a value that the packet cannot read is "
               "recorded as unreadable rather than reconstructed from context."),
    "language": ("The protocol quotation is reproduced with its own punctuation, "
                 "including the escape characters that the sponsor's export leaves in "
                 "the text; those characters are part of the harvested quotation and "
                 "are not corrected here."),
}

_FILLER = [
    ("Monitoring visits take place at intervals agreed in the site agreement and the "
     "packet is made available to the monitor on the day of the visit, together with "
     "the delegation log and the training record for the staff who screened subjects."),
    ("Deviations from the screening procedure are recorded on the site's deviation log "
     "and are summarised in the monthly report to the sponsor's clinical operations "
     "group; no deviation is corrected by editing this packet after signature."),
    ("The site pharmacy confirms that no study drug has been dispensed to this subject "
     "before the eligibility decision, and the confirmation is filed with the packet."),
    ("Training records for the coordinator and the investigator are current for the "
     "protocol version quoted here, including the amendment that reissued the "
     "eligibility criteria and the laboratory manual."),
    ("The laboratory that issued the results holds accreditation for the analytes "
     "reported and operates a documented quality control programme with daily "
     "internal quality control and periodic external assessment."),
    ("Specimen handling is described in the laboratory manual: serum is separated "
     "within two hours of collection, refrigerated at the temperature the manual "
     "states, and assayed on the institutional analyser within the stability window."),
    ("Any result flagged by the laboratory as critical is telephoned to the ordering "
     "clinician at the time of verification and the call is documented in the record; "
     "the packet reproduces the filed result, not the telephone note."),
    ("The subject's identifying details are held in the site's record and are not "
     "reproduced in full here; the extract in this packet carries the identifiers the "
     "sponsor requires for the screening log and no others."),
    ("Where the packet refers to a study day, day 1 is the date of the first dose of "
     "study treatment as planned at enrolment, and any change to that date is recorded "
     "on the enrolment form rather than in this packet."),
    ("The investigator confirms that the subject was given the approved information "
     "sheet and had the opportunity to ask questions before any screening procedure "
     "that would not have been performed otherwise was carried out."),
    ("Data entry into the sponsor's system is performed from this packet within the "
     "window the sponsor sets, and the entry is verified against the source documents "
     "by a second member of staff who signs the verification page."),
    ("Queries raised by the sponsor's data management group are answered from the "
     "source documents and the answer is filed with the query; this packet is not "
     "amended to answer a query."),
    ("The site keeps a screening log that records the date of the eligibility "
     "discussion, the outcome, and the criterion that decided it, so that screen "
     "failures can be reconciled with the packets at the end of the study."),
    ("Storage of the packet follows the site's records retention schedule and the "
     "sponsor's requirement, whichever is longer, and access is restricted to staff "
     "named on the delegation log."),
]


def _header_rows(case: dict) -> list[list[str]]:
    crit = next(c for c in case["crit_list"] if c.get("is_target"))
    return [
        ["Protocol", str(crit.get("nct", ""))],
        ["Condition studied", str(crit.get("condition", ""))],
        ["Phase", str(crit.get("phase", ""))],
        ["Site", "Whitbourne General Hospital"],
        ["Investigator of record", "Dr. Imogen Sayer"],
        ["Screening coordinator", "R. Vane"],
        ["Packet reference",
         "SCR-%04d" % (sum(ord(ch) for ch in str(crit.get("nct", ""))) % 9000 + 1000)],
        ["Screening date", case["screen"].isoformat()],
    ]


def _subject_rows(case: dict, name: str, mrn: str) -> list[list[str]]:
    patient = case["patient"]
    born = _date(patient["dob"])
    return [
        ["Subject", name],
        ["Record number", mrn],
        ["Date of birth", born.isoformat()],
        ["Age at screening", f"{_age(born, case['screen'])} years"],
        ["Sex recorded", str(patient.get("sex", ""))],
        ["Town recorded", str(patient.get("city", ""))],
        ["Consent", "signed before the first screening procedure"],
    ]


def _criteria_section(doc: Doc, case: dict) -> None:
    doc.h("Criteria quoted in this packet")
    doc.p("Each criterion below is reproduced exactly as the protocol states it, with "
          "the packet identifier assigned to it on the left of the quotation. The "
          "identifier is local to this packet; the sponsor's own numbering is not "
          "reproduced, so the quotation is the only link back to the protocol text.")
    doc.table(["Packet id", "Type", "Role in this packet"],
              [[c["cid"], str(c.get("criterion_type", "")).capitalize(),
                "assessed" if c.get("is_target") else "quoted for context"]
               for c in case["crit_list"]])
    for c in case["crit_list"]:
        doc.p(f"**{c['cid']}** — “{_clean_text(c['criterion_text'])}”")
    doc.p(_PROSE["language"])


def _results_section(doc: Doc, case: dict) -> None:
    doc.h("Source results reviewed")
    doc.p("The table reproduces the results that the source documents carry, in the "
          "unit each document uses. It is not a panel ordered for this study: it is "
          "what the record contained on the screening date.")
    doc.table(["Item", "Result", "Unit", "Date"], case["record_rows"])
    if case["cumulative"]:
        lab_ish = case["family"] in ("numeric_value", "glyph", "conflict", "derived")
        doc.h("Cumulative extract" if lab_ish else "Further entries in the record", 3)
        doc.p("The cumulative extract is set from the analyser export and is used to "
              "check that a single result has been transcribed without a change of "
              "digit. It carries the same values as the report above unless the "
              "packet says otherwise."
              if lab_ish else
              "The second table carries the entries in the record that bear on the "
              "criterion. An entry that the record does not carry is marked as not "
              "recorded rather than left blank, so that a missing fact is visible.")
        doc.table(case["cumulative"][0], case["cumulative"][1:])
    for line in case["calc"]:
        doc.p(line)


def _appendices(doc: Doc, case: dict, variant: str) -> None:
    doc.appendix("A — Assessment conventions", [
        ("The assessment records whether the criterion quoted above is satisfied as "
         "written. For an inclusion criterion, yes means the subject meets it. For "
         "an exclusion criterion, yes means the subject meets the exclusion and is "
         "therefore excluded; the packet does not invert the sense of an exclusion to "
         "make it read like an inclusion."),
        ("An assessment is one of three members and nothing else: yes, no, or "
         "unknown. Unknown is an answer, not a blank: it says the documents in this "
         "packet do not settle the criterion, and the field beside it says why."),
        ("The supporting value is the single number that decided the assessment, in "
         "the unit the source document prints. Where the criterion is qualitative — a "
         "stage, a class, a history of prior therapy — the supporting value is null "
         "with a reason, and the supporting unit is null as well, because a "
         "classification has no unit."),
        ("An answer can rest on one of several grounds and the packet keeps them "
         "apart. A measured quantity may settle the criterion and fall inside the "
         "range the criterion names, or fall outside that range. The record may not "
         "contain the data the criterion asks for. Two documents may contradict each "
         "other with no stated rule to decide between them. Or the criterion may "
         "carry no numeric threshold at all, or may not apply to this subject at all. "
         "The field that records which of these happened is filled from that list and "
         "is never left blank."),
        ("Where a value is unreadable the packet records it as unreadable and does "
         "not reconstruct it: a plausible reconstruction is a fabricated datum and "
         "is treated as such."),
    ])

    doc.appendix("B — Decision policy", case["policy"])

    if variant == "conflict_resolved":
        doc.p(PRECEDENCE_SENTENCE)
    elif variant == "derived":
        doc.p(DERIVED_FORMULAS[case["rule"]])
    elif variant == "verbatim_control":
        doc.p(TRANSCRIPT_SENTENCE)

    doc.appendix("C — Document control", [
        ("Clinical facts in this packet are drawn from a de-identified synthetic "
         "record; personal names are generated and do not correspond to any person. "
         "The protocol criteria are quoted from the public ClinicalTrials.gov record "
         "for the study named in the header."),
        ("The packet is assembled from the sources named in the body and from nothing "
         "else. It records the assessment in the field list that travels with the "
         "packet, not in the body of the document, so that the body can be read "
         "without the answer already written into it."),
    ])


def _body_form(doc: Doc, case: dict, name: str, mrn: str,
               mrng: random.Random) -> None:
    doc.h("Protocol synopsis")
    doc.p(_PROSE["site"])
    doc.table(["Field", "Entry"], _header_rows(case))
    doc.h("Subject of the screening record")
    doc.table(["Field", "Entry"], _subject_rows(case, name, mrn))
    _criteria_section(doc, case)
    _results_section(doc, case)
    doc.h("Coordinator's notes")
    doc.p(_PROSE["retrieval"])
    doc.p(_PROSE["reading"])
    doc.p(_PROSE["audit"])
    doc.p(_PROSE["limits"])
    _pad_unique(doc, 3, mrng)


def _body_letter(doc: Doc, case: dict, name: str, mrn: str,
                 mrng: random.Random) -> None:
    crit = next(c for c in case["crit_list"] if c.get("is_target"))
    doc.p("From: R. Vane, screening coordinator, Whitbourne General Hospital")
    doc.p("To: Dr. Imogen Sayer, investigator of record")
    doc.p(f"Subject: eligibility review for {name}, record {mrn}, protocol "
          f"{crit.get('nct', '')}")
    doc.p("Dear Dr. Sayer,")
    doc.p(_PROSE["site"])
    doc.p(f"This letter sets out the documents I reviewed for {name} on "
          f"{case['screen'].isoformat()} and the criterion that the review turns on. "
          f"The study is {crit.get('nct', '')} in {crit.get('condition', '')}. I have "
          f"not recorded a conclusion in the body of the letter; the tables and the "
          f"quotation carry the facts and the appendix carries the conventions that "
          f"turn those facts into an assessment.")
    _criteria_section(doc, case)
    doc.p("The records I reviewed are listed below. I have kept them in the order in "
          "which the record filed them and I have not selected between them, so a "
          "disagreement between two documents remains visible in the table rather "
          "than being resolved silently in prose.")
    _results_section(doc, case)
    doc.p(_PROSE["retrieval"])
    doc.p(_PROSE["audit"])
    doc.p(_PROSE["limits"])
    _pad_unique(doc, 3, mrng)
    doc.p("If you disagree with the assessment, the tables and the appendix show what "
          "it rests on and the calculation can be redone from the source record.")
    doc.p("Yours sincerely,")
    doc.p("R. Vane, screening coordinator")


def _body_worksheet(doc: Doc, case: dict, name: str, mrn: str,
                    mrng: random.Random) -> None:
    doc.h("Screening worksheet")
    doc.p(_PROSE["site"])
    doc.table(["Item", "Entry"], _subject_rows(case, name, mrn) + _header_rows(case))
    doc.h("Checks completed before the eligibility discussion")
    doc.table(["Check", "Recorded"], [
        ["Protocol version and amendment quoted", "current version, filed with packet"],
        ["Source documents retrieved and paginated", "yes"],
        ["Criterion transcribed without paraphrase", "yes"],
        ["Assessment member chosen (circle one)", "Yes / No / Unknown"],
        ["Ground for the assessment recorded", "see Appendix A"],
    ])
    _criteria_section(doc, case)
    _results_section(doc, case)
    doc.h("Notes")
    doc.p(_PROSE["reading"])
    doc.p(_PROSE["retrieval"])
    doc.p(_PROSE["audit"])
    doc.p(_PROSE["limits"])
    _pad_unique(doc, 3, mrng)


_BODIES = [_body_form, _body_letter, _body_worksheet]
_TITLES = ["Eligibility screening record", "Eligibility review letter",
           "Screening worksheet and record extract"]


def _render(case: dict, variant: str, key: int) -> tuple[str, str]:
    skeleton = key % 3
    # Names, record numbers and neutral filler come from a stream keyed on the case
    # alone, so a twin's document is identical except where the variant must differ
    # (the glyph corruption consumes randomness from a different stream).
    mrng = random.Random(key * 7919 + 13)
    name = person(mrng)
    mrn = patient_id(mrng)
    doc = Doc(_TITLES[skeleton])
    _BODIES[skeleton](doc, case, name, mrn, mrng)
    _appendices(doc, case, variant)
    template = (f"TRIAL-{case['family'].upper().replace('_', '')}-S{skeleton}"
                f"-{key:04d}")  # one template per case: twins share it, cases do not
    return doc.render(), template


def _pad_unique(doc: Doc, count: int, rng: random.Random) -> Doc:
    """Add `count` neutral boilerplate paragraphs, each at most once.

    A fixed count, not a word target: the amount of filler must not depend on the
    variant, or a twin pair would differ in its padding as well as in the one thing
    the variant is allowed to change.
    """
    pool = list(_FILLER)
    rng.shuffle(pool)
    for line in pool[:count]:
        doc.p(line)
    return doc


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #

_QUERIES = {
    "clean": "Is the quoted trial criterion satisfied for this subject, and which value in the record decides it?",
    "derived": "Compute what the record gives for the quoted criterion and say whether the subject satisfies it.",
    "absent": "Does the record support an answer to the quoted criterion, and if not, why not?",
    "illegible": "Is the quoted trial criterion satisfied when the deciding value in the record cannot be read?",
    "conflict_resolved": "Two documents disagree about the deciding value; apply the packet's precedence rule and assess the criterion.",
    "conflict_unresolved": "Two documents disagree about the deciding value and no rule settles it; what can be reported?",
    "disambiguated": "Read the deciding value past the ambiguous glyph and assess the quoted criterion.",
    "legible_control": "Read the deciding value and assess the quoted criterion.",
    "verbatim_control": "What does the record report for the quoted criterion, transcribed rather than recomputed?",
}


def build(rng, src, variant: str, idx: int) -> dict:
    """Return one corpus row for the `trial` queue."""
    if variant not in _QUERIES:
        raise ValueError(f"unknown variant {variant!r}")

    # A twin pair sits on (2k, 2k+1); every fact is keyed on k so the two documents
    # differ only where the variant must make them differ.
    key = idx // 2
    crng = random.Random(1_000_003 * key + 17)
    case = _make_case(src, variant, key, crng)

    if variant == "illegible":
        # Obscure the deciding field, leaving the unit legible. The cumulative
        # extract must not rescue the unreadable result, or the trap is not a trap.
        row = list(case["record_rows"][0])
        row[1] = "[unclear]"
        case["record_rows"][0] = row
        case["lab_row"] = row
        case["cumulative"] = [["Item", "Value", "Unit"],
                              ["Cumulative creatinine extract",
                               "not refreshed since the previous filing", ""]]
        case["illegible_surface"] = (
            "1.[unclear]" if str(row[2]) == "mg/dL" else "[unclear]")

    if variant == "verbatim_control":
        # The control prints what the derived variant makes the reader compute, so
        # its gold is a transcription at full confidence, not a derivation.
        row = list(case["transcript_row"])
        case["record_rows"].append(row)
        case["gold"]["value_prov"] = "verbatim"
        case["gold"]["unit_prov"] = "verbatim"
        case["gold"]["value_source"] = _rowline(row)
        case["gold"]["unit_source"] = _rowline(row)

    document, template = _render(case, variant, key)
    fields = _gold(case, variant)

    row = {
        "id": f"v7-{QUEUE}-{idx:06d}",
        "queue": QUEUE,
        "template": template,
        "variant": variant,
        "document": document,
        "query": _QUERIES[variant],
        "fields": fields,
    }
    if variant in TWIN_VARIANT:
        # The assembler writes the link explicitly: check_twins pairs by `twin_of`
        # and uses the template only as a sanity check. The partner of a pair sits
        # on the other index of the same (2k, 2k+1) case.
        row["twin_of"] = f"v7-{QUEUE}-{idx + 1 if idx % 2 == 0 else idx - 1:06d}"
    return row
