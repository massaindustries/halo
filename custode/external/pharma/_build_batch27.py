#!/usr/bin/env python3
"""Build TRAIN batch 27: calibration clean_multipage / clean_narrative / clean_structured."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "calibration")
os.makedirs(OUT, exist_ok=True)

DOC1 = """
# Dissolved-Oxygen Meter Calibration Certificate — DO-2026-04117

| Document control | Entry |
| --- | --- |
| Certificate number | DO-2026-04117 |
| Certificate revision | Rev 1 |
| Date of issue | 2026-02-20 |
| Packet pagination | Page 1 of 3 |
| Issuing laboratory | Calder Vale Metrology Ltd, Warrington |
| Service performed at | Owner site, Purified Water Plant, sampling panel 2 |
| Field of accreditation | Dissolved oxygen and electrochemistry |
| Compiled by | Metrology desk, Warrington |

## 1. Identification of the item

This certificate records one calibration visit to a single dissolved-oxygen meter, carried out at the owner site and issued a few days afterwards. The meter is named by the asset number printed on its own label and repeated in each heading and in the identification table, so that a reviewer does not have to resolve a shortened workshop code before matching the certificate to the instrument on the panel. The certificate covers one instrument only. Other meters visited at the same plant on the same day are recorded on separate certificates and are not reproduced here.

The instrument is an optical dissolved-oxygen meter used to check the dissolved-oxygen level of purified water at the sampling panel before the water is released to the loop. It is serviced on a fixed schedule because the reading it produces supports a release decision for the water it checks. The visit recorded in this packet was the scheduled periodic visit. No unscheduled repair was performed, the luminescent sensor cap was not replaced and the meter required no adjustment, so the reading taken on arrival stands as the reading of record and no second set of readings is reported for the primary check point.

| Instrument identification | Entry |
| --- | --- |
| Instrument identifier | DO-2026-51E8T3 |
| Instrument | Optical dissolved-oxygen meter |
| Manufacturer model | HQ40d meter with LDO101 probe |
| Serial number | 2045-771903 |
| Sensor type | Luminescent optical dissolved-oxygen probe |
| Label check | Label font read back cleanly; the asset number matched the service order |
| Condition on arrival | Sensor cap intact, cable sound, display steady |

## 2. Reference standard and traceability

The visit was performed against water-saturated air at the local barometric pressure, whose oxygen content is related to the unit of dissolved-oxygen saturation through the solubility of oxygen in air-saturated water. The reference value is therefore fixed by the local barometric pressure and the ambient temperature, both of which are stated on the certificate, and the same values are quoted in the metrology register entry for this visit. The reference procedure is itself checked against the owner's working instruction whenever the barometer is recalibrated, and its record was current on the day of the visit.

| Reference and method | Entry |
| --- | --- |
| Reference standard | water-saturated air (barometric reference) |
| Reference record | DO-WSA-0431, current to 2027-01-31 |
| Zero check standard | certified zero-oxygen solution |
| Method | One-point calibration in water-saturated air |
| Local barometric pressure | 101.3 kPa |
| Ambient temperature | 20.8 °C |

The chain of traceability matters to a reviewer who has to decide whether the reading taken on this visit can support a release decision. The reference value expressed as percent saturation depends on the barometric pressure at the panel, which is recorded above, and the certificate states that pressure rather than leaving the reader to assume standard sea-level conditions. Nothing in this packet is inferred from a calibration sticker or from a service interval; every entry describes work the laboratory reported as completed on the day stated.

## 3. Readings taken on arrival

The meter was checked against water-saturated air at the start of the visit, before any sample was read, and the figure found on arrival was written onto the certificate. The laboratory does not round an instrument reading to a neat figure; the reading is transcribed at the resolution the display shows. Because no adjustment was made, the arrival reading stands as the reading of record for the primary check point. A reader who needs the reading after an adjustment will not find one here, because none was made.

| Reading at the primary point | Entry |
| --- | --- |
| As-found error | -1.4 % saturation |
| Stated tolerance | ±2.0 % saturation |
| Repeatability, five readings | 0.6 % saturation |
| Stabilisation time before the reading | 5 minutes |
| Display resolution | 0.1 % saturation |

The as-found error of -1.4 % saturation is compared with the stated tolerance of ±2.0 % saturation under the desk procedure set out in the appendix. Both figures are copied from the certificate and neither is recalculated by the desk.

Footnote (a): the as-found error is the deviation of the meter reading from the reference value at the primary check point, expressed in the unit the laboratory reports, which is percent saturation.

## 4. Conditions and handling during the visit

Ambient conditions are noted because a reading taken outside the stated conditions would have to be repeated. The probe was allowed to polarise and to reach thermal equilibrium before the first reading, the sensor face was blotted free of water droplets, and the storage sleeve was fitted with a moistened sponge so that the air above the sensor stayed saturated. Handling marks and transport notes are copied from the work order and are not rewritten by the metrology desk.

| Handling record | Entry |
| --- | --- |
| Warm-up before the first reading | 15 minutes |
| Readings taken | five at the primary point, one at the zero point |
| Adjustment made | none |
| Transport notes | none recorded for this visit |

## Page 2 of 3

## 5. The second check point and the reading of record

The visit also included a zero-oxygen check, performed with a certified zero-oxygen solution, and the figure found there is reported in the table below. That figure is recorded for information and confirms that the sensor responds at the low end of its range; it is not the reading against which the visit is judged. The reading of record is the as-found error at the primary check point in section 3, and the appendix states which point that is and why. Keeping both rows visible means that a reviewer can see the whole visit rather than a single figure lifted out of it.

| Second check point | Entry |
| --- | --- |
| Zero-oxygen check | 0.2 % saturation |
| Zero-point tolerance applied at the desk | 0.5 % saturation |
| Barometric pressure during the zero check | 101.3 kPa |
| Purpose of this row | informational, not the reading of record |

## 6. Next due date and the approved interval

The certificate states the next due date directly, so a planner does not have to advance the calibration date by an interval to schedule the next visit. The owner sets the interval, and the approved interval for this class of meter is twelve months, which agrees with the date printed below. A reminder is raised thirty days before the due date so that the visit can be booked without letting the calibration lapse.

| Scheduling | Entry |
| --- | --- |
| Calibration date | 2026-02-17 |
| Next due date | 2027-02-17 |
| Approved interval | 12 months |
| Reminder lead time | 30 days |

## 7. Authorisation and issue

The person who performed the visit signed the certificate, and that name is carried into the register entry for the same visit. The signature block below is reproduced from the signed original; the desk does not add a signature of its own. A reviewer who has to trace a particular reading should quote the certificate number, the asset number and the calibration date when raising a query, so that the correct visit is found without searching the whole history of the panel.

| Authorisation | Entry |
| --- | --- |
| Certifying technician | Priya Raghunathan |
| Signature | [signed] P. Raghunathan |
| Date signed | 2026-02-20 |
| Countersignature | Metrology desk reviewer |
| Original file | held with the signed certificate behind the compiled copy |

## Page 3 of 3

## 8. What this packet does and does not claim

This packet shows which instrument was visited, which reference was used, what the meter read on arrival, and who signed the certificate. It does not claim that the meter will hold that reading forever, and it does not replace the owner's own acceptance decision for the water checked with the meter. Where the laboratory and the register record different figures for the same visit, the reader is directed to the appendix rather than left to choose between them. A doubtful identifier is queried with the laboratory rather than silently corrected by the desk.

Where a figure on this certificate disagrees with the register entry kept beside it, the desk does not average the two and does not prefer the more convenient one. The appendix names which source governs, and the superseded figure is retained unchanged so that the correction can be traced. A reviewer who finds a reading that looks unusual should quote the certificate number and the asset number rather than the workshop nickname of the panel.

## Appendix — the metrology desk procedure for reading this certificate

### A.1 Judging a visit by the error against the tolerance

Compare the recorded as-found error at the primary check point with the stated tolerance on the certificate. A visit whose recorded error is no larger in magnitude than the tolerance is recorded as an acceptable visit. A visit whose recorded error is larger in magnitude than the tolerance is recorded as a non-conforming visit. A visit that the certificate sets aside because the reference could not be verified is recorded as an undetermined visit, whatever the recorded error. Where the certificate records neither an error nor a tolerance, the visit is left undetermined.

| Certificate wording | Recorded judgement |
| --- | --- |
| error no larger in magnitude than the tolerance | acceptable visit |
| error larger in magnitude than the tolerance | non-conforming visit |
| reference could not be verified, visit set aside | undetermined visit |
| no error or no tolerance recorded | undetermined visit |

### A.2 Which check point is the reading of record

The reading of record is the as-found error at the primary check point, that is, the check point whose nominal value sits inside the meter's routine working range. A check point outside that range, such as a zero-oxygen check, is recorded as an informational reading and is never the reading against which the visit is judged.

### A.3 Sources in this file

Each figure is taken from the source named beside it. The certificate is the document of record, and the register entry for the same visit is kept together with it so that any figure can be traced back to the document that supplied it.

### A.4 Unreadable entries

Where a printed entry cannot be read on the scanned certificate, the desk transcribes that entry as unreadable rather than estimating it from the surrounding text, and asks the laboratory for the original before the entry is used in a summary.

Footnotes: (1) Barometric pressure is recorded in kPa as printed by the laboratory. (2) The reference record is held by the metrology desk and is not reproduced in this packet. (3) The primary check point was the point used for routine checking of the purified water.
""".strip()

DOC2 = """
# Calibration memorandum — one melting-point apparatus visit

To: metrology desk file (MP-2026-01884)
From: Dario Fenwick, metrology desk
Date: 2026-04-13
Subject: certificate and register entry for the melting-point visit described below

## How to read this memorandum

This memorandum gathers the metrology paperwork for one melting-point apparatus, together with the certificate issued after the most recent service visit and the notes kept by the laboratory that performed it. The apparatus is kept on the metrology schedule because it produces readings on which a release decision is taken for the material tested with it. The certificate is written by the calibration laboratory and is filed here unchanged, so the wording a reviewer reads is the wording the laboratory issued. Each figure in the packet is accompanied by the source from which the desk took it, and the tables below name that source.

The desk compiles this kind of memorandum when a work order is raised for the apparatus or when an auditor asks to see the metrology history behind a measurement. The packet describes one visit only. Paperwork for other instruments serviced at the same laboratory on the same days is filed separately and is not mixed into this memorandum.

| Document control | Entry |
| --- | --- |
| File reference | MP-2026-01884 |
| Memorandum revision | Rev 1 |
| Page | Page 1 of 2 |
| Instrument identifier | MPA-2026-42C7L6 |
| Instrument | Automatic melting-point apparatus |
| Compiled | 2026-04-13 by Dario Fenwick, metrology desk |
| Sources filed behind this memorandum | certificate, instrument logbook extract, work order |

## Why this apparatus is on the schedule

An automatic melting-point apparatus measures the temperature at which a crystalline material changes to a clear liquid, and that figure is one of the identity tests used to confirm that a raw material is the substance the label claims. Because the reading it produces feeds a release decision, the apparatus is treated as an instrument whose performance has to be shown rather than assumed. The service visit recorded here is the periodic visit; it is not a repair, and no furnace component was replaced at this visit.

The memorandum is deliberately short on interpretation. The desk records what the laboratory reported, names the reference used, and leaves the judgement of the visit to the procedure in the appendix. A reviewer who wants to know whether the visit satisfies the owner's requirement should apply that procedure to the two figures below rather than infer a judgement from the fact that the visit was completed.

## Certificate summary

The certificate arrived from the laboratory as a signed file and is added to this collection without editing by the desk. The summary below reproduces the entries that matter to a planner: which reference was used, when the visit was made and when the next one falls due, what the apparatus read on arrival, the tolerance the owner applies, and who signed the certificate.

| Field | Entry |
| --- | --- |
| Instrument identifier | MPA-2026-42C7L6 |
| Instrument | Automatic melting-point apparatus |
| Reference standard | certified benzoic acid reference standard (122.0 °C) |
| Calibration date | 2026-04-09 |
| Next due date | 2027-04-09 |
| As-found error | -0.6 °C |
| Stated tolerance | ±1.0 °C |
| Certifying technician | Elena Vasquez |

The certificate names the reference by its assigned melting point and its own traceable chain, not only by an internal label. The reference set is serviced on its own schedule, and the chain back to the primary standard is quoted on the certificate. Nothing in this memorandum is inferred from a service interval or from a calibration sticker, and no estimate is used to fill a missing reading, date or identifier anywhere in the packet.

## Notes the laboratory added

Reference capillaries are themselves checked against the schedule, and a reading taken at the wrong heating rate would have to be repeated, so the laboratory noted the heating rate and the reference values beside every reading. The furnace was allowed to reach its starting temperature before each capillary was placed, and the clear point was observed through the viewing lens. Where the laboratory and the metrology register record different figures for the same visit, the register that governs is named in the appendix, and the reader is directed there rather than left to choose between two numbers.

| Visit note | Entry |
| --- | --- |
| References used at this visit | benzoic acid, vanillin |
| Heating rate | 1.0 °C/min |
| Start below the expected clear point | 5 °C |
| Furnace component replaced at this visit | none |
| Adjustment made | none |

## What the certificate does and does not say

The certificate reports what the apparatus read on arrival at each reference, in the unit the laboratory uses for temperature, and it names the reference set against which those readings were taken. It does not decide whether the apparatus is fit for the identity test it serves; that decision belongs to the owner and is taken with the tolerance stated in the summary table. The certificate also does not promise that the apparatus will hold the same reading until the next due date, and it says nothing about samples measured between visits. A reviewer who needs a reading after an adjustment will not find one in this packet, because no adjustment was made at this visit and the arrival reading therefore stands as the reading of record.

Two things follow from that. First, the figures in the summary table are the figures of record for the visit, and they are copied, not recalculated, by the desk. Second, the judgement of the visit is not stated anywhere in the certificate; it is produced by applying the procedure in the appendix to the as-found error and the stated tolerance. A reader who marks the visit as satisfactory merely because the laboratory completed it would be substituting an assumption for the recorded figures, and that assumption is exactly what the appendix rule is written to prevent.

## Where each figure comes from

The desk keeps a small index so that any figure in this memorandum can be traced to the document that supplied it. The index is not a separate record of its own; it points at the certificate and the instrument logbook extract that sit behind it, so that an auditor can move from a figure back to its page without searching the whole file.

| Figure | Source document | Kept where |
| --- | --- | --- |
| reference standard | certificate, traceability section | behind this memorandum |
| calibration date and next due date | certificate, scheduling section | behind this memorandum |
| as-found error and tolerance | certificate, readings section | behind this memorandum |
| certifying technician | certificate, signature block | signed original retained |

## Reading this packet

An auditor who opens this memorandum is invited to compare the as-found error with the tolerance, using the rule in the appendix, and to treat the certificate as the document of record. The desk keeps an incomplete metrology history visible, because a gap that has been smoothed away cannot later be investigated. The compiled copy is retained with the apparatus record and the work orders that surround the visit, and the original signed file is kept behind the compiled copy so that any entry can be traced back to the laboratory.

## Page 2 of 2

## Appendix — the metrology desk procedure for reading this memorandum

### A.1 Judging a visit by the error against the tolerance

Compare the recorded as-found error with the stated tolerance on the certificate. A visit whose recorded error is no larger in magnitude than the tolerance is recorded as an acceptable visit. A visit whose recorded error is larger in magnitude than the tolerance is recorded as a non-conforming visit. A visit that the certificate sets aside because the reference could not be verified is recorded as an undetermined visit, whatever the recorded error. Where the certificate records neither an error nor a tolerance, the visit is left undetermined.

The as-found error of -0.6 °C is compared with the stated tolerance of ±1.0 °C under this procedure.

| Certificate wording | Recorded judgement |
| --- | --- |
| error no larger in magnitude than the tolerance | acceptable visit |
| error larger in magnitude than the tolerance | non-conforming visit |
| reference could not be verified, visit set aside | undetermined visit |
| no error or no tolerance recorded | undetermined visit |

### A.2 Which reference sets the reading of record

Where the visit checked more than one reference, the reading of record is the as-found error at the reference whose assigned melting point falls inside the working range the apparatus is used over. A reference outside that range is recorded as an informational reading and is not the reading against which the visit is judged.

### A.3 Sources in this file

Each figure in the certificate summary is taken from the source named beside it, and the instrument logbook extract is the metrology register entry for the same visit. Where the certificate and the instrument logbook extract disagree, the instrument logbook extract governs and the certificate figure is retained only as a superseded certificate entry.

### A.4 Unreadable entries

Where a printed entry on a scanned certificate cannot be read, the file transcribes that entry as unreadable rather than estimating it from the surrounding text. An estimated entry is never written into the summary or the tables. Readers who find an unreadable entry should ask the metrology desk for the original certificate.

Footnotes: (1) Temperature figures are recorded as the laboratory printed them, in the unit shown on the certificate. (2) The reference certificate is held by the laboratory and is not reproduced here.
""".strip()

DOC3 = """
# Calibration data sheet — benchtop turbidity meter, CAL-2026-11507

| Data sheet control | Entry |
| --- | --- |
| Data sheet number | CAL-2026-11507 |
| Revision | Rev 2 |
| Date of issue | 2026-06-26 |
| Pagination | Page 1 of 2 |
| Instrument identifier | TUR-2026-63H4Q9 |
| Instrument | Benchtop turbidity meter |
| Register | Water-quality and optical instruments |
| Issued by | Meridian Calibration Services, Leeds |

## 1. Purpose and scope of this data sheet

This data sheet restates one calibration certificate into the rows an equipment database expects. The certificate itself is the document of record and is retained behind this data sheet; the rows below are the desk's transcription and add no judgement of their own. The sheet covers one instrument and one visit, and the identifier is written in full in every header so that no shortened code has to be resolved before the records are matched.

## 2. The instrument

The turbidity meter is used to check the clarity of purified and process water against the owner's specification, and the readings it produces feed a release decision for the water used in processing. The meter is serviced on a fixed schedule because a dirty vial well or a drifting light source can move every reading the meter produces. The visit recorded here is the scheduled periodic visit. The vial well was cleaned before the visit but no optical component was replaced, and the instrument was not adjusted, so the reading taken on arrival stands as the reading of record.

| Instrument record | Entry |
| --- | --- |
| Instrument identifier | TUR-2026-63H4Q9 |
| Instrument | Benchtop turbidity meter |
| Manufacturer model | Hach TL2310 laboratory turbidimeter |
| Serial number | 2310-556021 |
| Measurement unit | NTU |
| Condition on arrival | Vial well clean, optical window free of scratches, display steady |

## 3. Reference standard and traceability

The visit was performed against formazin primary standards whose values are traceable to a formazin concentrate through an unbroken chain of dilutions. The standards carry their own lot record, and that record was current on the day of the visit. The meter is calibrated as a ratio instrument with ratio mode off, so that the reading responds to the scattered light in the way the low-range method requires.

| Reference and conditions | Entry |
| --- | --- |
| Reference standard | formazin primary standards, 20 NTU and 600 NTU |
| Standard lot | FZ-4430, current to 2027-03-31 |
| Method | Ratio mode off, one reading per standard |
| Ambient temperature | 24.2 °C |
| Sample temperature at the reading | 24.2 °C |

## 4. Readings taken on arrival

The meter was checked against the low-range standard at the start of the visit, before any sample was read, and the figure found on arrival was written onto the certificate. The laboratory does not round an instrument reading to a neat figure; the reading is transcribed at the resolution the display shows. No adjustment was made, so no second set of readings is reported for the low-range point.

| Standard, nominal and reading | Nominal | Reading on arrival |
| --- | --- | --- |
| Low-range standard | 20 NTU | 20.6 NTU |
| High-range standard | 600 NTU | 600.9 NTU |
| Repeatability, three readings | — | 0.1 NTU |
| Display resolution | — | 0.001 NTU |

The as-found error of 0.6 NTU is compared with the stated tolerance of ±0.5 NTU under the desk procedure set out in the appendix. Both figures are copied from the certificate and neither is recalculated by the desk.

| Reading of record at the low-range standard | Entry |
| --- | --- |
| As-found error | 0.6 NTU |
| Stated tolerance | ±0.5 NTU |
| Blank reading, dilution water | 0.02 NTU |
| Stray light check | below 0.01 NTU |

Footnote (a): the as-found error is the deviation of the meter reading from the nominal value of a standard, expressed in the unit the laboratory reports.

## 5. The second standard and the reading of record

The visit also included a high-range check against the 600 NTU standard, and that figure is reported in the table in section 4. It is recorded for information and confirms that the meter responds linearly above the low range; it is not the reading against which the visit is judged, because the water the meter checks always sits in the low range. The reading of record is the as-found error at the low-range standard, and the appendix states which standard that is and why.

| Second standard | Entry |
| --- | --- |
| High-range check | 600.9 NTU against a 600 NTU nominal |
| High-range tolerance applied at the desk | ±6.0 NTU |
| Purpose of this row | informational, not the reading of record |

## Page 2 of 2

## 6. Next due date and the approved interval

The certificate states the next due date directly, so a planner does not have to advance the calibration date by an interval to schedule the next visit. The owner sets the interval, and the approved interval for this class of meter is six months, which agrees with the date printed below. A reminder is raised thirty days before the due date so that the visit can be booked without letting the calibration lapse.

| Scheduling | Entry |
| --- | --- |
| Calibration date | 2026-06-23 |
| Next due date | 2026-12-23 |
| Approved interval | 6 months |
| Reminder lead time | 30 days |

## 7. Authorisation and retention

The person who performed the visit signed the certificate, and that name is carried into the register row for the same visit. The signature block below is reproduced from the signed original. The compiled data sheet is retained with the instrument record, and access is limited to the calibration desk, the laboratory named on the certificate and auditors working on the instrument.

| Authorisation | Entry |
| --- | --- |
| Certifying technician | Rohan Deshpande |
| Signature | [signed] R. Deshpande |
| Date signed | 2026-06-26 |
| Countersignature | Calibration desk reviewer |
| Original file | held with the signed certificate behind this data sheet |

## 8. What this data sheet does and does not claim

This data sheet shows which instrument was visited, which standards were used, what the meter read on arrival, and who signed the certificate. It does not claim that the meter will hold those readings forever, and it does not replace the owner's own acceptance decision for the water checked with the meter. A doubtful identifier is queried with the laboratory rather than silently corrected by the desk.

The register does not decide whether the visit satisfies the owner's requirement. That decision follows only from applying the procedure in the appendix to the as-found error and the stated tolerance, both of which are copied from the certificate without recalculation. A reader who marks the visit acceptable because the laboratory completed it, or because the data sheet carries a filing stamp, would be substituting an assumption for the recorded figures.

## Appendix — the calibration desk procedure for reading this data sheet

### A.1 Judging a visit by the error against the tolerance

Compare the recorded as-found error at the low-range standard with the stated tolerance on the certificate. A visit whose recorded error is no larger in magnitude than the tolerance is recorded as an acceptable visit. A visit whose recorded error is larger in magnitude than the tolerance is recorded as a non-conforming visit. A visit that the certificate sets aside because the reference could not be verified is recorded as an undetermined visit, whatever the recorded error. Where the certificate records neither an error nor a tolerance, the visit is left undetermined.

| Certificate wording | Recorded judgement |
| --- | --- |
| error no larger in magnitude than the tolerance | acceptable visit |
| error larger in magnitude than the tolerance | non-conforming visit |
| reference could not be verified, visit set aside | undetermined visit |
| no error or no tolerance recorded | undetermined visit |

### A.2 Which standard is the reading of record

The reading of record is the as-found error at the low-range standard, that is, the standard whose value sits inside the range in which the meter is used. A standard above that range is recorded as an informational reading and is never the reading against which the visit is judged.

### A.3 Sources in this file

Each figure in the readings tables is taken from the source named beside it. The certificate is the document of record, and the register row for the same visit is kept together with it so that any figure can be traced back to the document that supplied it.

### A.4 Unreadable entries

Where a printed entry cannot be read on the scanned certificate, the desk transcribes that entry as unreadable rather than estimating it from the surrounding text, and asks the laboratory for the original before the entry is written into the register.

Footnotes: (1) Turbidity figures are recorded in NTU as printed by the laboratory. (2) The standard lot record is held by the calibration desk and is not reproduced here.
""".strip()

CASES = [
    {
        "id": "calibration-0079",
        "queue": "calibration",
        "scenario_class": "clean",
        "scenario_tag": "clean_multipage",
        "document": DOC1,
        "query": "From this three-page dissolved-oxygen meter certificate, give the instrument identifier and instrument, the reference standard used, the calibration date and next due date, the as-found error against the stated tolerance, the judgement the desk procedure yields for the visit, and the certifying technician.",
        "trap": "A three-page certificate repeats the header on every page and prints a second, informational zero-oxygen reading beside the primary one, so the reader must take the error and tolerance from the primary check point and apply the appendix rule rather than judge the zero check.",
        "references": [
            {"title": "USGS Techniques and Methods 9-A6.2 - Dissolved Oxygen", "url": "https://pubs.usgs.gov/tm/09/a6.2/tm9a6.2.pdf", "borrowed": "The relation between percent saturation, barometric pressure and water-saturated air calibration, and the Oxygen-solubility reference, shape the traceability section of this certificate."},
            {"title": "EPA - Field Measurement of Dissolved Oxygen Operating Procedure (FSBPROC-106)", "url": "https://www.epa.gov/sites/default/files/2017-07/documents/field_do_measurement106_af.r4.pdf", "borrowed": "The water-saturated-air calibration method, the barometric-pressure dependence and the practice of recording the arrival reading drive the readings and scheduling tables."},
            {"title": "NIST SOP 1 - Calibration Certificate Preparation (NISTIR 6969)", "url": "https://www.nist.gov/system/files/documents/2019/05/13/sop-1-calibration-certificate-preparation-20190506.pdf", "borrowed": "The ordered set of certificate elements (unique number per page, item identity, dates, results with units, authoriser) shapes the header block and this paginated packet."}
        ],
        "gold": {
            "asset_id": {"value": "DO-2026-51E8T3", "source": "| Instrument identifier | DO-2026-51E8T3 |", "confidence": 0.97},
            "instrument": {"value": "Optical dissolved-oxygen meter", "source": "| Instrument | Optical dissolved-oxygen meter |", "confidence": 0.97},
            "standard": {"value": "water-saturated air (barometric reference)", "source": "| Reference standard | water-saturated air (barometric reference) |", "confidence": 0.97},
            "calibration_date": {"value": "2026-02-17", "source": "| Calibration date | 2026-02-17 |", "confidence": 0.97},
            "due_date": {"value": "2027-02-17", "source": "| Next due date | 2027-02-17 |", "confidence": 0.97},
            "as_found_error": {"value": -1.4, "source": "| As-found error | -1.4 % saturation |", "confidence": 0.97},
            "tolerance": {"value": 2.0, "source": "| Stated tolerance | ±2.0 % saturation |", "confidence": 0.97},
            "result": {"value": "pass", "source": "The as-found error of -1.4 % saturation is compared with the stated tolerance of ±2.0 % saturation under the desk procedure set out in the appendix.", "confidence": 0.85},
            "technician": {"value": "Priya Raghunathan", "source": "| Certifying technician | Priya Raghunathan |", "confidence": 0.97}
        }
    },
    {
        "id": "calibration-0080",
        "queue": "calibration",
        "scenario_class": "clean",
        "scenario_tag": "clean_narrative",
        "document": DOC2,
        "query": "Reading this calibration memorandum for the automatic melting-point apparatus, report the instrument identifier and instrument, the reference standard, the calibration date and next due date, the as-found error against the stated tolerance, the judgement the desk procedure yields, and the certifying technician.",
        "trap": "The memorandum is written as narrative prose with the figures buried in a summary table, and the correction of a superseded certificate entry is described in the appendix, so a skim reader may take the wrong figure or treat a completed visit as an acceptable one.",
        "references": [
            {"title": "Mettler-Toledo melting point calibration substances", "url": "https://www.sigmaaldrich.com/deepweb/assets/sigmaaldrich/product/documents/258/468/melting-point-standards-fl8678en-ms.pdf", "borrowed": "The benzophenone and benzoic acid reference substances with their assigned clear points at a stated heating rate ground the reference-standard row of this memorandum."},
            {"title": "Stanford Research Systems - Determination of Melting Points According to Pharmacopeia", "url": "https://thinksrs.com/downloads/pdfs/applicationnotes/MP_Protocols.pdf", "borrowed": "The calibration-check procedure in which measured clear points are compared with assigned values at 1 °C/min informs the appendix rule that computes the as-found error."},
            {"title": "ISO/IEC 17025:2017 - General requirements for the competence of testing and calibration laboratories", "url": "https://www.iso.org/standard/66912.html", "borrowed": "The idea that a calibration certificate states conformity only with a documented decision rule is used to keep the judgement in the appendix rather than the certificate."}
        ],
        "gold": {
            "asset_id": {"value": "MPA-2026-42C7L6", "source": "| Instrument identifier | MPA-2026-42C7L6 |", "confidence": 0.97},
            "instrument": {"value": "Automatic melting-point apparatus", "source": "| Instrument | Automatic melting-point apparatus |", "confidence": 0.97},
            "standard": {"value": "certified benzoic acid reference standard (122.0 °C)", "source": "| Reference standard | certified benzoic acid reference standard (122.0 °C) |", "confidence": 0.97},
            "calibration_date": {"value": "2026-04-09", "source": "| Calibration date | 2026-04-09 |", "confidence": 0.97},
            "due_date": {"value": "2027-04-09", "source": "| Next due date | 2027-04-09 |", "confidence": 0.97},
            "as_found_error": {"value": -0.6, "source": "| As-found error | -0.6 °C |", "confidence": 0.97},
            "tolerance": {"value": 1.0, "source": "| Stated tolerance | ±1.0 °C |", "confidence": 0.97},
            "result": {"value": "pass", "source": "The as-found error of -0.6 °C is compared with the stated tolerance of ±1.0 °C under this procedure.", "confidence": 0.85},
            "technician": {"value": "Elena Vasquez", "source": "| Certifying technician | Elena Vasquez |", "confidence": 0.97}
        }
    },
    {
        "id": "calibration-0081",
        "queue": "calibration",
        "scenario_class": "clean",
        "scenario_tag": "clean_structured",
        "document": DOC3,
        "query": "From this turbidity meter calibration data sheet, give the instrument identifier and instrument, the reference standard, the calibration date and next due date, the as-found error against the stated tolerance, the judgement the desk procedure yields, and the certifying technician.",
        "trap": "The data sheet flattens nominal values, arrival readings and tolerances into wide tables and also reports a high-range check, so the reader must pull the low-range error and tolerance apart and apply the appendix rule instead of trusting the filing stamp.",
        "references": [
            {"title": "ISO 7027-1:2016 - Water quality, determination of turbidity, quantitative methods", "url": "https://www.iso.org/standard/62801.html", "borrowed": "The nephelometric turbidity unit NTU and the equivalence between NTU and FNU fix the measurement unit used throughout this data sheet."},
            {"title": "Hach TU5200 Basic User Manual (DOC022.53.80488)", "url": "https://cdn.hach.com/7FYZVWYB/at/gcfp6vvqvw6vsh9n8kzj5m/DOC0225380488_8ed.pdf", "borrowed": "The formazin calibration points, the ratio-on and ratio-off modes and the low-range accuracy specification shape the reference and readings tables."},
            {"title": "CalibraWorks - ISO 17025 calibration certificate requirements", "url": "https://www.calibraworks.com/guides/calibration-certificate-requirements", "borrowed": "The ordered certificate elements and the before-and-after reading convention shape the decoded rows and the authorisation block of this data sheet."}
        ],
        "gold": {
            "asset_id": {"value": "TUR-2026-63H4Q9", "source": "| Instrument identifier | TUR-2026-63H4Q9 |", "confidence": 0.97},
            "instrument": {"value": "Benchtop turbidity meter", "source": "| Instrument | Benchtop turbidity meter |", "confidence": 0.97},
            "standard": {"value": "formazin primary standards, 20 NTU and 600 NTU", "source": "| Reference standard | formazin primary standards, 20 NTU and 600 NTU |", "confidence": 0.97},
            "calibration_date": {"value": "2026-06-23", "source": "| Calibration date | 2026-06-23 |", "confidence": 0.97},
            "due_date": {"value": "2026-12-23", "source": "| Next due date | 2026-12-23 |", "confidence": 0.97},
            "as_found_error": {"value": 0.6, "source": "| As-found error | 0.6 NTU |", "confidence": 0.97},
            "tolerance": {"value": 0.5, "source": "| Stated tolerance | ±0.5 NTU |", "confidence": 0.97},
            "result": {"value": "fail", "source": "The as-found error of 0.6 NTU is compared with the stated tolerance of ±0.5 NTU under the desk procedure set out in the appendix.", "confidence": 0.85},
            "technician": {"value": "Rohan Deshpande", "source": "| Certifying technician | Rohan Deshpande |", "confidence": 0.97}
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
