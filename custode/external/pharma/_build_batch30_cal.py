#!/usr/bin/env python3
"""Builder for the Batch 30 calibration cases (calibration-0088 .. 0090)."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

DOC88 = """# Meridian Biopharma - Pressure Instrument Calibration Certificate Extract

Meridian Biopharma Ltd, Engineering Metrology, Utilities Block U2, Room U2-06
Document No.: CAL-CERT-2026-1432 | Certificate revision: 01 | Page 1 of 3
Instrument file: PG-U2-044 | Extract assembled for planning review: 2026-10-02
The signed certificate is retained in the metrology archive under the same number.

## 1. Certificate cover block

| Element | Entry as printed on the cover |
| --- | --- |
| Asset ID | PG-U2-044 |
| Instrument | WIKA CPG1500 precision digital pressure gauge, 0 to 250 bar |
| Manufacturer serial | 12884076 |
| Location | Utilities Block U2, high-pressure manifold |
| Reference standard | Deadweight tester, certificate DW-2025-0912 |
| Calibration date | 2026-09-15 |
| Next due | 2027-09-14 |
| Technician | R. Lindqvist |
| Work instruction | WI-CAL-142 (in force) |

The cover block repeats the identification printed on the signed certificate and was
transcribed when this extract was assembled for a planning review. The gauge is a precision
digital instrument used to check the pressure of the high-pressure manifold that feeds the
clean-steam generator, and it reads directly in bar. It is scheduled on an annual cycle, so
the next due date carried on the cover is one year less one day after the calibration date.
The cover also names the deadweight tester that furnished the reference pressure; the
tester's own certificate is kept with the file and was current on the day the work was done.
The work instruction named on the cover was the version in force at the time of the visit
and no later version has been issued against this instrument.

## 2. The instrument and the reason for the visit

The gauge had been in service on the manifold since its previous calibration and had
recorded no fault or alarm between visits. It is a digital instrument with a four-and-a-half
digit display and a moulded case, and it is carried to the manifold rather than mounted, so
the technician takes the reference pressure to the instrument instead of removing it. The
visit of 2026-09-15 was a routine annual calibration, not a fault call, and the instrument
was in its normal operating condition when the work began. The deadweight tester used as
the reference was set up on a bench beside the manifold, allowed to reach room temperature,
and levelled before any pressure was applied. The technician recorded the ambient
temperature at the start and the end of the run, and the two figures differed by less than
half a degree.

## 3. Test points on the operative sheet 2

The measurements below are the ones the technician entered on the field copy of sheet 2 and
signed at the foot of the table. Each row sets the applied pressure from the deadweight
tester against the pressure the gauge indicated, and the deviation is written as a
percentage of the instrument span. The permitted band printed with the field table is the
one this plant applies to the instrument.

| Applied pressure | Gauge indication | As-found deviation |
| --- | --- | --- |
| 0 bar | 0.00 bar | 0.00 % of span |
| 50 bar | 49.96 bar | 0.04 % of span |
| 100 bar | 99.86 bar | 0.09 % of span |
| 150 bar | 149.62 bar | 0.13 % of span |
| 200 bar | 199.94 bar | 0.18 % of span |
| 250 bar | 249.58 bar | 0.16 % of span |

| Item | Value printed with the field table |
| --- | --- |
| Permitted band | +-0.25 % of span on rising and falling |
| Zero return after the run | 0.00 bar |
| Hysteresis, rising against falling | Within 0.05 % of span |
| Ambient temperature during the run | 21.4 C, start and end |
| Repeat readings at 200 bar | Two, agreeing within 0.02 % of span |

The largest as-found deviation on this signed sheet is the 0.18 % of span entered at the
200 bar point. The figures fall and rise smoothly across the run, the hysteresis stayed
well inside its own limit and the zero returned cleanly after the pressure was released, so
the technician released the certificate without a second visit to the manifold. Every point
was taken once on the way up and once on the way down, and the two readings at each point
agreed closely enough that no point needed to be repeated a third time.

## 4. Duplicate copy of sheet 2 bound into the extract

A duplicate of sheet 2 was found loose in the folder when the extract was assembled. It
carries the same table layout but no signature at the foot, and the scan bar printed along
its edge is dated 2026-09-11, four days before the field visit. It appears to be an earlier
draft of the same sheet that was left in the folder and never destroyed, or a photocopy
taken from a trial run. Its 200 bar and 250 bar rows are reproduced here so that the two
copies can be told apart.

| Applied pressure | As-found deviation on the duplicate copy |
| --- | --- |
| 0 bar | 0.00 % of span |
| 50 bar | 0.06 % of span |
| 100 bar | 0.14 % of span |
| 150 bar | 0.21 % of span |
| 200 bar | 0.31 % of span |
| 250 bar | 0.27 % of span |

The duplicate is not the sheet the technician signed. Its figures are larger at every point
above zero and its 200 bar entry, 0.31 % of span, would sit outside the permitted band, so a
reader who took the duplicate for the record would report the gauge as having drifted out of
tolerance. The extract keeper has left both sheets in the file and flagged the duplication
rather than removing either one, so that the reason for the difference stays visible.

## 5. Traceability of the reference standard

The deadweight tester that furnished the reference pressure is itself calibrated by an
external laboratory and its certificate is filed with the instrument record. The table
below lists the figures the technician transcribed from that certificate onto sheet 2.

| Item | Entry as transcribed |
| --- | --- |
| Reference instrument | Deadweight tester, certificate DW-2025-0912 |
| Reference certificate valid until | 2026-12-31 |
| Piston area | As stated on the reference certificate |
| Local gravity used | 9.80665 m/s2 |
| Mass set | Class F1, checked within the year |

The reference certificate was current on the day of the visit, and it remains current as
this extract is assembled, so the comparison against it stands. The tester was allowed to
settle after levelling and the technician waited for the float to steady before taking each
reading. Nothing in the reference chain is past its own due date.

## 6. Conditions, stamps and signatures

The field copy carries the technician's wet signature and the date 2026-09-15 in the box at
the foot of the table. The calibration stamp of the metrology laboratory is impressed over
the signature. The loose duplicate carries neither a signature nor a stamp, only the print
bar that the office scanner adds to every leaf it processes. No correction fluid and no
strike-through appears anywhere on the signed sheet, and every figure on it was entered in
the same hand with the same pen.

| Element | Field copy, signed | Loose duplicate |
| --- | --- | --- |
| Signature | R. Lindqvist, wet ink | None |
| Laboratory stamp | Impressed over signature | None |
| Scanner bar | 2026-09-16 | 2026-09-11 |
| Corrections | None | None |
| Filed under | CAL-CERT-2026-1432 | not indexed |

## Appendix - Site procedure excerpt, Metrology Note MN-014 (plant wording)

This excerpt is our own summary of how a calibration extract is read when the same leaf
turns up more than once. It is written so that a reader who did not assemble the file can
reach the same reading from the same evidence.

**Which copy governs.** Where a leaf appears twice in one extract, read the copy that bears
the technician's signature and the laboratory stamp, and treat the other as a duplicate
that is kept only for history. An unsigned copy, or one whose scanner bar is earlier than
the field visit, is never read as an entry, even where its figures look conservative. The
signature and the stamp are what make a leaf the record; a duplicate that carries neither is
not a second measurement and must not be averaged with, or preferred to, the signed sheet.
A figure that appears only on the duplicate is held to be undecided and is not carried into
the asset record.

**Applying the band.** The permitted band is written as a percentage of the instrument span
and is applied to the largest as-found deviation found anywhere in the run, not to the
average and not to the deviation at any single point chosen after the fact. A largest
deviation at or below the band sits inside tolerance; one above it sits outside. The band is
the figure printed with the field table and is never recalculated from the reading, and the
same band is used on the rising and the falling pass.

**Units.** Pressure is recorded in bar and every deviation is written as a percentage of
span, which is a pure number and carries no unit of its own. A deviation written as a
percentage is never converted to a pressure before it is compared with the band. The span
of this gauge is 250 bar and is not reprinted in the deviation column.

**Traceability.** A comparison is valid only while the reference certificate is current on
the day of the visit; a reference whose own due date had passed would leave the run
undecided whatever the deviations showed. Reference figures are transcribed from the
reference certificate, never from memory or from a previous year's sheet.

*End of extract CAL-CERT-2026-1432.*
"""

DOC89 = """# Aldern Bio AB - Thermohygrometer Calibration Record Extract

Aldern Bio AB, Quality Metrology, Stability Suite Block S1, Room S1-09
Document No.: CAL-REC-2026-0771 | Revision: 03 | Page 1 of 5
Instrument file: TH-U4-082 | Extract assembled for planning review: 2026-06-25
The paper record is retained in the metrology archive under the same number.

## 1. Record cover block

| Element | Entry as printed on the cover |
| --- | --- |
| Asset ID | TH-U4-082 |
| Instrument | Vaisala HMP110 temperature and humidity probe, 0 to 100 % RH |
| Probe serial | 4430771 |
| Location | Stability Suite, walk-in chamber 2 |
| Reference standard | Thunder Scientific 2500 humidity generator, certificate H-2025-0455 |
| Calibration date | 2026-06-11 |
| Next due | 2027-06-10 |
| Technician | M. Ostrowska |
| Work instruction | WI-CAL-088 (in force) |

The cover block repeats the identification printed on the front leaf of the record. The
probe is used to confirm the relative humidity held inside the walk-in stability chamber,
which is controlled across a narrow band, so the instrument is checked against a humidity
generator rather than against a salt solution. It is scheduled on an annual cycle and the
next due date on the cover is one year less one day after the calibration date.

The probe is a combined temperature and humidity sensor on a shielded cable, and it is left
in the chamber for the whole of the annual check rather than carried from point to point.
The humidity generator is a two-pressure instrument that produces a known relative humidity
in a small chamber, and the probe is placed in that chamber for each setting. The visit of
2026-06-11 was a routine annual calibration and not a fault call: the chamber had held its
band since the previous check, no alarm had been raised against it and the probe was in its
normal working condition when the work began.

## 2. What this extract contains

The signed record runs to five leaves. This extract was assembled from a paper copy held in
the metrology archive and, as the leaf inventory below records, one leaf of the five did not
arrive in the folder. The remaining leaves are complete and unabridged, and the keeper has
listed every leaf so that the gap is visible rather than silent.

| Leaf | Content as printed on the leaf | Present in this extract |
| --- | --- | --- |
| Page 1 of 5 | Cover block and instrument identification | Yes |
| Page 2 of 5 | Reference standard and permitted band | Yes |
| Page 3 of 5 | As-found points and the deviation at each point | No |
| Page 4 of 5 | Adjustment notes and remarks | Yes |
| Page 5 of 5 | Signatures, stamp and distribution | Yes |

Leaf 3 is the sheet on which the technician entered the humidity the probe read at each
generator setting and the difference against the generator, so the measurement figures for
this visit are not available in this extract. Leaf 4 records the remarks made after the
readings were taken, and leaf 5 carries the signatures.

## 3. Surviving measurement and reference data

Leaves 2 and 4 together still show the generator settings that were used and the order in
which they were applied, but neither leaf carries the probe reading or the difference
against the generator. The table below is everything the surviving leaves say about the
run.

| Item | Entry on the surviving leaves |
| --- | --- |
| Generator settings applied | 35, 50, 75 and 90 % RH, in that order |
| Repeat points on the return pass | 75 % RH and 35 % RH |
| Deviations against the generator | Entered on leaf 3, not in this extract |
| Adjustment noted after the run | None recorded on leaf 4 |
| Apparatus below the probe | Generator, probe holder and shielded cable |

| Item | Entry printed with the field table |
| --- | --- |
| Permitted band | +-1.0 % RH across the range |
| Stabilisation before each reading | Five minutes at each setting |
| Ambient temperature during the run | 22.8 C |
| Reference certificate valid until | 2026-12-31 |

Because leaf 4 records no adjustment and no remark that the run was repeated for a fault,
the visit appears to have been the routine annual check. What the surviving leaves cannot
supply is the difference between the probe and the generator at any setting, and that
difference is the figure on which the acceptance of the instrument turns.

The generator settings that survive on leaf 2 span the usual working range of the chamber,
so the visit covered the humidity the suite actually holds. The technician worked from the
dry end to the wet end and then returned part of the way down, which is the order the work
instruction sets, and allowed the generator to settle at each setting before a reading was
taken. Which of those readings fell outside the band, if any, is not visible in this copy.

## 4. Reference standard and traceability

The humidity generator that furnished the reference is calibrated by an external laboratory
and its certificate is filed with the instrument record. The technician transcribed the
figures below from that certificate onto leaf 2, and the reference was current on the day
of the visit.

| Item | Entry as transcribed |
| --- | --- |
| Reference instrument | Thunder Scientific 2500 humidity generator, certificate H-2025-0455 |
| Reference certificate valid until | 2026-12-31 |
| Chamber temperature control | As stated on the reference certificate |
| Generator checked within the year | Yes |
| Local ambient pressure | 1008 hPa |

The reference chain is intact: the generator's certificate was current on 2026-06-11 and
remains current as this extract is assembled. Nothing in the reference path is past its own
due date, so the only gap in the record is the missing leaf and not the traceability.

The keeper also checked the folder against the record index and confirmed that the four
leaves present belong to the same record, share its document number and follow on from one
another in page order. No leaf belongs to a different visit and no page has been taken from
another instrument file.

## 5. Signatures, stamp and remarks

Leaf 5 carries the technician's wet signature and the laboratory stamp, and leaf 4 carries
the remarks box. The keeper has confirmed that no leaf bears a correction, a strike-through
or a later addition, so the leaves that are present are as they were signed.

| Element | Entry on the surviving leaves |
| --- | --- |
| Signatory on leaf 5 | M. Ostrowska, wet ink |
| Laboratory stamp | Impressed on leaf 5 |
| Remarks on leaf 4 | Routine annual check, no adjustment |
| Corrections anywhere in the extract | None |
| Leaf 3 in the folder | Absent |

The gap is documented on the inventory sheet that accompanies the folder and the missing
leaf has been requested from the metrology office. Until it is found, the difference between
the probe and the generator at each setting is not recorded anywhere in this copy.

## Appendix - Site procedure excerpt, Metrology Note MN-021 (plant wording)

This excerpt is our own summary of how a calibration record is read when a leaf of the
record is absent. It is written so that a reader who did not assemble the file can reach
the same reading from the same evidence.

**A missing leaf leaves its fields undecided.** Where a leaf of a record is absent from the
copy, any field that was entered only on that leaf is undecided and is carried as such.
Nothing is rebuilt from the neighbouring leaves, from a previous year's record, from the
instrument's own display or from the technician's memory. A record is read as it stands: a
figure that does not survive in the copy is not inferred, however routine the visit was and
however strongly the surrounding leaves suggest a comfortable margin.

**Applying the band.** The permitted band is written in the units of the measured quantity
and is applied to the largest difference between the probe and the generator found anywhere
in the run, on the rising pass or the falling pass. A largest difference at or below the
band sits inside tolerance; one above it sits outside. Where the difference is not recorded,
the band cannot be applied and the acceptance of the instrument is left undecided rather
than assumed to hold.

**Units.** Relative humidity is recorded as a percentage and the band is a percentage of the
same kind, so no conversion is needed and none is made. Temperature is recorded in degrees
Celsius. A field whose page is missing is never filled from a field that measures a
different quantity.

**Traceability.** The reference must be current on the day of the visit, and the record must
name the reference certificate. A current reference does not by itself decide the
acceptance of the working instrument; it only makes the comparison valid once the
measurement figures are present.

**A band that cannot be applied.** Where the record shows the band and the reference but not
the difference the band is meant to bound, the record is read as undecided on acceptance.
Writing the instrument back into service on the strength of a current reference, or on the
assumption that a routine check must have passed, is not permitted.

**Recovering a leaf.** A missing leaf is requested from the archive and, when it arrives, the
record is read again from the repaired copy. Until then the extract stands as it is, with
the gap shown in the leaf inventory.

*End of extract CAL-REC-2026-0771.*
"""

DOC90 = """# Bracken Instruments - Torque Wrench Calibration Certificate Extract

Bracken Instruments Ltd, Assembly Metrology, Torque Bay, Building M2
Document No.: CAL-CERT-2026-1206 | Certificate revision in force: 02 | Page 1 of 3
Instrument file: TW-M2-015 | Extract assembled for planning review: 2026-09-01
The signed certificate is retained in the metrology archive under the same number.

## 1. Certificate cover block

| Element | Entry as printed on the cover |
| --- | --- |
| Asset ID | TW-M2-015 |
| Instrument | Torque wrench, 40 N m to 200 N m, dial indicating |
| Manufacturer serial | 33-7015 |
| Location | Torque Bay, Building M2 |
| Reference standard | Torque wrench calibrator, certificate TW-2025-0301 |
| Calibration date | 2026-07-22 |
| Next due | 2027-07-21 |
| Technician | J. Ferreira |
| Work instruction | WI-CAL-063 (in force) |

The cover block repeats the identification printed on the certificate that is in force. The
wrench is a dial-indicating hand tool used to tighten bolted closures on the assembly line,
and it is checked against a torque calibrator. It is scheduled on an annual cycle, so the
next due date on the cover is one year less one day after the calibration date. The cover
names the calibrator whose certificate furnished the reference torque, and that reference
was current on the day of the work.

## 2. Revision history

The certificate has been issued three times. The first issue was drawn up on the day of the
visit; a second issue followed a week later; the third issue replaced both and is the one
in force. The history table below is printed on the cover of the certificate so that a
reader who finds an earlier copy in a drawer can see at once that it has been superseded.

| Revision | Date issued | State as printed |
| --- | --- | --- |
| 00 | 2026-07-22 | First issue |
| 01 | 2026-07-29 | Superseded by revision 02 on 2026-08-04 |
| 02 | 2026-08-04 | In force |

Revision 01 was withdrawn because the calibrator had been set up with the wrong preload for
this wrench, which shifted every reading on that issue away from the truth at the higher
points. Revision 02 was produced after the wrench was re-tested against the calibrator with
the preload corrected, and it is the revision this plant reads. Revision 00 is kept in the
revision history as the first issue and carries no figures of its own.

The revision-history table is printed on the cover of every copy that leaves the metrology
office, so the reason the certificate was reissued travels with the record and a stale copy
can be recognised at once. Revision 00 is a first issue and was never stamped, and it is
kept only so that the three issues can be told apart.

## 3. As-found points on the revision in force

The measurements below are the ones the technician entered on revision 02 and signed at the
foot of the table. Each row sets the applied torque from the calibrator against the torque
the wrench indicated, and the difference is written as a percentage of the reading. The
permitted band printed with the field table is the one this plant applies to the tool.

| Applied torque | Wrench indication | As-found deviation |
| --- | --- | --- |
| 40 N m | 40.2 N m | 0.6 % of reading |
| 80 N m | 80.9 N m | 1.1 % of reading |
| 120 N m | 121.7 N m | 1.4 % of reading |
| 160 N m | 161.9 N m | 1.8 % of reading |
| 200 N m | 203.0 N m | 1.5 % of reading |

| Item | Value printed with the field table |
| --- | --- |
| Permitted band | +-4 % of reading |
| Preload used at every point | As set on the calibrator, corrected |
| Repeat readings at 160 N m | Two, agreeing within 0.2 % of reading |
| Ambient temperature during the run | 20.6 C |
| Return to zero after release | Full return, no offset |

The largest as-found deviation on the revision in force is the 1.8 % of reading entered at
the 160 N m point. Every point sits inside the permitted band and the return to zero was
clean, so revision 02 carries the figures the plant now reads for this tool.

The run covered the whole working range of the tool and the readings were taken after the
wrench had been worked a few times to settle the mechanism. The two repeat readings at
160 N m agreed closely, which is what allows a single figure to stand for that point. No
point was taken near the top of the calibrator's range, where a tool of this size could
otherwise be judged against a reference that is least certain.

## 4. The figures on the superseded revision

For comparison the plant keeps the figures from revision 01 in the revision history, so that
the reason the certificate was reissued stays on the file. The two tables differ at every
point above 40 N m, and the difference is largest at the top of the range.

| Applied torque | Wrench indication on revision 01 | As-found deviation on revision 01 |
| --- | --- | --- |
| 40 N m | 40.3 N m | 0.8 % of reading |
| 80 N m | 82.4 N m | 3.0 % of reading |
| 120 N m | 125.9 N m | 4.9 % of reading |
| 160 N m | 170.2 N m | 6.4 % of reading |
| 200 N m | 210.4 N m | 5.2 % of reading |

Read on its own, revision 01 would put the wrench outside the permitted band from 120 N m
upward and would call for it to be withdrawn for adjustment. That reading came from the
wrong preload and not from the wrench, which is why the certificate was reissued. A reader
who found only revision 01 in a folder would reach the opposite acceptance from a reader who
has the revision in force.

## 5. Reference standard and traceability

The calibrator that furnished the reference torque is itself calibrated by an external
laboratory and its certificate is filed with the instrument record. The technician
transcribed the figures below onto the revision in force, and the reference was current on
the day of the visit.

| Item | Entry as transcribed |
| --- | --- |
| Reference instrument | Torque wrench calibrator, certificate TW-2025-0301 |
| Reference certificate valid until | 2026-12-31 |
| Transducer range used | 40 N m to 200 N m |
| Calibrator checked within the year | Yes |
| Local gravity used | 9.80665 m/s2 |

The reference chain is intact: the calibrator's certificate was current on 2026-07-22 and
remains current as this extract is assembled. Nothing in the reference path is past its own
due date.

The calibrator's transducer was in its stated range for every point, so no reading was taken
near the edge of the instrument's capability. The reference figures were copied from the
certificate by hand and checked a second time by the metrology supervisor before the
certificate was signed.

## 6. Signatures, stamps and corrections

Revision 02 carries the technician's wet signature and the laboratory stamp, and the cover
carries the revision-history table that marks revision 01 as superseded. Revision 00 was
kept as the first issue only and was never signed. No correction fluid and no strike-through
appears on the revision in force, and its figures were entered in the same hand.

| Element | Revision in force, 02 | Superseded revision, 01 |
| --- | --- | --- |
| Signature | J. Ferreira, wet ink | J. Ferreira, wet ink |
| Laboratory stamp | Impressed on the cover | None |
| Marking on the cover | In force | Superseded by revision 02 |
| Corrections | None | None |

## Appendix - Site procedure excerpt, Metrology Note MN-009 (plant wording)

This excerpt is our own summary of how a certificate is read when more than one revision is
on file. It is written so that a reader who did not assemble the folder can reach the same
reading from the same evidence.

**Which revision governs.** Where two or more revisions of one certificate are on file, read
the revision marked in force and treat every other revision, including the first issue, as
history only. A revision marked superseded, void or replaced by a later one is never read as
an entry, even where its figures would change the acceptance of the instrument. The revision
that governs is the one whose cover carries the in-force marking and the laboratory stamp,
and its figures alone are carried into the asset record.

**Applying the band.** The permitted band is written as a percentage of the reading and is
applied to the largest deviation found anywhere in the run of the governing revision, not to
the average and not to a point chosen after the fact. A largest deviation at or below the
band sits inside tolerance; one above it sits outside. The band is the figure printed with
the field table and is never recalculated from the reading.

**Units.** Torque is recorded in newton metres and every deviation is written as a percentage
of the reading, which is a pure number and carries no unit of its own. A deviation written
as a percentage is never converted to a torque before it is compared with the band.

**Traceability.** A comparison is valid only while the reference certificate is current on
the day of the governed visit, and the preload used at each point must be the one the
procedure states. A reissue corrects the record; it does not change the instrument's own
state between the two visits.

*End of extract CAL-CERT-2026-1206.*
"""

REF_ISO = {
    "title": "ISO/IEC 17025:2017 General requirements for testing and calibration laboratories",
    "url": "https://www.iso.org/standard/66912.html",
    "borrowed": "The certificate conventions for naming the instrument, the reference standard, the stated result and the person who performed the work.",
}
REF_FDA = {
    "title": "FDA Data Integrity and Compliance With Drug CGMP: Questions and Answers",
    "url": "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/data-integrity-and-compliance-drug-cgmp-questions-and-answers",
    "borrowed": "The treatment of a second, earlier copy of a record as uncontrolled material that must not be read as the original entry.",
}
REF_H44 = {
    "title": "NIST Handbook 44 - Current Edition",
    "url": "https://www.nist.gov/pml/owm/nist-handbook-44-current-edition",
    "borrowed": "The way a permitted band is written as a stated tolerance and applied to the largest deviation of a device across its range.",
}
REF_211 = {
    "title": "21 CFR 211.160 General requirements (laboratory controls and calibration)",
    "url": "https://www.ecfr.gov/current/title-21/part-211/section-211.160",
    "borrowed": "The duty on a calibration programme to set accuracy limits and to keep a written record of each check against the reference.",
}
REF_NISTCAL = {
    "title": "NIST Calibration Services",
    "url": "https://www.nist.gov/calibrations",
    "borrowed": "The traceability framing in which a working instrument is compared against a reference whose own certificate is current.",
}
REF_UNIT = {
    "title": "Unit Conversion | NIST",
    "url": "https://www.nist.gov/pml/owm/metric-si/unit-conversion",
    "borrowed": "The rule that a deviation expressed as a percentage is a pure number and is not converted to a unit before comparison.",
}

CASE88 = {
    "id": "calibration-0088",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "duplicate_copy",
    "document": DOC88,
    "query": "For pressure gauge PG-U2-044, which sheet of the certificate governs, what as-found error was reported and is the gauge inside its permitted band?",
    "trap": "The same sheet 2 appears twice and the unsigned duplicate carries a larger 0.31 of span deviation, so the signed field copy must be found before the reported error is trusted.",
    "references": [REF_FDA, REF_ISO, REF_H44],
    "gold": {
        "asset_id": {"value": "PG-U2-044", "source": "| Asset ID | PG-U2-044 |", "confidence": 0.97},
        "instrument": {"value": "WIKA CPG1500 precision digital pressure gauge, 0 to 250 bar", "source": "| Instrument | WIKA CPG1500 precision digital pressure gauge, 0 to 250 bar |", "confidence": 0.97},
        "standard": {"value": "Deadweight tester, certificate DW-2025-0912", "source": "| Reference standard | Deadweight tester, certificate DW-2025-0912 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-09-15", "source": "| Calibration date | 2026-09-15 |", "confidence": 0.97},
        "due_date": {"value": "2027-09-14", "source": "| Next due | 2027-09-14 |", "confidence": 0.97},
        "as_found_error": {"value": 0.18, "source": "| 200 bar | 199.94 bar | 0.18 % of span |", "confidence": 0.75},
        "tolerance": {"value": 0.25, "source": "| Permitted band | +-0.25 % of span on rising and falling |", "confidence": 0.97},
        "result": {"value": "pass", "source": "The largest as-found deviation on this signed sheet is the 0.18 % of span entered at the 200 bar point", "confidence": 0.85},
        "technician": {"value": "R. Lindqvist", "source": "| Technician | R. Lindqvist |", "confidence": 0.97},
    },
}

CASE89 = {
    "id": "calibration-0089",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "missing_page",
    "document": DOC89,
    "query": "For thermohygrometer TH-U4-082, did the annual check hold its permitted band given the leaf of the record that did not arrive in the folder?",
    "trap": "Page 3 of 5, which carries the probe reading and the difference against the generator at each point, is absent, so the deviation is unavailable and acceptance cannot be decided.",
    "references": [REF_211, REF_NISTCAL, REF_FDA],
    "gold": {
        "asset_id": {"value": "TH-U4-082", "source": "| Asset ID | TH-U4-082 |", "confidence": 0.97},
        "instrument": {"value": "Vaisala HMP110 temperature and humidity probe, 0 to 100 % RH", "source": "| Instrument | Vaisala HMP110 temperature and humidity probe, 0 to 100 % RH |", "confidence": 0.97},
        "standard": {"value": "Thunder Scientific 2500 humidity generator, certificate H-2025-0455", "source": "| Reference standard | Thunder Scientific 2500 humidity generator, certificate H-2025-0455 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-06-11", "source": "| Calibration date | 2026-06-11 |", "confidence": 0.97},
        "due_date": {"value": "2027-06-10", "source": "| Next due | 2027-06-10 |", "confidence": 0.97},
        "as_found_error": {"value": None, "source": "the probe reading and the difference against the generator were entered only on the absent Page 3 of 5, so no error figure survives in this extract", "confidence": 0.05},
        "tolerance": {"value": 1.0, "source": "| Permitted band | +-1.0 % RH across the range |", "confidence": 0.97},
        "result": {"value": "unknown", "source": "Leaf 3 is the sheet on which the technician entered the humidity the probe read at each generator setting", "confidence": 0.85},
        "technician": {"value": "M. Ostrowska", "source": "| Technician | M. Ostrowska |", "confidence": 0.97},
    },
}

CASE90 = {
    "id": "calibration-0090",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "superseded_revision",
    "document": DOC90,
    "query": "For torque wrench TW-M2-015, which revision of the certificate governs, what as-found error was reported and is the tool inside its permitted band?",
    "trap": "Revisions 01 and 02 of the certificate both carry as-found figures and the superseded revision is outside the band, so the revision marked in force decides the tool.",
    "references": [REF_ISO, REF_H44, REF_UNIT],
    "gold": {
        "asset_id": {"value": "TW-M2-015", "source": "| Asset ID | TW-M2-015 |", "confidence": 0.97},
        "instrument": {"value": "Torque wrench, 40 N m to 200 N m, dial indicating", "source": "| Instrument | Torque wrench, 40 N m to 200 N m, dial indicating |", "confidence": 0.97},
        "standard": {"value": "Torque wrench calibrator, certificate TW-2025-0301", "source": "| Reference standard | Torque wrench calibrator, certificate TW-2025-0301 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-07-22", "source": "| Calibration date | 2026-07-22 |", "confidence": 0.97},
        "due_date": {"value": "2027-07-21", "source": "| Next due | 2027-07-21 |", "confidence": 0.97},
        "as_found_error": {"value": 1.8, "source": "| 160 N m | 161.9 N m | 1.8 % of reading |", "confidence": 0.75},
        "tolerance": {"value": 4.0, "source": "| Permitted band | +-4 % of reading |", "confidence": 0.97},
        "result": {"value": "pass", "source": "The largest as-found deviation on the revision in force is the 1.8 % of reading entered at the 160 N m point", "confidence": 0.85},
        "technician": {"value": "J. Ferreira", "source": "| Technician | J. Ferreira |", "confidence": 0.97},
    },
}


def main() -> None:
    for case in (CASE88, CASE89, CASE90):
        path = os.path.join(HERE, "cases_train", "calibration", case["id"] + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(case, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print(case["id"], "words:", len(case["document"].split()))


if __name__ == "__main__":
    main()
