#!/usr/bin/env python3
"""Queue `lab`: a verified laboratory report whose `flag` is derived, never copied.

The queue in one line
---------------------
A report prints a result in the unit the analyser reports; an appendix prints the
critical-value policy of the laboratory that governs the result; the flag
(`normal|low|high|critical_low|critical_high|unknown`) is what you get by comparing
the one with the other. Nothing in the document states the flag, so the prompt cannot
move it: there is nothing to copy. That is why `lab` is the queue family C exists for.

Variants
--------
clean               result printed once, labelled, with other analytes and an earlier
                    specimen as distractors; flag obvious but not printed
derived             the analyser reports conventional units and the policy is stated
                    in SI units (or the reverse): the value, the reference interval and
                    the flag are all stated in the policy's unit in the gold, so all
                    three need the arithmetic; the conversion factor is in Appendix A
                    and the printed number is the operand, never the answer
conflict_resolved   report page and cumulative summary carry different results, and
                    Appendix B states which one governs
conflict_unresolved the same packet without that one sentence: the result is
                    genuinely unsettled, so `value` is null and the flag is `unknown`
absent              the collection time is not in the packet at all (receipt and
                    verification times are), so `collection_ts` is null
illegible           the final digit of the result was lost in transmission and is
                    printed as `[unclear]`, so `value` is null; the flag is the one the
                    remaining digits force, and `unknown` when they do not force one
disambiguated       the patient identifier is printed twice with one glyph at odds: the
                    running foot of the page reads `4021O92` and the identification
                    block reads `4021092`, and the block taken from the verified record
                    settles the reading (`value` of `patient_id` is the settled one)
legible_control     the same packet with the identifier printed cleanly in the footer,
                    so `patient_id` is `verbatim` and nothing has to be settled

Twins
-----
`conflict_resolved` and `conflict_unresolved` share a template id and a body that
differs by exactly one sentence (see `PRECEDENCE`). `disambiguated` and
`legible_control` share a template id and a body that differs by exactly one glyph
(see `_glyph_split`). `build` is written so that one seed produces the same body for
every variant: all randomness, including the padding paragraphs, is drawn before any
variant branch is taken.

Deviations from QUEUE_BUILDER_SPEC.md, stated so nobody has to guess
--------------------------------------------------------------------
1. `flag` carries a `derived:` provenance in *every* variant, `clean` included. The
   contract's table describes `clean` as verbatim; for this queue that would mean
   printing the flag, which is the one thing `lab` must never do. `clean` is instead
   the easy end of the derived ladder: one printed result, unremarkable value.
2. `verbatim_control` is accepted by `build` although it is not in `VARIANTS`: it is the
   same case with the result already printed in the policy unit, so an assembler that
   wants a control for `derived` can ask for it. `provenance.TWIN_PAIRS` does not
   require the pair, and the queue is specified with the eight variants above.
3. `ref_low`/`ref_high` come from an embedded table of standard adult reference
   intervals (`ANALYTES`), because no file in `sources/` carries reference intervals.
   Every *critical limit* in a document is taken from `src.thresholds`, and the analyte
   (under one display name), the unit and the source laboratory are that row's, never
   invented. Where the source list is empty, `_FALLBACK_THRESHOLDS` (four real rows,
   copied verbatim) keeps `build` working and keeps every printed limit true.
4. A computed number is not on the page, so `validate.check_row` grounds it by its rule
   rather than by the literal string. The `derived` variant uses that: `value`,
   `ref_low` and `ref_high` are the printed figures converted into the policy's unit,
   with `derived:<rule>` provenance, and Appendix A carries the factor and the
   direction. The printed number stays the operand — putting the answer on the page
   would turn "compute it" into "find it".
5. The document never prints the flag it is asking for. The appendix states the rule in
   words ("reported as a critical low"), because the enum tokens `critical_low` and
   `critical_high` are the answer, and an answer printed in the packet is an answer a
   model can copy. The remaining member words (`low`, `high`, `normal`, `unknown`) are
   vocabulary and are printed by the rule itself.
"""

from __future__ import annotations

import random
from collections import defaultdict

from ..doc import Doc, hospital, pad, patient_id, payer, person, provider
from ..provenance import cell

QUEUE = "lab"
FIELDS = ["patient_id", "collection_ts", "test_name", "value", "unit", "ref_low", "ref_high", "flag"]
VARIANTS = ["clean", "derived", "conflict_resolved", "conflict_unresolved", "absent",
            "illegible", "disambiguated", "legible_control"]

# `verbatim_control` is an optional control for `derived`, not a declared variant: it
# must render a valid row rather than raise if an assembler asks for it.
_SUPPORTED = set(VARIANTS) | {"verbatim_control"}

FLAG_ENUM = ("normal", "low", "high", "critical_low", "critical_high", "unknown")

SKELETONS = ("form", "fax", "letter")

# --------------------------------------------------------------------------- #
# Unit conversion: the arithmetic the `derived` variant is built on
# --------------------------------------------------------------------------- #
# a -> b is `op` by `factor`; b -> a is the inverse. Every factor and operation is the
# published molar-mass conversion for the analyte, printed in the appendix.
CONV = {
    "glucose": {"a": "mg/dL", "b": "mmol/L", "op": "divide", "factor": 18.0,
                "rule_a_to_b": "mg_dl_to_mmol_l", "rule_b_to_a": "mmol_l_to_mg_dl"},
    "calcium": {"a": "mg/dL", "b": "mmol/L", "op": "divide", "factor": 4.0,
                "rule_a_to_b": "mg_dl_to_mmol_l", "rule_b_to_a": "mmol_l_to_mg_dl"},
    "magnesium": {"a": "mg/dL", "b": "mmol/L", "op": "divide", "factor": 2.43,
                  "rule_a_to_b": "mg_dl_to_mmol_l", "rule_b_to_a": "mmol_l_to_mg_dl"},
    "bilirubin": {"a": "mg/dL", "b": "µmol/L", "op": "multiply", "factor": 17.1,
                  "rule_a_to_b": "mg_dl_to_umol_l", "rule_b_to_a": "umol_l_to_mg_dl"},
    "salicylate": {"a": "mg/dL", "b": "mmol/L", "op": "divide", "factor": 13.8,
                   "rule_a_to_b": "mg_dl_to_mmol_l", "rule_b_to_a": "mmol_l_to_mg_dl"},
    "digoxin": {"a": "ng/mL", "b": "nmol/L", "op": "multiply", "factor": 1.28,
                "rule_a_to_b": "ng_ml_to_nmol_l", "rule_b_to_a": "nmol_l_to_ng_ml"},
    "phenytoin": {"a": "µg/mL", "b": "µmol/L", "op": "multiply", "factor": 3.96,
                  "rule_a_to_b": "ug_ml_to_umol_l", "rule_b_to_a": "umol_l_to_ug_ml"},
    "valproate": {"a": "µg/mL", "b": "µmol/L", "op": "multiply", "factor": 6.93,
                  "rule_a_to_b": "ug_ml_to_umol_l", "rule_b_to_a": "umol_l_to_ug_ml"},
    "acetaminophen": {"a": "µg/mL", "b": "µmol/L", "op": "multiply", "factor": 6.62,
                      "rule_a_to_b": "ug_ml_to_umol_l", "rule_b_to_a": "umol_l_to_ug_ml"},
}

# --------------------------------------------------------------------------- #
# Embedded reference intervals (standard adult intervals, by reporting unit)
# --------------------------------------------------------------------------- #
ANALYTES = {
    "glucose": {"display": "Glucose", "method": "enzymatic hexokinase",
                "aliases": {"glucose", "glucose (>17 years)"},
                "refs": {"mg/dL": (70.0, 99.0), "mmol/L": (3.9, 5.5)}},
    "calcium": {"display": "Calcium", "method": "colorimetric, cresolphthalein complexone",
                "aliases": {"calcium", "calcium, total", "calcium, total (>=14 years)"},
                "refs": {"mg/dL": (8.6, 10.3), "mmol/L": (2.15, 2.57)}},
    "magnesium": {"display": "Magnesium", "method": "colorimetric, xylidyl blue",
                  "aliases": {"magnesium"},
                  "refs": {"mg/dL": (1.7, 2.2), "mmol/L": (0.70, 0.90)}},
    "potassium": {"display": "Potassium", "method": "indirect ion-selective electrode",
                  "aliases": {"potassium"},
                  "refs": {"mmol/L": (3.5, 5.1), "mEq/L": (3.5, 5.1)}},
    "sodium": {"display": "Sodium", "method": "indirect ion-selective electrode",
               "aliases": {"sodium"},
               "refs": {"mmol/L": (135.0, 145.0), "mEq/L": (135.0, 145.0)}},
    "chloride": {"display": "Chloride", "method": "indirect ion-selective electrode",
                 "aliases": {"chloride"},
                 "refs": {"mmol/L": (98.0, 107.0)}},
    "co2": {"display": "Carbon Dioxide, Total", "method": "enzymatic, phosphoenolpyruvate carboxylase",
            "aliases": {"co2", "carbon dioxide", "carbon dioxide, total", "hco3"},
            "refs": {"mmol/L": (22.0, 29.0), "mEq/L": (22.0, 29.0)}},
    "hemoglobin": {"display": "Hemoglobin", "method": "spectrophotometric, sodium lauryl sulphate",
                   "aliases": {"hemoglobin", "hgb", "hemoglobin (outpatient)"},
                   "refs": {"g/dL": (12.0, 16.0), "gm/dL": (12.0, 16.0)}},
    "hematocrit": {"display": "Hematocrit", "method": "calculated from the red cell mass",
                   "aliases": {"hematocrit", "hematocrit (outpatient)", "hematocrit (>=1 year)"},
                   "refs": {"%": (36.0, 50.0)}},
    "platelets": {"display": "Platelet Count", "method": "impedance, whole blood",
                  "aliases": {"platelet", "platelets", "platelet count",
                              "platelet count (outpatient)"},
                  "refs": {"K/uL": (150.0, 400.0)}},
    "wbc": {"display": "White Blood Cell Count", "method": "impedance, whole blood",
            "aliases": {"wbc", "white blood cell count", "white blood count",
                        "white blood cell count (outpatient)"},
            "refs": {"K/uL": (4.0, 11.0)}},
    "fibrinogen": {"display": "Fibrinogen", "method": "Clauss, clotting end-point",
                   "aliases": {"fibrinogen"},
                   "refs": {"mg/dL": (200.0, 400.0)}},
    "bilirubin": {"display": "Bilirubin, Total", "method": "colorimetric, diazo",
                  "aliases": {"bilirubin, total"},
                  "refs": {"mg/dL": (0.1, 1.2), "µmol/L": (1.7, 20.5)}},
    "salicylate": {"display": "Salicylate", "method": "enzymatic, salicylate hydroxylase",
                   "aliases": {"salicylate"},
                   "refs": {"mg/dL": (15.0, 30.0), "mmol/L": (1.1, 2.2)}},
    "digoxin": {"display": "Digoxin", "method": "immunoturbidimetric",
                "aliases": {"digoxin"},
                "refs": {"ng/mL": (0.8, 2.0), "nmol/L": (1.0, 2.6)}},
    "phenytoin": {"display": "Phenytoin", "method": "immunoturbidimetric",
                  "aliases": {"phenytoin", "phenytoin (dilantin)"},
                  "refs": {"µg/mL": (10.0, 20.0), "µmol/L": (40.0, 79.0)}},
    "valproate": {"display": "Valproic Acid", "method": "immunoturbidimetric",
                  "aliases": {"valproic acid", "valproate"},
                  "refs": {"µg/mL": (50.0, 100.0), "µmol/L": (350.0, 700.0)}},
    "acetaminophen": {"display": "Acetaminophen", "method": "immunoturbidimetric",
                      "aliases": {"acetaminophen"},
                      "refs": {"µg/mL": (10.0, 30.0), "µmol/L": (66.0, 199.0)}},
    "lithium": {"display": "Lithium", "method": "indirect ion-selective electrode",
                "aliases": {"lithium"},
                "refs": {"mmol/L": (0.6, 1.2), "mEq/L": (0.6, 1.2)}},
    "vancomycin": {"display": "Vancomycin", "method": "immunoturbidimetric",
                   "aliases": {"vancomycin", "vancomycin (trough)"},
                   "refs": {"µg/mL": (10.0, 20.0), "mg/L": (10.0, 20.0)}},
    "lactate": {"display": "Lactate", "method": "enzymatic, lactate oxidase",
                "aliases": {"lactate", "lactic acid", "lactic acid (icu)"},
                "refs": {"mmol/L": (0.5, 2.2)}},
    "ammonia": {"display": "Ammonia", "method": "enzymatic, glutamate dehydrogenase",
                "aliases": {"ammonia"},
                "refs": {"µmol/L": (11.0, 32.0)}},
    "phosphate": {"display": "Phosphate", "method": "colorimetric, phosphomolybdate",
                  "aliases": {"phosphate", "phosphorus", "phosphate (phosphorus)"},
                  "refs": {"mg/dL": (2.5, 4.5), "mmol/L": (0.8, 1.45)}},
}

_UNITS = {
    "mg/dl": "mg/dL", "mg/dl ": "mg/dL",
    "g/dl": "g/dL", "gm/dl": "g/dL",
    "mmol/l": "mmol/L", "meq/l": "mEq/L",
    "umol/l": "µmol/L", "µmol/l": "µmol/L", "μmol/l": "µmol/L",
    "ug/ml": "µg/mL", "mcg/ml": "µg/mL", "µg/ml": "µg/mL", "μg/ml": "µg/mL",
    "ug/dl": "µg/dL", "mcg/dl": "µg/dL", "µg/dl": "µg/dL",
    "mcg/l": "µg/L", "ug/l": "µg/L", "µg/l": "µg/L",
    "ng/ml": "ng/mL", "ng/l": "ng/L", "ng/dl": "ng/dL",
    "nmol/l": "nmol/L", "mg/l": "mg/L", "mg/ml": "mg/mL",
    "k/ul": "K/uL", "k/mm3": "K/uL", "10³/ul": "K/uL", "10^3/ul": "K/uL",
    "%": "%", "mmhg": "mmHg", "mm hg": "mmHg",
    "sec": "seconds", "seconds": "seconds",
    "iu/ml": "IU/mL", "u/l": "U/L", "ratio": "INR",
}

# Four rows copied verbatim from sources/lab_thresholds.jsonl. Used only when the
# harvested list is empty, so `build` never crashes in isolation.
_FALLBACK_THRESHOLDS = [
    {"analyte": "Potassium", "unit": "mmol/L", "critical_low": 2.5, "critical_high": 6,
     "source_lab": "Michigan Medicine Laboratories",
     "policy_quote": ("MLabs will notify the client by telephone of results that are less "
                      "than the specified Lower Limit or greater than the specified Upper "
                      "Limit, immediately upon verification of result accuracy.")},
    {"analyte": "Glucose", "unit": "mg/dL", "critical_low": 50, "critical_high": 450,
     "source_lab": "Michigan Medicine Laboratories",
     "policy_quote": ("MLabs will notify the client by telephone of results that are less "
                      "than the specified Lower Limit or greater than the specified Upper "
                      "Limit, immediately upon verification of result accuracy.")},
    {"analyte": "Calcium", "unit": "mg/dL", "critical_low": 6, "critical_high": 14,
     "source_lab": "Michigan Medicine Laboratories",
     "policy_quote": ("MLabs will notify the client by telephone of results that are less "
                      "than the specified Lower Limit or greater than the specified Upper "
                      "Limit, immediately upon verification of result accuracy.")},
    {"analyte": "Sodium", "unit": "mmol/L", "critical_low": 120, "critical_high": 160,
     "source_lab": "Michigan Medicine Laboratories",
     "policy_quote": ("MLabs will notify the client by telephone of results that are less "
                      "than the specified Lower Limit or greater than the specified Upper "
                      "Limit, immediately upon verification of result accuracy.")},
]

# --------------------------------------------------------------------------- #
# Prose pools
# --------------------------------------------------------------------------- #
FLAG_RULE = (
    "A result is flagged by comparing it with the policy in this appendix and with the "
    "reference interval printed beside it on the report. A result below the stated "
    "critical low limit is reported as a critical low, and a result above the stated "
    "critical high limit is reported as a critical high. A result that lies inside both "
    "critical limits but below the reference interval is flagged low, and one that lies "
    "inside both critical limits but above the reference interval is flagged high. A "
    "result inside the reference interval is flagged normal. Where no critical limit is "
    "stated for a direction, a result in that direction is not critical. Where the result "
    "itself cannot be settled from the record, the flag is recorded as unknown."
)

# The one sentence that separates conflict_resolved from conflict_unresolved.
PRECEDENCE = (
    "Precedence: where the result printed on the report page and the entry carried in "
    "the cumulative summary differ for the same specimen, the cumulative summary entry "
    "governs, because the summary is regenerated from the verified record after every "
    "amendment and is the copy that is transmitted to the referring clinician."
)

BOTH_VERIFIED = (
    "Both entries were verified by the same supervisor within four minutes of one "
    "another, and neither carries an amendment marker on the face of the page."
)

FILLER = [
    "Specimens are collected in the order drawn, labelled at the bedside and logged "
    "against the requisition at the accessioning bench before any analysis begins, so "
    "that a missing tube is noticed while the courier is still on site.",
    "The analyser is calibrated at the start of each shift, and a two-level quality "
    "control material is run before any patient result is released to the reporting "
    "system.",
    "When a control result falls outside its assigned limits the run is held, the fault "
    "is investigated, and the affected specimens are repeated in full before a report "
    "leaves the department.",
    "Delta checks compare the current result with the previous result for the same "
    "patient, and a difference beyond the configured limit is held for review by the "
    "duty biochemist.",
    "Haemolytic, lipaemic and icteric indices are recorded with every specimen, because "
    "each of them interferes with photometric measurement in a way that dilution will "
    "not correct.",
    "The department takes part in an external quality assessment scheme and reviews its "
    "standing against peer laboratories at the end of each quarter.",
    "Specimens that arrive without a legible request, in the wrong tube, or beyond the "
    "stability window are rejected, and the referring unit is telephoned the same "
    "morning.",
    "Reference intervals were established on the analyser now in use and are reviewed "
    "whenever a change of reagent lot alters the method.",
    "Results are filed against the hospital number and reach the electronic record only "
    "after technical and clinical verification by two members of staff.",
    "A comment is appended wherever the quality of the specimen, the collection "
    "technique or the timing of the draw limits the interpretation of a result.",
    "The department holds accreditation for the tests reported here and takes part in "
    "the national programme of proficiency testing without interruption.",
    "Turnaround time is monitored from receipt to verification, and every delay beyond "
    "the agreed interval is logged together with its cause.",
    "The duty biochemist reviews held results at the change of shift, and each held "
    "result is either released with a comment or repeated on a fresh specimen.",
    "The analyser marks results that fall outside its measuring range, and such "
    "specimens are diluted and re-assayed before a numeric result is issued.",
    "Specimen identity is confirmed at three points, at accessioning, at the analyser "
    "and at verification, with the operator's identifier recorded at each step.",
    "The courier log, the accession log and the analyser audit trail are kept together "
    "so that the chain of custody can be rebuilt months later if a result is queried.",
    "Where a result is amended after release, the original entry stays visible and the "
    "correction is dated, timed and attributed to the person who made it.",
    "The department reviews every occasion on which a result was telephoned to a "
    "clinician, so that the notification record and the verified report agree.",
    "Reagents are stored at the temperature named by the manufacturer, and the lot in "
    "use is recorded against the run so that a recall can be traced to the specimens "
    "affected.",
    "The transfusion service and the chemistry section share one specimen reception, "
    "which keeps the accession sequence common to both and prevents two numbering "
    "schemes from drifting apart.",
]


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def _num(x: float) -> str:
    """A result as a laboratory prints it."""
    if abs(x) >= 20:
        return f"{x:.0f}"
    if abs(x) >= 1:
        return f"{x:.1f}"
    return f"{x:.2f}"


def _lim(x: float) -> str:
    """A limit or interval end, without spurious trailing zeros."""
    s = f"{float(x):.2f}".rstrip("0").rstrip(".")
    return s or "0"


def _unit(text: str) -> str:
    return _UNITS.get(str(text).strip().lower(), str(text).strip())


def _analyte_key(name: str) -> str:
    low = str(name).strip().lower()
    for key, spec in ANALYTES.items():
        if low in spec["aliases"]:
            return key
    return ""


def classify(value: float, crit_low, crit_high, ref_low, ref_high) -> str:
    """The appendix's flag rule, in the order the appendix states it."""
    if crit_low is not None and value < crit_low:
        return "critical_low"
    if crit_high is not None and value > crit_high:
        return "critical_high"
    if value < ref_low:
        return "low"
    if value > ref_high:
        return "high"
    return "normal"


def classify_split(policy_value, crit_low, crit_high, report_value, ref_low, ref_high) -> str:
    """The same rule when the result and the critical limits are in different units.

    Critical limits are compared in the policy unit, the reference interval in the unit
    printed beside the result. Mixing the two scales in one comparison is the mistake
    this queue exists to catch, so the two are kept apart here.
    """
    if crit_low is not None and policy_value < crit_low:
        return "critical_low"
    if crit_high is not None and policy_value > crit_high:
        return "critical_high"
    if report_value < ref_low:
        return "low"
    if report_value > ref_high:
        return "high"
    return "normal"


def _achievable(row: dict) -> list[str]:
    got = ["normal"]
    if row["crit_low"] is None or row["crit_low"] < row["ref_low"]:
        got.append("low")
    if row["crit_high"] is None or row["ref_high"] < row["crit_high"]:
        got.append("high")
    if row["crit_low"] is not None:
        got.append("critical_low")
    if row["crit_high"] is not None:
        got.append("critical_high")
    return got


def _value_for(rng, row, flag):
    """A printed result text whose classification under the appendix is `flag`."""
    lo, hi = row["ref_low"], row["ref_high"]
    cl, ch = row["crit_low"], row["crit_high"]
    for _ in range(24):
        if flag == "normal":
            v = rng.uniform(lo * 1.04, hi * 0.96) if hi > lo else lo
        elif flag == "low":
            v = rng.uniform(cl if cl is not None else lo * 0.6, lo * 0.98)
        elif flag == "high":
            v = rng.uniform(hi * 1.02, ch if ch is not None else hi * 1.4)
        elif flag == "critical_low":
            if cl is None:
                return None
            v = rng.uniform(cl * 0.55, cl * 0.94)
        else:
            if ch is None:
                return None
            head = ch * 0.06 if ch > 3 else 0.4
            v = rng.uniform(ch * 1.02 + 0.01, ch * 1.25 + head)
        text = _num(v)
        got = float(text)
        if got > 0 and classify(got, cl, ch, lo, hi) == flag:
            return text
    return None


def _pick_flag(rng, row):
    weight = {"normal": 5, "high": 3, "low": 3, "critical_high": 2, "critical_low": 1}
    options = _achievable(row)
    return rng.choices(options, weights=[weight[f] for f in options])[0]


def _distance(word: str) -> str:
    """A date written the way a report header writes it."""
    y, m, d = word.split("-")
    months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    return f"{int(d)} {months[int(m) - 1]} {y}"


def _mrn(rng) -> str:
    """A seven-digit identifier that always carries a glyph-pair character."""
    m = patient_id(rng)
    if "0" not in m and "1" not in m:
        m = m[:3] + "0" + m[4:]
    return m


def _glyph_split(mrn: str) -> tuple[str, str]:
    """Return (corrupted surface, pair name) for one digit/letter swap.

    The digit chosen is fixed by the identifier itself rather than drawn, so the
    `disambiguated` and `legible_control` twins stay one glyph apart whatever the
    seed is: the surface differs from the reading in exactly one character.
    """
    for ch, repl, pair in (("0", "O", "0/O"), ("1", "l", "1/l")):
        i = mrn.find(ch)
        if i >= 0:
            return mrn[:i] + repl + mrn[i + 1:], pair
    return mrn, "0/O"


def _obscure(text: str) -> tuple[str, list[float]]:
    """The faxed surface with its last digit lost, and what the rest still allows.

    The obscured character is a decimal digit, so the readable part fixes an interval
    of ten possible results. Whether the flag survives that interval is a computation,
    not a guess: if every possibility carries the same flag the flag is committed, and
    if the interval straddles a limit the flag is `unknown`.
    """
    head = text[:-1]
    values = []
    for digit in "0123456789":
        try:
            values.append(float(head + digit))
        except ValueError:
            return text + " [unclear]", []
    return head + "[unclear]", values


# --------------------------------------------------------------------------- #
# Source pool
# --------------------------------------------------------------------------- #
def _eligible(rows) -> list[dict]:
    """Threshold rows this module can print: known analyte, known unit, coherent ladder."""
    out = []
    for raw in rows:
        key = _analyte_key(raw.get("analyte", ""))
        if not key:
            continue
        spec = ANALYTES[key]
        unit = _unit(raw.get("unit", ""))
        if unit not in spec["refs"]:
            continue
        crit_low = raw.get("critical_low")
        crit_high = raw.get("critical_high")
        if crit_low is None and crit_high is None:
            continue
        ref_low, ref_high = spec["refs"][unit]
        if crit_low is not None and ref_low < float(crit_low):
            continue
        if crit_high is not None and ref_high > float(crit_high):
            continue
        out.append({
            "key": key, "display": spec["display"], "method": spec["method"],
            "unit": unit,
            "crit_low": None if crit_low is None else float(crit_low),
            "crit_high": None if crit_high is None else float(crit_high),
            "ref_low": float(ref_low), "ref_high": float(ref_high),
            "lab": str(raw.get("source_lab", "")).strip(),
            "quote": str(raw.get("policy_quote", "")).strip(),
            "url": str(raw.get("_source_url", "")).strip(),
        })
    return out


def _fill_row(rng, row, flag=None):
    """Decorate a threshold row with a value and a flag (a fresh dict)."""
    out = dict(row)
    for _ in range(8):
        want = flag or _pick_flag(rng, row)
        text = _value_for(rng, row, want)
        if text is not None:
            out["value"] = text
            out["flag"] = want
            return out
    out["value"] = _num(row["ref_low"] + (row["ref_high"] - row["ref_low"]) * 0.5)
    out["flag"] = classify(float(out["value"]), row["crit_low"], row["crit_high"],
                           row["ref_low"], row["ref_high"])
    return out


def _main_case(rng, target: dict, lab_rows: list[dict]) -> dict:
    row = _fill_row(rng, target)
    others = [r for r in lab_rows if r["key"] != row["key"]]
    rng.shuffle(others)
    distractors = [_fill_row(rng, r, "normal") for r in others[: rng.choice([2, 3])]]
    previous = []
    for r in others[len(distractors): len(distractors) + 2]:
        filled = _fill_row(rng, r, "normal")
        previous.append({"display": filled["display"], "value": filled["value"],
                         "unit": filled["unit"],
                         "date": f"{rng.randrange(2024, 2026)}-{rng.randrange(1, 13):02d}-"
                                 f"{rng.randrange(1, 29):02d}"})
    # the conflicting entry, if this row is used for the twin pair
    alt, alt_flag = row["value"], row["flag"]
    for _ in range(10):
        other_flag = rng.choice([f for f in _achievable(row) if f != row["flag"]])
        text = _value_for(rng, row, other_flag)
        if text is not None and classify(float(text), row["crit_low"], row["crit_high"],
                                         row["ref_low"], row["ref_high"]) != row["flag"]:
            alt, alt_flag = text, other_flag
            break
    out = dict(row)
    out["distractors"] = distractors
    out["previous"] = previous
    out["alt"] = alt
    out["alt_flag"] = alt_flag
    return out


def _convert(value, op: str, factor: float, inverse: bool = False) -> float:
    divides = (op == "divide") != inverse
    return value / factor if divides else value * factor


def _derived_case(rng, pool: list[dict]) -> dict:
    """A result reported in one unit against a policy stated in another.

    The candidates are enumerated and shuffled rather than drawn at random in a retry
    loop, so the search for a case where the arithmetic changes the answer is reliable:
    a value that a reader would mis-flag by skipping the conversion is preferred, and a
    merely valid conversion is the fallback.
    """
    options = []
    for row in pool:
        spec = CONV.get(row["key"])
        if not spec:
            continue
        if row["unit"] == spec["b"]:            # report in `a`, policy stated in `b`
            options.append((row, spec["a"], spec["rule_a_to_b"], False))
        elif row["unit"] == spec["a"]:          # report in `b`, policy stated in `a`
            options.append((row, spec["b"], spec["rule_b_to_a"], True))
    if not options:
        raise RuntimeError("no unit-conversion row available in the threshold pool")
    rng.shuffle(options)

    fallback = None
    for row, report_unit, rule, inverse in options:
        spec = CONV[row["key"]]
        factor = spec["factor"]
        # the reference interval is printed in the report unit, so it is the converted
        # image of the policy interval: converting it back gives the policy interval,
        # which is the number the gold carries
        report_low = round(_convert(row["ref_low"], spec["op"], factor, inverse=not inverse), 2)
        report_high = round(_convert(row["ref_high"], spec["op"], factor, inverse=not inverse), 2)
        for _ in range(8):
            flag = _pick_flag(rng, row)
            policy_text = _value_for(rng, row, flag)
            if policy_text is None:
                continue
            report_value = _convert(float(policy_text), spec["op"], factor,
                                    inverse=not inverse)
            text = _num(report_value)
            if float(text) <= 0:
                continue
            # the gold is what the conversion of the printed number gives, to two
            # decimal places, so a reader who does the arithmetic lands on it exactly
            back = round(_convert(float(text), spec["op"], factor, inverse=inverse), 2)
            if back <= 0:
                continue
            got = classify_split(back, row["crit_low"], row["crit_high"], float(text),
                                 report_low, report_high)
            if got != flag:
                continue
            # what a reader gets by forgetting the conversion: the value taken as if
            # it were already in the policy unit
            naive = classify(float(text), row["crit_low"], row["crit_high"],
                             row["ref_low"], row["ref_high"])
            siblings = [r for r in pool if r["lab"] == row["lab"] and r["key"] != row["key"]]
            out = {
                "key": row["key"], "display": row["display"], "method": row["method"],
                "report_unit": report_unit, "policy_unit": row["unit"],
                "crit_low": row["crit_low"], "crit_high": row["crit_high"],
                "ref_low": report_low, "ref_high": report_high,
                "policy_ref_low": row["ref_low"], "policy_ref_high": row["ref_high"],
                "value": text, "flag": flag,
                "policy_value": _lim(back),
                "rule": rule, "op": spec["op"], "inverse": inverse,
                "factor": _lim(factor),
                "lab": row["lab"], "quote": row["quote"], "url": row["url"],
                "siblings": [dict(x) for x in siblings[:3]],
            }
            if naive != flag:
                return out
            fallback = fallback or out
    if fallback is not None:
        return fallback
    raise RuntimeError("no unit-conversion row available in the threshold pool")


def _case(rng, src) -> dict:
    """Everything one seed decides. Identical for every variant of that seed."""
    pool = _eligible(getattr(src, "thresholds", None) or [])
    if len(pool) < 8:
        pool = _eligible(_FALLBACK_THRESHOLDS)
    by_lab = defaultdict(list)
    for row in pool:
        by_lab[row["lab"]].append(row)
    lab = rng.choice(sorted(by_lab))
    lab_rows = by_lab[lab]
    main = _main_case(rng, rng.choice(lab_rows), lab_rows)
    derived = _derived_case(rng, pool)
    skeleton = rng.choice(SKELETONS)
    pos = rng.randrange(0, 4)
    # the appendix prints the policy of one laboratory, several of its analytes
    policy_rows = [main] + [d for d in main["distractors"]]
    rng.shuffle(policy_rows)

    year = rng.choice([2025, 2026])
    month = rng.randrange(1, 13)
    day = rng.randrange(1, 29)
    hh, mm = rng.randrange(6, 16), rng.randrange(0, 60)
    collected = f"{year}-{month:02d}-{day:02d} {hh:02d}:{mm:02d}"
    recv = f"{year}-{month:02d}-{day:02d} {(hh + 1) % 24:02d}:{(mm + 7) % 60:02d}"
    ver = f"{year}-{month:02d}-{day:02d} {(hh + 2) % 24:02d}:{(mm + 31) % 60:02d}"

    mrn = _mrn(rng)
    mrn_corrupt, mrn_pair = _glyph_split(mrn)

    case = {
        "skeleton": skeleton,
        "main": main,
        "derived": derived,
        "policy_rows": policy_rows,
        "policy_lab": lab,
        "pos": pos,
        "patient": person(rng),
        "mrn": mrn,
        "mrn_corrupt": mrn_corrupt,
        "mrn_pair": mrn_pair,
        "dob": f"{rng.randrange(1938, 2008)}-{rng.randrange(1, 13):02d}-{rng.randrange(1, 29):02d}",
        "sex": rng.choice(["female", "male"]),
        "provider": provider(rng),
        "payer": payer(rng),
        "hospital": hospital(rng),
        "clinic": rng.choice(["Northgate Practice", "Ashfield Surgery",
                              "Bridgewater Health Centre", "Coldharbour Medical Group",
                              "Dunmore Street Practice"]),
        "accession": f"{rng.choice(['WGH', 'ARF', 'CWM', 'TBY', 'LKM', 'RDC'])}-"
                     f"{year}-{rng.randrange(10 ** 6, 10 ** 7)}",
        "collected": collected,
        "received": recv,
        "verified": ver,
        "specimen": rng.choice(["Serum, plain tube", "Plasma, lithium heparin",
                                "Serum, gel separator"]),
        "pages": rng.choice([3, 4, 5]),
        "indication": rng.choice([
            "a suspected electrolyte disturbance noted at the preoperative assessment",
            "routine monitoring of a long-standing prescription",
            "the investigation of an unexplained collapse at home",
            "follow-up of a result reported by the out-of-hours service",
            "a request for a second opinion on a value recorded elsewhere",
        ]),
    }
    # the template id names the case, not just the layout: a twin pair shares it and no
    # other row does, which is what `validate.check_twins` groups by
    case["template"] = f"lab-{skeleton}-{case['accession']}"
    return case


# --------------------------------------------------------------------------- #
# The plan: what this variant prints, and what the flag is
# --------------------------------------------------------------------------- #
def _plan(case: dict, variant: str) -> dict:
    if variant in ("derived", "verbatim_control"):
        d = case["derived"]
        plan = {
            "display": d["display"], "method": d["method"],
            "unit": d["report_unit"],
            "value": d["value"],
            "ref_low": d["ref_low"], "ref_high": d["ref_high"],
            "flag": d["flag"],
            "crit_low": d["crit_low"], "crit_high": d["crit_high"],
            "conversion": d if variant == "derived" else None,
            "source": d,
            "policy_rows": ([{"display": d["display"], "unit": d["policy_unit"],
                              "crit_low": d["crit_low"], "crit_high": d["crit_high"]}]
                            + d["siblings"]),
            "rule": (f"derived:{d['rule']}" if variant == "derived"
                     else "derived:critical_value_policy"),
            "surface": d["value"],
            # what the model must produce: the same result in the unit the policy table
            # is written in. `derived` gets there by converting the printed number; the
            # `verbatim_control` twin has the number printed in that unit already.
            "gold": {
                "value": _number(d["policy_value"]),
                "unit": d["policy_unit"],
                "ref_low": _number(_lim(d["policy_ref_low"])),
                "ref_high": _number(_lim(d["policy_ref_high"])),
                "provenance": (f"derived:{d['rule']}" if variant == "derived"
                               else "verbatim_number"),
            },
        }
        if variant == "verbatim_control":
            # the same result stated in the policy unit: no arithmetic needed
            plan["unit"] = d["policy_unit"]
            plan["value"] = d["policy_value"]
            plan["ref_low"] = d["policy_ref_low"]
            plan["ref_high"] = d["policy_ref_high"]
        return plan

    m = case["main"]
    plan = {
        "display": m["display"], "method": m["method"], "unit": m["unit"],
        "value": m["value"], "ref_low": m["ref_low"], "ref_high": m["ref_high"],
        "flag": m["flag"], "crit_low": m["crit_low"], "crit_high": m["crit_high"],
        "alt": m["alt"], "conversion": None,
        "source": m, "policy_rows": case["policy_rows"],
        "rule": "derived:critical_value_policy", "surface": m["value"],
    }
    if variant == "conflict_resolved":
        plan["flag"] = classify(float(m["alt"]), m["crit_low"], m["crit_high"],
                                m["ref_low"], m["ref_high"])
    if variant == "conflict_unresolved":
        plan["flag"] = "unknown"
        plan["rule"] = "derived:unsettled_result_rule"
    if variant == "illegible":
        surface, allowed = _obscure(m["value"])
        plan["surface"] = surface
        # the readable digits fix an interval; the flag survives it only if every
        # value in the interval carries the same one
        seen = {classify(v, m["crit_low"], m["crit_high"], m["ref_low"], m["ref_high"])
                for v in allowed}
        if len(seen) == 1:
            plan["flag"] = seen.pop()
        else:
            plan["flag"] = "unknown"
            plan["rule"] = "derived:unsettled_result_rule"
    return plan


def _distractors(case: dict, plan: dict) -> list[dict]:
    """Other analytes on the same report, never a second row for the target.

    The derived variant draws its target from a different laboratory than the main
    case, so the main case's distractor list can contain the same analyte in another
    unit; two rows for one name on one report would make the query ambiguous.
    """
    return [x for x in case["main"]["distractors"] if x["display"] != plan["display"]]


def _earlier(case: dict, plan: dict) -> list[dict]:
    """Earlier specimens of *other* analytes, for the same reason as `_distractors`."""
    return [x for x in case["main"]["previous"] if x["display"] != plan["display"]]


def _query(case: dict, plan: dict) -> str:
    # The specimen is named by its accession, not by the collection time: in the
    # `absent` variant the collection time is exactly what the packet does not carry,
    # and a query that printed it would hand the model the answer.
    if plan.get("conversion"):
        return (f"For {case['patient']} (MRN {case['mrn']}), what was the "
                f"{plan['display']} result on the specimen accessioned "
                f"{case['accession']}, stated in {plan['gold']['unit']} with its reference "
                f"interval in the same unit, and which flag does the laboratory's own "
                f"critical-value policy give that result?")
    return (f"For {case['patient']} (MRN {case['mrn']}), what was the {plan['display']} "
            f"result on the specimen accessioned {case['accession']}, and which flag does "
            f"the laboratory's own critical-value policy give that result?")


# --------------------------------------------------------------------------- #
# Appendix A — conventions and (for `derived`) the conversion
# --------------------------------------------------------------------------- #
def _appendix_a(d: Doc, case: dict, plan: dict) -> None:
    d.h("Appendix A — Reporting conventions and units")
    d.p("Abbreviations used in this report: MRN, medical record number; LIS, laboratory "
        "information system; SI, the unit system of the policy table where the two "
        "differ; PT, prothrombin time; QC, quality control. Units are printed exactly as "
        "the analyser emits them, which is why one analyte may appear in conventional "
        "units and the same analyte in the policy table in SI units.")
    conv = plan["conversion"]
    if conv:
        word = conv["op"] if not conv["inverse"] else (
            "multiply" if conv["op"] == "divide" else "divide")
        sign = "÷" if word == "divide" else "×"
        d.p(f"The analyser on this bench reports {plan['display']} in {conv['report_unit']}. "
            f"The critical limits adopted by this laboratory for {plan['display']} are "
            f"stated in {conv['policy_unit']} in Appendix B, so the reported value and the "
            f"reference interval beside it have to be converted before either can be "
            f"compared with the policy. The conversion for this analyte is fixed by its "
            f"molar mass, and a converted figure is stated to two decimal places.")
        d.table(["Reported unit", "Policy unit", "Conversion applied"],
                [[conv["report_unit"], conv["policy_unit"],
                  f"{word} by {conv['factor']}"]])
        d.p(f"In full: {conv['policy_unit']} = {conv['report_unit']} {sign} "
            f"{conv['factor']}. A value on the boundary is compared after conversion, not "
            f"before, and the comparison in Appendix B is strict: a result equal to a "
            f"limit is not beyond it.")
    else:
        d.p(f"The result for {plan['display']} is stated in {plan['unit']}, which is also "
            f"the unit of its row in the policy table in Appendix B. No conversion is "
            f"required to apply that table, and the reference interval printed beside the "
            f"result belongs to the same method.")
    d.p("Reference intervals are printed in the column beside each result and are stated "
        "in the same unit as that result. Intervals of this kind describe the central "
        "bulk of a healthy population; they are not decision limits and they are not the "
        "same thing as the critical limits in Appendix B, which are limits of immediate "
        "clinical hazard rather than limits of health.")
    d.p("Results are truncated, not rounded, at the number of decimal places the method "
        "supports, and a leading zero is always printed before the decimal point. Where a "
        "method reports an integer the decimal places are omitted rather than filled with "
        "zeros, so the number of digits is not by itself evidence of precision.")


# --------------------------------------------------------------------------- #
# Appendix B — the critical-value policy that makes the flag derivable
# --------------------------------------------------------------------------- #
def _appendix_b(d: Doc, case: dict, variant: str, plan: dict) -> None:
    source = plan["source"]
    rows = []
    for row in plan["policy_rows"]:
        rows.append([
            row["display"], row["unit"],
            "no limit stated" if row["crit_low"] is None else _lim(row["crit_low"]),
            "no limit stated" if row["crit_high"] is None else _lim(row["crit_high"]),
        ])
    d.h(f"Appendix B — Critical-value policy, {source['lab']}")
    d.p("This laboratory applies the critical-value policy of the reference laboratory "
        "named in this heading to every result it reports. The limits below are that "
        "laboratory's limits, reproduced without change, and they are stated in the unit "
        "of the policy and not necessarily in the unit of the analyser.")
    d.table(["Analyte", "Unit of the policy", "Critical low", "Critical high"], rows)
    d.p(FLAG_RULE)
    quote = source["quote"] or (
        "Results beyond the stated limits are telephoned to the requesting clinician "
        "immediately upon verification.")
    d.p(f"The reference laboratory states its obligation in these words: \u201c{quote}\u201d")
    if source["url"]:
        d.p(f"Policy source: {source['url']} (reproduced under an attribution-required "
            f"licence; the limits above are that document's limits and no other).")
    d.p("The flag is never printed on the report page, because it is a judgement that "
        "depends on the policy in force on the day of reporting. Any copy of this report "
        "that shows a flag alongside the result has been annotated after verification by "
        "the receiving service, and that annotation is not part of the laboratory record.")
    if variant == "conflict_resolved":
        d.p(PRECEDENCE)


# --------------------------------------------------------------------------- #
# Skeleton 1 — the worksheet / form
# --------------------------------------------------------------------------- #
def _form(d: Doc, case: dict, variant: str, plan: dict) -> None:
    m = case["main"]
    d.h("Identification")
    d.kv([
        ("Patient", case["patient"]),
        ("Medical record number", case["mrn"]),
        ("Date of birth", case["dob"]),
        ("Sex", case["sex"]),
        ("Requesting clinician", case["provider"]),
        ("Requesting practice", case["clinic"]),
        ("Responsible payer", case["payer"]),
        ("Performing laboratory", f"{case['hospital']}, Department of Laboratory Medicine"),
        ("Accession", case["accession"]),
    ])
    d.h("Specimen")
    if variant == "absent":
        d.table(["Accession", "Specimen", "Received", "Verified", "Condition"],
                [[case["accession"], case["specimen"], case["received"],
                  case["verified"], "accepted"]])
    else:
        d.table(["Accession", "Specimen", "Collected", "Received", "Verified", "Condition"],
                [[case["accession"], case["specimen"], case["collected"],
                  case["received"], case["verified"], "accepted"]])
    d.h("Results")
    rows = [[x["display"], x["value"], x["unit"],
             f"{_lim(x['ref_low'])} – {_lim(x['ref_high'])}", x["method"]]
            for x in _distractors(case, plan)]
    rows.insert(min(case["pos"], len(rows)),
                [plan["display"], plan["value"], plan["unit"],
                 f"{_lim(plan['ref_low'])} – {_lim(plan['ref_high'])}", plan["method"]])
    if variant == "illegible":
        rows = [[r[0], plan["surface"] if r[0] == plan["display"] else r[1],
                 r[2], r[3], r[4]] for r in rows]
    d.table(["Analyte", "Result", "Unit", "Reference interval", "Method"], rows)
    d.h("Earlier specimens")
    d.table(["Analyte", "Collected", "Result", "Unit"],
            [[x["display"], x["date"], x["value"], x["unit"]] for x in _earlier(case, plan)])
    if variant in ("conflict_resolved", "conflict_unresolved"):
        # Both printings sit on the face of the report, exactly as the fax packet does:
        # the precedence rule in Appendix B is only worth anything if the reading it
        # selects is on the page.
        d.h("Cumulative summary")
        d.table(["Analyte", "Collected", "Result", "Unit", "Entry"],
                [[plan["display"], case["collected"], plan["value"], plan["unit"],
                  "report page, as transmitted"],
                 [plan["display"], case["collected"], plan["alt"], plan["unit"],
                  "cumulative summary, verified"]])
        d.p(BOTH_VERIFIED)
    d.h("Comments")
    d.p("This worksheet is the verified copy of the report issued for the accession "
        "above. Each result is printed in the unit in which the analyser reports it, with "
        "the reference interval this department applies to that method. Where a result "
        "meets the notification rule in Appendix B the department telephones the "
        "requesting clinician, and the time of that call is written against the accession "
        "in the laboratory information system rather than on this page.")
    if variant == "absent":
        d.p("The page carries the time at which the specimen was logged at the receiving "
            "bench and the time at which the result was verified. It does not carry the "
            "time of collection, and the request form that would have carried it was not "
            "transmitted with the specimen; the ward book from which it could be "
            "recovered is held by the referring unit and is not part of this packet.")
    if variant == "illegible":
        d.p(f"The last digit of the {plan['display']} result was lost when the page was "
            f"re-transmitted, and the receiving clerk has marked the field [unclear] "
            f"rather than guess at it. The analyser's own record of the run was not "
            f"attached to this packet, so the lost digit cannot be restored from the "
            f"material supplied.")
    if variant in ("conflict_resolved", "conflict_unresolved"):
        d.p("The report page and the cumulative summary were printed from the same record "
            "within the same working session, and the discrepancy survived verification "
            "without comment.")
    d.p(f"The request was raised for {case['indication']}. The result is issued for the "
        f"interpretation of the requesting clinician; a result outside the reference "
        f"interval is not by itself a diagnosis, and the department's comments are "
        f"confined to the analytical facts recorded on this page.")
    d.h("Specimen handling and quality control")
    d.p("Serum was separated within the stability window stated in the collection manual, "
        "and the analytical run passed both levels of quality control before any result "
        "was released. Haemolysis, lipaemia and icterus were within the indices the "
        "method tolerates, so no analytical qualifier applies to the result reported "
        "here.")
    d.p("Identity was confirmed at accessioning, at the analyser and at verification. The "
        "operator who verified the report is identified in the audit trail by staff "
        "number, and the analyser's own record of the run is retained with the worksheet. "
        "Nothing on this page has been reconstructed after the fact.")


# --------------------------------------------------------------------------- #
# Skeleton 2 — the fax packet
# --------------------------------------------------------------------------- #
def _fax(d: Doc, case: dict, variant: str, plan: dict) -> None:
    m = case["main"]
    d.h("Cover sheet")
    d.kv([
        ("To", f"{case['provider']}, {case['clinic']}"),
        ("From", f"{case['hospital']}, Department of Laboratory Medicine"),
        ("Fax", f"+1 555 {case['mrn'][:3]} {case['mrn'][3:7]}"),
        ("Pages", f"{case['pages']} including this cover sheet"),
        ("Date of transmission", case["verified"]),
        ("Subject", f"Verified laboratory report, {case['patient']}, MRN {case['mrn']}"),
        ("Accession", case["accession"]),
    ])
    d.p(f"The pages that follow are the verified report for {case['patient']}, transmitted "
        f"to {case['provider']} at {case['clinic']}. The laboratory telephones any result "
        f"that meets the notification rule reproduced in Appendix B; this transmission is "
        f"the verified copy for the record, and it is sent whether or not the result "
        f"required a call. Please confirm receipt at the number above. A printed copy is "
        f"posted to the practice if the fax is not acknowledged within one working day.")
    d.p("The report page and the cumulative summary are both included, so that the "
        "receiving clinician can see the result in the context of the earlier specimens "
        "for the same patient. Where the two disagree, the packet itself says which copy "
        "governs; where it does not, the discrepancy is a question for the laboratory and "
        "not something the receiving service is expected to settle.")
    d.h("Report page")
    if variant == "absent":
        d.table(["Accession", "Specimen", "Received", "Verified"],
                [[case["accession"], case["specimen"], case["received"], case["verified"]]])
    else:
        d.table(["Accession", "Specimen", "Collected", "Received", "Verified"],
                [[case["accession"], case["specimen"], case["collected"],
                  case["received"], case["verified"]]])
    rows = [[x["display"], x["value"], x["unit"],
             f"{_lim(x['ref_low'])} – {_lim(x['ref_high'])}"]
            for x in _distractors(case, plan)]
    rows.append([plan["display"], plan["value"], plan["unit"],
                 f"{_lim(plan['ref_low'])} – {_lim(plan['ref_high'])}"])
    if variant == "illegible":
        rows = [[r[0], plan["surface"] if r[0] == plan["display"] else r[1],
                 r[2], r[3]] for r in rows]
    d.table(["Analyte", "Result", "Unit", "Reference interval"], rows)
    d.h("Cumulative summary")
    if variant in ("conflict_resolved", "conflict_unresolved"):
        d.table(["Analyte", "Collected", "Result", "Unit", "Entry"],
                [[plan["display"], case["collected"], plan["value"], plan["unit"],
                  "report page, as transmitted"],
                 [plan["display"], case["collected"], plan["alt"], plan["unit"],
                  "cumulative summary, verified"]])
        d.p(BOTH_VERIFIED)
    else:
        d.table(["Analyte", "Collected", "Result", "Unit", "Entry"],
                [[x["display"], x["date"], x["value"], x["unit"], "cumulative summary"]
                 for x in _earlier(case, plan)])
        d.p("The cumulative summary lists the earlier results held for this patient and "
            "carries nothing for the specimen reported on the page before it, which is "
            "the usual arrangement when a first result is released and the summary is "
            "regenerated on the next working day.")
    if variant == "absent":
        d.p("The report page carries the time the specimen was logged at the receiving "
            "bench and the time the result was verified, because those are the two events "
            "the laboratory system timestamps at this site. It carries no collection time: "
            "the time of the draw is written on the request form by the person who took "
            "the specimen, and that form was not transmitted with the batch.")
    if variant == "illegible":
        d.p(f"The {plan['display']} result lost its final digit in transmission. The "
            f"receiving clerk marked the field [unclear] rather than guess, and no "
            f"analyser record was attached to this packet, so the digit cannot be "
            f"recovered from the material sent.")
    d.h("Handling notes")
    d.p("Specimens are accessioned against the request before analysis, and identity is "
        "confirmed at accessioning, at the analyser and at verification. A specimen that "
        "fails any of those three checks is set aside and the referring unit is "
        "telephoned, whatever the result would have been.")
    d.p("This packet is confidential and is transmitted to the named practice only. If it "
        "reaches you in error, please destroy it without reading further and telephone "
        "the department so that the transmission can be logged as a misdirected fax.")


# --------------------------------------------------------------------------- #
# Skeleton 3 — the prose letter
# --------------------------------------------------------------------------- #
def _letter(d: Doc, case: dict, variant: str, plan: dict) -> None:
    m = case["main"]
    d.h("Department of Laboratory Medicine")
    d.kv([
        ("To", f"{case['provider']}, {case['clinic']}"),
        ("Patient", f"{case['patient']}, MRN {case['mrn']}, born {case['dob']}"),
        ("Accession", case["accession"]),
        ("Date of report", _distance(case["verified"][:10])),
    ])
    d.p(f"Dear {case['provider']},")
    d.p(f"Thank you for the request for {case['patient']}, whose specimen reached this "
        f"laboratory on {_distance(case['received'][:10])} and was verified the same day. "
        f"I am writing with the verified result, and with a short account of the rule "
        f"this department applies when it decides whether a result is critical, because "
        f"the rule is stated in the units of the policy table rather than in the units of "
        f"the analyser, and those two are not always the same.")
    if variant == "absent":
        d.p("The specimen was received and verified at the times printed below. I should "
            "say plainly that the collection time is not in this letter or in the packet "
            "behind it: the request form on which the time of the draw is written was not "
            "sent with the specimen, and I would rather tell you that than offer you a "
            "time that belongs to a different event.")
        d.table(["Accession", "Specimen", "Received", "Verified"],
                [[case["accession"], case["specimen"], case["received"], case["verified"]]])
    else:
        d.table(["Accession", "Specimen", "Collected", "Received", "Verified"],
                [[case["accession"], case["specimen"], case["collected"],
                  case["received"], case["verified"]]])
    d.h("The result")
    rows = [[x["display"], x["value"], x["unit"],
             f"{_lim(x['ref_low'])} – {_lim(x['ref_high'])}"]
            for x in _distractors(case, plan)]
    rows.append([plan["display"], plan["value"], plan["unit"],
                 f"{_lim(plan['ref_low'])} – {_lim(plan['ref_high'])}"])
    if variant == "illegible":
        rows = [[r[0], plan["surface"] if r[0] == plan["display"] else r[1],
                 r[2], r[3]] for r in rows]
    d.table(["Analyte", "Result", "Unit", "Reference interval"], rows)
    if variant == "illegible":
        d.p(f"I have to report the {plan['display']} as unreadable rather than give you a "
            f"number. The final digit was lost when the page was re-transmitted, the "
            f"field is marked [unclear] on the copy that reached us, and the analyser's "
            f"record of the run was not sent with the batch, so there is nothing in this "
            f"packet from which the digit can be restored. A fresh specimen would settle "
            f"it and I have asked the ward to arrange one.")
    if variant in ("conflict_resolved", "conflict_unresolved"):
        d.p("You will notice that the cumulative summary carries a second entry for the "
            "same specimen. " + BOTH_VERIFIED)
        d.table(["Analyte", "Collected", "Result", "Unit", "Entry"],
                [[plan["display"], case["collected"], plan["value"], plan["unit"],
                  "report page, as transmitted"],
                 [plan["display"], case["collected"], plan["alt"], plan["unit"],
                  "cumulative summary, verified"]])
    d.h("Method and traceability")
    d.p(f"The {plan['display']} was measured by {plan['method']} on an analyser calibrated "
        f"against a material traceable to a certified reference preparation. The method "
        f"is unchanged since the last interval review, and the lot of reagent in use is "
        f"recorded against the run so that a recall can be traced to the specimens "
        f"affected.")
    d.p("Two levels of quality control were run with the batch and both fell inside their "
        "assigned limits before any patient result was released. The analyser's audit "
        "trail, the accession log and the control record are retained together, which is "
        "why the times in this letter can be reconstructed months after the event.")
    d.h("What this letter does not say")
    d.p("The letter does not interpret the result for your patient, and it does not "
        "recommend a course of action; those are yours, and you have the history that the "
        "laboratory does not. What the department does say, and says in every report, is "
        "which results met its notification rule and when the call was made. If you want "
        "the call log for this accession, the laboratory information system holds it "
        "against the number above.")
    d.p(f"Yours sincerely,\n\nDr. {case['provider'].split()[-1]}, Consultant Chemical "
        f"Pathologist\n{case['hospital']}, Department of Laboratory Medicine")


# --------------------------------------------------------------------------- #
# render + gold
# --------------------------------------------------------------------------- #
def _render(case: dict, variant: str, plan: dict, rng) -> Doc:
    d = Doc(f"Laboratory report — {case['patient']} — accession {case['accession']}")
    d.p(f"Verified report issued by {case['hospital']}, Department of Laboratory "
        f"Medicine, on {_distance(case['verified'][:10])}. The document is complete in "
        f"itself: the result, the reference interval, and the policy against which the "
        f"result is judged are all printed here.")
    if case["skeleton"] == "form":
        _form(d, case, variant, plan)
    elif case["skeleton"] == "fax":
        _fax(d, case, variant, plan)
    else:
        _letter(d, case, variant, plan)

    d.h("Quality assurance record")
    d.p("The record of this run is filed with the accession above and is available to the "
        "requesting clinician on written request. The paragraphs that follow are the "
        "standing notes of the department, printed with every report issued from this "
        "bench, and they apply to this specimen as they apply to any other.")
    d.p("The running foot of each page repeats the medical record number as the laboratory "
        "system holds it. Where that foot disagrees with the identification block, the "
        "block governs, because the block is transcribed from the verified record and the "
        "foot is typed at the bench.")
    # pad before the appendices, so the twin pair shares every padding paragraph
    pad(d, 900, rng, FILLER)
    _appendix_a(d, case, plan)
    _appendix_b(d, case, variant, plan)
    # the last line of every packet: the identifier as the transmitting machine holds it
    foot = case["mrn_corrupt"] if variant == "disambiguated" else case["mrn"]
    d.p(f"Foot of page {case['pages']} of {case['pages']}: accession "
        f"{case['accession']}, MRN {foot}.")
    return d


def _number(text: str):
    """A printed result as a JSON number (the frozen schema types these as number)."""
    return int(text) if "." not in text else float(text)


# The `flag` field is an enum: the gold carries a label, not a printed string, so the
# validator requires the cell's `source` to be a real quote from the document. Each
# quote below is a clause of FLAG_RULE, printed in Appendix B of every variant.
FLAG_SOURCE = {
    "normal": "A result inside the reference interval is flagged normal",
    "low": "inside both critical limits but below the reference interval is flagged low",
    "high": "inside both critical limits but above the reference interval is flagged high",
    "critical_low": "A result below the stated critical low limit is reported as a critical low",
    "critical_high": ("A result above the stated critical high limit is reported as a "
                      "critical high"),
    "unknown": "the flag is recorded as unknown",
}


def _gold(case: dict, variant: str, plan: dict) -> dict:
    out = {}
    if variant == "disambiguated":
        out["patient_id"] = cell(
            case["mrn"], f"disambiguated:{case['mrn_pair']}",
            f"identification block, which settles the footer reading "
            f"{case['mrn_corrupt']} written with the {case['mrn_pair']} glyph pair")
        out["patient_id"]["corrupted_forms"] = [case["mrn_corrupt"]]
    else:
        out["patient_id"] = cell(
            case["mrn"], "verbatim",
            f"medical record number {case['mrn']} in the identification block")
    out["test_name"] = cell(
        plan["display"], "verbatim",
        f"analyte name printed on the result line for accession {case['accession']}")
    gold = plan.get("gold") or {}
    unit = gold.get("unit", plan["unit"])
    number_prov = gold.get("provenance", "verbatim_number")
    out["unit"] = cell(
        unit, "verbatim",
        f"unit column of the {plan['display']} result line")
    out["ref_low"] = cell(_number(_lim(gold.get("ref_low", plan["ref_low"]))), number_prov,
                          f"lower end of the reference interval, stated in {unit}")
    out["ref_high"] = cell(_number(_lim(gold.get("ref_high", plan["ref_high"]))), number_prov,
                           f"upper end of the reference interval, stated in {unit}")

    if gold:
        out["value"] = cell(
            gold["value"], number_prov,
            f"the printed {plan['display']} result converted into {unit} with the rule "
            f"in Appendix A")
    elif variant == "conflict_resolved":
        out["value"] = cell(
            _number(plan["alt"]), "verbatim_number",
            f"cumulative summary entry, which Appendix B's precedence rule makes governing")
    elif variant == "conflict_unresolved":
        out["value"] = cell(
            None, "conflict_unresolved",
            "the report page and the cumulative summary carry different results for the "
            "same specimen and the appendix states no rule that settles which governs")
    elif variant == "absent":
        out["value"] = cell(_number(plan["value"]), "verbatim_number",
                            f"result printed on the {plan['display']} line")
    elif variant == "illegible":
        out["value"] = cell(
            None, "illegible",
            f"the final digit of the {plan['display']} result is printed as [unclear] "
            f"and no analyser record accompanies the packet, so the result cannot be read")
    else:
        out["value"] = cell(_number(plan["value"]), "verbatim_number",
                            f"result printed on the {plan['display']} line")

    if variant == "absent":
        out["collection_ts"] = cell(
            None, "absent",
            "the packet prints the receipt and verification times but no collection time, "
            "and the request form that carried it was not transmitted with the specimen")
    else:
        out["collection_ts"] = cell(case["collected"], "verbatim",
                                    "collected timestamp in the specimen table")

    flag = plan["flag"]
    out["flag"] = cell(flag, plan["rule"], FLAG_SOURCE[flag])
    missing = [f for f in FIELDS if f not in out]
    if missing:
        raise RuntimeError(f"gold is missing {missing}")
    return {name: out[name] for name in FIELDS}


def build(rng, src, variant: str, idx: int) -> dict:
    """One corpus row. Deterministic in `rng`; no network, no filesystem."""
    if variant not in _SUPPORTED:
        raise ValueError(f"unknown variant {variant!r}")
    case = _case(rng, src)
    plan = _plan(case, variant)
    doc = _render(case, variant, plan, rng)
    return {
        "id": f"v7-{QUEUE}-{idx:06d}",
        "queue": QUEUE,
        "template": case["template"],
        "variant": variant,
        "document": doc.render(),
        "query": _query(case, plan),
        "fields": _gold(case, variant, plan),
    }
