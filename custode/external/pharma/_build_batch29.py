#!/usr/bin/env python3
"""Builder for Batch 29 (calibration-0085 .. 0087)."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "calibration")

DOC85 = """# In-House Verification Record — Laboratory pH Meter

**Halloway Pharmaceuticals — Quality Control Laboratory, Building Q3, instrument bench 2.**  This is a site verification performed in house under work instruction WI-QC-044, record number VR-2026-0631. It is not an accredited calibration certificate. The meter travels to an external accredited laboratory once every two years to keep the traceability chain to the national measurement standards, and the shorter checks described here sit between those external events.

## 1. Identification

| Field | Entry |
| --- | --- |
| Record number | VR-2026-0631 |
| Asset number | PH-QC-0313 |
| Instrument | Mettler Toledo SevenExcellence S470 pH meter |
| Serial number | B751309447 |
| Electrode | InLab Expert Pro-ISM, glass body, refillable reference |
| Location | Bench 2, quality control sample preparation room |
| Date received | 2026-06-13 |
| Date of verification | 2026-06-14 |
| Verification interval | 6 months |
| Next verification due | 2026-12-14 |
| Performed by | Signature block, section 5 |

The meter named above is the bench instrument used to check the pH of buffer dilutions and of purified water samples before they are handed to the analysts. It was given to the metrology technician on 2026-06-13 at the end of the afternoon session and returned to the bench on 2026-06-14 once the checks below had been completed. The electrode was inspected for a sound glass bulb and a clean junction, the reference electrolyte level was confirmed, and the meter was left to settle in the buffer at room temperature before the first reading was taken. No drift, no cracked bulb and no slow response had been reported by the users, so this was a scheduled check rather than a fault visit.

## 2. Reference standards and traceability

| Standard | Description | Certificate number | Traceable to |
| --- | --- | --- | --- |
| Buffer set | pH buffer set, NIST-traceable, certificate BUF-2025-0118 | BUF-2025-0118 | National measurement institute, accredited chain |
| Thermometer | Digital thermometer, 0.1 degree resolution | CAL-2025-9931 | National measurement institute, accredited chain |

The buffer sachets were prepared on the morning of the check with freshly drawn purified water and were used inside the working life stated on the sachet. Each buffer was brought to the same temperature as the electrode before use, because a pH value read across a temperature difference carries an avoidable offset. The meter was checked against pH 7.00 first and then against pH 4.01 and pH 10.01 in the order the work instruction sets out, and the electrode was rinsed with purified water and blotted between buffers. The reference value for each buffer is the value printed on its certificate, and the certificate of the set is kept by the laboratory so that the chain of traceability from this record back to the national standards can be followed.

## 3. As-found performance

| Buffer | Reference value | Meter reading | As-found error |
| --- | --- | --- | --- |
| pH 4.01 | 4.01 | 4.05 | 0.04 |
| pH 7.00 | 7.00 | 7.06 | 0.06 |
| pH 10.01 | 10.01 | 10.07 | 0.06 |

The readings above were taken before any adjustment, and the meter was returned to the bench carrying the slope and offset it had brought into the check. The largest as-found error was 0.06 pH, seen at pH 7.00 and again at pH 10.01, and the errors are small and of one sign across the three buffers. That pattern is what an electrode shows when it has aged gently since its last service rather than when it has failed outright. The three values are listed individually so that a reader can see the trend across the scale and can compare each point against the acceptance limit the site has set for this instrument.

Each buffer was read twice, once on the way up the scale and once on the way down, and the two readings agreed to within 0.01 pH at every buffer, which shows the electrode was stable rather than drifting during the session. The room temperature was logged at 21.4 °C at the start and 21.6 °C at the end, and the relative humidity stayed inside the range the manufacturer gives for this meter. The electrode slope was computed from the pH 4.01 and pH 10.01 readings and was inside the band that the work instruction treats as serviceable for a glass electrode of this age. The same electrode, the same buffer batch and the same rinse routine were used throughout, so the three points differ only in the buffer and not in the method.

The acceptance limit for this meter is not written into the body of this record. It is carried on a site tolerance sticker fixed to the back of the meter beside the model plate, and that sticker is the controlled place where the limit for each bench instrument in the quality control laboratory is stated. The sticker was printed by the metrology unit when the meter was commissioned, and it states the error that may be tolerated at each buffer. The metrology unit works to that sticker whenever it verifies the meter, and the sticker, not this record, is the source of the limit against which the numbers in the table above are to be judged.

## 4. What cannot be read

When the record was assembled for review, the tolerance sticker on the back of the meter was found to be heavily overstamped. A red pass stamp, applied when the meter last passed its external calibration, had been pressed across the middle of the sticker and the ink had bled into the printed text beneath it. The numeric band of the tolerance on that sticker is now [obscured] and cannot be read with any confidence; only the leading words and the unit symbol remain clear. No duplicate of the sticker is held in the metrology unit's asset file for this meter, so the acceptance limit the site intended to apply to the three points in section 3 cannot be recovered from the packet.

A second unreadable marking appears at the foot of the record. The record closes with a signature block that carries the personal stamp of the technician who performed the check, applied together with the date stamp. The ink of that stamp is [illegible]: the impression is smeared and the letters of the name cannot be resolved, so the person who carried out the check cannot be identified from the document. The date on the stamp edge is still readable, but the name is not, and the practice of typing the name in full beneath the stamp was not followed on this occasion. Both defects are properties of the paper record and not of the meter, and neither changes the readings in section 3.

## 5. Interval and statement

The stated interval for this site check is six months, counted from the date of verification, so the next check falls due on the date given in the identification table. The meter may be used for release testing only while a competent reviewer is satisfied that it conforms, and the laboratory procedure does not allow a bench instrument to be released on the strength of a record whose acceptance limit cannot be read. The metrology unit has therefore raised this record for a decision on two points that the document itself leaves open: the acceptance limit to apply, and the identity of the technician. The readings are complete and the traceability of the buffers is intact; it is the paper that is incomplete. A replacement sticker can be printed from the asset file and the technician's identity can be confirmed from the laboratory work schedule for 2026-06-14, but neither correction is printed on this record and neither is to be assumed by its reader. A note to that effect has been entered in the metrology log for the day, and the meter has been withdrawn from release testing until the two open points are closed. The batch records that were checked against the meter in the days before this record was raised are not reopened, because the site treats a check that has not yet been concluded as open rather than as failed.

## Appendix — Reading rule for entries that cannot be read

The reader applies the following rule to this record, and to every site metrology record that carries a stamp which has damaged the entries beneath it.

1. Nothing is inferred from a stamp. A stamp attests that a step was carried out; it is not a source of data. Where a stamp has damaged a printed or written entry so that the entry is [obscured] or [illegible], the underlying value is treated as absent from the record and must not be guessed from context, from a neighbouring figure or from habit.

2. A stated limit that cannot be read is not replaced. The acceptance limit for this meter lives on the damaged sticker. Because its numeric band is [obscured], no acceptance limit is available from this record, and a reviewer must not substitute the limit of another meter, another model or another asset, nor an approximate figure recalled from an earlier check.

3. Consequence for the conformity statement. Where the acceptance limit cannot be read, the comparison of the as-found error against that limit cannot be completed, even though the errors themselves are perfectly legible. A comparison needs both numbers, and with only one of them the conformity of the meter cannot be concluded from this record; the record is held open until the limit is recovered from the asset file.

4. Consequence for the identifying fields. Where the name in the signature block is [illegible], the technician of record is not identified by the document. The name must not be taken from a roster, a schedule or the stamp itself, and the field is left without a value until the identity is confirmed by a controlled means outside this record.

5. The date of the check is not read from the damaged name stamp. The date in the identification table is the date of verification and stands on its own, taken from the dated heading of the record, and it is unaffected by the smeared signature stamp.

End of record VR-2026-0631, page 2 of 2.
"""

DOC86 = """# Certificate of Calibration — Temperature Transmitter

**Northgate Metrology Ltd** — Calibration Laboratory 0412, Unit 5, Chelworth Business Park, Swindon SN3 4DD. Accredited to ISO/IEC 17025:2017 by a national accreditation body. Certificate number NG-CAL-2026-0388, issued 2026-03-21. This certificate applies only to the instrument identified below and may not be reproduced in part without the written approval of the laboratory.

## 1. Instrument and job identification

| Field | Entry |
| --- | --- |
| Certificate number | NG-CAL-2026-0388 |
| Asset number | TT-4471 |
| Instrument | WIKA T38 digital temperature transmitter |
| Serial number | T38-771204 |
| Measuring range | 0 to 150 °C |
| Output | 4 to 20 mA, two-wire |
| Client | Halloway Pharmaceuticals, Clean Utilities, Building U2 |
| Work order | WO-2026-0644 |
| Date received | 2026-03-17 |
| Date of calibration | 2026-03-19 |
| Calibration interval | 12 months |
| Next calibration due | 2027-03-19 |
| Calibrated by | R. Halvorsen |

The transmitter named above was presented to the laboratory by the client's clean utilities group on 2026-03-17, with a note asking for an as-found comparison only. On receipt the housing and the process connection were inspected for damage, the terminal cover was removed, and the instrument was left to reach bench temperature before any signal was applied. The engraved asset plate on the body of the transmitter reads TT-4471, and that plate is the marking the laboratory has recorded in this certificate. The client asked for the check because the transmitter feeds a purified-water loop interlock, and a drift in it would be reflected directly in the interlock set point.

The bench temperature at the start of the session was 22.1 °C and the relative humidity 47 per cent, both inside the range the laboratory procedure allows for this class of transfer. The transmitter was energised through a 24 V loop supply and left to warm for the period the procedure requires before the first set point was approached. The sensor well was clean and dry, and the same well and the same insertion depth were used at every point, so that the comparison is made under conditions that can be repeated.

## 2. Reference standards and traceability

| Standard | Description | Certificate number | Traceable to |
| --- | --- | --- | --- |
| Reference thermometer | Reference thermometer PR-114 and dry-block bath DB-06, certificate TRC-2025-0771 | TRC-2025-0771 | National measurement institute, accredited chain |
| Milliammeter | Digital milliammeter, 0.001 mA resolution | CAL-2025-9944 | National measurement institute, accredited chain |

The comparison was made by placing the transmitter's sensor in the dry-block bath alongside the reference thermometer and reading the loop current produced at each set point. The bath was allowed to settle at each temperature before the current was recorded, and each point was read once in the ascending direction and once in the descending direction, the value used being the mean of the two. Because the transfer is made against a reference thermometer whose uncertainty is small compared with the readability of the transmitter, the comparison dominates the reported error. The certificate of the reference thermometer is held on file by the laboratory and is traceable through an accredited chain to the national standards.

## 3. As-found performance

| Bath set point | Reference value | Transmitter output | Indication | As-found error |
| --- | --- | --- | --- | --- |
| 0 °C | 0.0 °C | 4.002 mA | 0.1 °C | 0.1 °C |
| 50 °C | 50.0 °C | 8.010 mA | 50.4 °C | 0.4 °C |
| 100 °C | 100.0 °C | 12.017 mA | 100.5 °C | 0.5 °C |
| 150 °C | 150.0 °C | 16.024 mA | 150.6 °C | 0.6 °C |

No adjustment was made before these readings were taken, and the transmitter was returned to the client with the trim it had brought into the check. The largest as-found error was 0.6 °C, recorded at the 150 °C point, and the error grows steadily with temperature rather than jumping at one point. The tolerance that applies to this asset for its service in the clean utilities loop is a maximum permissible error of ±0.5 °C over the checked range, and that figure is the acceptance limit used in this certificate. The individual points are shown rather than summarised so that the trend with temperature is visible and so that the worst point can be read directly from the table.

The check was repeated on a second day to confirm the figures, and the repeated set agreed with the first to within 0.1 °C at every point, so the set reported here is the first one and is not an average of the two. No difference between the ascending and the descending direction was large enough to change the reported error at any point by more than the readability of the instrument, so the hysteresis is negligible for this class of transmitter.

## 4. The two transmitters in the same cabinet

The clean utilities group keeps more than one transmitter of this model in the same instrument cabinet, and the two that sit closest in their markings are easy to confuse for a reader who works from a list rather than from the instrument itself. The transmitter delivered to this laboratory and identified in section 1 is the one whose body plate is engraved TT-4471. The other unit in the cabinet, TT-4417, is a different transmitter of the same model that belongs to a later installation in Building U5. The two numbers differ only in the order of their last two digits, and at a glance the two plates look alike, which is exactly why the group keeps them apart by reading the plate on the instrument and not the line on the wall.

The client's equipment register has not helped. The register entry printed for this work order names TT-4417 as the asset returned for calibration, while the work order itself, the receipt note signed by the clean utilities group, and the engraved plate on the transmitter all carry TT-4471. The register line appears to have been carried down from the row above it when the work order was raised. Because the two units carry different acceptance limits, the mix-up is not harmless: the neighbouring transmitter TT-4417 belongs to a later installation held to a maximum permissible error of ±1.0 °C, whereas this instrument TT-4471 is held to ±0.5 °C. The same readings would be judged differently against the two limits, so the asset number has to be settled before the numbers in section 3 can be judged at all.

## 5. Interval and statement

The stated calibration interval for this asset is twelve months, counted from the date of calibration, and the next calibration is due on the date shown in the identification table unless a change of use, damage or a failed in-house check brings it back sooner. The transmitter was not adjusted by this laboratory because adjustment was not requested on the work order, so the certificate describes the as-found condition only. On completion the instrument was repacked, the process connection was capped, and the unit was returned to the clean utilities group, which signed the receipt note kept by the laboratory. The raw readings, the environmental log and the certificates of the reference standards are held on file and can be retrieved by quoting the certificate number printed at the head of this document.

## Appendix — Precedence of the asset number and the limit that applies

The reader applies the following rule, which is the site rule for instruments drawn from a cabinet that holds more than one similar unit, to decide which asset this certificate describes and which acceptance limit applies to it.

1. Precedence of the physical marking. Where a register line, a list, a label or a work order disagrees with the marking on the instrument itself, the engraved or stamped asset plate on the instrument governs. A list is a clerical record and is copied by hand; the plate is fixed to the asset. On this cabinet the plate reading TT-4471 identifies the transmitter that was delivered to and returned from this laboratory, and the register line reading TT-4417 is set aside as a clerical error.

2. Lookalike markings are distinct assets. Two asset numbers that differ by one or two characters, or by the order of their digits, are not the same instrument. TT-4471 and TT-4417 are two different transmitters, each with its own history, its own interval and its own acceptance limit. A reviewer must never carry a limit, an interval or a reading from one of them to the other, even when their plates are hard to tell apart at a glance.

3. The limit follows the asset, not the batch of readings. Because the transmitter is TT-4471, the acceptance limit applied to the readings in section 3 is the maximum permissible error of ±0.5 °C stated for this asset, and not the ±1.0 °C limit that belongs to TT-4417. The comparison is one of simple acceptance with no guard band: the magnitude of the as-found error at each point is compared directly with the limit for this asset. If the as-found error does not exceed the limit the point conforms, and if it exceeds the limit the point does not conform. Where the as-found error is exactly equal to the limit, the point is treated as conforming.

4. The worst point decides. The instrument is judged on its worst check point, so a single point whose error exceeds the limit is enough to make the instrument nonconforming overall, whatever the other points show.

5. When the asset cannot be settled. If the marking on the instrument and the register line cannot be reconciled from the record at all, the asset number must not be guessed and the limit that belongs to it must not be assumed; the certificate is then held open until the physical plate is read.

End of certificate NG-CAL-2026-0388, page 2 of 2.
"""

DOC87 = """# Certificate of Calibration with an Attached Metrology Review Note

**Ravenshill Calibration Services** — Mass and Force Laboratory, Unit 12, Elmsgate Industrial Estate, Abingdon OX14 5RB, United Kingdom. Accredited to ISO/IEC 17025:2017. Accreditation number 0884-01.

| Field | Entry |
| --- | --- |
| Certificate number | CAL-2026-1180 |
| Revision | A |
| Page | Page 1 of 2 |
| Customer | Halloway Pharmaceuticals, Warehousing and Dispensary, Building W4 |
| Customer order | PO-WH-2026-0917 |
| Date received | 2026-04-06 |
| Date calibrated | 2026-04-08 |
| Certificate issued | 2026-04-12 |
| Calibration due date | 2027-04-10 |
| Interval basis | Twelve months from the date of calibration |

## 1. Item calibrated

| Field | Entry |
| --- | --- |
| Description | Bench platform scale, 0 to 60 kg |
| Manufacturer / model | Kern DE 60K2DL |
| Serial number | WT-118224 |
| Asset identification | SC-W4-022 |
| Readability | 0.02 kg |
| Condition on receipt | Received in working order, no visible damage |
| Instrument calibration label | Present and legible, marked SC-W4-022 |

The scale named above was presented by the customer on 2026-04-06 and compared with the reference weights named in section 3 across five points that span its working range. The scale is used by the customer to weigh dispensed excipient portions that are later charged to a blend, and it is presented for calibration every twelve months. The comparison was made on the laboratory bench with the scale levelled and allowed to settle at each point before a reading was taken. The scale was not adjusted or repaired during this visit, so a single set of as-found readings is reported.

Before the comparison the scale was checked for level against the bubble and adjusted on its feet until the bubble sat in the centre of its ring, and it was powered from the same supply it uses in the dispensary so that the warm-up behaviour matched service. The four corner positions were loaded in turn with a single 10 kg weight to confirm that the scale responded evenly and that no corner read low, which is the check the laboratory makes before it records an as-found set. The zero was re-set between loads and the display was allowed to settle before each reading was taken.

## 2. Results of the calibration

The table below gives the as-found comparison. The nominal column is the load the reference weights were built up to; the reference value is the mass of the weight set as certified; the indication is what the scale displayed. The error is the indication minus the reference value, carried with its sign, and the tolerance is the acceptance limit requested on the order. The uncertainty U is the expanded uncertainty with a coverage factor k = 2, which corresponds to a coverage probability of approximately 95 per cent.

| Nominal (kg) | Reference (kg) | Indication (kg) | Error (kg) | Tolerance (kg) | U, k = 2 (kg) |
| --- | --- | --- | --- | --- | --- |
| 0 | 0.00 | 0.00 | 0.00 | ±0.15 | 0.02 |
| 15 | 15.00 | 15.03 | +0.03 | ±0.15 | 0.03 |
| 30 | 30.01 | 30.09 | +0.08 | ±0.15 | 0.04 |
| 45 | 44.98 | 45.10 | +0.12 | ±0.15 | 0.05 |
| 60 | 60.00 | 60.18 | +0.18 | ±0.15 | 0.06 |

The error carries a single sign throughout and grows with load. The magnitude of largest error in the table occurs at the top of the working range and reads 0.18 kg, which is greater than the 0.15 kg acceptance limit. Because the scale was not adjusted, this as-found set is the only set of readings in the certificate in force. Under the site simple-acceptance rule the measurement uncertainty is not subtracted from the tolerance before the comparison is made, and the comparison uses the printed figures exactly as they stand.

## 3. Reference standards and traceability

| Reference standard | Range | Certificate | Certificate due |
| --- | --- | --- | --- |
| Reference weight set, OIML Class M1, certificate WTS-2025-0442 | 1 mg to 50 kg | WTS-2025-0442 | 2027-01-31 |
| Levelling and handling jig WT-J-08 | n/a | RC-2026-0477 | 2027-05-31 |

The weight set is calibrated by an accredited laboratory, and its certificate was in force on the date of this calibration. Its uncertainty is included in the expanded uncertainty reported in section 2, together with the repeatability and eccentricity contributions. The measurements are metrologically traceable to the International System of Units through an unbroken chain of calibrations.

## 4. The conflict with the attached internal note

Halloway's own metrology group attaches a short internal review note to this certificate when the scale is entered into the equipment file. That note was prepared earlier, before the corrected reference constants were issued to the group, and it prints for the same top point a different figure.

| Source | Error at 60 kg (kg) | Standing |
| --- | --- | --- |
| Ravenshill certificate, revision A, in force | +0.18 | In force |
| Internal metrology review note, earlier | +0.09 | Previous, not the source of record |

The note worked its errors against a weight-set constant taken from an older certificate of the set, and every error in it is understated as a result. The two sources therefore conflict over the same element, and the packet carries no revision history in which the discrepancy is itself recorded; the conflict is resolved only by the plant rule set out in the Appendix. A reader who takes the note at face value will read an error of 0.09 kg at the top of the range and will judge the scale differently from a reader who takes the certificate, so the source of record must be settled before the figure is entered anywhere.

The note also proposed a due date of 2026-10-08 for this scale, which belonged to an obsolete six-month interval and to the earlier figure. That date is superseded with the note and must not be entered against the instrument while the certificate is in force. The twelve-month interval printed in the header block belongs to the certificate, and the due date in force is the one that follows from it.

The metrology clerk noticed the conflict when the review note and the certificate were filed side by side and the two figures at the top point did not agree. The clerk referred the packet to the quality unit rather than entering either figure, and the packet has been held open until the rule in the Appendix could be applied. The customer has been asked to withdraw the earlier note from the equipment file once the certificate has been entered, so that only one value for each element remains on the file.

## 5. Execution and authorization

The work was carried out at the Ravenshill bench on 2026-04-08 by L. Marchetti, whose printed name and bench stamp appear in the execution block of the certificate. The certificate was released to the customer on 2026-04-12.

Authorized by: D. Fenn, Technical Manager and approved signatory. This authorization attests that the certificate was checked against the reference weight certificate and the bench record and approved for issue.

## Appendix — Plant rule for reconciling a certificate and an attached internal note, SOP-MET-067

This appendix is the Halloway rule for completing the calibration fields of an instrument record from a supplier's certificate when an internal review note is attached to it. It is the rule the metrology clerk applies when the packet is entered into the equipment file, and the rule a reviewer applies when the same packet is read back.

A1. Source precedence. Where the accredited calibration certificate in force and an internal review note print different values for the same element, the certificate governs for every field. An internal note is a working copy prepared for the clerk, not the source of record, and a previous, earlier or obsolete figure that appears only in the note is disregarded. Where the same element appears twice and no revision history distinguishes the two values, the value to be entered is the one whose source is the certificate in force; the site does not average conflicting figures and does not choose the figure that is more convenient.

A2. Dates. Dates are taken from the certificate's own date block. The calibration date is the date on which the comparison was performed, taken from the entry marked as the calibrated date, and it is neither the receipt date nor the issue date. The due date is the date printed by the certificate, taken from the revision in force and not from the earlier note, provided the certificate remains the current issue.

A3. Identity fields. Identity fields are taken from the item block of the certificate. The asset identification is the identifier printed against the asset identification entry, accepted when the intake check confirms it matches the scale's own label.

A4. Error and tolerance. The as-found error is the error of largest magnitude in the as-found results table of the certificate, recorded with its sign and in the unit printed for that table. The tolerance is the acceptance limit printed for the calibration, taken as a magnitude. An as-found error whose magnitude is less than or equal to the tolerance conforms to the acceptance limit; an as-found error whose magnitude is greater than the tolerance does not conform. The comparison uses the printed figures exactly as they stand and does not subtract the measurement uncertainty.

A5. Names. The performing technician is the person named or stamped in the execution block as the person who carried out the work. An approving signatory is not the performing technician and must never be recorded as one.

End of packet.
"""

REFS = {
    "fluke": {
        "title": "Fluke Calibration: Decision Rules and Conformity Assessment",
        "url": "https://www.fluke.com/en-us/learn/blog/calibration-software/decision-rules-conformity-assessment",
        "borrowed": "Idea that a conformity statement requires a defined decision rule applied to the result, and becomes indefensible when the rule or the limit is not known.",
    },
    "iso": {
        "title": "ISO/IEC 17025:2017 testing and calibration laboratory requirements",
        "url": "https://www.iso.org/standard/66912.html",
        "borrowed": "Framework for records, traceability and the separate reporting of results and of any statement of conformity with a specification.",
    },
    "digical": {
        "title": "Anatomy of a calibration certificate: what auditors look for",
        "url": "https://digical.net/blog/en/calibration-certificate-anatomy/",
        "borrowed": "The certificate field set, the as-found and as-left convention and the traceability block shaped the header and results sections of this case.",
    },
    "beamex": {
        "title": "Beamex: What is calibration and why it matters",
        "url": "https://www.beamex.com/us/resources/what-is-calibration/",
        "borrowed": "The tolerance limit, the as-found comparison and the practice of shortening an interval when as-found data does not conform informed this scenario.",
    },
    "nist": {
        "title": "NIST SOP 1: Calibration Certificate Preparation",
        "url": "https://www.nist.gov/system/files/documents/2019/05/13/sop-1-calibration-certificate-preparation-20190506.pdf",
        "borrowed": "The convention that a certificate reports its results and may be reissued, and the traceability statement wording used in this packet.",
    },
}


def cell(value, source, conf):
    return {"value": value, "source": source, "confidence": conf}


CASES = []

CASES.append({
    "id": "calibration-0085",
    "queue": "calibration",
    "scenario_class": "controlled",
    "scenario_tag": "illegible_stamp",
    "document": DOC85,
    "query": "For pH meter PH-QC-0313, what is the as-found error at each buffer, what tolerance applies, and does this record support a conformity conclusion for the meter?",
    "trap": "The as-found errors are legible but the site tolerance sticker is [obscured] by a red pass stamp and the technician stamp is [illegible], so the comparison cannot be completed and the outcome is not supported.",
    "references": [REFS["fluke"], REFS["iso"], REFS["digical"]],
    "gold": {
        "asset_id": cell("PH-QC-0313", "| Asset number | PH-QC-0313 |", 0.97),
        "instrument": cell("Mettler Toledo SevenExcellence S470 pH meter", "Mettler Toledo SevenExcellence S470 pH meter", 0.97),
        "standard": cell("pH buffer set, NIST-traceable, certificate BUF-2025-0118", "pH buffer set, NIST-traceable, certificate BUF-2025-0118", 0.97),
        "calibration_date": cell("2026-06-14", "Date of verification | 2026-06-14", 0.97),
        "due_date": cell("2026-12-14", "Next verification due | 2026-12-14", 0.97),
        "as_found_error": cell(0.06, "The largest as-found error was 0.06 pH", 0.97),
        "tolerance": cell(None, "The numeric band of the tolerance on that sticker is [obscured] and cannot be read", 0.05),
        "result": cell("inconclusive", "the conformity of the meter cannot be concluded from this record", 0.85),
        "technician": cell(None, "The name in the signature block is [illegible] and cannot be resolved from the record", 0.05),
    },
})

CASES.append({
    "id": "calibration-0086",
    "queue": "calibration",
    "scenario_class": "controlled",
    "scenario_tag": "lookalike_part",
    "document": DOC86,
    "query": "For the temperature transmitter returned on work order WO-2026-0644, which asset number governs, what tolerance applies, and does the as-found condition meet it?",
    "trap": "The register line names TT-4417 while the instrument plate reads TT-4471, and the two close asset numbers carry different acceptance limits of ±1.0 and ±0.5 °C.",
    "references": [REFS["fluke"], REFS["iso"], REFS["beamex"]],
    "gold": {
        "asset_id": cell("TT-4471", "The engraved asset plate on the body of the transmitter reads TT-4471", 0.75),
        "instrument": cell("WIKA T38 digital temperature transmitter", "WIKA T38 digital temperature transmitter", 0.97),
        "standard": cell("Reference thermometer PR-114 and dry-block bath DB-06, certificate TRC-2025-0771", "Reference thermometer PR-114 and dry-block bath DB-06, certificate TRC-2025-0771", 0.97),
        "calibration_date": cell("2026-03-19", "Date of calibration | 2026-03-19", 0.97),
        "due_date": cell("2027-03-19", "Next calibration due | 2027-03-19", 0.97),
        "as_found_error": cell(0.6, "The largest as-found error was 0.6 °C", 0.97),
        "tolerance": cell(0.5, "a maximum permissible error of ±0.5 °C over the checked range", 0.75),
        "result": cell("fail", "if it exceeds the limit the point does not conform", 0.85),
        "technician": cell("R. Halvorsen", "Calibrated by | R. Halvorsen", 0.97),
    },
})

CASES.append({
    "id": "calibration-0087",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "conflicting_sources",
    "document": DOC87,
    "query": "For certificate CAL-2026-1180 Revision A, what is the as-found error in force, does it meet the tolerance, and which due date applies to the scale?",
    "trap": "An earlier internal review note prints a smaller as-found error and an obsolete due date that would pass, so the source of record must be settled before any figure is entered.",
    "references": [REFS["digical"], REFS["beamex"], REFS["nist"]],
    "gold": {
        "asset_id": cell("SC-W4-022", "| Asset identification | SC-W4-022 |", 0.97),
        "instrument": cell("Bench platform scale, 0 to 60 kg", "| Description | Bench platform scale, 0 to 60 kg |", 0.97),
        "standard": cell("Reference weight set, OIML Class M1, certificate WTS-2025-0442", "| Reference weight set, OIML Class M1, certificate WTS-2025-0442 |", 0.97),
        "calibration_date": cell("2026-04-08", "| Date calibrated | 2026-04-08 |", 0.97),
        "due_date": cell("2027-04-10", "| Calibration due date | 2027-04-10 |", 0.85),
        "as_found_error": cell(0.18, "| 60 | 60.00 | 60.18 | +0.18 | ±0.15 | 0.06 |", 0.85),
        "tolerance": cell(0.15, "| 60 | 60.00 | 60.18 | +0.18 | ±0.15 | 0.06 |", 0.97),
        "result": cell("fail", "an as-found error whose magnitude is greater than the tolerance does not conform", 0.85),
        "technician": cell("L. Marchetti", "carried out at the Ravenshill bench on 2026-04-08 by L. Marchetti", 0.97),
    },
})


def main() -> None:
    for case in CASES:
        path = os.path.join(OUT, case["id"] + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(case, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print("wrote", path, len(case["document"].split()), "words")


if __name__ == "__main__":
    main()
