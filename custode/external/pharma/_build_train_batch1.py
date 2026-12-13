#!/usr/bin/env python3
"""Build TRAIN batch 1: calibration clean_multipage / clean_narrative / clean_structured."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "calibration")
os.makedirs(OUT, exist_ok=True)

DOC1 = """
# Instrument Calibration Certificate — CAL-2026-10482

| Document control | Entry |
| --- | --- |
| Certificate number | CAL-2026-10482 |
| Certificate revision | Rev 2 |
| Date of issue | 2026-03-13 |
| Packet pagination | Page 1 of 3 |
| Issuing laboratory | Rheinmetall Metrology Services, Mannheim |
| Service performed at | Owner site, Sterile Building A, weighing room |
| Field of accreditation | Mass and weighing instruments |
| Compiled by | Metrology desk, Mannheim |

## 1. Identification of the item

This certificate records one calibration visit to a single instrument, carried out on site on the date given in the tables and issued a short time afterwards. The instrument is named by the asset number printed on its own label and repeated in each table and heading, so that a reviewer does not have to resolve a shortened workshop code before matching the certificate to the machine on the bench. The certificate covers one item only. Readings taken on other balances visited on the same day are recorded on separate certificates and are not reproduced here.

The item is a precision balance used for weighing reference standards and small samples. It is serviced on a fixed schedule because the readings it produces support a release decision for the material weighed on it. The visit recorded in this packet was the scheduled periodic visit. No unscheduled repair was performed, no component was replaced and the instrument required no adjustment, so the readings taken on arrival stand as the readings of record and no second set of readings is reported.

| Instrument identification | Entry |
| --- | --- |
| Instrument identifier | INS-2026-48A2K7 |
| Instrument | Analytical balance |
| Manufacturer model | Precisa XR 205 SM-DR |
| Serial number | 88410-2207 |
| Label check | Label font read back cleanly; the asset number matched the service order |
| Condition on arrival | Clean and levelled; the spirit level sat inside its centre mark |

## 2. Reference standard and traceability

The visit was performed against a certified mass set whose values are traceable to the national mass standard through an unbroken chain of calibrations. The class of the set states the uncertainty the laboratory accepts for the work, and the same class is quoted in the metrology register entry for this visit. The reference set is itself serviced on its own schedule, and its certificate was current on the day of the visit.

| Reference and method | Entry |
| --- | --- |
| Reference standard | certified mass set, class E2 |
| Reference certificate | MET-E2-2291, current to 2027-01-31 |
| Method | Substitution weighing, class comparison |
| Nominal load checked | 200 g |
| Ambient temperature | 21.4 °C |
| Ambient humidity | 46 %RH |

The chain of traceability matters to a reviewer who has to decide whether the readings taken on this visit can support a release decision. The reference set was compared to the laboratory working standard within the last year, which in turn carries a certificate from the national institute. That unbroken path is what allows a reading to be related to the unit of mass, and the sentence above is the whole of what the certificate claims about it. Nothing in this packet is inferred from a service interval or from a calibration sticker; every entry describes work the laboratory reported as completed on the day stated.

## 3. Readings taken on arrival

The balance was checked against the reference mass at the start of the visit, before any reading was taken, and the figure found on arrival was written onto the certificate. The laboratory does not round an instrument reading to a neat figure; the reading is transcribed at the resolution the display shows. Because no adjustment was made, the arrival reading stands as the reading of record for this visit. A reader who needs the reading after an adjustment will not find one here, because none was made.

| Reading at the nominal load | Entry |
| --- | --- |
| As-found error | -0.03 mg |
| Stated tolerance | 0.05 mg |
| Repeatability, six readings | 0.02 mg |
| Eccentricity, load at corner | 0.01 mg |
| Display resolution | 0.01 mg |

The as-found error of -0.03 mg is compared with the stated tolerance of 0.05 mg under the desk procedure set out in the appendix. Both figures are copied from the certificate and neither is recalculated by the desk.

Footnote (a): the as-found error is the deviation of the balance reading from the value of the reference mass, expressed in the unit the laboratory reports.

## 4. Conditions and handling during the visit

Ambient conditions are noted because a reading taken outside the stated conditions would have to be repeated. The balance was allowed to settle before the first reading, the draft shield was closed for every reading, and the reference masses were handled with non-magnetic forceps and allowed to reach room temperature before use. Handling marks and transport notes are copied from the work order and are not rewritten by the metrology desk.

| Handling record | Entry |
| --- | --- |
| Warm-up before the first reading | 32 minutes |
| Readings taken | six at the nominal load, two at the corner |
| Adjustment made | none |
| Transport notes | none recorded for this visit |

## Page 2 of 3

## 5. Next due date and the approved interval

The certificate states the next due date directly, so a planner does not have to advance the calibration date by an interval to schedule the next visit. The owner sets the interval, and the approved interval for this class of balance is twelve months, which agrees with the date printed below. A reminder is raised thirty days before the due date so that the visit can be booked without letting the calibration lapse.

| Scheduling | Entry |
| --- | --- |
| Calibration date | 2026-03-11 |
| Next due date | 2027-03-11 |
| Approved interval | 12 months |
| Reminder lead time | 30 days |

## 6. Authorisation and issue

The person who performed the visit signed the certificate, and that name is carried into the register entry for the same visit. The signature block below is reproduced from the signed original; the desk does not add a signature of its own. A reviewer who has to trace a particular reading should quote the certificate number, the asset number and the calibration date when raising a query, so that the correct visit is found without searching the whole history.

| Authorisation | Entry |
| --- | --- |
| Certifying technician | Marta Lindqvist |
| Signature | [signed] M. Lindqvist |
| Date signed | 2026-03-13 |
| Countersignature | Metrology desk reviewer |
| Original file | held with the signed certificate behind the compiled copy |

## Page 3 of 3

## 7. What this packet does and does not claim

This packet shows which instrument was visited, which reference was used, what the balance read on arrival, and who signed the certificate. It does not claim that the balance will hold those readings forever, and it does not replace the owner's own acceptance decision for material weighed with the balance. Where the laboratory and the register record different figures for the same visit, the reader is directed to the appendix rather than left to choose between them. A doubtful identifier is queried with the laboratory rather than silently corrected by the desk. A certificate that cannot be matched with confidence to an instrument is held aside until the matching question is settled.

## Appendix — the metrology desk procedure for reading this certificate

### A.1 Judging a visit by the error against the tolerance

Compare the recorded as-found error with the stated tolerance on the certificate. A visit whose recorded error is no larger in magnitude than the tolerance is recorded as an acceptable visit. A visit whose recorded error is larger in magnitude than the tolerance is recorded as a non-conforming visit. A visit that the certificate sets aside because the reference could not be verified is recorded as an undetermined visit, whatever the recorded error. Where the certificate records neither an error nor a tolerance, the visit is left undetermined.

| Certificate wording | Recorded judgement |
| --- | --- |
| error no larger in magnitude than the tolerance | acceptable visit |
| error larger in magnitude than the tolerance | non-conforming visit |
| reference could not be verified, visit set aside | undetermined visit |
| no error or no tolerance recorded | undetermined visit |

### A.2 Turning a stated interval into a next due date

Where the certificate states a next due date directly, that date is used exactly as written. Where the certificate states an interval instead, the next due date is the calibration date advanced by that interval in whole months, keeping the day of the month; no other arithmetic and no rounding is applied.

### A.3 Sources in this file

Each figure is taken from the source named beside it. The certificate is the document of record, and the register entry for the same visit is kept together with it so that any figure can be traced back to the document that supplied it.

### A.4 Unreadable entries

Where a printed entry cannot be read on the scanned certificate, the desk transcribes that entry as unreadable rather than estimating it from the surrounding text, and asks the laboratory for the original before the entry is used in a summary.

Footnotes: (1) Degree values are recorded in °C as printed by the laboratory. (2) The reference certificate is held by the metrology desk and is not reproduced in this packet. (3) The nominal load checked was the load used for routine weighing of standards.
""".strip()

DOC2 = """
# Calibration memorandum — one instrument visit

To: metrology desk file (CAL-2026-07331)
From: Ivo Eberhardt, metrology desk
Date: 2026-05-21
Subject: certificate and register entry for the pH meter visit described below

## How to read this memorandum

This memorandum gathers the metrology paperwork for one instrument, together with the certificate issued after the most recent service visit and the notes kept by the laboratory that performed it. The instrument is kept on the metrology schedule because it produces readings on which a release decision is taken for the material tested with it. The certificate is written by the calibration laboratory and is filed here unchanged, so the wording a reviewer reads is the wording the laboratory issued. Each figure in the packet is accompanied by the source from which the desk took it, and the tables below name that source.

The desk compiles this kind of memorandum when a work order is raised for the instrument or when an auditor asks to see the metrology history behind a measurement. The packet describes one visit only. Paperwork for other instruments serviced at the same laboratory on the same days is filed separately and is not mixed into this memorandum.

| Document control | Entry |
| --- | --- |
| File reference | CAL-2026-07331 |
| Memorandum revision | Rev 1 |
| Page | Page 1 of 2 |
| Instrument identifier | INS-2026-13M6P4 |
| Instrument | Bench-top pH meter |
| Compiled | 2026-05-21 by Ivo Eberhardt, metrology desk |
| Sources filed behind this memorandum | certificate, instrument logbook extract, work order |

## Why this instrument is on the schedule

A bench-top pH meter produces readings that decide whether a buffer or a sample sits in the range required by a laboratory method. Those readings feed a release decision, so the meter is treated as an instrument whose performance has to be shown rather than assumed. The service visit recorded here is the periodic visit; it is not a repair, and no electrode was replaced at this visit.

The memorandum is deliberately short on interpretation. The desk records what the laboratory reported, names the reference used, and leaves the judgement of the visit to the procedure in the appendix. A reviewer who wants to know whether the visit satisfies the owner's requirement should apply that procedure to the two figures below rather than infer a judgement from the fact that the visit was completed.

## Certificate summary

The certificate arrived from the laboratory as a signed file and is added to this collection without editing by the desk. The summary below reproduces the entries that matter to a planner: which reference was used, when the visit was made and when the next one falls due, what the meter read on arrival, the tolerance the owner applies, and who signed the certificate.

| Field | Entry |
| --- | --- |
| Instrument identifier | INS-2026-13M6P4 |
| Instrument | Bench-top pH meter |
| Reference standard | national standard buffer set |
| Calibration date | 2026-05-19 |
| Next due date | 2026-11-19 |
| As-found error | 0.09 pH |
| Stated tolerance | 0.05 pH |
| Certifying technician | Ivo Eberhardt |

The certificate names the reference by its class and its own traceable chain, not only by an internal label. The buffer set is serviced on its own schedule, and the chain back to the national standard is quoted on the certificate. Nothing in this memorandum is inferred from a service interval or from a calibration sticker, and no estimate is used to fill a missing reading, date or identifier anywhere in the packet.

## Notes the laboratory added

Reference solutions are themselves checked against the schedule, and a reading taken outside the stated conditions would have to be repeated, so the laboratory noted the temperature and the buffer values beside every reading. The meter was allowed to stabilise before the first reading, and the electrode was rinsed between buffers. Where the laboratory and the metrology register record different figures for the same visit, the register that governs is named in the appendix, and the reader is directed there rather than left to choose between two numbers.

| Visit note | Entry |
| --- | --- |
| Buffers used | pH 4.01 and pH 7.00 |
| Temperature during the visit | 22.6 °C |
| Stabilisation before each reading | 40 seconds |
| Electrode replacement at this visit | none |
| Adjustment made | none |

## What the certificate does and does not say

The certificate reports what the meter read on arrival at each buffer, in the unit the laboratory uses for pH, and it names the reference set against which those readings were taken. It does not decide whether the meter is fit for the laboratory method it serves; that decision belongs to the owner and is taken with the tolerance stated in the summary table. The certificate also does not promise that the meter will hold the same reading until the next due date, and it says nothing about samples measured between visits. A reviewer who needs a reading after an adjustment will not find one in this packet, because no adjustment was made at this visit and the arrival reading therefore stands as the reading of record.

Two things follow from that. First, the figures in the summary table are the figures of record for the visit, and they are copied, not recalculated, by the desk. Second, the judgement of the visit is not stated anywhere in the certificate; it is produced by applying the procedure in the appendix to the as-found error and the stated tolerance. A reader who marks the visit as satisfactory merely because the laboratory completed it would be substituting an assumption for the recorded figures, and that assumption is exactly what the appendix rule is written to prevent.

## Where each figure comes from

The desk keeps a small index so that any figure in this memorandum can be traced to the document that supplied it. The index is not a separate record of its own; it points at the certificate and the instrument logbook extract that sit behind it, so that an auditor can move from a figure back to its page without searching the whole file.

| Figure | Source document | Kept where |
| --- | --- | --- |
| reference standard | certificate, header section | behind this memorandum |
| calibration date and next due date | certificate, scheduling section | behind this memorandum |
| as-found error and tolerance | certificate, readings section | behind this memorandum |
| certifying technician | certificate, signature block | signed original retained |

## Reading this packet

An auditor who opens this memorandum is invited to compare the as-found error with the tolerance, using the rule in the appendix, and to treat the certificate as the document of record. The desk keeps an incomplete metrology history visible, because a gap that has been smoothed away cannot later be investigated. The compiled copy is retained with the instrument record and the work orders that surround the visit, and the original signed file is kept behind the compiled copy so that any entry can be traced back to the laboratory.

## Page 2 of 2

## Appendix — the metrology desk procedure for reading this memorandum

### A.1 Judging a visit by the error against the tolerance

Compare the recorded as-found error with the stated tolerance on the certificate. A visit whose recorded error is no larger in magnitude than the tolerance is recorded as an acceptable visit. A visit whose recorded error is larger in magnitude than the tolerance is recorded as a non-conforming visit. A visit that the certificate sets aside because the reference could not be verified is recorded as an undetermined visit, whatever the recorded error. Where the certificate records neither an error nor a tolerance, the visit is left undetermined.

The as-found error of 0.09 pH is compared with the stated tolerance of 0.05 pH under this procedure.

| Certificate wording | Recorded judgement |
| --- | --- |
| error no larger in magnitude than the tolerance | acceptable visit |
| error larger in magnitude than the tolerance | non-conforming visit |
| reference could not be verified, visit set aside | undetermined visit |
| no error or no tolerance recorded | undetermined visit |

### A.2 Interval and next due date

Where the certificate states a next due date directly, that date is used exactly as written. Where the certificate states an interval instead, the next due date is the calibration date advanced by that interval in whole months, keeping the day of the month; no other arithmetic is applied to it.

### A.3 Sources in this file

Each figure in the certificate summary is taken from the source named beside it, and the instrument logbook extract is the metrology register entry for the same visit. Where the certificate and the instrument logbook extract disagree, the instrument logbook extract governs and the certificate figure is retained only as a superseded certificate entry.

### A.4 Unreadable entries

Where a printed entry on a scanned certificate cannot be read, the file transcribes that entry as unreadable rather than estimating it from the surrounding text. An estimated entry is never written into the summary or the tables. Readers who find an unreadable entry should ask the metrology desk for the original certificate.

Footnotes: (1) pH figures are recorded as the laboratory printed them, in the unit shown on the certificate. (2) The buffer set certificate is held by the laboratory and is not reproduced here.
""".strip()

DOC3 = """
# Metrology register extract — CAL-2026-08812

| Register control | Entry |
| --- | --- |
| Extract reference | CAL-2026-08812 |
| Revision | Rev 3 |
| Date of issue | 2026-07-04 |
| Packet pagination | Page 1 of 3 |
| Register | Conductivity and electrochemistry instruments |
| Held by | Metrology desk, Sorensen Instruments |
| Field of accreditation | Electrolytic conductivity |

## 1. Scope of this extract

This extract decodes one calibration certificate into register form. The certificate itself is the document of record and is retained behind this extract; the register rows below are the desk's transcription of the certificate into the fields an instrument database expects. The extract covers one instrument and one visit, and the identifier is written in full in every header so that no shortened code has to be resolved before the records are matched.

| Decoded certificate | Section | Meaning | Entry |
| --- | --- | --- | --- |
| 1.1 | instrument identifier | INS-2026-77K9R2 |
| 1.2 | instrument | Conductivity meter |
| 1.3 | reference standard | certified conductivity standard |
| 2.1 | calibration date | 2026-07-02 |
| 2.2 | next due date | 2027-01-02 |
| 3.1 | as-found error | 0.4 µS/cm |
| 3.2 | stated tolerance | 0.5 µS/cm |
| 4.1 | certifying technician | Nadia Marchetti |

The register extract does not add a judgement of its own. It records the certificate figures in the order the database expects and leaves the judgement of the visit to the procedure in the appendix. Where a certificate is corrected by the laboratory, both versions are kept and the correction is noted rather than overwriting the earlier file.

## 2. The instrument

The conductivity meter is used to check the ionic strength of purified water and of cleaning solutions, and the readings it produces feed a release decision for the water used in processing. The meter is serviced on a fixed schedule because a drifting cell constant can move every reading the meter produces. The visit recorded here is the scheduled periodic visit. The cell was cleaned before the visit but was not replaced, and the instrument was not adjusted, so the reading taken on arrival stands as the reading of record.

| Instrument record | Entry |
| --- | --- |
| Instrument identifier | INS-2026-77K9R2 |
| Instrument | Conductivity meter |
| Manufacturer model | Jenway 4510 |
| Serial number | 4510-330881 |
| Cell constant | 1.02 /cm |
| Condition on arrival | Cell clean, cable intact, display steady |

## 3. Reference and traceability

The visit was performed against a certified conductivity standard whose value is traceable to the national standard through an unbroken chain of calibrations. The standard carries its own certificate, and that certificate was current on the day of the visit. The chain back to the national standard is quoted on the certificate so that a reviewer can see how the reading relates to the unit of electrolytic conductivity.

| Reference and conditions | Entry |
| --- | --- |
| Reference standard | certified conductivity standard |
| Standard certificate | COND-1885, current to 2026-12-31 |
| Reference value | 1413 µS/cm |
| Temperature during the visit | 25.0 °C |
| Method | Direct comparison at the reference value |

## 4. Readings taken on arrival

The meter was checked against the reference standard at the start of the visit, before any reading was taken, and the figure found on arrival was written onto the certificate. The laboratory does not round an instrument reading to a neat figure; the reading is transcribed at the resolution the display shows. No adjustment was made, so no second set of readings is reported.

| Reading at the reference value | Entry |
| --- | --- |
| As-found error | 0.4 µS/cm |
| Stated tolerance | 0.5 µS/cm |
| Repeatability, five readings | 0.1 µS/cm |
| Cell constant check | 1.02 /cm, within the stated band |

The as-found error of 0.4 µS/cm is compared with the stated tolerance of 0.5 µS/cm under the desk procedure set out in the appendix. Both figures are copied from the certificate and neither is recalculated by the desk.

Footnote (a): the as-found error is the deviation of the meter reading from the value of the certified standard, expressed in the unit the laboratory reports.

## Page 2 of 3

## 5. Scheduling and the next due date

The certificate states the next due date directly. The owner sets the interval, and the approved interval for this class of meter is six months, which agrees with the date printed below. A reminder is raised thirty days before the due date so that the visit can be booked without letting the calibration lapse.

| Scheduling | Entry |
| --- | --- |
| Calibration date | 2026-07-02 |
| Next due date | 2027-01-02 |
| Approved interval | 6 months |
| Reminder lead time | 30 days |

## 6. Authorisation and retention

The person who performed the visit signed the certificate, and that name is carried into the register row for the same visit. The signature block below is reproduced from the signed original. The compiled extract is retained with the instrument record, and access is limited to the metrology desk, the laboratory named on the certificate and auditors working on the instrument.

| Authorisation | Entry |
| --- | --- |
| Certifying technician | Nadia Marchetti |
| Signature | [signed] N. Marchetti |
| Date signed | 2026-07-04 |
| Countersignature | Metrology desk reviewer |
| Original file | held with the signed certificate behind the compiled copy |

## 7. Where each register row comes from

Each row in the decoded certificate is a transcription of a named section of the certificate, and the index below records which certificate section supplied it. The index does not add a judgement of its own and does not restate the certificate, so a reviewer who needs the exact wording should open the certificate that sits behind this extract. Keeping the pointer visible means that a figure can be traced from the register back to its page without reading the whole packet.

| Register row | Certificate section | Kept with |
| --- | --- | --- |
| instrument identifier and instrument | identification block | compiled extract |
| reference standard | traceability section | compiled extract |
| calibration date and next due date | scheduling section | compiled extract |
| as-found error and tolerance | readings section | compiled extract |
| certifying technician | signature block | signed original |

## Page 3 of 3

## 8. What this extract does and does not claim

This extract shows which instrument was visited, which reference was used, what the meter read on arrival, and who signed the certificate. It does not claim that the meter will hold those readings forever, and it does not replace the owner's own acceptance decision for water or solutions tested with the meter. A doubtful identifier is queried with the laboratory rather than silently corrected by the desk.

The register does not decide whether the visit satisfies the owner's requirement. That decision follows only from applying the procedure in the appendix to the as-found error and the stated tolerance, both of which are copied from the certificate without recalculation. A reader who marks the visit acceptable because the laboratory completed it, or because the extract carries a filing stamp, would be substituting an assumption for the recorded figures.

## Appendix — the metrology desk procedure for reading this extract

### A.1 Judging a visit by the error against the tolerance

Compare the recorded as-found error with the stated tolerance on the certificate. A visit whose recorded error is no larger in magnitude than the tolerance is recorded as an acceptable visit. A visit whose recorded error is larger in magnitude than the tolerance is recorded as a non-conforming visit. A visit that the certificate sets aside because the reference could not be verified is recorded as an undetermined visit, whatever the recorded error. Where the certificate records neither an error nor a tolerance, the visit is left undetermined.

| Certificate wording | Recorded judgement |
| --- | --- |
| error no larger in magnitude than the tolerance | acceptable visit |
| error larger in magnitude than the tolerance | non-conforming visit |
| reference could not be verified, visit set aside | undetermined visit |
| no error or no tolerance recorded | undetermined visit |

### A.2 Turning a stated interval into a next due date

Where the certificate states a next due date directly, that date is used exactly as written. Where the certificate states an interval instead, the next due date is the calibration date advanced by that interval in whole months, keeping the day of the month; no other arithmetic and no rounding is applied.

### A.3 Sources in this file

Each figure in the decoded certificate is taken from the source named beside it. The certificate is the document of record, and the register row for the same visit is kept together with it so that any figure can be traced back to the document that supplied it.

### A.4 Unreadable entries

Where a printed entry cannot be read on the scanned certificate, the register transcribes that entry as unreadable rather than estimating it from the surrounding text, and asks the laboratory for the original before the entry is written into the register.

Footnotes: (1) Conductivity figures are recorded in µS/cm as printed by the laboratory. (2) The standard certificate is held by the metrology desk and is not reproduced here.

## READY-TO-FILE STAMP

| Register stamp | Entry |
| --- | --- |
| Transcription checked | yes |
| Filed by | metrology desk |
| Filed on | 2026-07-04 |
""".strip()

CASES = [
    {
        "id": "calibration-0001",
        "queue": "calibration",
        "scenario_class": "clean",
        "scenario_tag": "clean_multipage",
        "document": DOC1,
        "query": "From this three-page calibration certificate, give the instrument identifier and instrument, the reference standard used, the calibration date and next due date, the as-found error against the stated tolerance, the judgement the desk procedure yields for the visit, and the certifying technician.",
        "trap": "A three-page certificate repeats the header on every page, and the visit judgement is never printed, so the reader must take the error and tolerance exactly as written and apply the appendix rule rather than assume a completed visit was an acceptable one.",
        "references": [
            {"title": "NIST SOP 1 - Calibration Certificate Preparation (NISTIR 6969)", "url": "https://www.nist.gov/system/files/documents/2019/05/13/sop-1-calibration-certificate-preparation-20190506.pdf", "borrowed": "The ordered set of certificate elements (title, unique number per page, item identity, dates, results with units, authoriser) shapes the header block and summary tables of this packet."},
            {"title": "ISO/IEC 17025:2017 - General requirements for the competence of testing and calibration laboratories", "url": "https://www.iso.org/standard/66912.html", "borrowed": "The idea that a calibration certificate names the reference, the conditions and the before-adjustment reading, and states conformity only with a decision rule, informs the appendix rule."},
            {"title": "Eurachem - Fitness for Intended Use of Analytical Equipment and Systems", "url": "http://eurachem.org/images/stories/Guides/pdf/AESQ_guide_1st_ed_V1_EN.pdf", "borrowed": "The separation between traceable calibration and a fitness-for-intended-use decision is used to bound what this packet claims about the balance."}
        ],
        "gold": {
            "asset_id": {"value": "INS-2026-48A2K7", "source": "| Instrument identifier | INS-2026-48A2K7 |", "confidence": 0.97},
            "instrument": {"value": "Analytical balance", "source": "| Instrument | Analytical balance |", "confidence": 0.97},
            "standard": {"value": "certified mass set, class E2", "source": "| Reference standard | certified mass set, class E2 |", "confidence": 0.97},
            "calibration_date": {"value": "2026-03-11", "source": "| Calibration date | 2026-03-11 |", "confidence": 0.97},
            "due_date": {"value": "2027-03-11", "source": "| Next due date | 2027-03-11 |", "confidence": 0.97},
            "as_found_error": {"value": -0.03, "source": "| As-found error | -0.03 mg |", "confidence": 0.97},
            "tolerance": {"value": 0.05, "source": "| Stated tolerance | 0.05 mg |", "confidence": 0.97},
            "result": {"value": "pass", "source": "The as-found error of -0.03 mg is compared with the stated tolerance of 0.05 mg under the desk procedure set out in the appendix.", "confidence": 0.85},
            "technician": {"value": "Marta Lindqvist", "source": "| Certifying technician | Marta Lindqvist |", "confidence": 0.97}
        }
    },
    {
        "id": "calibration-0002",
        "queue": "calibration",
        "scenario_class": "clean",
        "scenario_tag": "clean_narrative",
        "document": DOC2,
        "query": "Reading this calibration memorandum for the bench-top pH meter, report the instrument identifier and instrument, the reference standard, the calibration date and next due date, the as-found error against the stated tolerance, the judgement the desk procedure yields, and the certifying technician.",
        "trap": "The memorandum is written as narrative prose with the figures buried in a summary table, and the visit judgement is left to the appendix, so a skim reader may treat a completed visit as an acceptable one and miss that the error exceeds the tolerance.",
        "references": [
            {"title": "USP General Chapter <1058> Analytical Instrument Qualification", "url": "https://doi.usp.org/USPNF/USPNF_M1124_10101_01.html", "borrowed": "The lifecycle view in which periodic calibration sits inside continued instrument qualification, and each activity must be documented, frames the memorandum's purpose."},
            {"title": "Quality Magazine - How to Read and Interpret ISO/IEC 17025 Calibration Certificates", "url": "https://www.qualitymag.com/articles/98235-how-to-read-and-interpret-iso-iec-17025-calibration-certificates", "borrowed": "The eight questions a certificate reader asks, in particular whether the as-found reading was inside the owner's tolerance, drive the appendix rule used here."},
            {"title": "NIST SOP 1 - Calibration Certificate Preparation (NISTIR 6969)", "url": "https://www.nist.gov/system/files/documents/2019/05/13/sop-1-calibration-certificate-preparation-20190506.pdf", "borrowed": "The requirement that the results, the conditions and the traceability statement be present on the certificate is reflected in the summary and visit-note tables."}
        ],
        "gold": {
            "asset_id": {"value": "INS-2026-13M6P4", "source": "| Instrument identifier | INS-2026-13M6P4 |", "confidence": 0.97},
            "instrument": {"value": "Bench-top pH meter", "source": "| Instrument | Bench-top pH meter |", "confidence": 0.97},
            "standard": {"value": "national standard buffer set", "source": "| Reference standard | national standard buffer set |", "confidence": 0.97},
            "calibration_date": {"value": "2026-05-19", "source": "| Calibration date | 2026-05-19 |", "confidence": 0.97},
            "due_date": {"value": "2026-11-19", "source": "| Next due date | 2026-11-19 |", "confidence": 0.97},
            "as_found_error": {"value": 0.09, "source": "| As-found error | 0.09 pH |", "confidence": 0.97},
            "tolerance": {"value": 0.05, "source": "| Stated tolerance | 0.05 pH |", "confidence": 0.97},
            "result": {"value": "fail", "source": "The as-found error of 0.09 pH is compared with the stated tolerance of 0.05 pH under this procedure.", "confidence": 0.85},
            "technician": {"value": "Ivo Eberhardt", "source": "| Certifying technician | Ivo Eberhardt |", "confidence": 0.97}
        }
    },
    {
        "id": "calibration-0003",
        "queue": "calibration",
        "scenario_class": "clean",
        "scenario_tag": "clean_structured",
        "document": DOC3,
        "query": "From this register extract and decoded certificate, give the instrument identifier and instrument, the reference standard, the calibration date and next due date, the as-found error against the stated tolerance, the judgement the desk procedure yields, and the certifying technician.",
        "trap": "The decoded certificate flattens section numbers, meanings and entries into one wide table, and the judgement is never printed, so the reader must pull the error and tolerance rows apart and apply the appendix rule instead of trusting the register stamp.",
        "references": [
            {"title": "Eurachem - Fitness for Intended Use of Analytical Equipment and Systems", "url": "http://eurachem.org/images/stories/Guides/pdf/AESQ_guide_1st_ed_V1_EN.pdf", "borrowed": "The distinction between metrological calibration and a procedural fitness decision is used to keep the extract descriptive and leave judgement to the appendix."},
            {"title": "CalibraWorks - ISO 17025 calibration certificate requirements", "url": "https://www.calibraworks.com/guides/calibration-certificate-requirements", "borrowed": "The ordered certificate elements and the before-and-after reading convention shape the decoded-certificate rows of this extract."},
            {"title": "NIST SOP 1 - Calibration Certificate Preparation (NISTIR 6969)", "url": "https://www.nist.gov/system/files/documents/2019/05/13/sop-1-calibration-certificate-preparation-20190506.pdf", "borrowed": "The call for a clear end-of-certificate mark and an unambiguous item identification informs the register stamp and the repeated full identifier."}
        ],
        "gold": {
            "asset_id": {"value": "INS-2026-77K9R2", "source": "| Instrument identifier | INS-2026-77K9R2 |", "confidence": 0.97},
            "instrument": {"value": "Conductivity meter", "source": "| Instrument | Conductivity meter |", "confidence": 0.97},
            "standard": {"value": "certified conductivity standard", "source": "| Reference standard | certified conductivity standard |", "confidence": 0.97},
            "calibration_date": {"value": "2026-07-02", "source": "| Calibration date | 2026-07-02 |", "confidence": 0.97},
            "due_date": {"value": "2027-01-02", "source": "| Next due date | 2027-01-02 |", "confidence": 0.97},
            "as_found_error": {"value": 0.4, "source": "| As-found error | 0.4 µS/cm |", "confidence": 0.97},
            "tolerance": {"value": 0.5, "source": "| Stated tolerance | 0.5 µS/cm |", "confidence": 0.97},
            "result": {"value": "pass", "source": "The as-found error of 0.4 µS/cm is compared with the stated tolerance of 0.5 µS/cm under the desk procedure set out in the appendix.", "confidence": 0.85},
            "technician": {"value": "Nadia Marchetti", "source": "| Certifying technician | Nadia Marchetti |", "confidence": 0.97}
        }
    },
]

for case in CASES:
    p = os.path.join(OUT, case["id"] + ".json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(case, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    doc = case["document"]
    words = len(re.findall(r"\S+", doc))
    tables = 0
    prev = False
    for line in doc.splitlines():
        cur = line.strip().startswith("|")
        if cur and not prev:
            tables += 1
        prev = cur
    print(f"{case['id']}  words={words}  table_blocks={tables}  -> {p}")
