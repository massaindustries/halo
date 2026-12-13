#!/usr/bin/env python3
"""Batch 18: calibration-0052 (wrong_part_number), -0053 (clean_multipage),
-0054 (clean_narrative). Distinct artifacts and wording from the existing cases."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "calibration")

DOC52 = """# Calderbank Pharma plc — Calibration Service Docket, Loss-on-Drying Moisture Analyzer

Calderbank Pharma plc, API Quality Metrology, Building H4, weighing workshop
Docket No. CAL-DK-2026-11407 | Docket revision 03 | Page 1 of 3
Raised for the metrology review of 2026-07-20. The signed original is filed in the metrology archive under the same docket number.

## 1. Header block, as typed by the desk

| Element | Entry on the docket header |
| --- | --- |
| Asset tag | MA-3C-214 |
| Instrument | Kern DBS 60-3 loss-on-drying moisture analyzer |
| Instrument serial | KD-4419027 |
| Location | API Quality Metrology, weighing bench 3 |
| Reference standard | OIML M1 20 g weight, certificate 88217-2025 |
| Calibration date | 2026-07-14 |
| Next due | 2027-07-13 |
| Technician | Ilse Brandner |
| Work order | WO-CAL-2026-1140 |

The header was typed at the desk from the office copy of the work request when the docket was opened, and it is not the identification block of the visit. The instrument is a halogen-heating moisture analyzer used to determine the loss on drying of incoming excipients and of in-process granulate. It sits on a twelve-month cycle, so the next due date shown above is the calibration date advanced by twelve months less one day. The docket covers one analyzer and one visit; the checks taken on other instruments in the same week are filed under their own docket numbers.

## 2. What this docket is meant to show

This docket lets the metrology reviewer see which analyzer was visited, against which reference mass it was verified, what it read before any adjustment, and who carried out and signed off the work. It reproduces the header, the identification check made at the bench, the reference and ambient conditions, the verification points and the close-out. It does not reproduce the instrument printouts, the halogen-lamp energy log or the certificate of the reference weight, all of which travel with the signed original in the archive. Nothing here is inferred from a service interval or from a calibration sticker; every entry describes work the technician reported as completed on the day stated.

The identification check is the part that matters. The docket header and the identification block do not carry the same asset tag, and they differ in a single character. Only one of the two tags is the one on the analyzer and on the work order. The discrepancy is printed plainly and is not in dispute; what has to be settled is which of the two tags this visit belongs to. That is decided by the desk procedure in the appendix, and not by taking whichever tag appears first on the page.

Everything else in the packet follows from that answer, because a visit filed under the wrong tag follows the wrong analyzer through its whole service history. A reviewer who accepts the header spelling would attach this check to the analyzer on the neighbouring bench and would let the analyzer that was actually verified drift past its due date with no record that it had been seen.

## 3. The two tags carried by this docket

| Where the tag is written | Reading seen |
| --- | --- |
| Docket header, at the top of every page | MA-3C-214 |
| Identification block, section 4 | MA-3C-212 |
| Asset label fitted to the analyzer housing | MA-3C-212 |
| Work order WO-CAL-2026-1140 | MA-3C-212 |
| Housing label of the analyzer on bench 4 | MA-3C-214 |

The technician read the tag from the housing label, wrote it on the work order and repeated it in the verification leaf. The work order agrees with the label. The only place the other tag appears is the header, which the desk typed from the office copy and which is regenerated whenever the docket is reprinted. The two tags are a single character apart and they sort next to each other in the site instrument list, which is why the procedure treats them as two separate assets until the register proves otherwise.

## 4. Identification check made at the bench

| Check | Entry |
| --- | --- |
| Asset label on the analyzer | MA-3C-212 |
| Label condition | printed label fully legible; read back twice |
| Model plate on the analyzer | Kern DBS 60-3 |
| Asset on the work order | MA-3C-212 |
| Analyzers on the bench | one analyzer present; no second unit on the visit |

The analyzer was switched on and left to warm for the period the work instruction requires before any weighing, and the pan and draft ring were cleaned. The model plate and the label are the two marks the technician checked against the work order before starting, and both were written on the verification leaf in the same hand.

## 5. Reference weight, conditions and method

| Traceability element | Entry |
| --- | --- |
| Reference standard | OIML M1 20 g weight, certificate 88217-2025 |
| Reference certificate current to | 2028-01-31 |
| Nominal mass checked | 20 g |
| Ambient temperature | 22.4 °C |
| Ambient humidity | 44 %RH |
| Method | Comparison against the reference mass under the 105 °C drying programme |

The reference weight is traceable to the national mass standard through an unbroken chain of calibrations, and its certificate was current on the day of the visit. Conditions were inside the range the work instruction allows. The drying programme used for the check is the one the laboratory uses for excipients, so the reading is taken under the same heating profile as routine work rather than under a shorter bench profile.

## 6. Verification points

| Test point | Nominal mass | Deviation as printed | Band applied |
| --- | --- | --- | --- |
| Low | 2 g | 0.008 g | as per class band |
| Mid-low | 5 g | 0.011 g | as per class band |
| Mid | 10 g | 0.015 g | as per class band |
| High | 20 g | 0.013 g | as per class band |

The deviation is printed once on the verification leaf and is not in dispute. The largest figure is 0.015 g at the ten-gram point. The band for the class is plus or minus 0.020 g, and every point was taken with the reference mass placed centrally on the pan. The analyzer was allowed to settle between points, the same reference mass was used throughout, and no point was repeated because of drift. No adjustment was made at this visit, so the reading as left equals the reading as found and no second set of figures is reported. Where the desk has to decide which figure decides the visit, it takes the largest magnitude recorded on the leaf, which in this packet is the ten-gram figure.

## 7. Close-out and verification

| Sign-off | Name as signed | Role on the docket | Date |
| --- | --- | --- | --- |
| Work performed | Ilse Brandner | Metrology technician | 2026-07-14 |
| Independent review | K. Ostrowski | Metrology reviewer | 2026-07-16 |
| Docket issue | K. Ostrowski | Metrology reviewer | 2026-07-16 |

The reviewer signed the verification leaf after checking the reported deviations against the reduction of the analyzer printout. The reviewer also initialled the identification line, which is where the housing tag, and not the header spelling, is shown to be the one the work was carried out under. A reviewer who has to trace a particular figure should quote the docket number, the asset tag as it stands on the label, and the calibration date when raising a query, so that the correct visit is found without searching the whole history.

The docket stops at the close-out. The signed original in the archive carries the instrument printouts, the halogen-lamp energy log and the certificate of the reference weight, which were not reproduced here because they are not needed to settle any field this docket asks the reviewer to read.

## Appendix — Calderbank Metrology Desk SOP-MET-031, reconciling a docket with the analyzer

A1. Which tag governs. The asset tag of the visit is the one written in the identification block and repeated on the work order. Where the docket header, a reprint strip or a register printout gives a tag that differs from the block by one character, the block governs; the other tag is carried as the neighbouring instrument and does not move the visit.

A2. One character apart. Two tags a single character apart are treated as two different assets. The desk compares each candidate with the label on the instrument and with the work order and keeps the tag that both carry; a candidate that appears only in the header is set aside on that ground alone.

A3. The band and the deviation. The acceptance band is the symmetric interval fixed for the class of analyzer, printed in the same unit as the deviation. The reader takes the magnitude of the deviation and ignores the sign: a magnitude at or below the band lies inside it, and a magnitude above the band lies outside it. A figure equal to the band is read as inside. The unit is taken from the docket and is not converted.

A4. Which point decides. The deciding figure is the largest magnitude recorded at any verification point. No point is set aside as unimportant.

A5. Dates and names. The calibration date is the date printed on the header and repeated on the verification leaf. The technician named on the header performed the work; a reviewer who countersigns verifies the record without replacing that name.

A6. Sources in this file. Each figure is taken from the source named beside it, and the register entry for the same visit is kept with the docket so that any figure can be traced to the document that supplied it. The docket is the record; where a register entry and the docket disagree, the docket governs and the difference is queried.

Footnotes: (1) Masses are reported in grams as printed on the docket. (2) The reference certificate is held by the metrology desk and is not reproduced here. (3) The class band applies to a single reading at each nominal point and is not a repeatability limit.

End of docket CAL-DK-2026-11407, page 3 of 3. Filed by API Quality Metrology, Building H4.
"""

DOC53 = """# Feldvik Biologics AB — Freeze-Dryer Shelf Thermometry Dossier

Feldvik Biologics AB, Sterile Production, Lyophilisation Suite 1
Dossier No. LYO-CAL-2026-0338 | Revision 01 | Page 1 of 3
Prepared for the suite calibration file on 2026-06-01. The signed certificate and the sensor history are held together in the suite dossier.

## Dossier control

| Element | Entry |
| --- | --- |
| Asset tag | LYO-A1-SH2-PT1 |
| Instrument | Shelf temperature sensor, Pt100 resistance thermometer |
| Instrument serial | P1-7732041 |
| Lyophiliser | Suite 1 freeze-dryer, chamber A1, shelf 2 |
| Reference standard | Calibrated reference Pt100 probe, certificate T-2025-3081 |
| Calibration date | 2026-06-03 |
| Next due | 2026-12-03 |
| Technician | Erik Sandvik |

This dossier gathers the thermometry paperwork for one shelf sensor on one freeze-dryer, together with the certificate issued after the most recent check. The sensor is kept on the suite schedule because the shelf temperature it reports sets the ice-sublimation rate through primary drying and so decides the residual moisture of the batch loaded on that shelf.

## 1. Why this sensor is on the schedule

A freeze-dryer shelf runs a temperature programme that holds a setpoint while the product dries, and the sensor on the shelf is the only in-process measure of that setpoint. The sensor is therefore treated as a product-critical instrument and is checked every six months rather than yearly. The check recorded here is the periodic one; no cable, connector or transmitter was replaced, and no shelf-fluid leak was found.

The dossier is short on interpretation. The desk records what the thermometry team reported, names the reference probe used, and leaves the judgement of the check to the procedure in the appendix. A reviewer who wants to know whether the shelf sensor still meets its band applies that procedure to the figures below rather than assuming a completed check was a passing one.

## 2. Equipment record

| Element | Entry |
| --- | --- |
| Sensor type | Four-wire Pt100, class A, stainless sheath |
| Cable and connector | Silicone lead through the chamber wall port, bayonet plug at the logger |
| Logger | Suite 1 thermometry logger, channel 6 |
| Shelf under test | Chamber A1, shelf 2, loaded with a placebo tray |
| Sensor position | Centre of the shelf, at the tray base |
| Condition on arrival | sheath clean, lead undamaged, plug seated |

The sensor was left in its normal position in the shelf rather than taken out, so the check includes the whole path from the measuring junction to the logger channel. The placebo tray holds the sensor flat against the shelf, which is how it sits during a real cycle.

## 3. Reference and traceability

| Traceability element | Entry |
| --- | --- |
| Reference standard | Calibrated reference Pt100 probe, certificate T-2025-3081 |
| Reference certificate current to | 2027-05-31 |
| Method | Comparison in a stirred bath, sensor and reference side by side |
| Bath stability during the check | 0.05 °C |
| Ambient temperature | 20.8 °C |

The reference probe carries a certificate from an accredited laboratory and its values are traceable to the national temperature scale through that certificate, so the chain from this sensor to the scale is unbroken for this check. The reference certificate was current on the day of the work. The two probes were read against the same logger at each setpoint and neither was moved between points.

The bath was checked against its own reference before the shelf sensor was compared, and the thermometry team recorded the stability so that a reviewer can see the comparison was made under steady conditions rather than during a ramp. The reference probe is kept in a protective case between checks and is itself recalibrated on an annual cycle, so the traceability quoted here stands only while that certificate remains current. A reviewer who finds the reference certificate past its own due date does not read the figures of this check as traceable, whatever the sheet says, and raises the matter with the thermometry team before the check is used.

## 4. Verification points

| Shelf setpoint | Deviation as printed | Band applied |
| --- | --- | --- |
| -20 °C | 0.2 °C | as per class band |
| -40 °C | 0.3 °C | as per class band |
| -60 °C | 0.2 °C | as per class band |

The deviation is printed once on the certificate and is not in dispute. The largest figure is 0.3 °C at the minus-forty-degree setpoint. The band for this sensor is plus or minus 0.5 °C, and every point was held until the bath was stable before the reading was taken. No adjustment was made at this check, so the reading as left equals the reading as found.

## Page 2 of 3

## 5. Calculation of the deviation

The deviation at each setpoint is the sensor reading minus the reference reading, taken from the certificate leaf and copied without recalculation. The sign is kept in the leaf because the direction of a drift matters to the shelf programme, but the magnitude is what the reviewer compares with the band. The three setpoints are read only from their own table; the as-left condition is not read from a second set of figures, because none was produced.

## 6. Scheduling and interval

| Scheduling | Entry |
| --- | --- |
| Calibration date | 2026-06-03 |
| Next due date | 2026-12-03 |
| Approved interval | 6 months |
| Reminder lead time | 30 days |
| Event that triggers the check | six-month cycle, or a shelf-fluid change |

The certificate states the next due date directly, so a planner does not have to advance the calibration date by an interval to book the next visit. The approved interval for a shelf sensor on this suite is six months, which agrees with the date printed above. A reminder is raised thirty days before the due date so the check can be booked before the sensor falls overdue.

The suite planner keeps the reminder lead time in the schedule beside the approved interval so that a check can be booked without counting from the due date by hand. A shelf sensor whose check is not booked before its due date is flagged as overdue in the suite calendar, and the change is raised with the production lead before that shelf carries a new batch. Where the dossier and the suite calendar disagree about a date, the dossier as filed governs and the calendar is corrected, so the printed certificate and not the planning tool is what a reviewer treats as the record.

## Page 3 of 3

## 7. Authorisation and issue

| Sign-off | Name as signed | Role | Date |
| --- | --- | --- | --- |
| Check performed | Erik Sandvik | Thermometry technician | 2026-06-03 |
| Independent review | H. Lindgren | Suite QA reviewer | 2026-06-04 |
| Certificate issue | H. Lindgren | Suite QA reviewer | 2026-06-04 |

The person who performed the check signed the certificate, and that name is carried into the suite dossier for the same event. The signature block is reproduced from the signed original; the desk adds no signature of its own. A reviewer who has to trace a particular figure should quote the dossier number, the asset tag and the calibration date when raising a query, so the correct check is found without searching the whole history.

## Appendix — Feldvik Sterile Production SOP-LYO-118, reading a shelf thermometry dossier

A1. The error of record. The error of record for the check is the largest magnitude of the deviation measured across the setpoints. It is one number, and it is the value a reviewer compares with the band. The sign of each deviation stays in the table, but the magnitude, not the sign, decides the comparison.

A2. The band and the comparison. The acceptance band is the symmetric interval fixed for a shelf sensor of this type, printed in the same unit as the deviation. The sensor conforms when the error of record is no larger in magnitude than the band. A figure equal to the band is read as inside the band. The comparison is made on the printed figures exactly, at the precision printed, with no rounding and no guard band. The unit is taken from the certificate and is not converted.

A3. Which figure decides. Where several setpoints are printed, the deciding figure is the largest magnitude, not the figure nearest the nominal load and not the one that happens to sit beside the band in the table.

A4. Interval and next due date. Where the certificate states a next due date directly, that date is used exactly as written. Where it states an interval instead, the next due date is the calibration date advanced by that interval in whole months, keeping the day of the month.

A5. Sources in this file. Each figure is drawn from the source named beside it, and the sensor history for the same shelf is kept with the certificate so that any figure can be traced to the document that supplied it. The certificate is the record.

A6. Unreadable entries. Where a printed entry cannot be read on the scanned certificate, the desk transcribes it as unreadable rather than estimating it, and asks the issuing team for the original before the entry is used.

Footnotes: (1) Temperatures are reported in °C as printed on the certificate. (2) The reference probe certificate is held by the thermometry team and is not reproduced here.

End of dossier LYO-CAL-2026-0338, page 3 of 3. Held by Lyophilisation Suite 1, Sterile Production.
"""

DOC54 = """# Metrology note — the purified-water conductivity meter and its last check

Metrology desk note, filed under CAL-NOTE-2026-0455
To: Stability and Utilities, Anselm Bio
From: Metrology desk, Building Q1
Date: 2026-04-28
Subject: the benchtop conductivity meter used for purified-water monitoring, and the reading it gave at its last periodic check

## What this note covers

This note records the last periodic check of the benchtop conductivity meter that the utilities team uses to monitor the purified-water loop in Building Q1. It gathers the instrument record, the certificate issued after the check, and the notes the metrology team kept, so that a reviewer reading the loop history in a later audit can follow one meter from a reading back to the certificate behind it. The meter is not a laboratory curiosity; a reading above the limit stops a point-of-use and holds the water from the loop, so the numbers under it are treated as release information.

The note describes one instrument and one event. Instruments serviced by the same team in the same month are filed under their own note numbers, and their figures are not mixed into this one.

| Note control | Entry |
| --- | --- |
| File reference | CAL-NOTE-2026-0455 |
| Revision | Rev 1 |
| Page | Page 1 of 2 |
| Asset tag | CM-2A-019 |
| Instrument | Benchtop conductivity meter |
| Compiled | 2026-04-28 by the metrology desk |

## Why the meter is on the schedule

The meter reads the conductivity of a sample drawn from the loop, and the protocol for the loop sets an action level on that reading. A meter that reads low would pass water that should have been diverted, and a meter that reads high would divert water that was in fact acceptable, so both directions of error cost something. That is why the meter is checked on a fixed interval rather than being trusted from its last commissioning.

The meter was checked with a certified standard solution and not against a second meter of the same make, because two meters of the same make can share a bias. The standard is a certified potassium chloride solution whose value is stated on its own certificate and is traceable to the national standard for electrolytic conductivity.

The standard solution is drawn fresh for each check and is discarded after use, so its value is never carried over from an earlier visit on the strength of the bottle being the same one. The team opens it at the temperature stated on its own certificate and lets it reach the room before the cell is immersed, because a cold standard reads low and would flatter the meter. A reading taken from a standard that has stood open, or that has been topped up from a second bottle, is not accepted and the check is repeated with a fresh aliquot.

## The reading and the limit

The certificate arrived from the metrology team as a signed file and is filed here without editing. The table below reproduces the entries a planner needs: which standard was used, when the check was made and when the next one falls due, what the meter read, the tolerance the site applies, and who signed the certificate.

| Field | Entry |
| --- | --- |
| Asset tag | CM-2A-019 |
| Instrument | Benchtop conductivity meter |
| Reference standard | certified 0.01 mol/L KCl standard, certificate C-2026-0455 |
| Calibration date | 2026-04-27 |
| Next due date | 2027-04-26 |
| As-found error | 0.5 percent of reading |
| Stated tolerance | 2.0 percent of reading |
| Technician | Petra Halvorsen |

The certificate reports the reading on arrival at the standard once, in the unit the team uses, and names the solution against which it was taken. It does not decide whether the meter is fit for the loop it serves; that decision belongs to the site and is taken with the tolerance stated above. The certificate also does not promise that the meter will hold that reading until the next due date, and it says nothing about samples drawn between checks.

The certificate is scoped to the meter and the day of the check. It does not cover the sampling point, the tubing between the loop and the meter, or the way a sample is drawn, so a point-of-use reading that looks wrong is not by itself evidence that the meter has drifted; the sample path is checked separately and its own record is filed with the loop paperwork rather than here.

## Notes the metrology team added

Reference solutions are themselves checked against their own schedule, and a reading taken outside the stated conditions would be repeated, so the team noted the temperature and the cell condition beside the reading. The cell was rinsed with purified water and blotted between the standard and the sample, and the meter was allowed to stabilise before each reading.

| Check note | Entry |
| --- | --- |
| Standard used | 0.01 mol/L KCl, nominal 1413 µS/cm at 25 °C |
| Temperature during the check | 24.7 °C |
| Temperature compensation | automatic, set to 25 °C |
| Cell condition | plates clean, no coating, constant free of cracks |
| Adjustment made | none |

## Where each figure comes from

The desk keeps a small index so that any figure in this note can be traced to the document that supplied it. The index is not a record of its own; it points at the certificate and the instrument logbook extract that sit behind the note, so that an auditor can move from a figure back to its page without searching the whole file.

| Figure | Source document | Kept where |
| --- | --- | --- |
| reference standard | certificate, methods and standards section | behind this note |
| calibration date and next due date | certificate, scheduling section | behind this note |
| as-found error and tolerance | certificate, readings section | behind this note |
| technician | certificate, signature block | signed original retained |

## Page 2 of 2

## Reading this note

A reviewer who opens this note is invited to compare the as-found error with the stated tolerance, using the rule in the appendix, and to treat the certificate as the document of record. The desk keeps an incomplete history visible, because a gap that has been smoothed away cannot later be investigated. The original signed file is kept behind the compiled copy so that any entry can be traced back to the metrology team.

The desk also files the previous check beside the current one, so a reviewer can see the direction of travel and not only the latest figure. Two checks in a row drifting the same way are worth a query even when each one sits inside the tolerance, because the pair says more about the meter than either figure alone. That history does not change the judgement of the check in this note, which is taken from this certificate alone and from the procedure below; the earlier sheets are there to be read, not to be averaged into this one.

## Appendix — Anselm Bio metrology desk procedure for reading this note

### A.1 Judging the check by the error against the tolerance

Compare the recorded as-found error with the stated tolerance on the certificate. A check whose recorded error is no larger in magnitude than the tolerance is recorded as an acceptable check. A check whose recorded error is larger in magnitude than the tolerance is recorded as a non-conforming check. A check that the certificate sets aside because the standard could not be verified is recorded as an undetermined check, whatever the recorded error. Where the certificate records neither an error nor a tolerance, the check is left undetermined.

| Certificate wording | Recorded judgement |
| --- | --- |
| error no larger in magnitude than the tolerance | acceptable check |
| error larger in magnitude than the tolerance | non-conforming check |
| standard could not be verified, check set aside | undetermined check |
| no error or no tolerance recorded | undetermined check |

### A.2 The comparison and the unit

The error and the tolerance are read in the unit the certificate states, and the error is expressed as a percentage of reading. The comparison is made on the printed figures exactly, at the precision printed, with no rounding and no guard band, and the magnitudes are compared without regard to sign.

### A.3 Interval and next due date

Where the certificate states a next due date directly, that date is used exactly as written. Where the certificate states an interval instead, the next due date is the calibration date advanced by that interval in whole months, keeping the day of the month; no other arithmetic is applied to it.

### A.4 Sources in this file

Each figure in the certificate summary is taken from the source named beside it, and the instrument logbook extract is the register entry for the same event. Where the certificate and the instrument logbook extract disagree, the certificate governs and the difference is queried with the metrology team.

### A.5 Unreadable entries

Where a printed entry on a scanned certificate cannot be read, the note transcribes that entry as unreadable rather than estimating it from the surrounding text. Readers who find an unreadable entry should ask the metrology desk for the original certificate.

Footnotes: (1) Conductivity readings are recorded as the team printed them, in the unit shown on the certificate. (2) The standard solution certificate is held by the metrology team and is not reproduced here.

End of note CAL-NOTE-2026-0455, page 2 of 2. Filed by the metrology desk, Building Q1.
"""

REF_NIST_HB = {
    "title": "NIST Office of Weights and Measures — Handbooks (Handbook 44, Handbook 159)",
    "url": "https://www.nist.gov/pml/owm/owm-products-and-services/publications-and-documentary-standards/handbooks",
    "borrowed": "Handbook 44's split between acceptance and maintenance tolerance, and the moisture-meter transfer method in Handbook 159, shape how the loss-on-drying band is read against the recorded deviation.",
}
REF_QUALITY = {
    "title": "How to Read & Interpret ISO/IEC 17025 Calibration Certificates (Quality Magazine)",
    "url": "https://www.qualitymag.com/articles/98235-how-to-read-and-interpret-iso-iec-17025-calibration-certificates",
    "borrowed": "The list of elements an ISO/IEC 17025 certificate must report, above all the as-found reading and the conformity decision, structures the summary tables of this packet.",
}
REF_211_160 = {
    "title": "21 CFR 211.160 — General requirements (laboratory controls)",
    "url": "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-C/part-211/subpart-D/section-211.160",
    "borrowed": "The rule that instruments not meeting established specifications shall not be used, and that a calibration programme name limits for accuracy, underlies the band rule in the appendix.",
}
REF_211_194 = {
    "title": "21 CFR 211.194 — Laboratory records",
    "url": "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-C/part-211/subpart-J/section-211.194",
    "borrowed": "The requirement that a laboratory record carry the signature of the performer and of a second reviewer frames the close-out and verification block.",
}
REF_ISO17025 = {
    "title": "ISO/IEC 17025:2017 — Testing and calibration laboratories",
    "url": "https://www.iso.org/standard/66912.html",
    "borrowed": "The view that conformity is stated only against a named decision rule, rather than as a bare verdict, informs the appendix procedure.",
}
REF_NIST_SOP = {
    "title": "NIST SOP 1 — Calibration Certificate Preparation (NISTIR 6969)",
    "url": "https://www.nist.gov/system/files/documents/2019/05/13/sop-1-calibration-certificate-preparation-20190506.pdf",
    "borrowed": "The ordered certificate elements (unique identifier, item identity, conditions, results with units, authoriser) shape the header and summary tables of this dossier.",
}


def field(value, source, confidence):
    return {"value": value, "source": source, "confidence": confidence}


CASES = [
    {
        "id": "calibration-0052",
        "queue": "calibration",
        "scenario_class": "real_fault",
        "scenario_tag": "wrong_part_number",
        "document": DOC52,
        "query": "Which asset tag does the calibration docket CAL-DK-2026-11407 belong to, and did the moisture analyzer stay inside its class band at that visit?",
        "trap": "The docket header prints the look-alike tag MA-3C-214 of the analyzer on the neighbouring bench, one character from the tag of record MA-3C-212 in the identification block, so the instrument must be read from the block and the appendix rule.",
        "references": [REF_NIST_HB, REF_QUALITY, REF_211_160],
        "gold": {
            "asset_id": field("MA-3C-212", "| Asset label on the analyzer | MA-3C-212 |", 0.75),
            "instrument": field("Kern DBS 60-3 loss-on-drying moisture analyzer",
                                "| Instrument | Kern DBS 60-3 loss-on-drying moisture analyzer |", 0.97),
            "standard": field("OIML M1 20 g weight, certificate 88217-2025",
                              "| Reference standard | OIML M1 20 g weight, certificate 88217-2025 |", 0.97),
            "calibration_date": field("2026-07-14", "| Calibration date | 2026-07-14 |", 0.97),
            "due_date": field("2027-07-13", "| Next due | 2027-07-13 |", 0.97),
            "as_found_error": field(0.015, "| Mid | 10 g | 0.015 g | as per class band |", 0.97),
            "tolerance": field(0.02, "The band for the class is plus or minus 0.020 g, and every point was taken with the reference mass placed centrally", 0.97),
            "result": field("pass",
                            "The largest figure is 0.015 g at the ten-gram point. The band for the class is plus or minus 0.020 g", 0.85),
            "technician": field("Ilse Brandner", "| Technician | Ilse Brandner |", 0.97),
        },
    },
    {
        "id": "calibration-0053",
        "queue": "calibration",
        "scenario_class": "clean",
        "scenario_tag": "clean_multipage",
        "document": DOC53,
        "query": "From this three-page dossier for the chamber A1 shelf sensor, give the asset tag and instrument, the reference probe, the calibration and next due dates, the as-found error against the band, the judgement the procedure yields, and the technician.",
        "trap": "The dossier runs to three pages with the readings on one leaf and the scheduling on another, and the judgement of the check is never printed, so the reader must take the error and the band exactly as written and apply the appendix rule.",
        "references": [REF_NIST_SOP, REF_211_194, REF_ISO17025],
        "gold": {
            "asset_id": field("LYO-A1-SH2-PT1", "| Asset tag | LYO-A1-SH2-PT1 |", 0.97),
            "instrument": field("Shelf temperature sensor, Pt100 resistance thermometer",
                                "| Instrument | Shelf temperature sensor, Pt100 resistance thermometer |", 0.97),
            "standard": field("Calibrated reference Pt100 probe, certificate T-2025-3081",
                              "| Reference standard | Calibrated reference Pt100 probe, certificate T-2025-3081 |", 0.97),
            "calibration_date": field("2026-06-03", "| Calibration date | 2026-06-03 |", 0.97),
            "due_date": field("2026-12-03", "| Next due | 2026-12-03 |", 0.97),
            "as_found_error": field(0.3, "| -40 °C | 0.3 °C | as per class band |", 0.97),
            "tolerance": field(0.5, "The band for this sensor is plus or minus 0.5 °C, and every point was held until the bath was stable", 0.97),
            "result": field("pass",
                            "The largest figure is 0.3 °C at the minus-forty-degree setpoint. The band for this sensor is plus or minus 0.5 °C", 0.85),
            "technician": field("Erik Sandvik", "| Technician | Erik Sandvik |", 0.97),
        },
    },
    {
        "id": "calibration-0054",
        "queue": "calibration",
        "scenario_class": "clean",
        "scenario_tag": "clean_narrative",
        "document": DOC54,
        "query": "Reading this metrology note for the purified-water conductivity meter, report the asset tag and instrument, the reference standard, the calibration and next due dates, the as-found error against the tolerance, the judgement the desk procedure yields, and the technician.",
        "trap": "The note is written as narrative prose with the figures buried in a summary table, and the judgement is left to the appendix, so a skim reader may treat a completed check as an acceptable one without comparing the error with the tolerance.",
        "references": [REF_QUALITY, REF_NIST_HB, REF_211_160],
        "gold": {
            "asset_id": field("CM-2A-019", "| Asset tag | CM-2A-019 |", 0.97),
            "instrument": field("Benchtop conductivity meter", "| Instrument | Benchtop conductivity meter |", 0.97),
            "standard": field("certified 0.01 mol/L KCl standard, certificate C-2026-0455",
                              "| Reference standard | certified 0.01 mol/L KCl standard, certificate C-2026-0455 |", 0.97),
            "calibration_date": field("2026-04-27", "| Calibration date | 2026-04-27 |", 0.97),
            "due_date": field("2027-04-26", "| Next due date | 2027-04-26 |", 0.97),
            "as_found_error": field(0.5, "| As-found error | 0.5 percent of reading |", 0.97),
            "tolerance": field(2.0, "| Stated tolerance | 2.0 percent of reading |", 0.97),
            "result": field("pass",
                            "The reading was 0.5 percent of reading and the tolerance is 2.0 percent of reading", 0.85),
            "technician": field("Petra Halvorsen", "| Technician | Petra Halvorsen |", 0.97),
        },
    },
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for c in CASES:
        p = os.path.join(OUT, c["id"] + ".json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(c, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print(c["id"], len(c["document"].split()), "words ->", p)


if __name__ == "__main__":
    main()
