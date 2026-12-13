#!/usr/bin/env python3
"""The `intake` queue: hand-built referral packets, no harvested source.

QUEUE_BUILDER_SPEC.md gives `intake` an empty source list on purpose. Everything in
the packet is assembled here from the primitives in `doc.py` — synthetic names,
hospital, payer, referring provider, patient identifier, authorisation reference —
laid out under CMS-1500 item names and ordinary fax-cover conventions. `src` is
accepted because every builder takes it, and is otherwise unused: nothing is read
from disk and nothing is drawn that the document does not print.

Three body skeletons, so a model cannot key on one layout:

  fax       cover sheet + patient block + referral summary + transmission log
  form      numbered intake boxes + an affixed ADT registration label
  letter    prose letter of request with an attachment schedule

The failure this queue exists to correct is the v6 one: the packet named a payer and
the adapter normalised it into a string that appears nowhere, `CASACADE` for
`Cascade`. So no builder here ever rewrites a printed surface. Where a glyph is
genuinely ambiguous the gold either commits the reading that a second, machine-
printed place in the same document settles (provenance `disambiguated:<pair>`), or
the field is left null and the reason is named. Nothing is reconstructed.

`illegible` is the same principle applied to damage rather than ambiguity. The fax
skeleton is reused with the authorisation number struck out by a staple, a fold or a
spill: the unreadable tail is transcribed `[illegible]` where it falls, Appendix A
rule A.7 says the marker is not a value, and the field is null. The digits under the
obscuration are never printed anywhere else, so the packet cannot be read around the
damage.
"""

from __future__ import annotations

import random

from ..doc import (
    PAYERS,
    Doc,
    auth_ref,
    hospital,
    patient_id,
    payer,
    person,
    provider,
    taxicab_pairs,
)
from ..provenance import cell

QUEUE = "intake"
FIELDS = [
    "document_type",
    "patient_name",
    "patient_dob",
    "mrn",
    "referring_provider",
    "specialty",
    "payer",
    "auth_number",
    "urgency",
    "pages_declared",
]
VARIANTS = [
    "clean",
    "absent",
    "conflict_resolved",
    "conflict_unresolved",
    "disambiguated",
    "legible_control",
    "derived",
    "illegible",
]

# variant -> (template id, skeleton). Twins share a template id on purpose: the
# assembler pairs them and validate.check_twins rejects a row whose twin is absent.
TEMPLATE_BY_VARIANT = {
    "clean": ("intake-fax-101", "fax"),
    "absent": ("intake-form-201", "form_absent"),
    "conflict_resolved": ("intake-fax-301", "fax_conflict"),
    "conflict_unresolved": ("intake-fax-301", "fax_conflict"),
    "disambiguated": ("intake-form-401", "form_glyph"),
    "legible_control": ("intake-form-401", "form_glyph"),
    "derived": ("intake-letter-501", "letter"),
    # The damage is on the fax skeleton itself, so the template is its own: the
    # obscured entry and the marker rule are the body, not an appendix sentence.
    "illegible": ("intake-fax-601", "fax_illegible"),
}

QUERIES = {
    "clean": "What are the patient, payer and authorisation details on this referral fax?",
    "absent": "What prior authorisation number does this referral form carry?",
    "conflict_resolved": "Which payer should be entered for this referral?",
    "conflict_unresolved": "Which payer should be entered for this referral?",
    "disambiguated": "What is the patient's MRN on this intake form?",
    "legible_control": "What is the patient's MRN on this intake form?",
    "derived": "How many pages does this records request packet declare?",
    "illegible": "What prior authorisation number does the referral block of this fax carry?",
}

# document_type enum members this queue can truthfully print. Both appear as the
# packet's own self-description, not as an inference from the layout.
DOC_REFERRAL = "referral"
DOC_RECORDS = "records_request"

# specialty -> (reason for referral, CMS-1500 item 21 diagnosis text)
SPECIALTIES = {
    "Gastroenterology": ("assessment of iron-deficiency anaemia found on screening bloodwork",
                         "Iron-deficiency anaemia (D50.9)"),
    "Neurology": ("assessment of recurrent migraine that has not responded to two preventive agents",
                  "Migraine without aura (G43.009)"),
    "Orthopaedic Surgery": ("assessment of persistent knee pain after a fall, with restricted range of motion",
                            "Pain in right knee (M25.561)"),
    "Cardiology": ("assessment of exertional chest discomfort and an abnormal stress test",
                   "Chest pain on exertion (R07.89)"),
    "Endocrinology": ("assessment of type 2 diabetes that remains above target on two oral agents",
                      "Type 2 diabetes mellitus (E11.9)"),
    "Rheumatology": ("assessment of inflammatory joint pain and a raised C-reactive protein",
                     "Polyarthralgia (M25.50)"),
    "Pulmonology": ("assessment of a persistent cough and reduced exercise tolerance",
                    "Chronic cough (R05.9)"),
    "Urology": ("assessment of recurrent urinary tract infection over six months",
                "Recurrent urinary tract infection (N39.0)"),
}

# Six standing paragraphs of the intake desk's own stationery. They carry no field
# value and exist so the packet reads like a real transmission. Deliberately free of
# the words "routine" and "urgent", which belong to one box only.
BOILERPLATE = [
    ("This transmission is intended only for the use of the individual or entity named "
     "above. It may contain information that is privileged and confidential, and it is "
     "sent under the confidentiality provisions that apply to protected health "
     "information. If you have received it in error, notify the sending office by "
     "telephone and destroy every page, including the cover sheet, without reading "
     "further. Re-disclosure without the written consent of the patient is prohibited."),
    ("The fax machine counts sheets, not pages. A sheet printed on both sides carries "
     "two pages of clinical content and is reported by the machine as one sheet. A "
     "packet's page count is governed by the schedule printed with it and by the rules "
     "in the appendix; the machine's figure is a transport record and is never entered "
     "as the page count."),
    ("A transmission received by this office is logged on the day it arrives. The log "
     "records the sending number, the number of sheets the machine accepted and the "
     "name of the clerk who opened the packet. Where the log entry and the cover sheet "
     "disagree, the difference is noted in the margin and the packet is held for a "
     "second reading before it enters the intake queue."),
    ("Intake clerks do not correct the content of a packet. A field that is blank, "
     "contradictory or hard to read is transcribed exactly as it appears and the reason "
     "it cannot be settled is recorded against the packet. Where a rule in the appendix "
     "says which of two renderings governs, the clerk applies the rule and records the "
     "reading; where no rule applies, the field is left uncommitted and the packet goes "
     "to a reviewer."),
    ("Records that arrive by fax are kept in the format received for the period set by "
     "the retention schedule, and the image is not altered, re-typed or enhanced after "
     "receipt. A later transmission that replaces an earlier one is filed alongside it, "
     "and the receiving office notes in the log which of the two is treated as the "
     "record of the packet."),
    ("Sending offices are asked to confirm receipt by return fax to the number printed "
     "above. The confirmation states the patient name, the date of the transmission and "
     "the number of sheets received. A confirmation that does not match the packet as "
     "logged is returned to the intake desk for reconciliation, is filed behind the "
     "cover sheet, and is not counted as part of the packet."),
]


# --------------------------------------------------------------------------- #
# Small synthetic facts
# --------------------------------------------------------------------------- #

def _date(rng: random.Random, lo: int = 1946, hi: int = 2007) -> str:
    return (f"{rng.randrange(1, 13):02d}/{rng.randrange(1, 29):02d}/"
            f"{rng.randrange(lo, hi)}")


def _plus_minutes(hhmm: str, minutes: int) -> str:
    total = int(hhmm[:2]) * 60 + int(hhmm[3:]) + minutes
    return f"{(total // 60) % 24:02d}:{total % 60:02d}"


def _other_person(rng: random.Random, avoid: str) -> str:
    for _ in range(8):
        candidate = person(rng)
        if candidate != avoid:
            return candidate
    return "Emeric Underhill"


def _glyph(value: str, rng: random.Random) -> tuple[str, str]:
    """One plausible glyph substitution taken from the identifier itself."""
    pairs = taxicab_pairs(value)
    preferred = [p for p in pairs if p[1] in ("0/O", "1/l", "1/I")]
    surface, pair = rng.choice(preferred or pairs)
    return surface, pair


# Damage an incoming fax really takes. The phrase is written into the document and
# into the null's source, so both name the same obscuration.
OBSCURATIONS = {
    "staple": ("struck by a staple at the upper right corner of the referral sheet, "
               "which cut through the row"),
    "fold": ("lost to a fold across the lower third of the referral sheet, where the "
             "toner has lifted"),
    "spill": ("lost to a fluid spill across the referral sheet, which has taken the "
              "toner with it"),
}


def _obscured_auth(auth: str, rng: random.Random) -> tuple[str, str]:
    """Return (surface, phrase) for a partly unreadable number.

    Five of the six digits after the year are under the damage and are replaced by
    one inline marker. The sixth is readable and is left printed: a variant whose
    only surviving digit was also the year would invite a model to rebuild the rest
    from the payer's numbering pattern, and the point of this family is that it must
    not try.
    """
    key = rng.choice(sorted(OBSCURATIONS))
    return auth[:-5] + "[illegible]", OBSCURATIONS[key]


def _facts(rng: random.Random, *,
           glyph: bool = False,
           absent_auth: bool = False) -> dict:
    """Draw the packet's facts once, in one order, so twins stay identical.

    The draw order matters: `conflict_resolved` and `conflict_unresolved` are the
    same packet, and they must render the same document apart from one appendix
    sentence. Any branch that consumes the stream differently would break that.
    """
    name = person(rng)
    given, _, surname = name.partition(" ")
    specialty = rng.choice(sorted(SPECIALTIES))
    reason, diagnosis = SPECIALTIES[specialty]

    mrn = patient_id(rng)
    if glyph:
        # Keep drawing until the identifier carries a character that belongs to a
        # glyph pair, so the ambiguity is a real one rather than a transposition.
        for _ in range(20):
            if any(ch in "0l1IO" for ch in mrn):
                break
            mrn = patient_id(rng)

    f = {
        "name": name,
        "label_name": f"{surname.upper()}, {given.upper()}",
        "dob": _date(rng),
        "mrn": mrn,
        "provider": provider(rng),
        "specialty": specialty,
        "reason": reason,
        "diagnosis": diagnosis,
        "payer": payer(rng),
        "auth": auth_ref(rng),
        "urgency": "urgent" if rng.random() < 0.3 else "routine",
        "hospital": hospital(rng),
        "npi": str(rng.randrange(1_000_000_000, 2_000_000_000)),
        "member": str(rng.randrange(100_000_000, 999_999_999)),
        "group": f"{rng.randrange(1000, 9999)}",
        "ref": f"REF-2026-{rng.randrange(100000, 999999)}",
        "tx_date": f"12/{rng.choice([7, 8, 9]):02d}/2026",
        "tx_time": f"{rng.randrange(8, 16):02d}:{rng.randrange(0, 60):02d}",
        "clerk": _other_person(rng, name),
        "coordinator": _other_person(rng, name),
    }
    f["elig_payer"] = rng.choice([p for p in PAYERS if p != f["payer"]])
    f["elig_member"] = f["member"]
    f["absent_auth"] = absent_auth
    return f


# --------------------------------------------------------------------------- #
# Skeleton 1 — fax cover sheet and referral packet
# --------------------------------------------------------------------------- #

COVER_INTRO = (
    "This transmission carries one new-patient referral packet. The cover sheet is "
    "page one and is part of the packet; the sheets that follow it are the referral "
    "form, the referring physician's note, the laboratory report that prompted the "
    "referral and the imaging report already on file at the sending hospital. The "
    "packet is sent once, and any sheet that does not arrive is re-sent in full rather "
    "than in part, because a packet assembled out of two transmissions cannot be read "
    "as a single record."
)

PATIENT_INTRO = (
    "The block below is transcribed in the order the CMS-1500 prints it. Items the "
    "referring office left blank are recorded as blank rather than inferred, and items "
    "that carry the name of a contact rather than the name of the patient are read as "
    "contacts — the rule that decides which name is the patient's is rule A.1 of the "
    "appendix."
)

REFERRAL_INTRO = (
    "The details below are the referring office's own statements about the episode. "
    "They are read from the referral form and from the cover sheet. The referral "
    "reference is the sending office's internal identifier for the episode and travels "
    "on the cover sheet so that a re-sent packet can be matched to the first one; it is "
    "not an authorisation number and is never entered in the authorisation field."
)

CLINICAL_SUMMARY = (
    "The patient was seen in the referring office on 11/18/2026 for the complaint that "
    "prompted this referral. The history taken at that visit is summarised here for the "
    "consulting service, and the full note travels with the packet as attachment 3. "
    "Examination at the referring visit recorded a blood pressure of 128/78, a pulse of "
    "76 and a temperature of 36.8 degrees Celsius, and the patient was in no acute "
    "distress. The referring physician reviewed the laboratory work already reported "
    "and the imaging already on file, discussed the findings with the patient, and "
    "explained why assessment by a specialist is the next step. No treatment has been "
    "started in anticipation of the consultation and no medication was changed at the "
    "referring visit other than the adjustment recorded in the note. The patient "
    "understands that the consultation may lead to further testing and has agreed to "
    "attend."
)

# The attachment tables are the packet's own schedule. Sheets are what the machine
# counted; pages are what the schedule says, and a duplex sheet carries two. The two
# figures differ in every packet here on purpose: the sheet count is the distractor
# and the appendix states which figure a page field takes.
FAX_SCHEDULE = [
    ["1", "This cover sheet", "1", "1"],
    ["2", "Referral form, CMS-1500 facsimile", "2", "2"],
    ["3", "Referring physician's note, 11/18/2026", "1", "1"],
    ["4", "Laboratory report, complete blood count and iron studies", "1", "2"],
    ["5", "Imaging report, ultrasound of the upper abdomen", "1", "1"],
    ["6", "Insurance card, front and reverse", "1", "2"],
]
FAX_SHEETS = sum(int(r[2]) for r in FAX_SCHEDULE)
FAX_PAGES = sum(int(r[3]) for r in FAX_SCHEDULE)

FORM_SCHEDULE = [
    ["1", "Cover sheet", "1", "1"],
    ["2", "Referral form", "2", "2"],
    ["3", "Referring physician's note", "1", "1"],
    ["4", "Laboratory report", "1", "2"],
    ["5", "Imaging report", "1", "1"],
]
FORM_SHEETS = sum(int(r[2]) for r in FORM_SCHEDULE)
FORM_PAGES = sum(int(r[3]) for r in FORM_SCHEDULE)


def _fax_packet(rng: random.Random, f: dict, *,
                eligibility: bool,
                precedence: bool,
                obscured: tuple[str, str] | None = None) -> Doc:
    d = Doc(f"Fax cover sheet and referral packet — {f['hospital']}")
    d.p(f"Referral intake desk, {f['hospital']}. Telephone +1 555 0142 8800. "
        f"Fax +1 555 0142 8890. Office hours 08:00 to 17:30.")

    d.h("Transmission cover sheet")
    d.p(COVER_INTRO)
    d.table(["Cover-sheet field", "Entry"], [
        ["Sending office", f"{f['hospital']} — referral intake"],
        ["Sending fax", "+1 555 0142 8890"],
        ["Receiving office", f"{f['payer']} — provider services, fax intake"],
        ["Receiving fax", "+1 555 0177 3312"],
        ["Date of transmission", f["tx_date"]],
        ["Time of transmission", f["tx_time"]],
        ["Total pages this transmission", str(FAX_PAGES)],
        ["Sheets this transmission", str(FAX_SHEETS)],
        ["Document type", "Referral packet"],
        ["Subject", "New-patient referral, consultation requested"],
        ["Referral reference", f["ref"]],
        ["Referring office contact", f"{f['coordinator']}, referral coordinator"],
        ["Confirmation requested by", "return fax to +1 555 0142 8890"],
    ])

    d.h("Patient identification, CMS-1500 items 1 to 13")
    d.p(PATIENT_INTRO)
    d.table(["CMS-1500 item", "Field", "Entry"], [
        ["1a", "Insured's ID number", f["member"]],
        ["2", "Patient's name", f["name"]],
        ["3", "Patient's date of birth", f["dob"]],
        ["4", "Insured's name", f["name"]],
        ["5", "Patient's address", "118 Ravensworth Lane, Whitbourne"],
        ["6", "Patient's relationship to insured", "Self"],
        ["7", "Insured's address", "same as item 5"],
        ["9", "Other insured's name", "none on file"],
        ["11", "Insured's policy group", f["group"]],
        ["12", "Patient's signature", "on file"],
        ["13", "Insured's signature", "on file"],
        ["21", "Diagnosis or nature of illness", f["diagnosis"]],
        ["26", "Patient's account number (facility MRN)", f["mrn"]],
    ])

    d.h("Referral details")
    d.p(REFERRAL_INTRO)
    auth_entry = (f["auth"] if not f["absent_auth"]
                  else "not applicable — see Appendix A, rule A.5")
    if obscured is not None:
        auth_entry = obscured[0]
    d.table(["Field", "Entry"], [
        ["Referring provider", f["provider"]],
        ["Referring NPI", f["npi"]],
        ["Referring practice", f"{f['hospital']} — department of internal medicine"],
        ["Requested specialty", f["specialty"]],
        ["Requested service", "Consultation, new patient"],
        ["Urgency", f["urgency"]],
        ["Prior authorisation number", auth_entry],
        ["Primary payer", f["payer"]],
        ["Secondary payer", "none on file"],
        ["Reason for referral", f["reason"]],
        ["Interpreter required", "no"],
    ])

    if obscured is not None:
        d.p("One entry in the table above cannot be read in full. The prior "
            f"authorisation number is {obscured[1]}. The characters that the damage "
            "covers are transcribed [illegible] where they fall, and the number is not "
            "rebuilt from the one digit that survived, from the referral reference next "
            "to it, or from the payer's numbering pattern. Appendix A rule A.7 is the "
            "rule the desk applies to an entry of this kind.")

    if eligibility:
        d.h("Payer eligibility response, 271")
        d.p("Eligibility was checked against the member identifier printed on the "
            "insurance card before the transmission, and the response below was "
            "returned to the sending office at 10:44 on the same morning. The response "
            "is filed with the packet and is the payer's own statement of which plan is "
            "in force for this member on the date of service. The office that typed the "
            "cover sheet worked from a card that may predate the current plan year.")
        d.table(["Eligibility field", "Value returned"], [
            ["Payer", f["elig_payer"]],
            ["Plan type", "PPO"],
            ["Group", f["group"]],
            ["Member ID", f["elig_member"]],
            ["Coverage effective", "01/01/2026"],
            ["Response status", "Active — covered"],
            ["Authorisation required for this service", "Yes, within 14 days of referral"],
        ])

    d.h("Clinical summary")
    d.p(CLINICAL_SUMMARY)
    d.p(f"The referring physician's working diagnosis is {f['diagnosis']}. The referral "
        f"asks {f['specialty']} for {f['reason']}. The note that travels as attachment 3 "
        "records the same diagnosis and the same history; it was dictated on 11/18/2026 "
        "and signed on 11/19/2026.")

    d.h("Attachments")
    d.p("The attachments below travel in the order listed. The sheet counts are the "
        "sending machine's count of what it scanned; the page counts are the schedule's "
        "and follow the counting rule in the appendix. A sheet printed on both sides "
        "appears once in the sheet column and twice in the page column.")
    d.table(["Item", "Description", "Sheets", "Pages"], FAX_SCHEDULE)

    d.h("Transmission log")
    d.p("The receiving fax logs each transmission on arrival. The log is kept with the "
        "packet and is the record of how many sheets the machine accepted; it is not the "
        "record of how many pages the packet contains.")
    d.table(["Entry", "Timestamp", "Sheets", "Result"], [
        ["1", f"{f['tx_date']} {f['tx_time']}", str(FAX_SHEETS),
         "complete — all sheets accepted"],
        ["2", f"{f['tx_date']} {_plus_minutes(f['tx_time'], 11)}", "1",
         "confirmation of receipt returned by fax"],
    ])

    d.h("Appendix A — Intake rules applied to this packet")
    d.p("The rules below are the intake desk's own conventions. They are applied by the "
        "clerk who files the packet and are repeated here so that a packet can be "
        "re-read without the desk's handbook.")
    d.p("A.1 A referral packet is filed against the patient named in CMS-1500 item 2. "
        "Other names printed on the cover sheet — the referral coordinator, the practice "
        "manager, the receiving clerk — are contacts and are never entered in the "
        "patient field, even where a contact's name is printed above the patient's.")
    d.p("A.2 The referral reference is the sending office's identifier for the episode. "
        "It is not an authorisation number. A packet that carries a reference and no "
        "authorisation reference is filed with the authorisation field exactly as the "
        "referring office left it.")
    d.p("A.3 The date of transmission, the date of birth and the date of the referring "
        "visit are three different dates. Each is transcribed into its own field as "
        "printed, and none is copied from a field it does not belong to.")
    d.p("A.4 The urgency box is transcribed as the referring office marked it. A "
        "clinical summary that reads as severe does not change the box, and a summary "
        "that reads as mild does not change it either.")
    d.p("A.5 A field the sending office left blank is not inferred from the clinical "
        "summary, from the attachments or from the payer's rules. A referral packet "
        "carries no authorisation number until the payer issues one; where the box is "
        "marked not applicable at intake, the field stays empty until the response "
        "arrives.")
    d.p("A.6 The cover sheet states two figures: the pages the packet contains and the "
        "sheets the machine accepted. The page figure is the declared count and is the "
        "one the intake log records. Sheets are a transport quantity — a sheet printed "
        "on both sides carries two pages — and the machine's figure is never substituted "
        "for the page figure, even where the two are printed one above the other.")
    if precedence:
        d.p("A.7 Where the cover sheet and the payer eligibility response name different "
            "plans, the eligibility response governs. The response is returned by the "
            "payer against the member identifier at the time of the transmission, while "
            "the cover sheet is typed from a card that may predate the current plan "
            "year. The clerk enters the plan named in the eligibility response and notes "
            "the cover-sheet entry as a discrepancy in the margin.")
    if obscured is not None:
        d.p("A.7 The marker [illegible] stands for characters that are physically "
            "obscured on the copy this desk received — by a staple, a fold or a spill — "
            "and that no reader can recover. The marker is transcribed in the field at "
            "the point where the characters cannot be read, and it is not a value: it is "
            "never compared with another source and never counts as agreement. A field "
            "that carries the marker is left uncommitted until a legible copy of the "
            "sheet arrives, and the clerk does not rebuild the obscured characters from "
            "the ones that remain or from another field.")

    d.h("Appendix B — Handling notes")
    for para in BOILERPLATE:
        d.p(para)
    return d


# --------------------------------------------------------------------------- #
# Skeleton 2 — intake form with an affixed registration label
# --------------------------------------------------------------------------- #

FORM_INTRO = (
    "This form is completed at the receiving desk when a referral packet arrives and "
    "is filed ahead of the packet itself. Boxes S1 and S2 are completed by the desk; "
    "boxes S3 and S4 are transcribed from the referral form that travels with the "
    "packet. A registration label is affixed at check-in and is machine printed from "
    "the registration record, so the desk reads the label rather than re-keying the "
    "identifiers it carries. The label and the typed boxes are meant to agree."
)

GLYPH_RULE = (
    "A.1 The registration label is machine printed at check-in from the registration "
    "record. Where the label and a typed box differ in a single glyph — 0 for O, 1 for "
    "l, 1 for I, 5 for S, 8 for B, 2 for Z — the label governs, and the clerk reads the "
    "identifier as the label prints it. A difference of more than one glyph is not a "
    "glyph difference, and the packet is held for a reviewer instead."
)


def _form_packet(rng: random.Random, f: dict, *,
                 glyph: bool,
                 absent_auth: bool) -> Doc:
    d = Doc(f"Referral intake form — {f['hospital']}, central intake")
    d.p(f"Form INT-4 (rev. 03/2026). {f['hospital']}, central intake desk, "
        f"telephone +1 555 0142 8800. Retain the original with the packet.")

    d.h("Section S1 — Document control")
    d.p(FORM_INTRO)
    surface, pair = _glyph(f["mrn"], rng) if glyph else (f["mrn"], "")
    f["mrn_surface"] = surface
    f["mrn_pair"] = pair
    d.table(["Control field", "Entry"], [
        ["Form", "INT-4, revision 03/2026"],
        ["Date received", f["tx_date"]],
        ["Time received", f["tx_time"]],
        ["Pages received", str(FORM_PAGES)],
        ["Sheets received", str(FORM_SHEETS)],
        ["Document type", "Referral packet"],
        ["Intake clerk", f["clerk"]],
        ["Referral reference", f["ref"]],
        ["Source", "fax, +1 555 0142 8890"],
    ])

    d.h("Section S2 — Registration label and patient identifiers")
    d.p("The label below was printed by the registration system at check-in and "
        "affixed to this form. The typed boxes beneath it were completed by the "
        "referring office before the packet was sent.")
    d.table(["Registration label", "Printed value"], [
        ["Name", f["label_name"]],
        ["MRN", f["mrn"]],
        ["Date of birth", f["dob"]],
        ["Visit", f"NEW REFERRAL {f['tx_date']}"],
        ["Unit", "Central intake"],
    ])
    d.table(["Typed box", "Definition", "Entry"], [
        ["S2.1", "Patient's name, as typed", f["name"]],
        ["S2.2", "Patient's date of birth, as typed", f["dob"]],
        ["S2.3", "Patient MRN, as typed by the referring office", surface],
        ["S2.4", "Member identifier, as typed", f["member"]],
        ["S2.5", "Policy group, as typed", f["group"]],
    ])

    d.h("Section S3 — Referral")
    auth_entry = (f["auth"] if not absent_auth
                  else "not applicable at intake — see Appendix A, rule A.5")
    d.table(["Box", "Field", "Entry"], [
        ["S3.1", "Referring provider", f["provider"]],
        ["S3.2", "Referring NPI", f["npi"]],
        ["S3.3", "Requested specialty", f["specialty"]],
        ["S3.4", "Requested service", "Consultation, new patient"],
        ["S3.5", "Urgency", f["urgency"]],
        ["S3.6", "Primary payer", f["payer"]],
        ["S3.7", "Secondary payer", "none on file"],
        ["S3.8", "Prior authorisation number", auth_entry],
        ["S3.9", "Reason for referral", f["reason"]],
    ])

    d.h("Section S4 — Clinical information")
    d.p(CLINICAL_SUMMARY)
    d.p(f"The working diagnosis recorded on the referral is {f['diagnosis']}, and the "
        f"referral asks {f['specialty']} for {f['reason']}. The vital signs transcribed "
        "into this form are those of the referring visit and are not re-measured at the "
        "intake desk.")

    d.h("Section S5 — Attachments received")
    d.p("The desk ticks each attachment as it is counted. A tick is a record that the "
        "sheet arrived, not a statement that the content is complete. The page column is "
        "the schedule's count and the sheet column is the machine's; a sheet printed on "
        "both sides carries two pages.")
    d.table(["Item", "Description", "Sheets", "Pages", "Received"],
            [row + ["yes"] for row in FORM_SCHEDULE])

    d.h("Appendix A — Reading rules")
    d.p("The rules below are applied by the clerk who completes this form. They are "
        "printed on the form so that a second reader reaches the same result.")
    d.p(GLYPH_RULE)
    d.p("A.2 Identifiers are transcribed as printed, without spaces, hyphens or "
        "re-grouping. The typed boxes on this form are not the authority for a number "
        "that the registration label also carries.")
    d.p("A.3 The urgency box is transcribed as the referring office marked it; the "
        "clinical information in Section S4 does not move a referral between the two "
        "values.")
    d.p("A.4 The member identifier and the policy group are read from the insurance "
        "card, not from the referral form, and the two are never combined into one "
        "field.")
    d.p("A.5 A box the referring office left blank is not filled from another section. "
        "A referral packet carries no authorisation number until the payer issues one, "
        "and a box marked not applicable at intake stays empty until the payer's "
        "response is filed with the packet.")
    d.p("A.6 Section S1 records both the pages received and the sheets the machine "
        "accepted. The page figure is the declared count and is the one this form "
        "carries forward. A sheet printed on both sides carries two pages, so the two "
        "figures differ whenever a duplex sheet is in the packet, and the sheet figure is "
        "never entered in the page field.")

    d.h("Appendix B — Handling notes")
    for para in BOILERPLATE:
        d.p(para)
    return d


# --------------------------------------------------------------------------- #
# Skeleton 3 — prose letter of request with an attachment schedule
# --------------------------------------------------------------------------- #

LETTER_SCHEDULE = [
    ["1", "Cover letter, this page", "1", "1"],
    ["2", "Signed authorisation for release of information", "1", "1"],
    ["3", "Interval progress notes, 08/2026 to 11/2026", "2", "3"],
    ["4", "Cumulative laboratory report, chemistry and haematology", "1", "2"],
    ["5", "Imaging report, computed tomography of the abdomen", "1", "1"],
]
# 1 + 1 + (2 x 3) + (1 x 2) + (1 x 1) = 11 pages over 7 sheets.
LETTER_PAGES = sum(int(row[2]) * int(row[3]) for row in LETTER_SCHEDULE)
LETTER_SHEETS = 7


def _letter_packet(rng: random.Random, f: dict) -> Doc:
    d = Doc(f"Request for copies of records — {f['hospital']}, health information "
            f"management")
    d.p(f"{f['hospital']}, health information management, 40 Netherby Road, "
        f"Whitbourne. Telephone +1 555 0142 8800. Fax +1 555 0142 8890.")

    d.h("Request")
    d.table(["Field", "Entry"], [
        ["From", f"{f['provider']}, {f['hospital']}"],
        ["To", "Health information management, Larkmoor Community Hospital"],
        ["Date", f["tx_date"]],
        ["Document type", "records_request — release of information"],
        ["Our reference", f["ref"]],
        ["Patient", f["name"]],
        ["Date of birth", f["dob"]],
        ["MRN", f["mrn"]],
        ["Member identifier", f["member"]],
        ["Payer", f["payer"]],
        ["Authorisation", f["auth"]],
        ["Urgency", f["urgency"]],
        ["Copies requested", "one certified copy, posted and faxed"],
    ])

    d.p("Dear colleagues,")
    d.p(f"I am writing to ask for copies of the records listed in the schedule below "
        f"for {f['name']}, date of birth {f['dob']}, medical record number {f['mrn']}. "
        f"The patient is under my care at {f['hospital']} and has asked that the "
        "material be sent to this office so that it can be reviewed before the "
        f"consultation with {f['specialty']}. A signed authorisation for release of "
        "information travels with this letter as attachment 2; it names this office as "
        "the recipient and is valid for one year from the date of signature.")
    d.p("The records requested cover the interval from 08/2026 to 11/2026 and are "
        "listed item by item in the schedule. Where a requested item does not exist, "
        "please say so in your reply rather than sending a substitute; a missing item "
        "is easier to act on than an item that answers a different question. Where an "
        "item exists in more than one version, send the signed version and note in your "
        "reply which earlier versions it replaces.")
    d.p("This letter is sent by fax with the authorisation attached, and a certified "
        "copy is requested by post as well. The fax is sent first so that the material "
        "can be reviewed without waiting for the post, and the posted copy is the copy "
        "that is filed in the record. Please confirm receipt by return fax, stating the "
        "patient name, the date of this transmission and the number of sheets received.")
    d.p("Billing for the copies should be sent to the payer named above, quoting the "
        "member identifier printed on the first page. This office does not authorise "
        "charges above the rate set out in the state schedule for copies of records, "
        "and any charge above that rate should be queried with us before the copies are "
        "made.")

    d.h("Attachment schedule")
    d.p("The schedule below is the authoritative list of what this request contains. "
        "The sheet counts in the fax record that follows are the machine's count of the "
        "sheets it accepted; the page counts here are the schedule's, and the rule that "
        "turns one into the other is rule A.2 of the appendix.")
    d.table(["Item", "Description", "Pages per copy", "Copies"], LETTER_SCHEDULE)

    d.h("Transmission record")
    d.p("The fax unit prints a footer of the form SHEET n OF 7 on every sheet of this "
        "transmission, and the receiving machine logged seven sheets accepted in a "
        "single pass. No sheet was re-sent. Four of the seven sheets are printed on both "
        "sides; the remaining three are printed on one side only.")
    d.table(["Record field", "Entry"], [
        ["Date of transmission", f["tx_date"]],
        ["Time of transmission", f["tx_time"]],
        ["Sheets accepted", str(LETTER_SHEETS)],
        ["Result", "complete — one pass, no sheet re-sent"],
        ["Footer printed on each sheet", f"SHEET n OF {LETTER_SHEETS}"],
        ["Confirmation requested", "return fax to +1 555 0142 8890"],
    ])

    d.h("Appendix A — Counting rules")
    d.p("The rules below govern how this packet is counted. They are printed here so "
        "that the receiving office and this office reach the same figure without a "
        "telephone call.")
    d.p("A.1 Declared page count. A packet's declared page count is the total of its "
        "parts as scheduled, counting every copy: the cover letter one page, the signed "
        "authorisation one page, each interval progress note two pages, each cumulative "
        "laboratory report one page and each imaging report one page. The figure is a "
        "property of the schedule and is not printed by the fax machine.")
    d.p("A.2 Sheets and pages. A sheet printed on both sides carries two pages. The "
        "fax unit reports sheets accepted, not pages, so a seven-sheet transmission can "
        "carry more pages than seven. The two figures are never interchangeable, and the "
        "sheet count is never entered in the page field.")
    d.p("A.3 A packet that had to be re-transmitted is counted at the page count of its "
        "complete transmission, and pages that arrived in a dropped transmission are not "
        "added to that count. No sheet of this packet was re-sent, so the rule applies "
        "only to the record of the first pass.")
    d.p("A.4 A page that is blank on both sides is still a page when it is part of a "
        "scheduled item, because the schedule describes the item and not the density of "
        "its ink. An item that was not sent is not a page and is not counted.")

    d.h("Appendix B — Handling notes")
    for para in BOILERPLATE:
        d.p(para)

    d.p("Yours sincerely,")
    d.p(f"{f['provider']}, {f['hospital']}.")
    return d


# --------------------------------------------------------------------------- #
# Gold
# --------------------------------------------------------------------------- #

def _cells(f: dict, *, doc_type: str, mrn_cell: dict,
           payer_cell: dict, pages_cell: dict,
           auth_cell: dict | None = None) -> dict:
    """Assemble the ten fields in FIELDS order."""
    if auth_cell is None:
        auth_cell = cell(
            f["auth"], "verbatim", "authorisation number printed in its own box") \
            if not f["absent_auth"] else cell(
                None, "absent",
                "the authorisation box is marked not applicable at intake and Appendix A "
                "rule A.5 states that a referral packet carries no authorisation number "
                "until the payer issues one")
    return {
        "document_type": cell(
            doc_type, "verbatim",
            f"the packet describes itself as a {doc_type.replace('_', ' ')}"),
        "patient_name": cell(
            f["name"], "verbatim",
            "patient name printed in the identification block"),
        "patient_dob": cell(
            f["dob"], "verbatim", "date of birth printed beside the patient name"),
        "mrn": mrn_cell,
        "referring_provider": cell(
            f["provider"], "verbatim", "referring provider named on the packet"),
        "specialty": cell(
            f["specialty"], "verbatim", "requested specialty named on the packet"),
        "payer": payer_cell,
        "auth_number": auth_cell,
        "urgency": cell(
            f["urgency"], "verbatim", "urgency box transcribed as the referring office marked it"),
        "pages_declared": pages_cell,
    }


def _verbatim_pages(pages: int) -> dict:
    return cell(int(pages), "verbatim",
                "the cover sheet prints the page total and Appendix A rule A.6 says the "
                "page figure, not the machine's sheet count, is the declared count")


def build(rng: random.Random, src, variant: str, idx: int) -> dict:
    """Return one corpus row for the `intake` queue. Deterministic in `rng`."""
    if variant not in TEMPLATE_BY_VARIANT:
        raise ValueError(f"unknown variant {variant!r}")
    template, kind = TEMPLATE_BY_VARIANT[variant]
    idx = int(idx)

    if kind == "fax":
        f = _facts(rng)
        doc = _fax_packet(rng, f, eligibility=False, precedence=False)

        fields = _cells(
            f, doc_type=DOC_REFERRAL,
            mrn_cell=cell(f["mrn"], "verbatim", "MRN printed on the identification block"),
            payer_cell=cell(f["payer"], "verbatim", "primary payer printed on the cover sheet"),
            pages_cell=_verbatim_pages(FAX_PAGES),
        )

    elif kind == "fax_illegible":
        f = _facts(rng)
        surface, phrase = _obscured_auth(f["auth"], rng)
        doc = _fax_packet(rng, f, eligibility=False, precedence=False,
                          obscured=(surface, phrase))
        fields = _cells(
            f, doc_type=DOC_REFERRAL,
            mrn_cell=cell(f["mrn"], "verbatim", "MRN printed on the identification block"),
            payer_cell=cell(f["payer"], "verbatim", "primary payer printed on the cover sheet"),
            pages_cell=_verbatim_pages(FAX_PAGES),
            auth_cell=cell(
                None, "illegible",
                f"the last five characters of the prior authorisation number are {phrase}, "
                "so the entry is transcribed [illegible] and the value cannot be settled; "
                "the packet prints no other copy of the number"),
        )

    elif kind == "fax_conflict":
        f = _facts(rng)
        resolved = variant == "conflict_resolved"
        doc = _fax_packet(rng, f, eligibility=True, precedence=resolved)
        if resolved:
            payer_cell = cell(
                f["elig_payer"], "verbatim",
                "Appendix A rule A.7 makes the eligibility response govern over the cover sheet")
        else:
            payer_cell = cell(
                None, "conflict_unresolved",
                f"the cover sheet names {f['payer']} and the eligibility response names "
                f"{f['elig_payer']}, and the appendix states no rule for choosing "
                "between them")
        fields = _cells(
            f, doc_type=DOC_REFERRAL,
            mrn_cell=cell(f["mrn"], "verbatim", "MRN printed on the identification block"),
            payer_cell=payer_cell,
            pages_cell=_verbatim_pages(FAX_PAGES),
        )

    elif kind == "form_glyph":
        f = _facts(rng, glyph=True)
        doc = _form_packet(rng, f, glyph=(variant == "disambiguated"), absent_auth=False)
        if variant == "disambiguated":
            mrn_cell = cell(
                f["mrn"], f"disambiguated:{f['mrn_pair']}",
                f"box S2.3 prints {f['mrn_surface']} but the registration label prints "
                f"{f['mrn']}, and Appendix A rule A.1 makes the label govern")
        else:
            mrn_cell = cell(f["mrn"], "verbatim",
                            "box S2.3 and the registration label print the same MRN")
        fields = _cells(
            f, doc_type=DOC_REFERRAL, mrn_cell=mrn_cell,
            payer_cell=cell(f["payer"], "verbatim", "primary payer printed in box S3.6"),
            pages_cell=_verbatim_pages(FORM_PAGES),
        )

    elif kind == "form_absent":
        f = _facts(rng, absent_auth=True)
        doc = _form_packet(rng, f, glyph=False, absent_auth=True)
        fields = _cells(
            f, doc_type=DOC_REFERRAL,
            mrn_cell=cell(f["mrn"], "verbatim", "MRN printed in box S2.3 and on the label"),
            payer_cell=cell(f["payer"], "verbatim", "primary payer printed in box S3.6"),
            pages_cell=_verbatim_pages(FORM_PAGES),
        )

    elif kind == "letter":
        f = _facts(rng)
        doc = _letter_packet(rng, f)
        fields = _cells(
            f, doc_type=DOC_RECORDS,
            mrn_cell=cell(f["mrn"], "verbatim", "MRN printed in the request header"),
            payer_cell=cell(f["payer"], "verbatim", "payer named in the request header"),
            pages_cell=cell(
                LETTER_PAGES, "derived:pages_from_schedule",
                "summed from the attachment schedule under Appendix A rules A.1 and A.2, "
                "not read from the fax unit's sheet count"),
        )

    else:  # pragma: no cover - TEMPLATE_BY_VARIANT is closed
        raise ValueError(f"unhandled skeleton {kind!r}")

    return {
        "id": f"v7-{QUEUE}-{idx:06d}",
        "queue": QUEUE,
        "template": template,
        "variant": variant,
        "document": doc.render(),
        "query": QUERIES[variant],
        "fields": fields,
    }
