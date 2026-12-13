# -*- coding: utf-8 -*-
"""Builder for Batch 4 training cases (calibration real_fault)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------
# calibration-0010  real_fault / duplicate_copy
# ----------------------------------------------------------------------------
doc1 = """# Northgate Pharma — Instrument Calibration Certificate Extract

Northgate Pharma, QC Laboratory Building C, Metrology Room
Document No.: CAL-CERT-2026-1188 | Revision: 00 | Page 1 of 2
Instrument file: BAL-C3-014 | Extract prepared for planning review: 2026-05-14
The signed original of this certificate remains in the metrology archive under the same number.

## 1. Certificate cover block

| Element | Entry as printed on the cover |
| --- | --- |
| Asset ID | BAL-C3-014 |
| Instrument | XS205DU analytical balance |
| Manufacturer serial | B412057831 |
| Location | Metrology Room, bench 2 |
| Reference standard | OIML E2 weight set 100 g, certificate W-2025-0418 |
| Calibration date | 2026-05-12 |
| Next due | 2027-05-11 |
| Technician | Marta Vlcek |
| Work instruction | WI-CAL-044 Rev 03 (in force) |

The cover block was transcribed when the certificate was filed for a planning review. It repeats the identification carried by the certificate itself; it is not a substitute for the signed leaves that follow it. The reference standard is the OIML E2 weight set named above, and the certificate for that weight set was in date on the day of the work. The instrument is a five-place analytical balance used for reference-standard and sample weighing in the QC laboratory. It is scheduled on an annual cycle, so the next due date printed on the cover is one year less one day after the calibration date.

## 2. What this extract is meant to show

This extract was assembled so that planning could see whether the balance was inside its acceptance band at the calibration carried out on 2026-05-12, what deviation was found when the standard was applied, and who performed and verified the work. The calibration followed the site work instruction WI-CAL-044, which fixes the test points, the reference standard to be used, and the acceptance band for a balance of this class. The extract reproduces the cover, the metrology summary page and the technician's sign-off. It does not reproduce the raw balance printouts, the environmental log, or the certificate of the reference standard; those travel with the full certificate in the archive and are cross-referenced here only where an identifier was copied onto the summary page.

A calibration certificate is meant to be a single, complete leaf, signed once and filed once. A reader is entitled to treat the foliation as a promise that each numbered leaf in the scan is present exactly once, and a promise that a figure printed on a leaf belongs to the run the certificate describes. This packet breaks that promise in one place, and the break is simple to describe.

## 3. The duplicated leaf

The certificate leaf foliated Page 2 of 2 is bound twice in the scan. The first occurrence is the operative leaf, in the position its foliation gives it, completed and signed at the close of the work on 2026-05-12. The second is a copy of the same leaf bound at the back and marked, in a hand that is not the technician's, "Copy 2 - earlier printout retained for reference". The copy was taken after the first placement of the reference standard, before the weight was lifted, turned and reseated and the verifying repeat reading was taken. It therefore carries the first, provisional figure and it does not carry the verification signature that closes the run. The two leaves are the same document at two different moments, and only one of them reflects the finished calibration.

| Leaf position | Marking | Deviation box | Verification block |
| --- | --- | --- | --- |
| Page 2 of 2, operative | none | 0.08 mg | signed, M. Vlcek, 2026-05-12 |
| Bound at back | Copy 2 - earlier printout retained for reference | 0.16 mg | blank |

The copy is easy to mistake for the operative leaf, because it is the cleaner of the two and is fully printed at the top, where the cover data repeat. Its deviation box reads 0.16 mg, a larger figure that a reader scanning for the worst number might take as the true finding. It is not the true finding. The first placement of the standard is known to seat imperfectly, and the work instruction requires the weight to be lifted, turned and replaced before the reading that is reported, so the provisional 0.16 mg belongs to the discarded first placement and was never carried onto the signed leaf. A duplicate leaf is still a leaf, and the reader has to decide which copy of a document that exists twice in the packet governs the reported number.

Nothing on the retained copy is forged, and nothing was removed from the operative leaf to hide the larger figure. The two leaves simply belong to two moments in one run, and the run has a start and a close. A reviewer scanning for the worst number will find the wrong number first, because the provisional figure is larger and because it sits on the leaf that prints cleanest. The reader who instead asks which leaf was signed at the close of the work will find the right one, and that question is answered by the verification block rather than by the size of the figure.

## 4. Metrology summary and acceptance

The summary page lists the test points worked through on 2026-05-12. The balance passed its internal self-calibration check before the external standard was applied, and the environmental log for the metrology room that day recorded 20.4 C and 45 percent relative humidity, both inside the range the work instruction allows for a weighing procedure.

| Test point | Nominal mass | Placement | Deviation as printed on the operative leaf | Acceptance band |
| --- | --- | --- | --- | --- |
| Low | 20 g | centred | 0.05 mg | plus or minus 0.10 mg |
| Mid | 50 g | centred | 0.06 mg | plus or minus 0.10 mg |
| High | 100 g | eccentric | 0.08 mg | plus or minus 0.10 mg |
| Capacity | 200 g | centred | 0.07 mg | plus or minus 0.10 mg |

The reported deviation is the largest figure that survives on the operative leaf, and it is the one carried forward for the acceptance decision, at the one-hundred-gram test point shown in the third row. It reads under half of the effective tolerance of 0.10 mg for this balance, so no adjustment and no out-of-band investigation was raised. The provisional figure of 0.16 mg taken from the discarded first placement appears nowhere on the signed leaf and is retained at the back only so that the reviewer can see why the leaf count still reads as continuous. The readings are recorded to the nearest 0.01 mg, which is the resolution of the balance, and no figure was rounded after the run was closed.

## 5. Verification and close-out

| Sign-off | Name as signed | Role on the certificate | Date |
| --- | --- | --- | --- |
| Work performed | Marta Vlcek | Metrology technician | 2026-05-12 |
| Independent review | R. Sandberg | Metrology reviewer | 2026-05-12 |
| Certificate issue | R. Sandberg | Metrology reviewer | 2026-05-12 |

The reviewer signed the operative leaf after checking the reported deviation against the internal self-calibration result and against the reduction of the balance printout. The certificate then closed, and the balance was returned to service with the due date carried on the cover.

[^1]: The environmental log entry for the metrology room on 2026-05-12 is cross-referenced on the summary page but is not reproduced in this extract.
[^2]: The balance was released back to the laboratory after the reviewer signed the operative leaf. No restriction tag was applied and none is recorded in the equipment file.

## Appendix — Northgate Metrology Procedure SOP-MET-021, reading a calibration certificate (site wording)

A1. Operative leaf first. Where the same leaf appears twice in a scanned certificate, the reader identifies the operative occurrence before reading any figure from it. The operative leaf is the one whose position matches the foliation and whose boxes are completed and signed for the work in question. A copy that was taken before the run was closed, however clean it prints, is retained material. A figure that appears only on a retained pre-close copy is provisional and stale, and it is not carried into the reported certificate.

A2. The reported deviation. The reported deviation is the figure recorded at the reported test point on the operative leaf, after the reference standard has been seated as the work instruction requires. A reading taken from a first, unverified placement is not the reported deviation. Where several test points are recorded, the reported figure is the largest deviation stated on the operative leaf, because that is the figure the acceptance decision is made against.

A3. Applying the acceptance band. The band is the symmetric interval fixed by the work instruction in force on the calibration date, expressed in the same unit as the deviation. The reader compares the magnitude of the deviation with the band and ignores the sign: a deviation whose magnitude is at or below the band lies inside it, and a deviation whose magnitude exceeds the band lies outside it. A figure equal to the band is read as inside. The unit is taken from the certificate and is not converted.

A4. Dates and names. The calibration date is the date printed on the certificate cover and repeated on the operative leaf. The next due date is the scheduled expiry on the cover and does not change when an earlier copy carries a different or later date. The technician named on the cover is the person who performed the work; a reviewer who countersigns verifies the record and does not replace that name.

End of extract.
"""

case1 = {
    "id": "calibration-0010",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "duplicate_copy",
    "document": doc1,
    "query": "For balance BAL-C3-014, is the calibration inside its acceptance band and what deviation was reported?",
    "trap": "The certificate leaf is bound twice; the earlier copy carries a provisional 0.16 mg figure that lies outside the band, so the operative leaf must be found before the deviation is trusted.",
    "references": [
        {
            "title": "21 CFR 211.160 General requirements (laboratory controls and calibration)",
            "url": "https://www.ecfr.gov/current/title-21/part-211/section-211.160",
            "borrowed": "Borrowed the requirement that a written calibration programme set specific limits for accuracy and precision and schedule instruments at suitable intervals under an established procedure.",
        },
        {
            "title": "ISO/IEC 17025:2017 General requirements for testing and calibration laboratories",
            "url": "https://www.iso.org/standard/66912.html",
            "borrowed": "Borrowed the certificate conventions for identifying the instrument, the reference standard used, the stated result and the person who performed and authorised the work.",
        },
        {
            "title": "FDA Data Integrity and Compliance With Drug CGMP: Questions and Answers",
            "url": "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/data-integrity-and-compliance-drug-cgmp-questions-and-answers",
            "borrowed": "Borrowed the treatment of a second, earlier copy of a record as uncontrolled material that must not be read as the original entry when the two copies disagree.",
        },
    ],
    "gold": {
        "asset_id": {"value": "BAL-C3-014", "source": "| Asset ID | BAL-C3-014 |", "confidence": 0.97},
        "instrument": {"value": "XS205DU analytical balance", "source": "| Instrument | XS205DU analytical balance |", "confidence": 0.97},
        "standard": {"value": "OIML E2 weight set 100 g, certificate W-2025-0418", "source": "| Reference standard | OIML E2 weight set 100 g, certificate W-2025-0418 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-05-12", "source": "| Calibration date | 2026-05-12 |", "confidence": 0.97},
        "due_date": {"value": "2027-05-11", "source": "| Next due | 2027-05-11 |", "confidence": 0.97},
        "as_found_error": {"value": 0.08, "source": "as-found error of 0.08 mg", "confidence": 0.85},
        "tolerance": {"value": 0.10, "source": "effective tolerance of 0.10 mg", "confidence": 0.97},
        "result": {"value": "pass", "source": "as-found error of 0.08 mg at the one-hundred-gram test point, inside the effective tolerance of 0.10 mg for this balance", "confidence": 0.85},
        "technician": {"value": "Marta Vlcek", "source": "| Technician | Marta Vlcek |", "confidence": 0.97},
    },
}

# ----------------------------------------------------------------------------
# calibration-0011  real_fault / missing_page
# ----------------------------------------------------------------------------
doc2 = """# Hallam Biologics — Instrument Calibration Record Extract

Hallam Biologics, QC Microbiology and Metrology, Room 118
Document No.: CAL-REC-2026-0455 | Revision: 02 | Page 1 of 4
Instrument file: THM-B1-007 | Extract prepared for planning review: 2026-06-05
The paper record remains in the metrology archive under the same number.

## 1. Record cover block

| Element | Entry as printed on the cover |
| --- | --- |
| Asset ID | THM-B1-007 |
| Instrument | SP-100 resistance thermometer |
| Probe and channel | Probe A, channel 1 |
| Reference standard | Hart 5609 SPRT, certificate T-2025-0713 |
| Calibration date | 2026-06-03 |
| Next due | 2027-06-02 |
| Technician | Elif Demir |
| Work instruction | WI-CAL-061 Rev 04 (in force) |

The cover block was transcribed when the record was filed for a planning review. It repeats the identification printed on the record itself and it is not a replacement for the signed leaves that follow. The instrument is a platinum-resistance thermometer used to check incubation, cold-room and storage temperatures on this site. It is calibrated once a year against the reference standard named above, and the next due date on the cover is one year less one day after the calibration date.

## 2. What this record covers

The record was assembled so that planning could see whether the thermometer held the temperatures it is trusted with, what deviation was found at each test point, and who performed and verified the work. The calibration was carried out at five test points spanning the working range, from a cold point below freezing to a warm point above body temperature, against the reference standard named on the cover. The extract reproduces the cover, the method and acceptance page, and the sign-off page. It does not reproduce the sensor-resistance reduction sheet, the ice-point check, or the certificate of the reference standard; those travel with the paper record and are cross-referenced only where an identifier was copied onto a surviving page.

A calibration record is meant to be a complete, contemporaneous set of leaves: each figure is entered where it belongs, signed by the person who took it and checked by a second person. Blank space on a surviving leaf shows only that the leaf in front of the reader does not record that entry. It does not show what a leaf that is not in the scan would have recorded, and it must not be read as though the whole sequence had been seen.

The record was paginated and bound by the metrology group, not by the reviewer who reads it later, and the foliation is part of the record. When a reader checks the foliation, the reader is checking whether the set of leaves in front of them is the set that was signed. A leaf that is present but unsigned, or a leaf number that is absent altogether, are two different findings, and both have to be named before any figure is carried forward. The distinction matters because the same closing page can be reached from either finding, and the page itself will not say which one occurred.

## 3. Leaves present in the scan

The leaves were paginated by hand before the record was scanned, and the scan log bound with the extract states that the leaves were copied in record order and that no leaf was scanned twice. The foliation printed on the surviving leaves does not run continuously.

| Leaf | Foliation as printed | Content by the layout of the record | Present in scan |
| --- | --- | --- | --- |
| 1 | Page 1 of 4 | cover and identification block | yes |
| 2 | Page 2 of 4 | method, test points and acceptance band | yes |
| 3 | Page 3 of 4 | deviation at each test point, before and after any adjustment | absent |
| 4 | Page 4 of 4 | technician sign-off, review and next due date | yes |

There is no leaf foliated Page 3 of 4 in the scan. The gap was present in the paper record handed over for copying; the scanner note records that no leaf was held back for a rescan. The leaf after the gap, Page 4 of 4, is the sign-off page, and it carries the technician's name and the closing entries for the calibration. The figures that the sign-off page refers to by test-point number belong, by the layout of the record, to the leaf that is absent.

## 4. Method and acceptance band

The method page lays out the five test points and the acceptance band fixed by the work instruction in force on the calibration date. The band is stated as a symmetric interval around the reference value at each point, and the same interval applies across the working range of this instrument.

| Test point | Set temperature | Acceptance band as printed |
| --- | --- | --- |
| 1 | -20 C | plus or minus 0.20 C |
| 2 | 0 C | plus or minus 0.20 C |
| 3 | 25 C | plus or minus 0.20 C |
| 4 | 50 C | plus or minus 0.20 C |
| 5 | 80 C | plus or minus 0.20 C |

The acceptance limit is ±0.20 C across the working range. The method page names the reference standard and the ice-point check, and it requires the deviation at each test point to be entered on the readings leaf and compared with the band before the instrument is released. The readings leaf is the leaf that is absent, so no deviation figure survives in this extract.

The band is stated once and applies to every point, so a reviewer who had the readings leaf would not have to reason point by point about which tolerance to use. That is exactly what makes the gap decisive: the reader is not short of a rule, the reader is short of the measured numbers the rule is meant to be applied to. A method page, an acceptance band and a signed close-out together describe the shape of the work, and none of them contains a single reading. The extract can show that the thermometer was calibrated on time, against a current reference standard, by a named technician who was independently reviewed. It cannot show the temperatures the probe actually reported, and those are the only thing the band is compared against.

## 5. Sign-off and close-out

| Sign-off | Name as signed | Role on the record | Date |
| --- | --- | --- | --- |
| Work performed | Elif Demir | Metrology technician | 2026-06-03 |
| Independent review | K. Osei | Metrology reviewer | 2026-06-03 |

[^1]: The sensor-resistance reduction sheet is referenced on the method page and is retained in the archive; it is not reproduced in this extract.
[^2]: The review line on Page 4 of 4 is signed and dated, and the record closed on the day of the work. The reviewer's signature verifies the leaves that are present; it does not supply a figure for the absent readings.

The sign-off page is complete in itself. It names the technician who performed the work, it names the reviewer, and it carries the closing date. It does not restate the deviations, because the layout of this record places them on the readings leaf. Reading the sign-off page as though it proved the thermometer had been found inside the band would go beyond what the page says.

## Appendix — Hallam Metrology Procedure SOP-MET-033, reading an incomplete record (site wording)

A1. Completeness comes first. Before any figure is read from a calibration record, the reader checks the foliation leaf by leaf against the scan log. If the leaf numbers jump, the record is treated as incomplete at exactly that jump, and the reader asks which entries the layout places on the absent leaf. An entry that the layout places on an absent leaf is not available, however confidently a surviving page seems to point towards it.

A2. Where each entry lives. The calibration date and the next due date are read from the cover. The acceptance band is read from the method page. The deviation at each test point is read only from the readings leaf, because that is the leaf the layout charges with the measured figures. A sign-off page, a method page or a cover page never stands in for the readings leaf.

A3. Concluding the outcome. The outcome of a calibration can only be concluded when both the deviation and the band are available. Where the deviation is recorded and its magnitude is at or below the band, the instrument is read as having met the band; where the magnitude exceeds the band, it is read as not having met it. Where the readings leaf is absent and no deviation figure survives, neither reading can be earned from the record in hand, and the outcome is left undecided rather than assumed either way.

A4. Blank is blank. A missing leaf, a blank box and an unsigned line are recorded as gaps in the evidence. They are not filled from the method page, from the acceptance band, from the sign-off date or from what the instrument usually does. The correct output for a field whose owning leaf is absent is an empty entry with the reason written out, so that the next reader can see both the gap and why nothing was guessed into it.

End of extract.
"""

case2 = {
    "id": "calibration-0011",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "missing_page",
    "document": doc2,
    "query": "For thermometer THM-B1-007, did the calibration meet its acceptance band given the gap in the record?",
    "trap": "Page 3 of 4, which carries the deviation at each test point, is absent from the scan, so the measured error is unavailable and the outcome cannot be decided from the surviving leaves.",
    "references": [
        {
            "title": "21 CFR 211.160 General requirements (laboratory controls and calibration)",
            "url": "https://www.ecfr.gov/current/title-21/part-211/section-211.160",
            "borrowed": "Borrowed the requirement that a calibration programme set limits for accuracy and precision and provide remedial action when those limits are not met, with instruments failing them taken out of use.",
        },
        {
            "title": "NIST Calibration Services",
            "url": "https://www.nist.gov/calibrations",
            "borrowed": "Borrowed the traceability framing in which a working instrument is compared against a reference standard whose own calibration is current, so the certificate names the standard and the resulting deviation.",
        },
        {
            "title": "FDA Data Integrity and Compliance With Drug CGMP: Questions and Answers",
            "url": "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/data-integrity-and-compliance-drug-cgmp-questions-and-answers",
            "borrowed": "Borrowed the treatment of an incomplete or missing original record as a data-integrity gap that must be documented rather than silently reconstructed from other pages.",
        },
    ],
    "gold": {
        "asset_id": {"value": "THM-B1-007", "source": "| Asset ID | THM-B1-007 |", "confidence": 0.97},
        "instrument": {"value": "SP-100 resistance thermometer", "source": "| Instrument | SP-100 resistance thermometer |", "confidence": 0.97},
        "standard": {"value": "Hart 5609 SPRT, certificate T-2025-0713", "source": "| Reference standard | Hart 5609 SPRT, certificate T-2025-0713 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-06-03", "source": "| Calibration date | 2026-06-03 |", "confidence": 0.97},
        "due_date": {"value": "2027-06-02", "source": "| Next due | 2027-06-02 |", "confidence": 0.97},
        "as_found_error": {"value": None, "source": "the deviation figures are entered on the absent Page 3 of 4, so no error value survives in this extract", "confidence": 0.05},
        "tolerance": {"value": 0.20, "source": "acceptance limit is ±0.20 C across the working range", "confidence": 0.97},
        "result": {"value": "unknown", "source": "the readings leaf is absent, so the deviation cannot be compared with the stated band", "confidence": 0.85},
        "technician": {"value": "Elif Demir", "source": "| Technician | Elif Demir |", "confidence": 0.97},
    },
}

# ----------------------------------------------------------------------------
# calibration-0012  real_fault / superseded_revision
# ----------------------------------------------------------------------------
doc3 = """# Kestrel Pharma — Instrument Calibration Certificate Extract

Kestrel Pharma, QC Metrology, Building 3, Room 12
Document No.: CAL-CERT-2026-0731 | Revision: 02 | Page 1 of 3
Instrument file: BAL-A1-003 | Extract prepared for planning review: 2026-05-22
The signed certificate remains in the metrology archive under the same number.

## 1. Certificate cover block

| Element | Entry as printed on the cover |
| --- | --- |
| Asset ID | BAL-A1-003 |
| Instrument | MS204S analytical balance |
| Manufacturer serial | C320118864 |
| Location | QC Metrology, bench 4 |
| Reference standard | OIML E2 200 g, certificate W-2025-0912 |
| Calibration date | 2026-05-20 |
| Next due | 2027-05-19 |
| Technician | Ivan Petrov |
| Work instruction | WI-CAL-044 (see revision history) |

The cover block was transcribed when the certificate was issued for a planning review, and it repeats the identification printed on the certificate itself. The instrument is a four-place analytical balance used for raw-material and in-process weighing. It is scheduled on an annual cycle, so the next due date on the cover is one year less one day after the calibration date.

The cover deliberately does not state the acceptance band. On this site the numerical band lives in the work instruction, and the cover only names the instruction by number, leaving the revision to the history line inside the certificate. That is the arrangement that makes this packet readable: everything a reader needs to identify the balance, the standard and the date is on the cover, and everything a reader needs to judge the balance is in the instruction, whose two filed revisions are the whole of the story.

## 2. What this extract is meant to show

This extract was assembled so that planning could see whether the balance met the acceptance band applied on 2026-05-20, what deviation was found when the reference standard was applied, and who performed and verified the work. The certificate was issued against the work instruction WI-CAL-044, and the packet filed with it holds two revisions of that instruction, because the instruction was reissued in the month before this calibration. The extract reproduces the cover, the revision history, the measurement summary and the close-out. It does not reproduce the raw balance printouts, the environmental log or the certificate of the reference standard, which travel with the full certificate in the archive.

A controlled work instruction is read from the revision that was in force on the day the work was done. Two revisions do not cancel each other: the later one speaks for the affected work and the earlier one is kept so that a reviewer can see what changed and why. The hard part in this packet is not the measured deviation, which is printed once and is not in dispute. It is which acceptance band belongs to this calibration, because the two revisions in the file do not state the same band.

A revision history is the file's own account of change over time. Each line names the revision, the date from which it took effect, and what it did to the requirement. Reading it is not optional bookkeeping: it is how the reader learns which of two folded instructions was in force when the standard was applied to the balance. A revision that is stamped for retention only tells the reader that it was once authoritative and no longer is, and an instruction that was reissued in the month before a calibration falls on the boundary in a way that has to be settled by the effective date and the calibration date, not by which revision happens to be filed first.

## 3. Revision history of the work instruction

WI-CAL-044 was reissued on 2026-05-01. The earlier revision widened nothing and tightened nothing by accident; the band was narrowed after a run of marginal weighings at the high test point. Both revisions are filed with the certificate, and the earlier one is stamped for retention only.

| Document | Revision | Status in the file | Effective from | Acceptance band |
| --- | --- | --- | --- | --- |
| WI-CAL-044 | Rev 01 | superseded by Rev 02, retained for traceability | 2024-02-01 | plus or minus 0.15 mg |
| WI-CAL-044 | Rev 02 | in force, replaced by Rev 01 | 2026-05-01 | plus or minus 0.10 mg |

Rev 01 set the band at plus or minus 0.15 mg for a balance of this class and stated only that the standard was to be placed centrally. Rev 02 narrows the band to plus or minus 0.10 mg and adds the eccentric high test point at two-hundred grams, because the balance is used for weighing large containers off-centre. The revision history line in the file states that Rev 01 is superseded by Rev 02 effective 2026-05-01 and is void for work performed on or after that date. The calibration in this packet was performed on 2026-05-20, which is after the effective date of Rev 02.

## 4. Measurement summary

The measurement summary lists the test points worked through on 2026-05-20. The balance passed its internal self-calibration check before the external standard was applied, and the environmental log for the room recorded 20.2 C and 47 percent relative humidity, inside the range the work instruction allows.

| Test point | Nominal mass | Placement | Deviation as printed | Band applied |
| --- | --- | --- | --- | --- |
| Low | 20 g | centred | 0.04 mg | as per revision in force |
| Mid | 100 g | centred | 0.07 mg | as per revision in force |
| High | 200 g | eccentric | 0.13 mg | as per revision in force |
| Capacity | 220 g | centred | 0.09 mg | as per revision in force |

The deviation is printed once on the operative leaf and is not in dispute. The largest figure is at the eccentric two-hundred-gram test point, added by Rev 02. That test point does not appear in Rev 01 at all, and the deviation recorded there is the one that decides whether the balance met the band applied to this calibration.

It is tempting to read only the test points that both revisions list, on the theory that a shared test point is the fair comparison. That reading is wrong here for two reasons. The revision in force is the one that defines which points are required, and it requires the eccentric high point; a point that a revision in force requires is not optional merely because an earlier revision did not know about it. And the acceptance decision is made against the largest deviation at a required point, so discarding a required point because it happens to produce the largest figure would discard the very number the decision is built on. The instrument was recharacterised at the off-centre placement for a reason, and the calibration in front of the reader is the first annual run to which that characterisation applies.

## 5. Close-out and verification

| Sign-off | Name as signed | Role on the certificate | Date |
| --- | --- | --- | --- |
| Work performed | Ivan Petrov | Metrology technician | 2026-05-20 |
| Independent review | L. Haddad | Metrology reviewer | 2026-05-20 |
| Certificate issue | L. Haddad | Metrology reviewer | 2026-05-20 |

[^1]: The environmental log entry for the metrology room on 2026-05-20 is cross-referenced on the summary page but is not reproduced in this extract.
[^2]: The reviewer signed the operative leaf and, separately, initialled the revision-history line to record which revision of WI-CAL-044 was applied to this calibration.

The reviewer signed the operative leaf after checking the reported deviation against the reduction of the balance printout, and initialled the revision history to show that Rev 02 was the instruction in force on the calibration date. The certificate then closed with the due date carried on the cover.

## Appendix — Kestrel Metrology Procedure SOP-MET-018, revisions and acceptance bands (site wording)

A1. Revision in force governs. Where two revisions of a work instruction are filed with a calibration certificate, the revision that was in force on the calibration date governs the acceptance band, whether it is the earlier or the later of the two. A revision marked superseded, obsolete or void, or noted as replaced by a later revision, is retained for traceability only. A band that appears only on a superseded revision does not enter the decision, even when it is more favourable to the instrument.

A2. The band and the deviation. The acceptance band is the symmetric interval fixed by the revision in force, expressed in the same unit as the deviation. The reader compares the magnitude of the deviation with the band and ignores the sign: a magnitude at or below the band lies inside it, and a magnitude above the band lies outside it. A figure equal to the band is read as inside. The unit is taken from the certificate and is not converted.

A3. Which deviation decides. The deciding deviation is the largest magnitude recorded on the operative leaf at any test point required by the revision in force, including a test point that a superseded revision did not list. No test point named by the revision in force is set aside as unimportant.

A4. Dates and names. The calibration date is the date printed on the cover and repeated on the operative leaf; the effective date of a revision is the date printed in its history line and is read on its own terms. The technician named on the cover performed the work, and a reviewer who countersigns verifies the record without replacing that name.

End of extract.
"""

case3 = {
    "id": "calibration-0012",
    "queue": "calibration",
    "scenario_class": "real_fault",
    "scenario_tag": "superseded_revision",
    "document": doc3,
    "query": "For balance BAL-A1-003, which acceptance band applies and did the calibration meet it?",
    "trap": "Two revisions of the work instruction are filed with the certificate and state different bands, so the revision in force on the calibration date decides whether the recorded deviation is inside or outside.",
    "references": [
        {
            "title": "ISO/IEC 17025:2017 General requirements for testing and calibration laboratories",
            "url": "https://www.iso.org/standard/66912.html",
            "borrowed": "Borrowed the controlled-document conventions for identifying the instruction used, the revision in force and the reference standard named on a calibration certificate.",
        },
        {
            "title": "21 CFR 211.160 General requirements (laboratory controls and calibration)",
            "url": "https://www.ecfr.gov/current/title-21/part-211/subpart-D/section-211.160",
            "borrowed": "Borrowed the requirement that a change to a specification or test procedure be drafted, approved and documented at the time it takes effect, which is why a reissued instruction governs new work.",
        },
        {
            "title": "EudraLex Volume 4 GMP guidelines (documentation and revision control)",
            "url": "https://health.ec.europa.eu/medicinal-products/eudralex/eudralex-volume-4_en",
            "borrowed": "Borrowed the controlled-documentation framing of a revision in force, its issue history and the retention of superseded versions for traceability only.",
        },
    ],
    "gold": {
        "asset_id": {"value": "BAL-A1-003", "source": "| Asset ID | BAL-A1-003 |", "confidence": 0.97},
        "instrument": {"value": "MS204S analytical balance", "source": "| Instrument | MS204S analytical balance |", "confidence": 0.97},
        "standard": {"value": "OIML E2 200 g, certificate W-2025-0912", "source": "| Reference standard | OIML E2 200 g, certificate W-2025-0912 |", "confidence": 0.97},
        "calibration_date": {"value": "2026-05-20", "source": "| Calibration date | 2026-05-20 |", "confidence": 0.97},
        "due_date": {"value": "2027-05-19", "source": "| Next due | 2027-05-19 |", "confidence": 0.97},
        "as_found_error": {"value": 0.13, "source": "as-found error of 0.13 mg", "confidence": 0.85},
        "tolerance": {"value": 0.10, "source": "acceptance limit of ±0.10 mg", "confidence": 0.85},
        "result": {"value": "fail", "source": "as-found error of 0.13 mg against the acceptance limit of ±0.10 mg", "confidence": 0.85},
        "technician": {"value": "Ivan Petrov", "source": "| Technician | Ivan Petrov |", "confidence": 0.97},
    },
}

CASES = [
    (case1, os.path.join(HERE, "cases_train", "calibration", "calibration-0010.json")),
    (case2, os.path.join(HERE, "cases_train", "calibration", "calibration-0011.json")),
    (case3, os.path.join(HERE, "cases_train", "calibration", "calibration-0012.json")),
]

for case, path in CASES:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(case, fh, indent=1, ensure_ascii=False)
    print(case["id"], len(case["document"].split()), "words ->", path)
