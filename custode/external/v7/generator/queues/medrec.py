#!/usr/bin/env python3
"""medrec — medication reconciliation across three documents.

One row is one discharge reconciliation record. The document always carries three
sources, reproduced without adjustment:

  1. the **discharge medication table** — the order the patient leaves on;
  2. the **GP pre-admission list** — what the practice last recorded at home;
  3. the **community pharmacy dispensing history** — strength, quantity, label Sig.

The reconciliation policy lives in the appendices of the document, never in the
prompt: Appendix A carries the precedence rule, Appendix B the discrepancy
dictionary, Appendix C the severity grades, Appendix D the high-alert list,
Appendix E the dosing conventions and Appendix F the transcription rules. A row is
answerable because the document states the rule that answers it.

Sources
-------
`src.medications` supplies generic names, strengths and dose forms (Synthea rows
carry ``name``/``DESCRIPTION`` plus ``dose_text``, ``start``, ``stop``), and
`src.patients` supplies the person (date of birth, sex, city). When
``src.medications`` is empty the module falls back to ``EMBEDDED_DRUGS`` below:
forty generic medicines with dose, unit, route and frequency held inside this file.
Nothing here touches the network or the filesystem.

Case identity and twins
-----------------------
The case a row describes is derived from ``idx``, not from ``rng``::

    key = idx // len(VARIANTS)          # one case per block of eight indices
    skeleton = key % 3                  # which of the three layouts is used
    variant = VARIANTS[idx % 8]

so the eight variants built at ``idx = 8k .. 8k+7`` describe the same patient and
the same medicines. The twinned families therefore share their body text and differ
only in the one sentence, the one glyph, or the one order expression that the
variant is about. ``rng`` is accepted for interface compatibility; using it for case
content would break that identity, so it is not consumed.

`verbatim_control` is not in this queue's variant list, but it was the twin of
`derived` in `provenance.TWIN_PAIRS` until that pair was dropped, and an assembler
built against the older map may still ask for it. `build` therefore accepts it and
returns a complete row; it is simply not advertised in `VARIANTS`.
"""

from __future__ import annotations

import random
import re

from ..doc import (Doc, auth_ref, hospital, pad, patient_id, payer, person,
                   provider)
from ..provenance import cell

QUEUE = "medrec"

FIELDS = [
    "patient_id",
    "drug_generic",
    "dose",
    "dose_unit",
    "frequency",
    "route",
    "discrepancy_type",
    "discrepancy_severity",
    "source_of_truth",
]

VARIANTS = [
    "clean",
    "derived",
    "absent",
    "illegible",
    "conflict_resolved",
    "conflict_unresolved",
    "disambiguated",
    "legible_control",
]

# `provenance.TWIN_PAIRS` used to name `verbatim_control` as the printed twin of
# `derived`, and an assembler built against that map may still ask for it. It is
# accepted by `build` and is a complete, valid row, but it is not advertised in
# VARIANTS, which is the eight-variant list this queue was specified with.
EXTRA_VARIANTS = ["verbatim_control"]
ALL_VARIANTS = VARIANTS + EXTRA_VARIANTS

TEMPLATES = [
    "medrec-discharge-table",
    "medrec-prose-summary",
    "medrec-corrected-packet",
]

# Which variant belongs to which case family. Twins must resolve to the same family
# so that they build the identical body.
GROUP = {
    "clean": "clean",
    "derived": "derived",
    "verbatim_control": "derived",
    "conflict_resolved": "conflict",
    "conflict_unresolved": "conflict",
    "disambiguated": "disambig",
    "legible_control": "disambig",
    "absent": "absent",
    "illegible": "illegible",
}
GROUP_ORDER = ["clean", "derived", "conflict", "disambig", "absent", "illegible"]

DISCREPANCY_TYPES = [
    "no_discrepancy", "omission", "dose_change", "frequency_change",
    "duplication", "new_addition", "discontinuation",
]
SEVERITIES = ["negligible", "low", "moderate", "severe"]

# --------------------------------------------------------------------------- #
# Embedded fallback: forty generic medicines with dose, unit, route, frequency
# --------------------------------------------------------------------------- #

EMBEDDED_DRUGS = [
    ("amlodipine", "5", "mg", "oral", "once daily", "tablet", "hypertension"),
    ("lisinopril", "10", "mg", "oral", "once daily", "tablet", "hypertension"),
    ("ramipril", "5", "mg", "oral", "once daily", "capsule", "hypertension"),
    ("bisoprolol", "5", "mg", "oral", "once daily", "tablet", "heart failure"),
    ("atorvastatin", "20", "mg", "oral", "at bedtime", "tablet", "hyperlipidaemia"),
    ("simvastatin", "40", "mg", "oral", "at bedtime", "tablet", "hyperlipidaemia"),
    ("metformin", "500", "mg", "oral", "twice daily", "tablet", "type 2 diabetes"),
    ("gliclazide", "40", "mg", "oral", "once daily", "tablet", "type 2 diabetes"),
    ("levothyroxine", "75", "microgram", "oral", "once daily", "tablet",
     "hypothyroidism"),
    ("omeprazole", "20", "mg", "oral", "once daily", "capsule", "reflux disease"),
    ("lansoprazole", "30", "mg", "oral", "once daily", "capsule", "reflux disease"),
    ("sertraline", "50", "mg", "oral", "once daily", "tablet", "depression"),
    ("citalopram", "20", "mg", "oral", "once daily", "tablet", "depression"),
    ("amitriptyline", "25", "mg", "oral", "at bedtime", "tablet",
     "neuropathic pain"),
    ("gabapentin", "300", "mg", "oral", "three times daily", "capsule",
     "neuropathic pain"),
    ("pregabalin", "75", "mg", "oral", "twice daily", "capsule",
     "neuropathic pain"),
    ("paracetamol", "1000", "mg", "oral", "three times daily", "tablet", "pain"),
    ("naproxen", "500", "mg", "oral", "twice daily", "tablet", "osteoarthritis"),
    ("ibuprofen", "400", "mg", "oral", "three times daily", "tablet",
     "osteoarthritis"),
    ("furosemide", "40", "mg", "oral", "once daily", "tablet", "heart failure"),
    ("bumetanide", "1", "mg", "oral", "once daily", "tablet", "heart failure"),
    ("spironolactone", "25", "mg", "oral", "once daily", "tablet", "heart failure"),
    ("hydrochlorothiazide", "25", "mg", "oral", "once daily", "tablet",
     "hypertension"),
    ("diltiazem", "60", "mg", "oral", "three times daily", "tablet", "angina"),
    ("isosorbide mononitrate", "20", "mg", "oral", "twice daily", "tablet",
     "angina"),
    ("warfarin", "3", "mg", "oral", "once daily", "tablet", "atrial fibrillation"),
    ("apixaban", "5", "mg", "oral", "twice daily", "tablet", "atrial fibrillation"),
    ("clopidogrel", "75", "mg", "oral", "once daily", "tablet",
     "secondary prevention"),
    ("aspirin", "75", "mg", "oral", "once daily", "tablet", "secondary prevention"),
    ("allopurinol", "100", "mg", "oral", "once daily", "tablet", "gout"),
    ("colchicine", "500", "microgram", "oral", "twice daily", "tablet", "gout"),
    ("prednisolone", "5", "mg", "oral", "once daily", "tablet", "polymyalgia"),
    ("salbutamol", "100", "microgram", "inhaled", "as required", "inhaler",
     "asthma"),
    ("beclometasone", "100", "microgram", "inhaled", "twice daily", "inhaler",
     "asthma"),
    ("cetirizine", "10", "mg", "oral", "once daily", "tablet", "allergic rhinitis"),
    ("loratadine", "10", "mg", "oral", "once daily", "tablet", "allergic rhinitis"),
    ("ferrous sulfate", "200", "mg", "oral", "once daily", "tablet",
     "iron deficiency"),
    ("alendronic acid", "70", "mg", "oral", "once weekly", "tablet", "osteoporosis"),
    ("enoxaparin", "120", "mg", "subcutaneous", "once daily", "prefilled syringe",
     "venous thromboembolism"),
    ("codeine phosphate", "30", "mg", "oral", "four times daily", "tablet", "pain"),
]

# Medicines that Appendix D calls high-alert. A target is never chosen from this
# set except where the case is deliberately about one (the weight-based order).
HIGH_ALERT = {
    "heparin", "enoxaparin", "warfarin", "apixaban", "rivaroxaban", "dabigatran",
    "insulin", "morphine", "oxycodone", "hydromorphone", "fentanyl", "codeine",
    "codeine phosphate", "hydrocodone", "digoxin", "methotrexate", "clopidogrel",
    "potassium chloride", "epinephrine", "adrenaline",
}

# Weight-based orders. The presentation printed in the dispensing history is the
# product supplied, so the calculated dose can be checked against it; the
# per-kilogram figure is the printed operand and the trap.
WEIGHT_ORDERS = [
    ("enoxaparin", "Enoxaparin", "subcutaneous", "1.5", "80", "120", "once daily",
     "120 mg/0.8 mL prefilled syringe", "inject one syringe subcutaneously once daily",
     "venous thromboembolism"),
    ("enoxaparin", "Enoxaparin", "subcutaneous", "1.5", "100", "150", "once daily",
     "150 mg/mL prefilled syringe", "inject one syringe subcutaneously once daily",
     "venous thromboembolism"),
]

SALTS = {
    "hydrochloride", "hcl", "bitartrate", "tartrate", "succinate", "maleate",
    "fumarate", "besylate", "mesylate", "sodium", "potassium", "calcium",
    "acetate", "monohydrate", "macrocrystals", "sulfate", "phosphate", "citrate",
}

INDICATION = {
    "amlodipine": "hypertension", "lisinopril": "hypertension",
    "ramipril": "hypertension", "bisoprolol": "heart failure",
    "atorvastatin": "hyperlipidaemia", "simvastatin": "hyperlipidaemia",
    "metformin": "type 2 diabetes", "gliclazide": "type 2 diabetes",
    "levothyroxine": "hypothyroidism", "omeprazole": "reflux disease",
    "lansoprazole": "reflux disease", "sertraline": "depression",
    "citalopram": "depression", "amitriptyline": "neuropathic pain",
    "gabapentin": "neuropathic pain", "pregabalin": "neuropathic pain",
    "paracetamol": "pain", "acetaminophen": "pain", "naproxen": "osteoarthritis",
    "ibuprofen": "osteoarthritis", "furosemide": "heart failure",
    "bumetanide": "heart failure", "spironolactone": "heart failure",
    "hydrochlorothiazide": "hypertension", "diltiazem": "angina",
    "isosorbide mononitrate": "angina", "clopidogrel": "secondary prevention",
    "aspirin": "secondary prevention", "allopurinol": "gout",
    "colchicine": "gout", "prednisolone": "polymyalgia", "salbutamol": "asthma",
    "beclometasone": "asthma", "cetirizine": "allergic rhinitis",
    "loratadine": "allergic rhinitis", "fexofenadine": "allergic rhinitis",
    "diphenhydramine": "allergic rhinitis", "ferrous sulfate": "iron deficiency",
    "alendronic acid": "osteoporosis", "warfarin": "atrial fibrillation",
    "apixaban": "atrial fibrillation", "enoxaparin": "venous thromboembolism",
    "codeine phosphate": "pain", "cephalexin": "skin infection",
    "ciprofloxacin": "urinary tract infection", "penicillin v": "dental infection",
    "metoprolol": "angina", "metoprolol succinate": "angina",
    "nitrofurantoin": "urinary tract infection",
}

ORAL_FORMS = (
    "Oral Tablet",
    "Oral Capsule",
    "Extended Release Oral Tablet",
    "Extended Release Oral Capsule",
    "Delayed Release Oral Tablet",
)

FILLER = [
    "The packet is filed in the discharge folder and a copy travels with the patient "
    "to the practice, which is asked to confirm the list at the first routine review.",
    "Where a document in this packet was received by fax, the cover sheet records the "
    "number of pages sent and the number of pages received, and the difference is "
    "chased with the sending site before the record is closed.",
    "The ward pharmacist countersigns the record and notes any item that was discussed "
    "with the prescriber during the reconciliation round, so that the discussion is "
    "visible to the next reader.",
    "The practice is asked to reconcile its own list against this record rather than "
    "against its memory of the admission, because the list it holds is the document "
    "that will be used at the next prescribing decision.",
    "A copy of the record is offered to the patient, who is invited to check the "
    "medicines against the boxes at home and to telephone the pharmacy if a box does "
    "not match the list.",
    "The record is retained with the discharge documentation for the period the "
    "hospital's records policy requires, and the reconciliation worksheet is retained "
    "with it so that the reasoning behind each entry can be reconstructed later.",
    "Nothing in this packet has been re-typed from a telephone message; where a "
    "document arrived verbally it was written down at the time by the receiving "
    "clinician and is marked as a verbal record on its face.",
]


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #

def _fmt(x: float) -> str:
    """Print a number the way a prescription does: 5, not 5.0; 2.5 unchanged."""
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return ("%.2f" % x).rstrip("0").rstrip(".")


def _display(generic: str) -> str:
    """'penicillin v' -> 'Penicillin V'."""
    return " ".join(w[:1].upper() + w[1:] for w in generic.split())


def _mrn(rng: random.Random) -> str:
    """A seven-digit MRN that always carries a glyph-pair character."""
    m = patient_id(rng)
    if "0" not in m and "1" not in m:
        m = m[:3] + "0" + m[4:]
    return m


def _glyph_split(mrn: str) -> tuple[str, str]:
    """Return (corrupted surface, pair name) for one digit/letter swap."""
    for ch, repl, pair in (("0", "O", "0/O"), ("1", "l", "1/l")):
        i = mrn.find(ch)
        if i >= 0:
            return mrn[:i] + repl + mrn[i + 1:], pair
    return mrn, "0/O"


def _parse_med(row: dict) -> dict | None:
    """Pull a generic, a strength and an oral dose form out of one source row."""
    name = str(row.get("name") or row.get("DESCRIPTION") or "").strip()
    if not name or "/" in name or "{" in name or "[" in name:
        return None
    m = re.match(r"^(.+?)\s+(\d+(?:\.\d+)?)\s+MG\s+(.+)$", name)
    if not m:
        return None
    head, strength, form = m.groups()
    form = form.strip()
    if form not in ORAL_FORMS:
        return None
    words = [w for w in re.split(r"\s+", head) if w]
    words = [w for w in words
             if w.lower() not in SALTS
             and not w.upper().endswith("HR")
             and not re.match(r"^(NDA|ANDA)\d+$", w.upper())
             and not re.match(r"^\d+(\.\d+)?$", w)
             and w.upper() != "ML"]
    if not words:
        return None
    generic = " ".join(words).strip().lower()
    generic = re.sub(r"\s+", " ", generic)
    if not generic:
        return None
    try:
        value = float(strength)
    except ValueError:
        return None
    return {
        "name": _display(generic),
        "name_lc": generic,
        "strength": value,
    }


def _pool(src) -> list[dict]:
    """Candidate medicines: the harvested rows, or the embedded forty."""
    out, seen = [], set()
    for row in (getattr(src, "medications", None) or []):
        med = _parse_med(row)
        if med and med["name_lc"] not in seen:
            seen.add(med["name_lc"])
            out.append(med)
    if not out:
        for generic, dose, unit, _route, _freq, _form, _ind in EMBEDDED_DRUGS:
            if generic in seen:
                continue
            seen.add(generic)
            out.append({
                "name": _display(generic),
                "name_lc": generic,
                "strength": float(dose),
                "unit": unit,
            })
    for med in out:
        med.setdefault("unit", "mg")
    return out


def _pick(rng: random.Random, pool: list[dict], exclude: set[str], k: int,
          lo: float = 2.0, hi: float = 500.0) -> list[dict]:
    """Pick `k` non-high-alert medicines of a usable strength, without repeats."""
    cands = [m for m in pool
             if m["name_lc"] not in exclude
             and m["name_lc"] not in HIGH_ALERT
             and lo <= m["strength"] <= hi]
    rng.shuffle(cands)
    return cands[:k]


def _age(dob: str, on: str) -> str:
    try:
        by, bm, bd = (int(x) for x in dob.split("-")[:3])
        y, m, d = (int(x) for x in on.split("-")[:3])
    except (ValueError, AttributeError):
        return "not recorded"
    years = y - by - (1 if (m, d) < (bm, bd) else 0)
    return str(years)


# --------------------------------------------------------------------------- #
# The case
# --------------------------------------------------------------------------- #

def _plain_med(rng, source: dict) -> dict:
    dose = _fmt(source["strength"])
    unit = source.get("unit", "mg")
    freq = rng.choice(["once daily", "twice daily"])
    directions = ("one tablet twice daily" if freq == "twice daily"
                  else "one tablet once daily")
    return {
        "name": source["name"],
        "dose_cell": dose,
        "unit": unit,
        "route_cell": "oral",
        "freq": freq,
        "ind": INDICATION.get(source["name_lc"], "long-term therapy"),
        "action": "continue",
        "gp_dose_cell": f"{dose} {unit}",
        "gp_freq": freq,
        "reviewed": "2026-09-14",
        "ph_date": "2026-10-02",
        "ph_strength": f"{dose} {unit} tablet",
        "ph_qty": "56 tablets",
        "ph_directions": directions,
    }


def _case(src, key: int, group: str) -> dict:
    idx_group = GROUP_ORDER.index(group)
    rng = random.Random((key * 1000003 + 7919 * (idx_group + 1) + 104729) & 0x7FFFFFFF)

    skeleton = key % len(TEMPLATES)
    patients = getattr(src, "patients", None) or []
    adults = [p for p in patients if str(p.get("dob") or "9999")[:4].isdigit()
              and int(str(p["dob"])[:4]) <= 1995]
    pat = rng.choice(adults or patients) if patients else {}
    dob = str(pat.get("dob") or "1958-04-12")
    sex = {"M": "male", "F": "female"}.get(str(pat.get("sex", "")).upper(),
                                           "not recorded")
    city = str(pat.get("city") or "Whitbourne")

    admit_day = rng.randrange(3, 18)
    los = rng.randrange(3, 7)
    admit = "2026-11-%02d" % admit_day
    discharge = "2026-11-%02d" % (admit_day + los)
    weight = rng.choice(["62", "70", "78", "80", "88", "94"])

    mrn = _mrn(rng)
    mrn_corrupt, mrn_pair = _glyph_split(mrn)

    pool = _pool(src)
    taken = {"enoxaparin", "warfarin"}

    # ---- the index medicine, by family -----------------------------------
    if group == "absent":
        target = {
            "name": "Warfarin",
            "dose_cell": "per INR (target 2.0–3.0)",
            "unit": "mg",
            "route_cell": "oral",
            "freq": "once daily",
            "ind": "atrial fibrillation",
            "action": "continue",
            "gp_dose_cell": "per INR (variable dose)",
            "gp_freq": "once daily",
            "reviewed": "2026-09-14",
            "ph_date": "2026-10-02",
            "ph_strength": "3 mg tablet",
            "ph_qty": "28 tablets",
            "ph_directions": "take as directed by the INR clinic",
        }
        gold_dose = None
        dose_rule = ""
        dose_source = ""
        dis_type, severity = "no_discrepancy", "negligible"
        drug_lc, drug = "warfarin", "Warfarin"
    elif group == "derived" and key % 2 == 0:
        # Weight-based order: the reconciled amount is per kilogram × weight.
        (slug, drug, route, per_kg, kg, product, freq, strength, directions,
         indication) = WEIGHT_ORDERS[key % len(WEIGHT_ORDERS)]
        weight = kg
        target = {
            "name": drug,
            "dose_cell": f"{per_kg} mg/kg",
            "unit": "mg",
            "route_cell": route,
            "freq": freq,
            "ind": indication,
            "action": "continue",
            "gp_dose_cell": f"{per_kg} mg/kg",
            "gp_freq": freq,
            "reviewed": "2026-09-14",
            "ph_date": "2026-10-02",
            "ph_strength": strength,
            "ph_qty": "28 syringes",
            "ph_directions": directions,
        }
        gold_dose = product
        dose_rule = "derived:weight_based_dose"
        dose_source = (f"{per_kg} mg/kg multiplied by the admission weight of "
                       f"{kg} kg, under Appendix E, E-3")
        dis_type, severity = "no_discrepancy", "negligible"
        drug_lc, drug = slug, drug
        target["dose_cell_control"] = product
    else:
        source = _pick(rng, pool, taken, 1)
        if not source:
            source = [{"name": "Amlodipine", "name_lc": "amlodipine",
                       "strength": 5.0}]
        source = source[0]
        drug = source["name"]
        drug_lc = source["name_lc"]
        strength = source["strength"]
        unit = source.get("unit", "mg")
        target = _plain_med(rng, source)
        if group == "derived":
            # Total daily dose in two divided doses: the dose is the total ÷ 2.
            per_dose = strength
            total = per_dose * 2
            target["dose_cell"] = (f"total {_fmt(total)} {unit} daily in "
                                   f"2 divided doses")
            target["dose_cell_control"] = _fmt(per_dose)
            target["freq"] = "twice daily"
            target["gp_dose_cell"] = (f"total {_fmt(total)} {unit} daily in "
                                      f"2 divided doses")
            target["gp_freq"] = "twice daily"
            target["ph_strength"] = f"{_fmt(per_dose)} {unit} tablet"
            target["ph_qty"] = "56 tablets"
            target["ph_directions"] = "one tablet twice daily"
            gold_dose = _fmt(per_dose)
            dose_rule = "derived:total_daily_split"
            dose_source = (f"total daily dose of {_fmt(total)} {unit} divided "
                           f"across 2 administrations, under Appendix E, E-2")
            dis_type, severity = "no_discrepancy", "negligible"
        elif group == "conflict":
            gp_dose = strength
            dis_dose = strength * 2
            while dis_dose > 1000:
                dis_dose = dis_dose / 2
            target["dose_cell"] = _fmt(dis_dose)
            target["gp_dose_cell"] = f"{_fmt(gp_dose)} {unit}"
            target["ph_strength"] = f"{_fmt(gp_dose)} {unit} tablet"
            target["freq"] = "once daily"
            target["gp_freq"] = "once daily"
            target["ph_directions"] = "one tablet once daily"
            gold_dose = _fmt(dis_dose)
            dose_rule = ""
            dose_source = ""
            dis_type, severity = "dose_change", "moderate"
        elif group == "illegible":
            target["route_cell"] = "[unclear]"
            gold_dose = _fmt(strength)
            dose_rule = ""
            dose_source = ""
            dis_type, severity = "no_discrepancy", "negligible"
        else:
            gold_dose = _fmt(strength)
            dose_rule = ""
            dose_source = ""
            dis_type, severity = "no_discrepancy", "negligible"

    target.setdefault("dose_cell_control", target["dose_cell"])

    # ---- two agreeing distractors ----------------------------------------
    distractors = []
    for extra in _pick(rng, pool, taken | {drug_lc}, 2):
        distractors.append(_plain_med(rng, extra))
    meds = [distractors[0], target] + distractors[1:] if distractors else [target]

    sot = "discharge medication table" if group == "conflict" else \
        "all three sources agree"

    return {
        "skeleton": skeleton,
        "key": key,
        "group": group,
        "name": person(rng),
        "mrn": mrn,
        "mrn_corrupt": mrn_corrupt,
        "mrn_pair": mrn_pair,
        "mrn_surface": mrn,
        "dob": dob,
        "age": _age(dob, discharge),
        "sex": sex,
        "city": city,
        "weight": weight,
        "admit": admit,
        "discharge": discharge,
        "ward": rng.choice(["Fenwick Ward", "Carrow Ward", "Bay 4, Medical Unit",
                            "Larch Ward"]),
        "consultant": provider(rng),
        "reporter": provider(rng),
        "pharmacist": provider(rng),
        "payer": payer(rng),
        "hospital": hospital(rng),
        "auth": auth_ref(rng),
        "gp_practice": f"{city} Road Surgery",
        "pharmacy": f"{city} Late-Night Pharmacy",
        "fax_area": "%03d" % rng.randrange(120, 999),
        "fax_tail": "%04d" % rng.randrange(1000, 9999),
        "drug": drug,
        "drug_lc": drug_lc,
        "gold_dose": gold_dose,
        "dose_rule": dose_rule,
        "dose_source": dose_source,
        "dis_type": dis_type,
        "severity": severity,
        "sot": sot,
        "meds": meds,
        "target": target,
        "rule": True,
        "note": "",
    }


def _apply(c: dict, variant: str) -> None:
    """Set only the slot the variant is about. Everything else stays put."""
    c["rule"] = variant != "conflict_unresolved"
    if variant == "disambiguated":
        c["mrn_surface"] = c["mrn_corrupt"]
    else:
        c["mrn_surface"] = c["mrn"]

    target = c["target"]
    if variant == "derived":
        target["dose_cell"] = target.get("dose_cell_derived",
                                         target["dose_cell"])
    elif variant == "verbatim_control":
        target["dose_cell"] = target["dose_cell_control"]

    group = c["group"]
    if group == "conflict":
        c["note"] = (
            f"Two different amounts are printed for {c['drug']}: the discharge "
            f"medication table carries {target['dose_cell']} {target['unit']} and "
            f"the GP pre-admission list carries {target['gp_dose_cell']}, while the "
            f"community pharmacy supplied only {target['gp_dose_cell']} tablets. "
            f"Every "
            f"printed amount is carried into this worksheet unchanged; the "
            f"worksheet does not choose between them (rule A-4).")
    elif group == "derived":
        c["note"] = (
            f"The order for {c['drug']} is written in a form that is not the amount "
            f"given at one administration. The dose column records the amount given "
            f"at one administration, obtained under the conventions in Appendix E.")
    elif group == "absent":
        c["note"] = (
            f"No source in this packet prints a number for the amount of "
            f"{c['drug']} given at one administration. All three documents agree "
            f"that the amount is set by the anticoagulant clinic against the INR, "
            f"and the dispensing history supplies a tablet strength rather than a "
            f"dose.")
    elif group == "illegible":
        c["note"] = (
            f"The route cell for {c['drug']} is physically damaged on the faxed "
            f"original of the discharge table and is transcribed as it appears, "
            f"under the transcription rules in Appendix F.")
    else:
        c["note"] = (
            f"The patient identifier appears twice in this packet: once at the head "
            f"of the record and once on the dispensing label printed in the "
            f"pharmacy section. Both printings are reproduced exactly as they appear "
            f"on the originals, under the transcription rules in Appendix F.")


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #

def _banner(c: dict) -> list[tuple[str, str]]:
    return [
        ("Patient", c["name"]),
        ("MRN", c["mrn_surface"]),
        ("Date of birth", c["dob"]),
        ("Age at discharge", c["age"]),
        ("Sex", c["sex"]),
        ("Admission weight", f"{c['weight']} kg"),
        ("Admitted", c["admit"]),
        ("Discharged", c["discharge"]),
        ("Ward", c["ward"]),
        ("Discharging consultant", c["consultant"]),
        ("Payer", c["payer"]),
        ("Authorisation", c["auth"]),
    ]


def _discharge_rows(c: dict) -> list[list[str]]:
    rows = []
    for i, m in enumerate(c["meds"], 1):
        rows.append([i, m["name"], m["dose_cell"], m["unit"], m["route_cell"],
                     m["freq"], m["ind"], m["action"]])
    return rows


def _gp_rows(c: dict) -> list[list[str]]:
    return [[m["name"], m["gp_dose_cell"], m["gp_freq"], m["reviewed"]]
            for m in c["meds"]]


def _pharm_rows(c: dict) -> list[list[str]]:
    return [[m["ph_date"], m["name"], m["ph_strength"], m["ph_qty"],
             m["ph_directions"]] for m in c["meds"]]


DISCHARGE_HEADER = ["#", "Medicine", "Dose", "Unit", "Route", "Frequency",
                    "Indication", "Discharge action"]
GP_HEADER = ["Medicine", "Dose", "Frequency", "Last reviewed"]
PHARM_HEADER = ["Dispensed", "Medicine", "Strength dispensed", "Quantity",
                "Directions on the label"]


def _appendices(doc: Doc, c: dict) -> None:
    doc.h("Appendix A — Reconciliation policy")
    doc.p("The rules below are the whole of the reconciliation policy for this "
          "packet. They are applied in order and nothing outside them is applied.")
    doc.p(f"A-1. Scope. Every medicine printed on the discharge medication table is "
          f"reconciled, one item at a time, against the GP pre-admission list and "
          f"against the community pharmacy dispensing history for the twelve months "
          f"before admission. A medicine carried by only one of the three documents "
          f"is still reconciled, and the documents that do not carry it are recorded "
          f"as not listed.")
    doc.p("A-2. Agreement. Where the three sources agree on every element that each "
          "of them prints, the reconciled entry is filed with the source of truth "
          "recorded as all three sources agree, and no discrepancy is raised.")
    doc.p("A-3. Transcription. Each source is reproduced exactly as printed. A "
          "value is never rounded, averaged, converted, re-expressed or harmonised "
          "across sources while the record is being built.")
    doc.p("A-4. Two candidates. Where two or more sources print different amounts "
          "for the same element, every printed amount is carried into the worksheet. "
          "The worksheet does not choose between them; it applies this policy and "
          "nothing else.")
    if c["rule"]:
        doc.p("A-5. Precedence for a reconciled dose. Where the sources print "
              "different amounts for the same medicine, the reconciled dose is the "
              "amount printed on the discharge medication table. The discharge table "
              "governs because it is the order written by the discharging prescriber "
              "after the reconciliation round and countersigned by the ward "
              "pharmacist; the GP pre-admission list and the community pharmacy "
              "dispensing history are recorded as the sources of the discrepancy and "
              "never override it. Where the discharge table does not print the "
              "element, the most recent dispensing record governs if it prints the "
              "element, and the GP list governs only where neither of the other two "
              "documents prints it; where none of the three prints the element, none "
              "is recorded.")
    else:
        doc.p("A-5. Sign-off. The worksheet is completed by the reconciling pharmacy "
              "technician and countersigned by the ward pharmacist before the "
              "discharge prescription is dispensed. A worksheet that is not "
              "countersigned is returned to the ward with the prescription, and the "
              "reason for the return is noted on the worksheet itself.")

    doc.h("Appendix B — Discrepancy data dictionary")
    doc.p("One token is recorded for the index medicine. The tokens are exclusive: "
          "the first definition that the documents satisfy is the one recorded.")
    doc.table(["Token", "Definition"], [
        ["no_discrepancy",
         "No difference is recorded between the three sources for this item: each "
         "source that carries it prints the same medicine, amount and frequency, no "
         "source prints a different value, and no source prints a route that differs "
         "from another source."],
        ["omission",
         "The medicine is carried by the GP list or the dispensing history, the "
         "discharge table does not list it, and no discharge note records a decision "
         "to stop it."],
        ["discontinuation",
         "The medicine is carried by the GP list or the dispensing history, it is "
         "absent from the discharge table, and the discharge note records that it "
         "was stopped."],
        ["dose_change",
         "The same medicine appears in more than one source with a different amount "
         "per administration while the frequency is unchanged."],
        ["frequency_change",
         "The same medicine appears in more than one source with a different "
         "frequency while the amount per administration is unchanged."],
        ["duplication",
         "The same generic medicine is listed twice within one source, or two "
         "products of the same generic are carried at the same time."],
        ["new_addition",
         "The medicine is listed on the discharge table and appears in neither the "
         "GP list nor the dispensing history."],
    ])

    doc.h("Appendix C — Severity grading")
    doc.p("The grades are read from the top of the table downwards and the first "
          "condition that holds fixes the grade. A grade is a property of the "
          "discrepancy, not of the reader's impression of the patient.")
    doc.table(["Condition", "Grade"], [
        ["No difference is recorded between the three sources", "negligible"],
        ["The same generic medicine is carried twice within one source", "severe"],
        ["The discrepancy concerns a medicine on the high-alert list in Appendix D",
         "severe"],
        ["A dose change in which the two printed amounts differ by more than 25 per "
         "cent", "moderate"],
        ["A change of frequency with the amount per administration unchanged",
         "moderate"],
        ["A dose change in which the two printed amounts differ by 25 per cent or "
         "less", "low"],
        ["An omission, a new addition or a documented discontinuation not already "
         "graded above", "low"],
    ])

    doc.h("Appendix D — High-alert medicines")
    doc.p("For the purposes of Appendix C the high-alert list is: the anticoagulants "
          "heparin, enoxaparin, warfarin, apixaban, rivaroxaban and dabigatran; every "
          "insulin; the opioids morphine, oxycodone, hydromorphone, fentanyl, codeine "
          "and hydrocodone; digoxin; methotrexate; clopidogrel; potassium chloride "
          "concentrate; adrenaline; and any medicine given by continuous intravenous "
          "infusion. A medicine that is not on this list is not high-alert, however "
          "serious the condition it treats.")

    doc.h("Appendix E — Dosing conventions")
    doc.p("E-1. The dose column records the amount given at one administration. It "
          "does not record a daily total, a weekly total, a concentration, a tablet "
          "strength or a target range.")
    doc.p("E-2. Where an order is written as a total daily dose in divided doses, "
          "divide the total by the number of administrations. The total itself is "
          "never entered in the dose column.")
    doc.p("E-3. Where an order is written per kilogram, multiply the per-kilogram "
          "amount by the admission weight printed in the patient block. The "
          "per-kilogram figure is never entered in the dose column, and a weight "
          "recorded on an earlier admission is not used.")
    doc.p("E-4. A dispensed tablet strength, syringe concentration or pack size is "
          "the strength of the product supplied. It is not the dose administered and "
          "is never entered in the dose column in place of an order that the sources "
          "do not print.")
    doc.p("E-5. Where no source prints an amount, no amount is recorded. A number "
          "from an earlier admission, a tablet strength, a pack quantity or a "
          "monitoring range is not a substitute for an amount.")
    doc.p("E-6. The dose form printed in the dispensing history — tablet, capsule, "
          "inhaler, syringe — describes the product supplied and is not a statement "
          "of route. A route is recorded only where a source prints a route.")

    doc.h("Appendix F — Transcription and fidelity")
    doc.p("F-1. The marker [unclear] stands for characters that are physically "
          "obscured, torn away or overprinted on the original received by this "
          "office. The transcription service does not guess at an obscured "
          "character, and an element that cannot be read is left unread rather than "
          "reconstructed from the rest of the record.")
    doc.p("F-2. An identifier whose glyph can be read as either a digit or a letter "
          "— 0 and O, 1 and l, 1 and I, 5 and S, 8 and B, 2 and Z — is settled only "
          "where a second printing of the same identifier in this packet agrees with "
          "one of the readings. The record then follows the second printing and the "
          "reading is filed at reduced confidence. Where there is no second "
          "printing, the character is [unclear].")
    doc.p("F-3. [unclear] is not a value. It is not compared with another source and "
          "it never counts as agreement.")
    doc.p("F-4. A document received by fax is transcribed from the received copy, "
          "not from the copy the sender believes was sent. Where the page count on "
          "the cover sheet and the page count received differ, the record says so.")

    doc.h("Appendix G — Distribution and filing")
    doc.p(f"This record is issued under {c['auth']} and is filed against the "
          f"discharge episode of {c['discharge']}. One copy goes to the patient, one "
          f"to {c['gp_practice']} and one to {c['pharmacy']}, which is asked to "
          f"check the dispensing history in Section 4 against its own records and to "
          f"telephone this office if a row does not match. The ward pharmacist "
          f"countersigns the record before distribution.")


def _render_table(c: dict) -> Doc:
    doc = Doc("Discharge medication reconciliation record")
    doc.h("Patient and episode")
    doc.kv(_banner(c))
    doc.p("This record was assembled on the ward at discharge by the clinical "
          "pharmacy technician from three documents, reproduced here without "
          "adjustment: the discharge medication table signed by the discharging "
          "prescriber and countersigned by the ward pharmacist, the GP pre-admission "
          "list faxed from the practice on the morning of admission, and the "
          "community pharmacy dispensing history for the twelve months before "
          "admission. The three documents were written by three different people for "
          "three different purposes, and they do not use the same words for the same "
          "thing. The record keeps every one of those differences visible, because "
          "the reconciliation decision is only as good as the evidence printed under "
          "it.")

    doc.h("Discharge medication table")
    doc.p("This is the order the patient leaves hospital on. The dose column records "
          "the amount given at one administration unless the cell says otherwise; "
          "the frequency column records how many administrations a day are intended. "
          "The discharge action column is completed by the prescriber at the end of "
          "the round and is the only place in this packet where an intention to stop "
          "a medicine is recorded.")
    doc.table(DISCHARGE_HEADER, _discharge_rows(c))

    doc.h("GP pre-admission medication list")
    doc.p(f"The practice sent this list as it stood on the morning of admission. It "
          f"carries the medicines {c['name'].split()[0]} was taking at home, with "
          f"the amount and frequency the practice last recorded, and it is the only "
          f"document in the packet that carries a review date for each item. The "
          f"practice does not print a route on its list.")
    doc.table(GP_HEADER, _gp_rows(c))

    doc.h("Community pharmacy dispensing history")
    doc.p(f"The pharmacy supplied the last twelve months of fills, and {c['pharmacy']} "
          f"confirms that the history is complete for this patient. Each row is one "
          f"dispensing event: the strength of the product handed over, the quantity "
          f"dispensed, and the directions printed on the label. The label directions "
          f"describe the product that was dispensed, which is not always the dose the "
          f"hospital intends.")
    doc.table(PHARM_HEADER, _pharm_rows(c))
    doc.p(f"The label at the head of the history prints the patient identifier as "
          f"MRN {c['mrn']}, and every row below it repeats the same printing.")

    doc.h("Reconciliation worksheet")
    doc.p("The worksheet records, for the index medicine, the patient identifier, "
          "the generic name, the amount given at one administration, the unit, the "
          "frequency, the route, the kind of discrepancy, its severity and the "
          "source of truth. The remaining medicines on the tables above are carried "
          "unchanged from the sources and are not scored.")
    doc.p(c["note"])
    doc.p("Where an order is written as a total daily dose or in milligrams per "
          "kilogram, the amount entered is the amount given at one administration, "
          "obtained under Appendix E. Where an order prints neither, no amount is "
          "entered (E-5).")
    _appendices(doc, c)
    pad(doc, 1150, random.Random(7), FILLER)
    return doc


def _render_letter(c: dict) -> Doc:
    doc = Doc("Discharge summary with medication reconciliation")
    doc.h("Patient and episode")
    doc.kv(_banner(c))
    doc.p(f"{c['name']} was admitted on {c['admit']} and discharged on "
          f"{c['discharge']} under the care of {c['consultant']}. This summary is "
          f"written for the practice and for the community pharmacy, and it carries "
          f"the three documents on which the discharge prescription rests: the "
          f"discharge medication table, the GP pre-admission list and the "
          f"dispensing history. The documents are reproduced without adjustment.")

    doc.h("The admission in brief")
    doc.p(f"The admission was managed on {c['ward']}. The medicine list was taken "
          f"on arrival from the practice list and from the boxes the patient brought "
          f"in, and it was reconciled again on the day of discharge, when the "
          f"discharge prescription was written. Both reconciliations are visible in "
          f"the tables that follow, rather than being smoothed away in the prose.")
    doc.p(f"At discharge the patient was mobile, eating and drinking, and was "
          f"considered safe to manage medicines at home with the support described "
          f"below. The practice is asked to review the list at the first routine "
          f"appointment and to tell this office if any item does not match its own "
          f"record, rather than correcting it silently in the practice system.")
    doc.p(f"The patient weighs {c['weight']} kg and that weight, recorded on "
          f"admission, is the weight used for any order written per kilogram in this "
          f"packet.")

    doc.h("Medicines on discharge")
    doc.p("The table below is the order the patient leaves hospital on. The dose "
          "column records the amount given at one administration unless the cell "
          "says otherwise, and the discharge action column records what the "
          "prescriber intends the patient to do with each item at home.")
    doc.table(DISCHARGE_HEADER, _discharge_rows(c))

    doc.h("Medicines the patient was taking before admission")
    doc.p(f"The practice list, as faxed on the morning of admission, is reproduced "
          f"below with the amount and frequency the practice last recorded. It "
          f"carries a review date for each item, which the discharge table does not, "
          f"and it does not carry a route.")
    doc.table(GP_HEADER, _gp_rows(c))

    doc.h("What the community pharmacy has dispensed")
    doc.p(f"{c['pharmacy']} supplied the dispensing history for the twelve months "
          f"before admission. Each row is one dispensing event, with the strength of "
          f"the product handed over, the quantity and the directions printed on the "
          f"label. The label describes the product, not the hospital's intention.")
    doc.table(PHARM_HEADER, _pharm_rows(c))
    doc.p(f"The label at the head of the history prints the patient identifier as "
          f"MRN {c['mrn']}, and every row below it repeats the same printing.")

    doc.h("Reconciliation worksheet")
    doc.p("The worksheet records, for the index medicine, the patient identifier, "
          "the generic name, the amount given at one administration, the unit, the "
          "frequency, the route, the kind of discrepancy, its severity and the "
          "source of truth. The policy that settles each of those is printed in the "
          "appendices, and the appendices are part of the record.")
    doc.p(c["note"])
    doc.p("Where an order is written as a total daily dose or in milligrams per "
          "kilogram, the amount entered is the amount given at one administration, "
          "obtained under Appendix E. Where an order prints neither, no amount is "
          "entered (E-5).")
    _appendices(doc, c)
    pad(doc, 1150, random.Random(11), FILLER)
    return doc


def _render_fax(c: dict) -> Doc:
    doc = Doc("Corrected discharge medication record — fax transmission")
    doc.h("Cover sheet")
    doc.kv([
        ("To", c["gp_practice"]),
        ("From", c["hospital"]),
        ("Fax", f"01{c['fax_area']} {c['fax_tail']}"),
        ("Pages", "3 including this sheet"),
        ("Subject", "Corrected discharge medication record and reconciliation"),
        ("Patient", c["name"]),
        ("MRN", c["mrn_surface"]),
        ("Authorisation", c["auth"]),
        ("Sent by", c["reporter"]),
    ])
    doc.p("This transmission replaces the record sent earlier in the day and is the "
          "copy of record. The earlier transmission carried the discharge table as "
          "it stood before the ward pharmacist's countersignature; the corrected "
          "table below is the signed version. Please destroy the earlier copy, and "
          "please check the medicines against the practice list and against the "
          "dispensing history reproduced here before the patient's next appointment.")

    doc.h("Correction notice")
    doc.p("Two corrections were made after the first transmission. The discharge "
          "action for one medicine was blank on the earlier copy and is completed "
          "here. The ward and the discharging consultant were transposed on the "
          "cover sheet of the earlier copy and are correct on this one. No dose, "
          "frequency or route was altered by the correction, and no medicine was "
          "added to or removed from the table by the correction.")
    doc.p(f"The record itself is assembled from three documents: the corrected "
          f"discharge medication table signed by {c['consultant']} and "
          f"countersigned by the ward pharmacist, the GP pre-admission list faxed "
          f"from the practice on the morning of admission, and the community "
          f"pharmacy dispensing history. All three are reproduced without "
          f"adjustment, in the order in which the ward worked through them.")

    doc.h("Corrected discharge medication table")
    doc.p("The dose column records the amount given at one administration unless the "
          "cell says otherwise. The discharge action column is the prescriber's "
          "instruction for the patient at home and is the only place in this packet "
          "where an intention to stop a medicine is recorded.")
    doc.table(DISCHARGE_HEADER, _discharge_rows(c))

    doc.h("GP pre-admission list as supplied")
    doc.p(f"The practice list was faxed on the morning of admission and carries the "
          f"medicines the patient was taking at home, with the amount and frequency "
          f"last recorded by the practice and the date of that review. The list does "
          f"not carry a route, and it is reproduced here in the order the practice "
          f"prints it.")
    doc.table(GP_HEADER, _gp_rows(c))

    doc.h("Community pharmacy dispensing history")
    doc.p(f"The dispensing history was supplied by {c['pharmacy']} for the twelve "
          f"months before admission and is reproduced row for row. Each row is one "
          f"dispensing event. The strength printed is the strength of the product "
          f"handed over, and the directions are those printed on the label.")
    doc.table(PHARM_HEADER, _pharm_rows(c))
    doc.p(f"The label at the head of the history prints the patient identifier as "
          f"MRN {c['mrn']}, and every row below it repeats the same printing.")

    doc.h("Reconciliation worksheet")
    doc.p("The worksheet records, for the index medicine, the patient identifier, "
          "the generic name, the amount given at one administration, the unit, the "
          "frequency, the route, the kind of discrepancy, its severity and the "
          "source of truth. The rules that settle each of those are printed in the "
          "appendices and form part of this record.")
    doc.p(c["note"])
    doc.p("Where an order is written as a total daily dose or in milligrams per "
          "kilogram, the amount entered is the amount given at one administration, "
          "obtained under Appendix E. Where an order prints neither, no amount is "
          "entered (E-5).")
    _appendices(doc, c)
    pad(doc, 1150, random.Random(13), FILLER)
    return doc


def _render(c: dict) -> Doc:
    return {
        0: _render_table,
        1: _render_letter,
        2: _render_fax,
    }[c["skeleton"]](c)


# --------------------------------------------------------------------------- #
# The gold
# --------------------------------------------------------------------------- #

def _gold(c: dict, variant: str) -> dict:
    target = c["target"]
    g: dict[str, dict] = {}

    if variant == "disambiguated":
        g["patient_id"] = cell(
            c["mrn"], f"disambiguated:{c['mrn_pair']}",
            "MRN printed at the head of the record and again on the dispensing label")
        g["patient_id"]["corrupted_forms"] = [c["mrn_corrupt"]]
    else:
        g["patient_id"] = cell(c["mrn"], "verbatim",
                               f"| MRN | {c['mrn_surface']} |")

    g["drug_generic"] = cell(c["drug_lc"], "verbatim",
                             f"the {target['name']} row of the discharge "
                             f"medication table")

    if variant == "conflict_unresolved":
        g["dose"] = cell(
            None, "conflict_unresolved",
            (f"the discharge table prints {target['dose_cell']} {target['unit']} "
             f"and the GP list prints {target['gp_dose_cell']}; the appendix carries "
             f"no precedence rule, so neither amount is the reconciled dose"))
    elif variant == "absent":
        g["dose"] = cell(
            None, "absent",
            (f"no source prints an amount per administration; the discharge order "
             f"reads {target['dose_cell']} and the dispensing history supplies a "
             f"tablet strength, not a dose"))
    elif variant == "derived":
        g["dose"] = cell(c["gold_dose"], c["dose_rule"], c["dose_source"])
    else:
        g["dose"] = cell(c["gold_dose"], "verbatim",
                         f"| {target['name']} | {target['dose_cell']} | "
                         f"{target['unit']} | in the discharge medication table")

    g["dose_unit"] = cell(target["unit"], "verbatim",
                          f"unit column of the {target['name']} row")

    g["frequency"] = cell(target["freq"], "verbatim",
                          f"frequency column of the {target['name']} row")

    if variant == "illegible":
        g["route"] = cell(
            None, "illegible",
            ("the route cell of the discharge table is obscured and transcribed "
             "[unclear]; no other source prints a route and the record does not "
             "infer one from the dose form"))
    else:
        g["route"] = cell(target["route_cell"], "verbatim",
                          f"route column of the {target['name']} row")

    g["discrepancy_type"] = cell(c["dis_type"], "verbatim",
                                 "Appendix B, discrepancy data dictionary")
    g["discrepancy_severity"] = cell(c["severity"], "verbatim",
                                     "Appendix C, severity grading")

    if variant == "conflict_unresolved":
        g["source_of_truth"] = cell(
            None, "conflict_unresolved",
            ("with two amounts printed and no precedence rule in the appendix, no "
             "source can be named as the source of truth for the dose"))
    else:
        g["source_of_truth"] = cell(c["sot"], "verbatim",
                                    "Appendix A, reconciliation policy")

    return {name: g[name] for name in FIELDS}


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #

def _query(c: dict) -> str:
    return (f"Reconcile the discharge medicines for MRN {c['mrn']}: what is the "
            f"reconciled dose of {c['drug_lc']}, with its unit, route and "
            f"frequency, and what kind of discrepancy does the record show?")


def build(rng, src, variant: str, idx: int) -> dict:
    """Return one corpus row for the medrec queue."""
    if variant not in ALL_VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
    key = idx // len(VARIANTS)
    c = _case(src, key, GROUP[variant])
    _apply(c, variant)
    doc = _render(c)
    return {
        "id": f"v7-{QUEUE}-{idx:06d}",
        "queue": QUEUE,
        "template": TEMPLATES[c["skeleton"]],
        "variant": variant,
        "document": doc.render(),
        "query": _query(c),
        "fields": _gold(c, variant),
    }
