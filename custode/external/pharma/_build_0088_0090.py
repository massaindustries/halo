#!/usr/bin/env python3
"""Build training cases calibration-0088/0089/0090."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "calibration")

DOC88 = """# Calderhill Pharma — Pressure Instrument Calibration Certificate Extract

Calderhill Pharma, QC Metrology, Unit 7, Building D
Document No.: CAL-CERT-2026-3390 | Revision: 00 | Page 1 of 2
Instrument file: PGN-D4-022 | Extract prepared for planning review: 2026-07-02
The signed certificate is held in the metrology archive under the same number.

## 1. Identification block

| Field | Entry as printed on the certificate |
| --- | --- |
| Asset ID | PGN-D4-022 |
| Instrument | WIKA CPG1500 digital pressure gauge |
| Range | 0 to 16 bar |
| Manufacturer serial | 41K2-8876 |
| Location | Utilities, compressor hall, panel 3 |
| Reference standard | DH Budenberg 580EH deadweight tester, certificate DW-2025-0447 |
| Calibration date | 2026-06-30 |
| Next due | 2027-06-29 |
| Technician | Priya Nandakumar |
| Work instruction | WI-CAL-072 Rev 02 (in force) |

This block was transcribed when the certificate was filed for a planning review. It repeats the identification printed on the certificate itself and does not stand in for the signed leaves that follow. The gauge is a battery-powered digital pressure gauge used to check the compressed-air and nitrogen headers that feed the packing lines. It is calibrated on an annual cycle against the deadweight tester named above, so the next due date printed here is one year less a day after the calibration date. The gauge has a full scale of sixteen bar and the site treats the acceptance band as one tenth of one percent of that full scale, expressed in the same unit as the deviation.

## 2. Scope of this extract

The extract was put together so that planning could see three things at once: whether the gauge was inside its acceptance band at the calibration carried out on 2026-06-30, what deviation the deadweight tester exposed at each pressurised point, and who performed and verified the work. The calibration followed the site instruction WI-CAL-072, which fixes the order of the test points, the reference standard to be used and the band for a gauge of this class. The extract reproduces the cover, the readings leaf and the sign-off. It does not reproduce the raw gauge printouts, the ambient log of the compressor hall or the certificate of the deadweight tester; those travel with the full certificate in the archive and are named here only where an identifier was copied onto a surviving leaf.

A pressure certificate is meant to be a single set of numbered leaves, each signed once at the close of the work. A reader may reasonably treat the foliation as a promise that each numbered leaf appears exactly once in the scan, and that a figure printed on a leaf belongs to the run the certificate describes. In this packet the foliation still reads as continuous, and yet one leaf is present twice. The break is small and it is easy to walk past.

## 3. The leaf that appears twice

The leaf foliated Page 2 of 2 is bound twice. The first occurrence is the operative leaf, in the position its foliation gives it, completed and initialled at the close of the work on 2026-06-30. The second is a duplicate of the same leaf placed at the back of the packet and marked, in a hand that is not the technician's, "Copy 2 — earlier printout kept for reference". That copy was taken after the first pressurisation of the gauge but before the piston of the deadweight tester had been brought up to its reference speed and before the soak the instruction requires, so it carries a provisional figure and it carries no verification initials. The two leaves are the same document at two different moments, and only one of them reflects the finished calibration.

| Leaf position | Marking | Regular deviation box | Verification block |
| --- | --- | --- | --- |
| Page 2 of 2, operative | none | 9 mbar | signed, P. Nandakumar, 2026-06-30 |
| Bound at the back | Copy 2 — earlier printout kept for reference | 21 mbar | blank |

The copy is the easier of the two to accept, because it prints more cleanly at the top, where the applied pressures repeat, and because its figure is the one a reader scanning for the worst number will meet first. Its box reads twenty-one millibar, a value beyond the band, and a hurried review could take that as the finding. It is not the finding. The first pressurisation of a deadweight tester is known to lag while the oil column settles, and the instruction requires the piston to be spun to speed and the assembly left to soak before the reading that is reported. The provisional twenty-one millibar belongs to the discarded first pressurisation and was never carried onto the signed leaf. Nothing was erased from the operative leaf and nothing on the copy was forged; the two leaves simply belong to the start and the close of a single run, and the packet leaves the reader to decide which copy governs.

## 4. As-found readings

The readings leaf lists the points worked through on 2026-06-30. The gauge tracked its own internal reference before the deadweight tester was attached, and the ambient log for the compressor hall that day recorded 22.6 C, inside the range the instruction allows for a pressure calibration.

| Test point | Applied pressure | Deviation on the operative leaf | Deviation on the retained copy | Acceptance band |
| --- | --- | --- | --- | --- |
| Zero | 0 bar | 1 mbar | 2 mbar | plus or minus 16 mbar |
| Low | 4 bar | 3 mbar | 5 mbar | plus or minus 16 mbar |
| Mid | 8 bar | 6 mbar | 11 mbar | plus or minus 16 mbar |
| High | 12 bar | 9 mbar | 21 mbar | plus or minus 16 mbar |
| Full scale | 16 bar | 4 mbar | 7 mbar | plus or minus 16 mbar |

The reported deviation is the largest figure that survives on the operative leaf, and it appears at the twelve-bar point shown in the fourth row. It reads nine millibar, a little over half of the band of sixteen millibar for this gauge, so no adjustment was made and no out-of-band investigation was raised. The provisional twenty-one millibar from the discarded pressurisation appears nowhere on the signed leaf and is kept at the back only so that the reviewer can see why the page count still reads as continuous. Readings are recorded to the nearest millibar, which is the resolution of the gauge, and nothing was rounded after the run closed.

## 5. Release and verification

| Sign-off | Name as signed | Role on the certificate | Date |
| --- | --- | --- | --- |
| Work performed | Priya Nandakumar | Metrology technician | 2026-06-30 |
| Independent review | D. Okafor | Metrology reviewer | 2026-06-30 |
| Certificate issue | D. Okafor | Metrology reviewer | 2026-06-30 |

The reviewer initialled the operative leaf after comparing the reported deviation with the gauge's internal check and with the reduction of the deadweight columns. The certificate then closed, and the gauge went back to the panel with the due date carried on the cover.

[^1]: The ambient log for the compressor hall on 2026-06-30 is named on the readings leaf but is not reproduced in this extract.
[^2]: The gauge was returned to service after the reviewer initialled the operative leaf. No restriction tag was applied and none is recorded in the equipment file.

## Appendix — Calderhill Metrology Procedure SOP-MET-051, which copy of a leaf governs (site wording)

A1. Operative leaf first. Where the same leaf is filed twice in a scanned certificate, the reader fixes which occurrence is operative before reading any figure from it. The operative leaf is the one whose position matches the foliation and whose boxes are completed and initialled for the work in question. A copy taken before the run closed, however clean it prints, is retained material.

A2. Reported deviation. The reported deviation is the figure entered at the reported point on the operative leaf, after the reference standard has been brought to the condition the instruction requires. A reading taken from a first, unverified pressurisation is not the reported deviation. Where several points are recorded, the reported figure is the largest deviation stated on the operative leaf, because that is the figure the decision is made against.

A3. Applying the band. The band is the symmetric interval fixed by the instruction in force on the calibration date, written in the same unit as the deviation. The reader compares the magnitude of the deviation with the band and ignores the sign: a magnitude at or below the band lies inside it, and a magnitude above the band lies outside it. A figure equal to the band is read as inside. The unit is taken from the certificate and is not converted.

A4. Dates and names. The calibration date is the date printed on the cover and repeated on the operative leaf. The next due date is the scheduled expiry on the cover and does not change because an earlier copy carries another date. The technician named on the cover performed the work; a reviewer who countersigns verifies the record and does not replace that name.

End of extract.
"""

DOC89 = """# Ashcombe Pharma — Instrument Calibration Record Extract

Ashcombe Pharma, Quality Control, Metrology Suite 2
Document No.: CAL-REC-2026-1512 | Revision: 01 | Page 1 of 4
Instrument file: PPM-B2-014 | Extract prepared for planning review: 2026-06-25
The paper record stays in the metrology archive under the same number.

## 1. Identification block

| Field | Entry as printed on the record |
| --- | --- |
| Asset ID | PPM-B2-014 |
| Instrument | Mettler Toledo SevenExcellence pH meter |
| Probe | InLab Expert Pro-ISM, serial 31448823 |
| Location | QC bench 6, buffer station |
| Reference standard | NIST-traceable pH buffer set, certificate B-2026-0231 |
| Calibration date | 2026-06-18 |
| Next due | 2027-06-17 |
| Technician | Jonas Heikkinen |
| Work instruction | WI-CAL-088 Rev 03 (in force) |

This block was transcribed when the record was filed for a planning review. It repeats the identification printed on the record and does not replace the signed leaves that follow. The instrument is a bench pH meter with a combined glass electrode, used to check the pH of purified water, buffer preparation and in-process solutions on this site. It is calibrated every year against the buffer set named above, so the next due date printed here is one year less a day after the calibration date.

## 2. Scope of this extract

The extract was assembled so that planning could see whether the electrode held the function check at each buffer point on 2026-06-18, what offset and slope the meter reported, and who performed and verified the work. The calibration followed the site instruction WI-CAL-088, which fixes the buffer points, the order in which they are measured, the reference standard and the acceptance band for a meter of this class. The extract reproduces the cover, the method and band page, and the sign-off page. It does not reproduce the electrode conditioning sheet, the temperature probe check or the certificate of the buffer set; those travel with the paper record and are named here only where an identifier was copied onto a surviving leaf.

A pH record is meant to be a complete and contemporaneous set of leaves: each figure is entered where the layout places it, signed by the person who took it and checked by a second person. Blank space on a surviving leaf says only that the leaf in front of the reader does not record that entry. It says nothing about what a leaf that is not in the scan would have recorded, and it must not be read as though the whole sequence had been seen. The foliation was applied by the metrology group, not by the reviewer who reads the record later, and it is part of the record: checking the foliation is how a reader learns whether the set of leaves present is the set that was signed.

## 3. Leaves that survived the scan

The leaves were paginated by hand before the record was copied, and the scan log bound with the extract states that the leaves were copied in record order and that none was copied twice. The foliation printed on the surviving leaves does not run without a break.

| Leaf | Foliation as printed | Content by the layout of the record | Present in scan |
| --- | --- | --- | --- |
| 1 | Page 1 of 4 | cover and identification block | yes |
| 2 | Page 2 of 4 | offset and slope at each buffer point | absent |
| 3 | Page 3 of 4 | method, buffer points and acceptance band | yes |
| 4 | Page 4 of 4 | technician sign-off, review and next due date | yes |

There is no leaf foliated Page 2 of 4 in the scan. The gap was present in the paper record handed over for copying; the scanner note records that no leaf was held back for a rescan. The leaf that follows the gap is the method page, and the leaf that closes the record carries the technician's name and the closing entries. The figures that the sign-off page refers to by buffer number belong, by the layout of the record, to the leaf that is absent.

## 4. Method and acceptance band

The method page lays out the buffer points and the band fixed by the instruction in force on the calibration date. The band is a symmetric interval around each buffer value, and the same interval applies at every point.

| Buffer point | Nominal value | Acceptance band as printed |
| --- | --- | --- |
| Acid | pH 4.01 | plus or minus 0.05 pH |
| Neutral | pH 7.00 | plus or minus 0.05 pH |
| Basic | pH 10.01 | plus or minus 0.05 pH |

The acceptance limit is ±0.05 pH at every buffer point, and the instruction also requires the electrode slope to fall between ninety-five and one hundred and five percent. The method page names the buffer set and the temperature probe check, and it requires the offset at each point to be entered on the readings leaf and compared with the band before the meter is released. The readings leaf is the leaf that is absent, so no offset figure and no slope value survive in this extract.

The band is stated once and applies at every point, so a reviewer who had the readings leaf would not have to reason point by point about which band to use. That is what makes the gap decisive: the reader is not short of a rule, the reader is short of the measured numbers the rule is meant to be applied to. A method page, a band and a signed close-out together describe the shape of the work, and none of them contains a single offset. The extract can show that the meter was calibrated on time, against a current buffer set, by a named technician who was independently reviewed. It cannot show what the electrode actually reported, and that is the only thing the band is compared against.

## 5. Sign-off and close-out

| Sign-off | Name as signed | Role on the record | Date |
| --- | --- | --- | --- |
| Work performed | Jonas Heikkinen | Metrology technician | 2026-06-18 |
| Independent review | S. Ramanathan | Metrology reviewer | 2026-06-18 |

[^1]: The electrode conditioning sheet is named on the method page and is kept in the archive; it is not reproduced in this extract.
[^2]: The review line on Page 4 of 4 is signed and dated, and the record closed on the day of the work. The reviewer's signature verifies the leaves that are present; it does not supply an offset for the absent readings.

The sign-off page is complete in itself: it names the technician who performed the work, names the reviewer and carries the closing date. It does not restate the offsets, because the layout of this record places them on the readings leaf. Reading the sign-off page as though it proved the electrode had been found inside the band would go beyond what the page says.

## Appendix — Ashcombe Metrology Procedure SOP-MET-077, reading an incomplete record (site wording)

A1. Completeness first. Before any figure is read from a calibration record, the reader checks the foliation leaf by leaf against the scan log. If the leaf numbers jump, the record is treated as incomplete at exactly that jump, and the reader asks which entries the layout places on the absent leaf. An entry that the layout places on an absent leaf is not available, however confidently a surviving page seems to point towards it.

A2. Where each entry lives. The calibration date and the next due date are read from the cover. The band is read from the method page. The offset at each buffer point and the electrode slope are read only from the readings leaf, because that is the leaf the layout charges with the measured figures. A method page, a cover page or a sign-off page never stands in for the readings leaf.

A3. Concluding the outcome. The outcome of a calibration can be concluded only when both the offset and the band are available. Where the offset is recorded and its magnitude is at or below the band, the electrode is read as having met the band; where the magnitude exceeds the band, it is read as not having met it. Where the readings leaf is absent and no offset survives, neither reading can be earned from the record in hand, and the outcome is left undecided rather than assumed either way.

A4. Blank is blank. A missing leaf, a blank box and an unsigned line are recorded as gaps in the evidence. They are not filled from the method page, from the band, from the sign-off date or from what the meter usually does. The correct output for a field whose owning leaf is absent is an empty entry with the reason written out, so that the next reader can see both the gap and why nothing was guessed into it.

End of extract.
"""

DOC90 = """# Brackenwood Pharma — Instrument Calibration Certificate Extract

Brackenwood Pharma, QC Metrology, Block 5, Room 22
Document No.: CAL-CERT-2026-2044 | Revision: 02 | Page 1 of 3
Instrument file: TDL-C1-021 | Extract prepared for planning review: 2026-07-09
The signed certificate is held in the metrology archive under the same number.

## 1. Identification block

| Field | Entry as printed on the certificate |
| --- | --- |
| Asset ID | TDL-C1-021 |
| Instrument | Testo 175 T3 temperature data logger |
| Channels | Thermocouple type K, channels 1 and 2 |
| Location | Cold room 2 and stability chamber 1 |
| Reference standard | Fluke 9142 dry-block, certificate DB-2025-0669 |
| Calibration date | 2026-07-02 |
| Next due | 2027-07-01 |
| Technician | Beatrix Kallweit |
| Work instruction | WI-CAL-095 Rev 01 (in force) |

This block was transcribed when the certificate was filed for a planning review. It repeats the identification printed on the certificate and does not stand in for the signed leaves that follow. The instrument is a two-channel temperature data logger used to record the cold room and stability chamber temperatures that this site holds throughout a product's shelf life. It is calibrated every year against the dry-block named above, so the next due date printed here is one year less a day after the calibration date.

## 2. Scope of this extract

The extract was assembled so that planning could see whether the logger met the acceptance band at the calibration carried out on 2026-07-02, what deviation each channel showed against the dry-block, and who performed and verified the work. The calibration followed the site instruction WI-CAL-095, which fixes the points across the working range, the reference standard and the band for a logger of this class. The certificate is filed in two revisions, because the first issue was withdrawn and reissued within a week of the work. The extract reproduces the cover, the revision history, the readings and the close-out. It does not reproduce the raw logger download, the ambient log or the certificate of the dry-block, which travel with the full certificate in the archive.

A certificate that exists in more than one revision is read from the revision that is in force. Two revisions of the same certificate do not cancel each other: the earlier one is kept so that a reviewer can see what was changed and why, and the later one speaks for the instrument. Here the measured deviation is not the disputed part of the packet; what the reader has to settle is which revision of the certificate carries the figure that belongs to this logger, because the two revisions in the file do not state the same deviation.

The revision history is the file's own account of change. Each line names the revision, the date it was issued and what it did to the recorded figure. Reading it is not optional bookkeeping: it is how the reader learns which of the two folded certificates to believe. A revision that is stamped void is telling the reader that it was once authoritative and no longer is, and a certificate that was withdrawn within a week of issue falls on the reader's attention in a way that has to be settled by the revision history rather than by which copy happens to sit on top of the file.

## 3. Revision history of the certificate

CAL-CERT-2026-2044 was reissued on 2026-07-07, five days after the work. The first issue had been built from a worksheet on which the deviation at the sixty-degree point had been copied, by hand, from a sister logger serviced in the same dry-block on the same afternoon. Both revisions are filed with the extract, and the earlier one is stamped for retention only.

| Revision | Status in the file | Issued | Deviation at 60 C as stated | Technician |
| --- | --- | --- | --- | --- |
| Rev 01 | superseded by Rev 02, void for use, retained for traceability | 2026-07-03 | 0.18 C | Beatrix Kallweit |
| Rev 02 | in force | 2026-07-07 | 0.34 C | Beatrix Kallweit |

The history line in the file states that Rev 01 is superseded by Rev 02 effective 2026-07-07 and is void for any purpose after that date. Rev 01 had carried the smaller figure of 0.18 C at the sixty-degree point; that figure belongs to the sister logger, whose own certificate carries it, and it was never measured on this instrument. Rev 02 carries 0.34 C, the figure taken from the download of this logger and checked against the dry-block set point before the certificate was reissued. The calibration in this packet was performed on 2026-07-02, and the reread of the download on which Rev 02 rests was made on 2026-07-06.

## 4. As-found readings

The readings carried on the revision in force list the points worked through on 2026-07-02, at channel 1, which is the channel used for the cold room. The logger passed its internal battery and memory check before the dry-block was set, and the ambient log for the metrology room that day recorded 21.1 C and 43 percent relative humidity, inside the range the instruction allows.

| Test point | Dry-block set point | Deviation on the revision in force | Deviation as stated on the superseded revision | Acceptance band |
| --- | --- | --- | --- | --- |
| Cold | -20 C | 0.10 C | 0.10 C | plus or minus 0.30 C |
| Freeze | 0 C | 0.14 C | 0.14 C | plus or minus 0.30 C |
| Ambient | 25 C | 0.09 C | 0.09 C | plus or minus 0.30 C |
| Warm | 60 C | 0.34 C | 0.18 C | plus or minus 0.30 C |

The acceptance limit is ±0.30 C across the working range, and the decision is made against the largest deviation on the revision in force, at any point the instruction requires. That figure appears at the sixty-degree point shown in the fourth row and reads thirty-four hundredths of a degree, which is above the band of thirty hundredths. The larger, correct figure is the one the superseded revision did not carry; choosing the revision first is what keeps a reader from believing the friendlier number. The readings are recorded to the nearest hundredth of a degree, which is the resolution of the logger.

It is tempting to average the two revisions, or to take the smaller of the two figures on the theory that a reissue should not penalise the instrument. That reading is wrong. The revision in force is the certificate; the superseded revision is retained paper, and a figure that lives only on it does not enter the decision, whether it flatters the instrument or not. The reissue was made to correct a hand-copied number, and the corrected number is the one the reader must use.

## 5. Release and verification

| Sign-off | Name as signed | Role on the certificate | Date |
| --- | --- | --- | --- |
| Work performed | Beatrix Kallweit | Metrology technician | 2026-07-02 |
| Independent review | H. Lindqvist | Metrology reviewer | 2026-07-07 |
| Certificate issue | H. Lindqvist | Metrology reviewer | 2026-07-07 |

The reviewer signed the revision in force after checking the corrected deviation against the logger download and the dry-block set point, and initialled the revision-history line to show that Rev 02 was the revision in force on the day this extract was prepared. The cold room was held on manual logging until the reissued certificate closed.

[^1]: The ambient log for the metrology room on 2026-07-02 is named on the readings leaf but is not reproduced in this extract.
[^2]: The superseded first issue is retained in the file under the same document number and is marked void; it is not a second, independent calibration.

## Appendix — Brackenwood Metrology Procedure SOP-MET-094, revisions of a certificate (site wording)

A1. Revision in force governs. Where two revisions of the same calibration certificate are filed with an extract, the revision that is in force governs every field of the certificate, whether it is the earlier or the later of the two. A revision marked superseded, obsolete or void, or noted as replaced by a later revision, is retained for traceability only.

A2. The band and the deviation. The acceptance band is the symmetric interval fixed by the instruction in force, written in the same unit as the deviation. The reader compares the magnitude of the deviation with the band and ignores the sign: a magnitude at or below the band lies inside it, and a magnitude above the band lies outside it. A figure equal to the band is read as inside. The unit is taken from the certificate and is not converted.

A3. Which deviation decides. The deciding deviation is the largest magnitude recorded, on the revision in force, at any test point the instruction requires. A figure that appears only on a superseded revision is not read, whether it is larger or smaller than the figure in force. The reader does not average the revisions and does not take the more favourable of the two.

A4. Dates and names. The calibration date is the date printed on the cover and repeated on the operative leaf; the issue date of a revision is the date printed in its history line and is read on its own terms. The technician named on the cover performed the work, and a reviewer who countersigns verifies the record without replacing that name.

End of extract.
"""

REF_ECFR = {"title": "21 CFR 211.160 General requirements (laboratory controls and calibration)",
            "url": "https://www.ecfr.gov/current/title-21/part-211/section-211.160",
            "borrowed": "Borrowed the requirement that a written calibration programme set specific limits for accuracy and precision and schedule instruments at suitable intervals under an established procedure."}
REF_ISO = {"title": "ISO/IEC 17025:2017 General requirements for testing and calibration laboratories",
           "url": "https://www.iso.org/standard/66912.html",
           "borrowed": "Borrowed the certificate conventions for identifying the instrument, the reference standard used, the stated result and the person who performed and authorised the work."}
REF_FDA = {"title": "FDA Data Integrity and Compliance With Drug CGMP: Questions and Answers",
           "url": "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/data-integrity-and-compliance-drug-cgmp-questions-and-answers",
           "borrowed": "Borrowed the treatment of a second, earlier copy of a record as uncontrolled material that must not be read as the original entry when the two copies disagree."}
REF_NIST = {"title": "NIST Calibration Services",
            "url": "https://www.nist.gov/calibrations",
            "borrowed": "Borrowed the traceability framing in which a working instrument is compared against a reference standard whose own calibration is current, so the certificate names the standard and the resulting deviation."}
REF_EUDRA = {"title": "EudraLex Volume 4 GMP guidelines (documentation and revision control)",
             "url": "https://health.ec.europa.eu/medicinal-products/eudralex/eudralex-volume-4_en",
             "borrowed": "Borrowed the controlled-documentation framing of a revision in force, its issue history and the retention of superseded versions for traceability only."}


def refs(*rs):
    return list(rs)


CASE88 = {
    "id": "calibration-0088",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "duplicate_copy",
    "document": DOC88,
    "query": "For pressure gauge PGN-D4-022, is the calibration inside its acceptance band and what deviation was reported?",
    "trap": "The reading leaf is bound twice and the earlier copy carries a provisional 21 mbar figure outside the band, so the operative leaf must be found before the deviation is trusted.",
    "references": refs(REF_ISO, REF_ECFR, REF_FDA),
    "gold": {
        "asset_id": {"value": "PGN-D4-022", "source": "| Asset ID | PGN-D4-022 |", "confidence": 0.97},
        "instrument": {"value": "WIKA CPG1500 digital pressure gauge", "source": "| Instrument | WIKA CPG1500 digital pressure gauge |", "confidence": 0.97},
        "standard": {"value": "DH Budenberg 580EH deadweight tester, certificate DW-2025-0447", "source": "| Reference standard | DH Budenberg 580EH deadweight tester, certificate DW-2025-0447 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-06-30", "source": "| Calibration date | 2026-06-30 |", "confidence": 0.97},
        "due_date": {"value": "2027-06-29", "source": "| Next due | 2027-06-29 |", "confidence": 0.97},
        "as_found_error": {"value": 9, "source": "| High | 12 bar | 9 mbar | 21 mbar | plus or minus 16 mbar |", "confidence": 0.85},
        "tolerance": {"value": 16, "source": "plus or minus 16 mbar", "confidence": 0.97},
        "result": {"value": "pass", "source": "as-found error of 9 mbar at the twelve-bar point on the operative leaf, inside the band of 16 mbar for this gauge", "confidence": 0.85},
        "technician": {"value": "Priya Nandakumar", "source": "| Technician | Priya Nandakumar |", "confidence": 0.97},
    },
}

CASE89 = {
    "id": "calibration-0089",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "missing_page",
    "document": DOC89,
    "query": "For pH meter PPM-B2-014, did the calibration meet its acceptance band given the gap in the record?",
    "trap": "Page 2 of 4, which carries the offset and slope at each buffer point, is absent from the scan, so the measured error is unavailable and the outcome cannot be decided.",
    "references": refs(REF_ECFR, REF_NIST, REF_FDA),
    "gold": {
        "asset_id": {"value": "PPM-B2-014", "source": "| Asset ID | PPM-B2-014 |", "confidence": 0.97},
        "instrument": {"value": "Mettler Toledo SevenExcellence pH meter", "source": "| Instrument | Mettler Toledo SevenExcellence pH meter |", "confidence": 0.97},
        "standard": {"value": "NIST-traceable pH buffer set, certificate B-2026-0231", "source": "| Reference standard | NIST-traceable pH buffer set, certificate B-2026-0231 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-06-18", "source": "| Calibration date | 2026-06-18 |", "confidence": 0.97},
        "due_date": {"value": "2027-06-17", "source": "| Next due | 2027-06-17 |", "confidence": 0.97},
        "as_found_error": {"value": None, "source": "the offset figures are entered on the absent Page 2 of 4, so no error value survives in this extract", "confidence": 0.05},
        "tolerance": {"value": 0.05, "source": "The acceptance limit is ±0.05 pH at every buffer point", "confidence": 0.97},
        "result": {"value": "unknown", "source": "the readings leaf is absent, so the offset cannot be compared with the stated band", "confidence": 0.85},
        "technician": {"value": "Jonas Heikkinen", "source": "| Technician | Jonas Heikkinen |", "confidence": 0.97},
    },
}

CASE90 = {
    "id": "calibration-0090",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "superseded_revision",
    "document": DOC90,
    "query": "For temperature logger TDL-C1-021, which revision of the certificate applies and did the calibration meet its band?",
    "trap": "Two revisions of the same certificate are filed and state different deviations, so the revision in force decides whether the recorded error is inside or outside the band.",
    "references": refs(REF_ISO, REF_EUDRA, REF_NIST),
    "gold": {
        "asset_id": {"value": "TDL-C1-021", "source": "| Asset ID | TDL-C1-021 |", "confidence": 0.97},
        "instrument": {"value": "Testo 175 T3 temperature data logger", "source": "| Instrument | Testo 175 T3 temperature data logger |", "confidence": 0.97},
        "standard": {"value": "Fluke 9142 dry-block, certificate DB-2025-0669", "source": "| Reference standard | Fluke 9142 dry-block, certificate DB-2025-0669 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-07-02", "source": "| Calibration date | 2026-07-02 |", "confidence": 0.97},
        "due_date": {"value": "2027-07-01", "source": "| Next due | 2027-07-01 |", "confidence": 0.97},
        "as_found_error": {"value": 0.34, "source": "| Warm | 60 C | 0.34 C | 0.18 C | plus or minus 0.30 C |", "confidence": 0.85},
        "tolerance": {"value": 0.3, "source": "| Cold | -20 C | 0.10 C | 0.10 C | plus or minus 0.30 C |", "confidence": 0.85},
        "result": {"value": "fail", "source": "as-found error of 0.34 C against the acceptance limit of ±0.30 C on the revision in force", "confidence": 0.85},
        "technician": {"value": "Beatrix Kallweit", "source": "| Technician | Beatrix Kallweit |", "confidence": 0.97},
    },
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for case in (CASE88, CASE89, CASE90):
        p = os.path.join(OUT, case["id"] + ".json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(case, f, indent=1, ensure_ascii=False)
        print("wrote", p, "words", len(case["document"].split()))


if __name__ == "__main__":
    main()
