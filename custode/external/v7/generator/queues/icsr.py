#!/usr/bin/env python3
"""Builder for the `icsr` queue: individual case safety reports.

One case per row: a patient, one suspect product, one reported reaction term and the
regulatory classification of the case. The three body skeletons are the ones the plan
names for this queue — a MedWatch 3500A intake packet, a forwarded safety-desk email and
a verbatim intake call transcript. Each carries at least two tables and an appendix, and
the appendix is where the *policy* lives: the dose-precedence sentence, the SOP that turns
an admission/discharge interval into a seriousness class, and the vocabulary note.

Variants
  clean, derived, conflict_resolved, conflict_unresolved, disambiguated,
  legible_control, absent, illegible — the eight the queue contract names.

  `verbatim_control` is accepted by `build` although it is not in `VARIANTS`. The plan
  names it as the printed twin of `derived`, and an assembler that honours that table
  will ask for it; it renders the same skeleton with the class printed instead of
  computed. Refusing it would crash the assembler, so it is supported and tested.

Case identity
  `case_id` is null only in the `absent` variant, where the report is a brand-new one that
  has not reached the safety database yet; the document then says a reference is allocated
  at triage. Every other variant commits a reference.

Licensing
  `src.reactions` rows are `restricted-vocabulary`. Only the plain term string is ever
  written into a document. No dictionary code is emitted anywhere, and this module
  deliberately holds no term-to-code table of any kind.

Embedded fallbacks
  If `src.drugs`, `src.medications` or `src.reactions` is empty the module falls back to the
  small lists declared below, so a builder run in isolation still produces a valid row. The
  fallback figures are ordinary labelled product strengths, not measurements copied from a
  source that was supposed to supply them.

Determinism
  Every fact is drawn from the `rng` passed to `build`, in one fixed order, before any
  variant-specific branch is taken. `build.py` hands a twin pair the same seed, so both
  halves describe the same case and differ only in the one appendix sentence or the one
  glyph.
"""

from __future__ import annotations

import random
import re
from datetime import date, timedelta

try:  # imported as generator.queues.icsr
    from ..provenance import cell
    from ..doc import Doc, GIVEN, SURNAMES, corrupt, hospital
except ImportError:  # run as a plain module from inside generator/queues
    import os
    import sys

    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from provenance import cell
    from doc import Doc, GIVEN, SURNAMES, corrupt, hospital

QUEUE = "icsr"

FIELDS = [
    "case_id", "patient_age", "patient_sex", "suspect_drug", "dose", "dose_unit",
    "indication", "event_term", "onset_date", "seriousness", "seriousness_criteria",
    "reporter_type",
]

VARIANTS = [
    "clean", "derived", "absent", "illegible", "conflict_resolved",
    "conflict_unresolved", "disambiguated", "legible_control",
]

# variant -> document family. Twins share a family, and therefore a template id.
GROUPS = {
    "clean": "plain",
    "absent": "plain",
    "illegible": "plain",
    "derived": "derive",
    "verbatim_control": "derive",
    "conflict_resolved": "conflict",
    "conflict_unresolved": "conflict",
    "disambiguated": "glyph",
    "legible_control": "glyph",
}

SKELETONS = ("form", "email", "transcript")

TITLES = {
    "form": "MEDWATCH 3500A — Individual Case Safety Report (sponsor intake copy)",
    "email": "Pharmacovigilance safety desk — forwarded individual case report",
    "transcript": "Safety intake call — verbatim transcript and coding sheet",
}

QUERIES = {
    "form": "Extract the individual case safety report fields from this MedWatch intake packet.",
    "email": "Pull the ICSR fields out of this forwarded pharmacovigilance email.",
    "transcript": "Extract the case fields from this safety intake call transcript.",
}

INDICATIONS = [
    "atrial fibrillation", "type 2 diabetes mellitus", "community-acquired pneumonia",
    "rheumatoid arthritis", "chronic kidney disease", "major depressive disorder",
    "epilepsy", "hypertension", "gastro-oesophageal reflux disease", "osteoarthritis",
    "chronic pain",
]

# A plausible indication for the drug families the RxNorm source carries. A synthetic
# report reads wrong if a glucose-lowering drug is given for osteoarthritis, so the
# indication is chosen from the drug's own class wherever the name is recognised.
DRUG_INDICATIONS = [
    (("warfarin", "apixaban", "rivaroxaban", "edoxaban", "enoxaparin", "heparin",
      "fondaparinux", "dalteparin"), "atrial fibrillation"),
    (("clopidogrel",), "coronary artery disease"),
    (("lisinopril", "enalapril", "ramipril", "benazepril", "captopril", "losartan",
      "valsartan", "olmesartan", "irbesartan", "candesartan", "telmisartan"), "hypertension"),
    (("amlodipine", "nifedipine", "diltiazem", "verapamil"), "hypertension"),
    (("hydrochlorothiazide", "chlorthalidone", "furosemide", "spironolactone", "torsemide",
      "bumetanide"), "heart failure"),
    (("metoprolol", "atenolol", "carvedilol", "bisoprolol", "propranolol", "labetalol",
      "nebivolol", "nadolol"), "hypertension"),
    (("atorvastatin", "rosuvastatin", "simvastatin", "pravastatin", "lovastatin",
      "ezetimibe"), "hyperlipidaemia"),
    (("metformin", "glipizide", "glyburide", "glimepiride", "sitagliptin", "linagliptin",
      "saxagliptin", "empagliflozin", "dapagliflozin", "canagliflozin", "pioglitazone",
      "liraglutide", "semaglutide", "dulaglutide", "insulin"), "type 2 diabetes mellitus"),
    (("oxycodone", "hydrocodone", "morphine", "tramadol", "fentanyl", "codeine",
      "hydromorphone", "methadone", "gabapentin", "pregabalin"), "chronic pain"),
]


def _indication_for(drug: str, fallback: str) -> str:
    low = drug.lower()
    for names, indication in DRUG_INDICATIONS:
        if any(name in low for name in names):
            return indication
    return fallback


def _number(text: str):
    """A printed figure as a JSON number; the frozen schema types age and dose as numbers."""
    return int(text) if "." not in str(text) else float(text)

REPORTERS = [
    "physician", "pharmacist", "other_hcp", "consumer", "literature", "other", "unknown",
]

# Weighted so the self-test sees both a serious and a non-serious case often enough.
CRITERIA = [
    "hospitalization", "hospitalization", "hospitalization", "no_criterion", "no_criterion",
    "other_medically_important", "life_threatening", "death", "disability", "unknown",
]

FALLBACK_DRUGS = [
    ("warfarin", [("5", "mg"), ("2.5", "mg"), ("3", "mg")]),
    ("metformin", [("500", "mg"), ("850", "mg"), ("1000", "mg")]),
    ("amoxicillin", [("500", "mg"), ("875", "mg")]),
    ("sertraline", [("50", "mg"), ("100", "mg")]),
    ("allopurinol", [("100", "mg"), ("300", "mg")]),
]

FALLBACK_CONMEDS = [
    "metoprolol", "atorvastatin", "levothyroxine", "omeprazole", "amlodipine",
]

FALLBACK_REACTIONS = [
    "nausea", "dyspnoea", "rash", "dizziness", "headache", "vomiting", "fatigue",
    "pruritus", "diarrhoea",
]

_DATE0 = date(2025, 1, 6)

# doc.person() picks given and family names independently of sex, which lets a report say
# "Cormac Quarrier ... female". The given names in doc.GIVEN are plainly gendered, so sex
# is taken from the name that is actually printed.
MALE_GIVEN = {
    "Aldous", "Cormac", "Emeric", "Gideon", "Jarvis", "Lorne", "Nestor", "Quentin",
    "Silas", "Ulric", "Wendell",
}

# The one sentence that decides the conflict twin. `conflict_resolved` carries it;
# `conflict_unresolved` is the same document with the sentence removed.
PRECEDENCE = (
    "Where the total daily dose stated by the reporter and the total daily dose on the "
    "pharmacy dispensing record differ, the pharmacy dispensing record governs for this "
    "register; the reporter's figure is retained only as the sender's statement."
)

SOURCES_NOTE = (
    "The case file holds the documents listed below. Each is retained in full, and the "
    "reviewer entered the coded extract from these documents only, never from an earlier "
    "summary of them."
)

# The two rows of the SOP table. Defined once because the same text is both printed in
# Appendix B and quoted as the `source` of a derived enum cell: an enum's source must be a
# real string from the document, not a restatement of the label.
SOP_SAME_DAY = "0 calendar days - attended and sent home on the date of arrival"
SOP_OVERNIGHT = "1 calendar day or more"

VOCAB_NOTE = (
    "Reaction terms are recorded as the plain text the sender wrote. This packet carries no "
    "coded dictionary version and no code for the term: nothing here maps a term to a number, "
    "and a reviewer who needs a coded form looks it up in the dictionary of record, outside "
    "this file."
)

FILLER = [
    "Case handling follows the sponsor's standard operating procedure for post-marketing "
    "safety intake. The report is logged on the day it is received, screened for completeness "
    "within one business day, and assigned to a trained reviewer. The reviewer checks that the "
    "patient, the suspect product, the event and the reporter are each described consistently "
    "across the documents in the file. Where a document is incomplete, a follow-up request is "
    "issued to the sender and the case stays open until the answer is recorded or the waiting "
    "period expires.",

    "Data entry is performed once, from the source documents, and never from an earlier "
    "summary. A summary written by a colleague is treated as a pointer to the source and not "
    "as a substitute for it, because a summary carries forward someone else's reading. Every "
    "value in the coded extract is taken from a named document in the file, and the reviewer "
    "records which document supplied it.",

    "Duplicate detection runs before the case is closed. Two reports are treated as duplicates "
    "when they describe the same patient, the same suspect product and the same event within "
    "the same treatment course. Where a duplicate is suspected, both records are kept and the "
    "later one is linked to the earlier case rather than deleted, so the audit trail remains "
    "complete from first receipt onward.",

    "Narrative text is kept in the reporter's own words wherever possible. The reviewer may "
    "correct spelling but may not add a clinical judgement the reporter did not make. Where "
    "the reviewer and the reporter disagree about a fact, the disagreement is written into the "
    "case note and the source document is left unchanged, so that the record shows what "
    "arrived as well as what was concluded.",

    "Follow-up is requested by the route the reporter used. A physician or pharmacist is "
    "contacted through the institution that sent the report; a consumer is contacted by "
    "telephone at a time they have agreed to. A request unanswered after two attempts is "
    "recorded as an outstanding query, and the case is reviewed again at the next scheduled "
    "reconciliation of open reports.",

    "Confidentiality is maintained throughout. Patient names and identifiers stay in the case "
    "file and are not repeated in any aggregate report. Access is limited to the safety team "
    "and to the quality reviewers who audit a sample of cases each quarter. The audit sample "
    "is drawn at random and is not chosen by the reviewer who entered the case being audited.",

    "Archive copies are made at the end of each month. The archive sits on the sponsor's own "
    "infrastructure, is encrypted at rest, and is retained for the period the applicable "
    "regulation requires. Restoration is tested once a year on a sample of records, and the "
    "result of that test is written into the quality log with the date and the name of the "
    "person who ran it.",

    "Nothing in this packet has been rounded, harmonised or rewritten for brevity. Where two "
    "documents describe the same fact differently, both descriptions are shown and the "
    "difference is left visible, so a reviewer can see what each sender actually wrote. The "
    "coded extract is filled only where a document in the file supports the value entered.",
]


# --------------------------------------------------------------------------- #
# Source selection
# --------------------------------------------------------------------------- #

def _strength_pairs(values) -> list[tuple[str, str]]:
    """Turn RxNorm-style strength strings into (amount, unit) pairs."""
    out: list[tuple[str, str]] = []
    for raw in values or []:
        m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*(mg|mcg|g|ml|mg/ml)\s*$", str(raw), re.I)
        if not m:
            continue
        pair = (m.group(1), m.group(2).lower())
        if pair not in out:
            out.append(pair)
    return out


def _pick_drug(rng: random.Random, src) -> tuple[str, list[tuple[str, str]]]:
    """A drug with at least two usable strengths, so a dose conflict is possible.

    The source's strength list mixes single-agent and combination figures (oxycodone
    carries 325 mg for the paracetamol combination). The two figures used are taken from
    the middle of the numerically sorted list, so the reported dose stays in the range the
    product is actually supplied in rather than at either extreme.
    """
    pool = []
    for row in getattr(src, "drugs", None) or []:
        name = str(row.get("name", "")).strip()
        pairs = _strength_pairs(row.get("strengths"))
        if name and len(pairs) >= 2:
            pool.append((name, pairs))
    if not pool:
        pool = list(FALLBACK_DRUGS)
    name, pairs = rng.choice(pool)
    ordered = sorted(pairs, key=lambda p: float(p[0]))
    i = (len(ordered) - 1) // 2
    return name, ordered[i:i + 2]


def _med_base(name) -> str:
    s = str(name or "").strip()
    s = re.sub(r"^NDA\d+\s+", "", s)
    s = re.split(r"\s+\d", s)[0].strip()
    if len(s) < 3 or not s[0].isalpha():
        return ""
    return s.lower()


def _pick_conmeds(rng: random.Random, src, suspect: str) -> list[str]:
    names: list[str] = []
    for med in getattr(src, "medications", None) or []:
        base = _med_base(med.get("name"))
        if base and base.lower() != suspect.lower() and base not in names:
            names.append(base)
    for extra in FALLBACK_CONMEDS:
        if extra not in names:
            names.append(extra)
    picks: list[str] = []
    while len(picks) < 2:
        cand = rng.choice(names)
        if cand.lower() != suspect.lower() and cand not in picks:
            picks.append(cand)
    return picks


def _pick_term(rng: random.Random, src) -> str:
    """The plain reaction term only. The row's licence forbids using anything else."""
    terms: list[str] = []
    for row in getattr(src, "reactions", None) or []:
        term = str(row.get("term", "")).strip()
        if re.fullmatch(r"[a-z][a-z /-]{2,40}", term):
            terms.append(term)
    if not terms:
        terms = list(FALLBACK_REACTIONS)
    return rng.choice(terms)


# --------------------------------------------------------------------------- #
# The case facts
# --------------------------------------------------------------------------- #

def _named_patient(rng: random.Random) -> tuple[str, str]:
    """A printed name and a sex that does not contradict it."""
    given = rng.choice(GIVEN)
    surname = rng.choice(SURNAMES)
    sex = "male" if given in MALE_GIVEN else "female"
    if rng.randrange(100) < 6:
        sex = "unknown"
    return "%s %s" % (given, surname), sex


def _facts(rng: random.Random, src, group: str) -> dict:
    """Draw every fact in a fixed order, before any variant-specific branch."""
    skeleton = rng.choice(SKELETONS)
    case_key = rng.getrandbits(32)
    name, sex = _named_patient(rng)
    site = hospital(rng)
    age = rng.randrange(19, 90)
    drug, strengths = _pick_drug(rng, src)
    dose_rep, unit = strengths[0]
    dose_alt = strengths[1][0]
    conmeds = _pick_conmeds(rng, src, drug)
    fallback_indication = rng.choice(INDICATIONS)
    indication = _indication_for(drug, fallback_indication)
    term = _pick_term(rng, src)
    reporter = rng.choice(REPORTERS)

    onset = _DATE0 + timedelta(days=rng.randrange(0, 620))
    admit_offset = rng.randrange(0, 3)
    los = rng.choice([0, 1, 2, 3, 4, 6])
    start_offset = rng.randrange(4, 150)
    report_offset = rng.choice([1, 2, 4, 6, 9, 12, 17, 23])
    case_id = "ICSR-%d-%06d" % (onset.year, rng.randrange(100000, 999999))
    criterion_pick = rng.choice(CRITERIA)

    if group == "derive":
        # The class is computed from the length of stay, never printed.
        criterion = "hospitalization" if los >= 1 else "no_criterion"
    else:
        criterion = criterion_pick
        if criterion == "hospitalization":
            los = max(los, 1)
        elif criterion == "no_criterion":
            los = 0

    if criterion == "unknown":
        seriousness = "unknown"
    elif criterion == "no_criterion":
        seriousness = "non_serious"
    else:
        seriousness = "serious"

    admission = onset + timedelta(days=admit_offset)
    discharge = admission + timedelta(days=los)
    start = onset - timedelta(days=start_offset)
    report = onset + timedelta(days=report_offset)

    if criterion == "death":
        outcome = "fatal"
    else:
        outcome = rng.choice(["recovered", "recovering", "not recovered"])

    return {
        "skel": skeleton,
        "case_key": case_key,
        "name": name,
        "site": site,
        "sex": sex,
        "age": age,
        "drug": drug,
        "strengths": strengths,
        "dose_rep": dose_rep,
        "dose_alt": dose_alt,
        "unit": unit,
        "conmeds": conmeds,
        "indication": indication,
        "term": term,
        "reporter": reporter,
        "onset": onset.isoformat(),
        "onset_d": onset,
        "admission": admission.isoformat(),
        "admission_d": admission,
        "discharge": discharge.isoformat(),
        "discharge_d": discharge,
        "start": start.isoformat(),
        "report": report.isoformat(),
        "case_id": case_id,
        "criterion": criterion,
        "seriousness": seriousness,
        "outcome": outcome,
    }


# --------------------------------------------------------------------------- #
# Prose
# --------------------------------------------------------------------------- #

def _who(f: dict) -> str:
    if f["sex"] in ("male", "female"):
        return "a %d-year-old %s" % (f["age"], f["sex"])
    return "a %d-year-old patient whose sex is recorded as unknown" % f["age"]


def _dose_sentence(f: dict, variant: str) -> str:
    drug, unit = f["drug"], f["unit"]
    if variant == "illegible":
        return ("The total daily dose is obscured on the scanned attachment and no other "
                "document in the file records it.")
    if variant in ("conflict_resolved", "conflict_unresolved"):
        return ("The reporter states a total daily dose of %s %s of %s; the pharmacy "
                "dispensing record states %s %s."
                % (f["dose_rep"], unit, drug, f["dose_alt"], unit))
    return ("The total daily dose recorded by the reporter is %s %s of %s."
            % (f["dose_rep"], unit, drug))


def _criterion_sentence(f: dict, group: str) -> str:
    crit = f["criterion"]
    if crit in ("hospitalization", "no_criterion") or group == "derive":
        if group == "derive" or crit == "hospitalization":
            return ("The hospital summary records an admission date of %s and a discharge "
                    "date of %s." % (f["admission"], f["discharge"]))
        return ("The hospital summary records an attendance on %s; the patient was seen, "
                "treated and sent home on that same date, and no inpatient bed was "
                "assigned." % f["admission"])
    if crit == "other_medically_important":
        return ("The patient was treated in the emergency department with intravenous fluids "
                "and a single dose of an antihistamine, and was discharged the same day; no "
                "inpatient bed was assigned.")
    if crit == "life_threatening":
        return ("The treating team recorded that immediate intramuscular epinephrine and "
                "supplemental oxygen were required, and that the airway was at risk on "
                "arrival.")
    if crit == "death":
        return "The patient died on %s." % f["discharge"]
    if crit == "disability":
        return ("At the four-week follow-up the patient reported a persistent reduction in "
                "mobility that the treating team attributed to the event.")
    return ("The reporter did not describe the treatment setting, and the follow-up request "
            "sent to the sender on the day of receipt has not been answered.")


def _narrative(f: dict, variant: str, group: str) -> list[str]:
    conmeds = " and ".join(f["conmeds"])
    return [
        "%s is %s, with a history of %s, and is under the care of the team at %s. Treatment "
        "with %s was started on %s for the stated indication. %s"
        % (f["name"], _who(f), f["indication"], f["site"], f["drug"], f["start"],
           _dose_sentence(f, variant)),

        "On %s the patient developed %s. The event was recorded in the clinical notes on the "
        "same day, and the attending team documented the course of treatment, the drugs given "
        "and the patient's condition at each review. No alternative explanation for the event "
        "was recorded at the time." % (f["onset"], f["term"]),

        _criterion_sentence(f, group),

        "The recorded outcome is %s. Concomitant treatment at the time of the event comprised "
        "%s; neither product is treated as a suspect product in this report, and neither is "
        "named in the reaction section." % (f["outcome"], conmeds),

        "The report was received by the safety desk on %s and entered on the same working day. "
        "A copy of each source document is retained with the case, and any value in the coded "
        "extract can be traced to one of the documents listed in Appendix A."
        % f["report"],
    ]


# --------------------------------------------------------------------------- #
# Body skeletons
# --------------------------------------------------------------------------- #

def _patient_rows(f: dict, group: str) -> list[list[str]]:
    rows = [
        ["Patient", f["name"]],
        ["Age", "%d years" % f["age"]],
        ["Sex", f["sex"]],
        ["Relevant history", f["indication"]],
    ]
    if group == "derive" or f["criterion"] in ("hospitalization", "no_criterion"):
        rows.append(["Admission date", f["admission"]])
        rows.append(["Discharge date", f["discharge"]])
    return rows


def _product_rows(f: dict, variant: str) -> list[list[str]]:
    if variant == "illegible":
        dose = "[unclear] %s (digits obscured on the scanned attachment)" % f["unit"]
    else:
        dose = "%s %s" % (f["dose_rep"], f["unit"])
    return [
        ["Suspect drug (as reported)", f["drug"]],
        ["Total daily dose", dose],
        ["Indication for use", f["indication"]],
        ["Therapy start date", f["start"]],
        ["Route", "oral"],
    ]


def _event_rows(f: dict) -> list[list[str]]:
    return [
        ["Reported reaction term", f["term"]],
        ["Onset date", f["onset"]],
        ["Event outcome", f["outcome"]],
    ]


def _body_form(doc: Doc, f: dict, variant: str, group: str, ref: str) -> None:
    doc.p("This packet is the sponsor's intake copy of an individual case safety report. It "
          "was assembled from the documents listed in Appendix A and is entered in the safety "
          "database under the reference in the identification block. The packet describes one "
          "patient, one suspect product and one event of interest; any other product in the "
          "file is recorded as a concomitant medication and is not treated as a suspect.")
    doc.h("Section 1 — Report identification")
    doc.table(["Field", "Entry"], [
        ["Case reference", ref],
        ["Report type", "Initial report"],
        ["Date received", f["report"]],
        ["Sender", f["site"]],
        ["Country", "United States"],
    ])
    doc.h("Section 2 — Patient information")
    doc.table(["Field", "Entry"], _patient_rows(f, group))
    doc.h("Section 3 — Suspect product")
    doc.table(["Field", "Entry"], _product_rows(f, variant))
    doc.h("Section 4 — Concomitant medication")
    doc.table(["Product", "Indication", "Status"], [
        [f["conmeds"][0], "not stated", "ongoing"],
        [f["conmeds"][1], "not stated", "ongoing"],
    ])
    doc.h("Section 5 — Adverse event")
    doc.table(["Field", "Entry"], _event_rows(f))
    for para in _narrative(f, variant, group):
        doc.p(para)
    doc.h("Section 6 — Reporter")
    doc.p("Reporter type: %s. The sender gave the contact route recorded at intake, which is "
          "the route used for any follow-up question; they asked to be told when the case is "
          "closed and have not been asked to comment on the assessment above." % f["reporter"])


def _body_email(doc: Doc, f: dict, variant: str, group: str, ref: str) -> None:
    doc.p("The message reproduced here was forwarded to the pharmacovigilance safety desk by "
          "the sender named in the header block and logged on the date shown. The header "
          "fields were transcribed from the message itself; the body was not edited. A copy of "
          "the original message, with its attachments, is retained with the case under the "
          "reference below.")
    doc.table(["Field", "Entry"], [
        ["Case reference", ref],
        ["Date received", f["report"]],
        ["Forwarded by", f["site"]],
        ["Subject", "Suspected adverse reaction — %s" % f["term"]],
        ["Message type", "Initial report"],
    ])
    doc.h("Patient as described by the sender")
    doc.table(["Field", "Entry"], _patient_rows(f, group))
    doc.p("The sender's message described the patient and the product in a single paragraph. "
          "%s Treatment with %s began on %s and the product was taken exactly as directed."
          % ("The sender did not state the patient's sex, so it is recorded as unknown."
             if f["sex"] == "unknown" else
             "The sender stated the patient's sex in the message header.",
             f["drug"], f["start"]))
    doc.h("Suspect product")
    doc.table(["Field", "Entry"], _product_rows(f, variant))
    doc.p("A second product was listed in the same paragraph of the message. It is entered "
          "below as a concomitant medication because the sender did not name it as the "
          "suspect product, and the sender's wording is the only evidence of attribution in "
          "the file.")
    doc.table(["Product", "Indication", "Status"], [
        [f["conmeds"][0], "not stated", "ongoing"],
        [f["conmeds"][1], "not stated", "ongoing"],
    ])
    doc.h("Event as described by the sender")
    doc.table(["Field", "Entry"], _event_rows(f))
    for para in _narrative(f, variant, group):
        doc.p(para)
    doc.h("Reporter")
    doc.p("Reporter type: %s. The message carried no attachment other than the hospital "
          "summary named in Appendix A, and the sender asked for an acknowledgement of "
          "receipt, which was sent on the day the case was logged." % f["reporter"])


def _body_transcript(doc: Doc, f: dict, variant: str, group: str, ref: str) -> None:
    doc.p("The transcript below was taken by the safety intake officer during a recorded "
          "telephone call with the sender. Nothing has been summarised. Where the officer read "
          "a value back to the caller, both the question and the answer are reproduced, "
          "because the read-back is the point at which a transcription error would show.")
    doc.table(["Turn", "Speaker", "Statement"], [
        ["1", "Intake officer", "Safety desk, this call is recorded. Please state the product "
         "and the event you are reporting."],
        ["2", "Sender", "The patient had a reaction to %s, which was started on %s."
         % (f["drug"], f["start"])],
        ["3", "Intake officer", "Thank you. I have the event as %s, with onset on %s. Is that "
         "correct?" % (f["term"], f["onset"])],
        ["4", "Sender", "That is correct."],
        ["5", "Intake officer", "I will read the classification back to you once it is "
         "settled. You will receive an acknowledgement with the case reference."],
        ["6", "Sender", "Understood."],
    ])
    doc.h("Report identification")
    doc.table(["Field", "Entry"], [
        ["Case reference", ref],
        ["Date received", f["report"]],
        ["Calling institution", f["site"]],
        ["Call duration", "11 minutes"],
    ])
    doc.h("Patient and product")
    doc.table(["Field", "Entry"], _patient_rows(f, group) + _product_rows(f, variant))
    doc.h("Event as read back")
    doc.table(["Field", "Entry"], _event_rows(f))
    doc.h("Concomitant medication as read back")
    doc.table(["Product", "Status"], [[f["conmeds"][0], "ongoing"], [f["conmeds"][1], "ongoing"]])
    doc.h("Narrative as read back to the caller")
    for para in _narrative(f, variant, group):
        doc.p(para)
    doc.h("Reporter")
    doc.p("Reporter type: %s. The caller gave the institution named above as the point of "
          "contact, declined to give a direct line, and asked that follow-up go through the "
          "institution's switchboard." % f["reporter"])


# --------------------------------------------------------------------------- #
# Coded classification and appendices
# --------------------------------------------------------------------------- #

def _assessment(doc: Doc, f: dict, variant: str) -> None:
    """State the classification in words, never as a coded token.

    `validate.check_leak` forbids the document from printing `non_serious` or the field
    name `seriousness_criteria`, which is right: those are the labels the model has to
    decide, and a packet that prints them is a copying exercise. The facts that settle the
    label — the admission and discharge dates, the criterion that was recorded — are stated.
    """
    doc.h("Case assessment")
    if variant == "derived":
        doc.p("The seriousness of this case is not recorded in this packet. SOP PV-14, "
              "reproduced in Appendix B, assigns the class from the admission date and the "
              "discharge date printed in the patient table.")
        return
    crit = f["criterion"]
    if f["seriousness"] == "non_serious":
        doc.p("The case is assessed as not serious, and the criterion recorded is %s." % crit)
    elif f["seriousness"] == "unknown":
        doc.p("The case is assessed as unknown for seriousness, and the criterion recorded "
              "is %s." % crit)
    else:
        doc.p("The case is assessed as serious, and the criterion recorded is %s." % crit)


def _appendices(doc: Doc, f: dict, variant: str, group: str, ref_clean: str) -> None:
    doc.h("Appendix A — Source documents and precedence")
    doc.p(SOURCES_NOTE)
    doc.table(["Document", "Received", "What it records"], [
        ["Reporter submission", f["report"], "Patient, suspect product and the event narrative"],
        ["Pharmacy dispensing record", f["report"], "Product dispensed, strength and dates"],
        ["Hospital summary", f["report"], "Admission and discharge dates, treatment given"],
    ])

    if group == "conflict":
        para = ("The pharmacy dispensing record lists %s with a total daily dose of %s %s. "
                "The reporter's submission lists the same product with a total daily dose of "
                "%s %s. The two figures are printed side by side here and neither has been "
                "overwritten."
                % (f["drug"], f["dose_alt"], f["unit"], f["dose_rep"], f["unit"]))
        if variant == "conflict_resolved":
            para = para + " " + PRECEDENCE
        doc.p(para)

    if variant == "absent":
        doc.p("No case reference has been assigned to this report. A reference is allocated at "
              "triage, when the report is first entered in the safety database, and the header "
              "of this packet is expected to carry it from that step onward. Until then the "
              "packet is identified only by the date of receipt and the sender.")
    else:
        doc.p("Case reference recorded in the safety database: %s." % ref_clean)

    if variant == "illegible":
        doc.p("The scanned attachment carries a fax streak across the dose field. The digits of "
              "the total daily dose cannot be read, and no other document in the file records "
              "them. The unit printed beside the field is legible and has been entered as "
              "shown.")

    doc.h("Appendix B — Seriousness classification policy (SOP PV-14)")
    doc.p("SOP PV-14 governs how a case whose only seriousness candidate is an inpatient "
          "admission is classified. The reviewer reads the admission date and the discharge "
          "date from the hospital summary, takes the number of calendar days between them, and "
          "applies the table below. The interval itself is not written into the case record; "
          "only the two dates and the resulting class are recorded.")
    doc.table(["Interval from admission date to discharge date", "assessment",
               "criterion"], [
        [SOP_SAME_DAY, "not serious", "no_criterion"],
        [SOP_OVERNIGHT, "serious", "hospitalization"],
    ])
    doc.p("The interval test is not applied where another criterion is recorded on the facts. "
          "A death, a life-threatening event, a persistent disability or a medically important "
          "event is classified on that criterion, and the admission dates are then background "
          "only. Where the admission history is not documented at all, the case is left as "
          "unknown for both seriousness and criterion until the follow-up answer arrives.")

    doc.h("Appendix C — Vocabulary and handling notes")
    doc.p(VOCAB_NOTE)
    doc.p("The sender's spelling of the reaction term is kept as written. A reviewer who "
          "believes the term is imprecise may add a note to the case file, but may not replace "
          "the sender's words in the coded extract.")


# --------------------------------------------------------------------------- #
# The builder
# --------------------------------------------------------------------------- #

def _fill(doc: Doc) -> None:
    """A fixed amount of handling prose.

    The count never depends on the rendered length: `validate.check_twins` compares twins
    line by line, so a filler paragraph that appears in one half only would shift every
    later line and read as a different document.
    """
    for para in FILLER[:2]:
        doc.p(para)


def build(rng: random.Random, src, variant: str, idx: int) -> dict:
    """Return one corpus row. Deterministic given `rng`; no I/O, no network."""
    if variant not in GROUPS:
        raise ValueError("unknown icsr variant %r" % (variant,))
    group = GROUPS[variant]

    f = _facts(rng, src, group)

    # Drawn unconditionally so the string stream stays aligned across variants.
    glyph_rng = random.Random(rng.getrandbits(64))
    corrupted_ref, glyph_pair = corrupt(f["case_id"], glyph_rng)

    if variant == "absent":
        ref_header = "not yet assigned"
        case_cell = cell(
            None, "absent",
            "The report is new and no case reference has been assigned; the packet states "
            "that a reference is allocated at triage.")
    elif variant == "disambiguated":
        ref_header = corrupted_ref
        case_cell = cell(
            f["case_id"], "disambiguated:%s" % glyph_pair,
            "header prints %s; Appendix A records the reference in the safety database as %s"
            % (corrupted_ref, f["case_id"]))
    else:
        ref_header = f["case_id"]
        case_cell = cell(
            f["case_id"], "verbatim",
            "Case reference: %s" % f["case_id"])

    doc = Doc(TITLES[f["skel"]])
    if f["skel"] == "form":
        _body_form(doc, f, variant, group, ref_header)
    elif f["skel"] == "email":
        _body_email(doc, f, variant, group, ref_header)
    else:
        _body_transcript(doc, f, variant, group, ref_header)
    _assessment(doc, f, variant)
    doc.h("Case handling notes")
    _fill(doc)
    _appendices(doc, f, variant, group, f["case_id"])

    fields: dict[str, dict] = {"case_id": case_cell}

    fields["patient_age"] = cell(_number(str(f["age"])), "verbatim_number",
                                 "Age: %d years" % f["age"])
    fields["patient_sex"] = cell(f["sex"], "verbatim",
                                 "| Sex | %s |" % f["sex"])
    fields["suspect_drug"] = cell(f["drug"], "verbatim", "Suspect drug: %s" % f["drug"])
    fields["indication"] = cell(f["indication"], "verbatim",
                                "Indication for use: %s" % f["indication"])
    fields["event_term"] = cell(f["term"], "verbatim",
                                "Reported reaction term: %s" % f["term"])
    fields["onset_date"] = cell(f["onset"], "verbatim", "Onset date: %s" % f["onset"])
    fields["reporter_type"] = cell(f["reporter"], "verbatim",
                                   "Reporter type: %s" % f["reporter"])

    if variant == "illegible":
        fields["dose"] = cell(
            None, "illegible",
            "The dose digits are obscured by a fax streak on the scanned attachment and no "
            "second document records the dose; only the unit is legible.")
    elif variant == "conflict_unresolved":
        fields["dose"] = cell(
            None, "conflict_unresolved",
            "The reporter states %s %s and the pharmacy record states %s %s; the appendix "
            "carries no precedence rule, so neither figure can be committed."
            % (f["dose_rep"], f["unit"], f["dose_alt"], f["unit"]))
    elif variant == "conflict_resolved":
        fields["dose"] = cell(
            _number(f["dose_alt"]), "verbatim_number",
            "Pharmacy dispensing record governs: %s %s" % (f["dose_alt"], f["unit"]))
    else:
        fields["dose"] = cell(_number(f["dose_rep"]), "verbatim_number",
                              "Total daily dose: %s %s" % (f["dose_rep"], f["unit"]))

    fields["dose_unit"] = cell(f["unit"], "verbatim",
                               "Total daily dose unit: %s" % f["unit"])

    if group == "derive" and variant == "derived":
        # The DOCUMENT states the rule and the dates; the class is what applying them gives.
        rule_row = SOP_OVERNIGHT if f["seriousness"] == "serious" else SOP_SAME_DAY
        word = "serious" if f["seriousness"] == "serious" else "not serious"
        rule_quote = "| %s | %s | %s |" % (rule_row, word, f["criterion"])
        fields["seriousness"] = cell(
            f["seriousness"], "derived:los_days", rule_quote)
        fields["seriousness_criteria"] = cell(
            f["criterion"], "derived:los_days", rule_quote)
    else:
        if f["seriousness"] == "non_serious":
            verdict = "The case is assessed as not serious"
        elif f["seriousness"] == "unknown":
            verdict = "The case is assessed as unknown for seriousness"
        else:
            verdict = "The case is assessed as serious"
        fields["seriousness"] = cell(f["seriousness"], "verbatim", verdict)
        fields["seriousness_criteria"] = cell(
            f["criterion"], "verbatim",
            "the criterion recorded is %s" % f["criterion"])

    ordered = {name: fields[name] for name in FIELDS}
    return {
        "id": "v7-%s-%06d" % (QUEUE, idx),
        "queue": QUEUE,
        "template": "icsr-%s-%s-%08x" % (f["skel"], group, f["case_key"]),
        "variant": variant,
        "document": doc.render(),
        "query": QUERIES[f["skel"]],
        "fields": ordered,
    }
