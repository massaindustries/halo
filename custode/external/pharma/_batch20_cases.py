#!/usr/bin/env python3
"""Build Batch 20 calibration cases 0058 (ambiguous_unit), 0059 (illegible_stamp),
0060 (lookalike_part)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "calibration")

DOC58 = """# Calibration Certificate - Overhead Crane Scale

Calderon Chemicals plc  |  Bulk Dispensary, Drum Bay 3, Building F17

Certificate HSC-CAL-2026-0567  |  Revision 1  |  Page 1 of 4

## 1. Item and calibration identification

| Field | Entry |
| --- | --- |
| Certificate number | HSC-CAL-2026-0567 |
| Asset ID | CRN-SC-7719 |
| Instrument | Kern HTS-series electronic crane scale, capacity 1000 kg / 2204.62 lbs |
| Serial number | KH-1000-4417 |
| Location | Drum bay 3, overhead rail, hook station B |
| Reference standard | OIML class M1 test weight set, certificate MTR-2026-0442 |
| Calibration procedure | MET-CAL-072 Rev. 2 |
| Calibration date | 2026-10-06 |
| Recalibration due | 2027-10-06 |
| Technician | Selina Groves |
| Ambient conditions during test | 20.6 \u00b0C, 47 % relative humidity |

This certificate records one comparison calibration of the overhead crane scale named above. The unit hangs from the travelling rail above drum bay 3 and weighs drums of excipient and bulk lactose as they are lifted from the pallet, so the figure the operator reads from its display enters the dispensing record of every container handled in the bay. The scale was checked where it works, at the hook station, with the loading cage suspended and still, because it cannot be taken down without stopping the bay. The reference loads were raised and lowered slowly by the bay hoist under the technician's control, and no reading was taken until the cage had stopped swinging and the display had settled.

The nameplate on this scale states its capacity twice, once as 1000 kg and once as 2204.62 lbs, and the certificate that accompanies the reference weight set follows the same habit: each weight is marked in kilograms and listed a second time in pounds. The two spellings name one physical limit. Section 4 of this certificate repeats the governing figure in the second spelling for readers who work in it, and the appendix below names the single unit in which the acceptance decision has to be taken. A reviewer who lifts the number from the wrong column will set a mass in pounds against a tolerance in kilograms and reach the wrong verdict for a scale that is, in fact, inside its criterion.

The instrument is not adjusted as part of this visit. The figures reported in section 3 describe the scale exactly as it was found when the technician arrived, and the as-found state is the state in which the bay returned it to service.

## 2. The reference weight set and its two spellings

The reference standard is an OIML class M1 test weight set assembled from large ring weights that are loaded onto the cage platform. Each ring carries its conventional mass in kilograms as its primary mark; the certificate issued with the set adds an equivalent value in pounds, so that a site whose procedure is written in the imperial system can read the same set. The table below lists each load used for this calibration in both spellings, together with the conventional mass the set certificate gives it.

| Load group | Marked on the weights (kg) | Listed on the set certificate (lbs) | Conventional mass (kg) |
| --- | --- | --- | --- |
| Group 1 | 200 | 440.925 | 200.000 |
| Group 2 | 500 | 1102.312 | 500.000 |
| Group 3 | 1000 | 2204.623 | 1000.000 |

The conversion used on the set certificate is one pound equal to 0.45359237 kilograms, the exact value for the international avoirdupois pound. The scale itself resolves and shows mass in kilograms in the mode the dispensary uses, and the acceptance criterion in the procedure named above is written in kilograms. The pounds column on the set certificate is a restatement for readers of the other spelling and is not the column against which the comparison is carried out.

## 3. As-found comparison results

The scale was compared with the reference rings at three load points spread across its working range. It was not adjusted before the comparison. The indication is read in kilograms, and the deviation is stated in kilograms with its sign shown.

| Test point | Applied (kg) | Indicated (kg) | Deviation (kg) | Tolerance (kg) |
| --- | --- | --- | --- | --- |
| 20 % of capacity | 200 | 200.2 | 0.2 | \u00b10.5 |
| 50 % of capacity | 500 | 499.7 | -0.3 | \u00b10.5 |
| 100 % of capacity | 1000 | 1000.1 | 0.1 | \u00b10.5 |

The deviation is the scale indication minus the applied load, with its sign kept, so a positive number means the scale reads high. The applied load is the conventional mass of the reference rings, taken from the set certificate and quoted in kilograms. The tolerance column is the acceptance criterion of the procedure named in the identification table and is symmetric about zero. The hook carried the cage freely throughout, and the zero indication was checked with the cage removed before the first load and again after the last.

## 4. Summary of the calibration

| Summary line | Value | Unit |
| --- | --- | --- |
| Largest as-found deviation | 0.3 | kg |
| Largest as-found deviation, restated | 0.661 | lbs |
| Tolerance | \u00b10.5 | kg |
| Tolerance, restated | \u00b11.102 | lbs |
| Repeatability at 500 kg | 0.2 | kg |

The summary gathers the figures that decide acceptance. The largest as-found deviation is the deviation of largest magnitude among the points in section 3, taken without its sign, and in this visit it occurred at the halfway point. The restated line repeats the same deviation in pounds using the exact conversion factor, for the convenience of a reader who works in that spelling. The tolerance is the figure printed in section 3, taken from the procedure named in the identification table. The restated tolerance is offered for the reader only and is not the criterion against which the comparison is made. Repeatability is reported for information and does not enter the acceptance computation.

## 5. Traceability of the reference standards

| Reference standard | Certificate | Calibrated | Recalibration due |
| --- | --- | --- | --- |
| OIML class M1 test weight set | MTR-2026-0442 | 2026-04-11 | 2027-04-11 |
| Ring weights, secondary transfer set | MTR-2025-0977 | 2025-11-08 | 2026-11-08 |
| Temperature and humidity probe | ENV-2026-0104 | 2026-02-02 | 2027-02-02 |

The comparison is traceable to the international system of units through the chain in the table. The class M1 set was calibrated by an accredited external laboratory, whose certificate names the national standard to which it is traceable and gives the conventional mass of every ring in kilograms. The secondary transfer set stands behind the primary set as an independent check and was not used for the readings in section 3. The temperature and humidity probe records the ambient conditions only and takes no part in the mass comparison.

## 6. Statement of conformity

A conformity statement is given for this calibration. The procedure against which the scale was compared is MET-CAL-072 Rev. 2, and the criterion it states is the tolerance printed in section 3 and repeated in section 4. The decision rule is simple acceptance with no guard band. The statement covers only the points listed in section 3 and only the unit the appendix makes canonical; a figure in the other spelling is a convenience for the reader and does not change the criterion. The statement says nothing about the long-term stability of the scale and does not on its own guarantee that it will stay inside the criterion until the recalibration date printed in the identification table.

## 7. Authorisation

The calibration was performed by the technician named in the identification table and the arithmetic was checked against the set certificate and the bay notebook before this certificate was issued. The reviewer confirmed the identity of the scale, the validity of the reference set on the calibration date, each deviation and the restatement of the governing deviation and of the tolerance in the other spelling. Authorised signature: Weighing Supervisor, Calderon Building F17, 2026-10-08. The calibration date and the due date have been posted to the instrument history, and the dispensary has been reminded to leave the scale in metric mode for dispensing.

## Appendix - Plant procedure MET-P-121, units on a weighing record

1. Canonical unit. For every weighing calibration record raised at this plant the unit of record for mass is the kilogram. A quantity shown in pounds is a convenience for a reader who works in that spelling and is a secondary statement of the same quantity.

2. Conversion. A value is brought from pounds into kilograms using one pound equal to 0.45359237 kilograms, the exact value for the international avoirdupois pound. It is converted once, at full precision, and then rounded for display; a restated figure is never converted a second time.

3. Which figure governs. The comparison of the governing deviation against the tolerance is made in kilograms, on the values printed in the kilogram columns. A figure restated in pounds is read as the same quantity and is not compared separately against the criterion.

4. Governing deviation. The figure that governs acceptance is the as-found deviation of largest magnitude, with its sign set aside. Readings on opposite sides of zero are not averaged and do not cancel one another.

5. Comparison rule. The governing deviation is inside the tolerance when its magnitude is less than or equal to the printed tolerance in kilograms; the endpoints count as inside. The comparison uses the kilogram values exactly as printed, at the precision shown, with no guard band.

6. Two spellings, one quantity. Where a quantity is printed in two units there is one value and not two; the appendix names the unit of record so that the comparison is not carried out twice with different outcomes.

End of certificate HSC-CAL-2026-0567, page 4 of 4.
"""

DOC59 = """# Certificate of Calibration - Dissolved-Oxygen Meter

Aveline Biotech  |  Water Systems Metrology, Purified-Water Loops

Certificate DO-CAL-2026-0344  |  Revision 1  |  Page 1 of 3

## 1. Item and calibration identification

| Field | Entry |
| --- | --- |
| Certificate number | DO-CAL-2026-0344 |
| Asset ID | DO-A1-0372 |
| Instrument | Optical dissolved-oxygen meter with luminescent sensor, range 0 to 20 mg/L |
| Serial number | OPT-372044 |
| Location | Purified-water loop PW-2, sample cooler |
| Reference standard | Certified zero-oxygen solution and saturated-air cell, certificate MTR-2026-0518 |
| Calibration procedure | MET-CAL-041 Rev. 4 |
| Calibration date | 2026-10-20 |
| Recalibration due | 2027-10-20 |
| Technician | [illegible] |
| Ambient conditions during test | 22.1 \u00b0C, 45 % relative humidity |

This certificate reports the comparison calibration of the dissolved-oxygen meter identified above. The meter carries a luminescent sensor in a stainless housing and sits on the sample cooler at purified-water loop PW-2, where it gives the continuous reading that the water system uses to show that the loop is protected from oxygen ingress. It was calibrated in place at the cooler, with the sensor withdrawn into its service port and the loop isolated upstream of the sample valve, so that the comparison could be made without draining the system. Before the reference solutions were introduced, the sensor was rinsed with purified water and blotted, and the reading of the meter was allowed to settle at each point before it was written down.

The record carries a handwritten entry in the identification table. The line for the technician should carry the printed name and the signature of the person who performed the calibration, but the field in the paper record has been damaged: an inked entry stamp was pressed over the name and has bled through the sheet, and the characters underneath cannot be read with confidence. The damaged characters have been transcribed as [illegible] in the table above, and the same damage is noted again in the authorisation block at the end of the certificate. The appendix sets out how a record is treated when a field is damaged in this way, and in particular whether the numeric comparison and the statement of conformity can still be concluded.

## 2. The damaged entry and the stamp record

The paper record was studied against the light and under a lens before this extract was prepared. Beneath the inked stamp the shape of some letters can be made out, but not enough to name the technician without guessing, and this site does not permit a name to be entered where the characters cannot be seen. A second mark, the reviewer's approval stamp in the authorisation block, is partly smudged and has been transcribed as [unclear] where the strokes have merged. The table below lists the damaged fields, what was seen on the record, and how the damage has been recorded.

| Field | Condition on the paper record | Transcription |
| --- | --- | --- |
| Technician | Inked stamp pressed over the name and bled through, characters not readable | [illegible] |
| Reviewer approval stamp | Lower edge of the stamp smudged, strokes merged | [unclear] |

The damage is confined to the two stamped entries. The printed identification block, the comparison table in section 3, the summary in section 4 and the traceability table in section 5 are all printed or cleanly written, and none of them is affected. The calibration date is printed at the head of the form when the work is raised and is not part of any handwriting, so it can be read without difficulty. The reviewer's stamp is damaged but the typed role line beside it is legible, and the identity of the reviewer is held in the metrology system against the certificate number.

## 3. As-found comparison results

The meter was compared with the reference solutions at four nominal points across its range. It was not adjusted before the comparison, so the figures below describe the sensor exactly as it was found. The readings were taken with the sensor in place at the sample cooler and the reference solution drawn through the service port.

| Test point | Applied (mg/L) | Indicated (mg/L) | Deviation (mg/L) | Tolerance (mg/L) |
| --- | --- | --- | --- | --- |
| 0 % of range | 0.00 | 0.02 | 0.02 | \u00b10.2 |
| 25 % of range | 5.00 | 4.85 | -0.15 | \u00b10.2 |
| 50 % of range | 10.00 | 10.20 | 0.20 | \u00b10.2 |
| 100 % of range | 20.00 | 20.40 | 0.40 | \u00b10.2 |

The deviation is the meter indication minus the applied value, with its sign shown, so a positive number means the meter reads high. The applied value is the oxygen concentration of the reference solution quoted on its own certificate. The tolerance column is the acceptance criterion taken from the procedure named in the identification table and is symmetric about zero. The same four points were read on the falling direction and agreed with the rising readings to within the resolution of the meter.

## 4. Summary of the calibration

| Summary line | Value | Unit |
| --- | --- | --- |
| Largest as-found deviation | 0.40 | mg/L |
| Tolerance | \u00b10.2 | mg/L |
| Expanded uncertainty of the comparison (k = 2) | 0.03 | mg/L |
| Resolution of the display | 0.01 | mg/L |

The summary gathers the figures that decide acceptance. The largest as-found deviation is the deviation of largest magnitude among the points in section 3, ignoring its sign, and it occurred at the top of the range. The tolerance is the value printed beside it, taken from the procedure named in the identification table. The expanded uncertainty is stated for information only and is not subtracted from the tolerance before the comparison, because this plant applies simple acceptance. The damaged technician entry does not change any of these figures, because every figure in this table is taken from the printed comparison table and the printed summary line, neither of which is part of the handwriting.

## 5. Traceability of the reference standards

| Reference standard | Certificate | Calibrated | Recalibration due |
| --- | --- | --- | --- |
| Certified zero-oxygen solution and saturated-air cell | MTR-2026-0518 | 2026-02-13 | 2027-02-13 |
| Oxygen reference solution, secondary set | MTR-2025-0931 | 2025-10-27 | 2026-10-27 |
| Temperature and humidity probe | ENV-2026-0104 | 2026-02-02 | 2027-02-02 |

The comparison is traceable to the international system of units through the chain shown in the table. The reference solutions were certified together by an accredited external laboratory and were both inside their intervals on the calibration date. The temperature and humidity probe records the ambient conditions only and does not enter the oxygen comparison.

## 6. Statement of conformity

A conformity statement is given for this calibration. The procedure against which the meter was compared is MET-CAL-041 Rev. 4, and the criterion it states is the tolerance printed in section 3 and repeated in section 4. The decision rule is simple acceptance with no guard band. The statement rests on the printed comparison table and the printed summary, which carry the identity of the meter and every number the comparison needs, and it is not defeated by the damaged handwriting in the identification table. On the figures printed above the governing deviation is larger than the tolerance, so the meter is out of tolerance at the top of its range and has been referred to the water systems quality unit before it is returned to the loop. The statement says nothing about the long-term stability of the sensor and does not on its own guarantee that it will stay inside the criterion until the recalibration date printed in the identification table.

## 7. Authorisation

The calibration was performed on the date printed above, and the numeric comparison was reviewed against the protective notebook before this certificate was issued. The reviewer confirmed the identity of the meter from the printed identification block, the validity of the reference solutions on the calibration date, the arithmetic of each deviation and the selection of the largest as-found deviation. The reviewer's stamp is damaged and has been transcribed as [unclear], so the signature line cannot be relied on for the reviewer's name; the metrology system holds the reviewer's identity against the certificate number and is the record of who approved the certificate. Because the technician field is damaged and cannot be read, no name has been entered there, and the field is left blank rather than filled with a guess. Authorised role: Calibration Supervisor, Aveline Water Systems.

## Appendix - Plant procedure MET-P-124, damaged fields on a calibration record

1. Damaged characters. Where a handwritten or stamped field is damaged so that its characters cannot be read with confidence, the damaged characters are transcribed inline as [illegible] or [unclear], according to whether the field is wholly unreadable or only partly smudged, and the transcribed field is left without a value. A name, a date or a number is never supplied by inference, by comparison with a neighbouring record, or by knowledge of who usually performs the work.

2. What a damaged field does not defeat. A damaged handwritten or stamped field does not by itself invalidate a calibration. Where the printed identification block carries the asset ID and the instrument, and where the printed comparison table and summary carry the numbers that decide acceptance, the outcome of the calibration is concluded from those printed figures as it would be for an undamaged record.

3. Outcome from the numbers. The outcome of the calibration is decided from the governing deviation and the tolerance, and not from any signature or stamp. The governing deviation is the as-found deviation of largest magnitude, with its sign set aside, and the tolerance is the symmetric criterion printed in the comparison table. The endpoints of the tolerance count as inside, and the comparison uses the printed numbers at the precision shown with no guard band. Where the governing deviation is larger than the tolerance, the instrument is out of tolerance and is referred to the quality unit.

4. Identity of the item. The item calibrated is the meter named by the asset ID in the printed identification block. A damaged technician field leaves the identity of the person uncertain and leaves the identity of the instrument untouched.

5. Recording the gap. A field left without a value because of damage is recorded as an open item, with the certificate number and the damaged field named, so that the missing entry can be closed later if the original can be read, or so that the reviewer's identity can be taken from the metrology system where the stamp alone is damaged.

End of certificate DO-CAL-2026-0344, page 3 of 3.
"""

DOC60 = """# In-House Calibration Record - Infrared Pyrometer

Nordhaven Pharma, Engineering Metrology, Fluid-Bed Suite. Record PYR-CAL-2026-0917, revision 01, issued 2026-09-15. Page 1 of 2. The signed original of this record remains in the engineering metrology archive under the same number.

| Field | Entry |
| --- | --- |
| Record number | PYR-CAL-2026-0917 |
| Instrument | Micro-Epsilon CSmicro infrared pyrometer, range -40 to 600 \u00b0C |
| Manufacturer / model | Micro-Epsilon CSmicro 2W |
| Instrument tag (asset ID of record) | PYR-L3-0216 |
| Serial number | 0216-1145 |
| Location | Fluid-bed dryer FD-02, inlet air duct |
| Reference standard | Blackbody cavity calibrator, certificate BB-CAL-2026-0404 |
| Calibration date | 2026-09-15 |
| Next calibration due | 2027-09-15 |
| Calibrated by | Nadia Petrova |

This record documents the in-house calibration of the infrared pyrometer that measures the inlet air temperature of fluid-bed dryer FD-02 in the Fluid-Bed Suite. The dryer is used to dry granulate for two commercial products, and its inlet temperature is a critical process parameter for every batch dried in the suite, so the site treats the pyrometer as a product-critical instrument and keeps it on a twelve-month calibration interval. The pyrometer is a non-contact instrument aimed through a sight glass at the duct, where it reads the surface temperature of the rising air stream. For the calibration it was removed from its mounting boss, brought to the metrology workshop, and aimed at the reference source across a fixed distance that matches the mounting distance in the duct. The comparison was made in rising order, and the reading at every set point was approached from below.

The page is written so that a reviewer can follow three things: the identity of the pyrometer, the standard against which it was compared, and the single error the site treats as the as-found error of record. It covers one instrument and one calibration event, and every number printed below belongs to dryer FD-02. Nothing on this record has been altered after the run was closed, and the earlier working copy of the readings was destroyed once the signed page was filed, so the sheet in front of the reviewer is the only copy of the point list.

## 1. Item identification and the look-alike mark

The pyrometer carries two marks that a reader can see in this packet. The tag written on the calibration label fitted to the housing is PYR-L3-0216, and the identical tag is written in the item-identification table above and in the engineering asset register kept for dryer FD-02. A second mark appears on a heatshrink sleeve crimped to the connecting cable, and that sleeve reads PYR-L3-0218. The sleeve was printed by the instrument maker when a batch of pyrometers was built for the suite, and it numbers the unit one character position differently from the calibration label, a difference of a single digit that reads almost identically in a parts list. The sleeve belongs to the same physical pyrometer but to the maker's batch sequence and not to the site asset number. It was photographed into this packet only because the technician recorded both marks to show that the label and the sleeve had been compared during the work.

| Mark | Reading seen | Where it is written |
| --- | --- | --- |
| Calibration label | PYR-L3-0216 | Fitted to the pyrometer housing |
| Item-identification table | PYR-L3-0216 | This record, above |
| Engineering asset register | PYR-L3-0216 | Site register, dryer FD-02 |
| Heatshrink sleeve | PYR-L3-0218 | Crimped to the connecting cable |

The two codes differ in one character position and they read very similarly in a parts list or a worklist. Where a mark differs from the item-identification table by a single character, the table is the asset ID of record, and the differing code is carried only as the maker's batch reference and does not name the instrument that was calibrated. That rule is written in the site procedure excerpted in the appendix, and it is the rule a reader is asked to apply to this page.

## 2. Conditions and reference standard

The comparison was performed in the engineering metrology workshop at 20.9 degrees Celsius and 43 percent relative humidity. The reference standard was a blackbody cavity calibrator, BB-CAL-2026-0404, whose certificate was current and whose own calibration due date, 2027-02-28, fell after the date of this work. A contact reference thermometer, REF-THM-6610, was used only to spot-check the temperature of the blackbody emissive plate before the run; it is not the standard against which the pyrometer was compared, and a figure taken from it would not be the error of record.

| Reference standard | Identity | Certificate | Calibration due |
| --- | --- | --- | --- |
| Blackbody cavity calibrator | BB-CAL-2026-0404 | BB-CAL-2026-0404 | 2027-02-28 |
| Contact reference thermometer | REF-THM-6610 | RT-2026-0603 | 2027-03-20 |

The pyrometer was allowed to come to workshop temperature for one hour before the run, its lens was inspected for dust and scratches and its cable for cuts, and its connector was checked for a firm seat. No damage and no loose fitting were found, and nothing in the condition of the instrument gave a reason to treat the readings as invalid. The blackbody was switched on and left to stabilise at each set point for the interval stated in its manual before a reading was taken, and its emissivity was set to the value stated on the certificate to match the setting used in the duct.

## 3. As-found readings

Four points were applied in rising order across the working range of the pyrometer. At each point the blackbody was allowed to stabilise and then the pyrometer indication was read, so that the error is the pyrometer indication minus the reference temperature. The sign of each error is kept in the table because the direction of a drift matters to the impact assessment, but the magnitude, not the sign, is the figure compared with the tolerance.

| Set point (C) | Reference reading (C) | Pyrometer indication (C) | Error (C) | Tolerance (+/- C) |
| --- | --- | --- | --- | --- |
| 50 | 50.0 | 51.0 | +1.0 | 5.0 |
| 150 | 150.0 | 151.5 | +1.5 | 5.0 |
| 300 | 300.0 | 302.0 | +2.0 | 5.0 |
| 500 | 500.0 | 498.5 | -1.5 | 5.0 |

The largest absolute error in the table is 2.0 degrees Celsius, at the three-hundred-degree point, and the stated tolerance for this pyrometer is 5.0 degrees Celsius. No adjustment was made to the pyrometer, and no repair was needed. Because no adjustment was made, the readings as left are the same as the readings as found and are not repeated in a second table. The readings are recorded to the nearest 0.1 degrees Celsius, which is the resolution of the blackbody, and no figure was rounded after the run was closed.

## 4. Traceability and handling

The blackbody calibrator carries a certificate from an accredited laboratory, and its readings are traceable to the national temperature scale through that certificate, so the chain from the pyrometer to the national standard is unbroken for this event. The reference was in date on 2026-09-15, and no item in the reference set was used past its due date. The pyrometer was carried to the workshop in a padded case, held by the housing and not by the cable, and returned to the mounting boss on the duct with a new seal after the record was signed. The conditions of the workshop stayed inside the range the procedure allows for the whole of the run, and the drift of the blackbody was inside the value stated in its manual.

## 5. Conformity, interval and sign-off

The error of record for this pyrometer is the largest absolute error measured across the as-found points, and that value is compared with the single tolerance stated for the instrument. The comparison is made on the printed numbers exactly, with no rounding and no guard band. On that basis the pyrometer is within tolerance at every point, and it is returned to dryer FD-02 with its original twelve-month interval unchanged.

The record was completed by the calibration technician and reviewed by the metrology supervisor. The technical sign-off below attests that the work was performed as described and that the numbers printed above were read from the blackbody and the pyrometer during the run. A green calibration label showing the next due date, 2027-09-15, was applied to the pyrometer housing, and the previous label was removed and filed with this record.

| Role | Name | Date |
| --- | --- | --- |
| Calibrated by | Nadia Petrova | 2026-09-15 |
| Reviewed by | T. Halvorsen | 2026-09-16 |
| Approved by | K. Lindqvist | 2026-09-17 |

## Appendix - Engineering Metrology Procedure QP-CAL-23, reading an in-house calibration record

The engineering metrology procedure QP-CAL-23 is excerpted here in the site's own words, for use with a paper calibration record. It decides the identifier of record, the error of record, the comparison the reader performs, and the unit in which the answer is given.

A1. The identifier of record. The asset ID of record for a calibration is the tag written in the item-identification table of the record. Where a cable sleeve, a batch mark, a field sticker or a register printout names a code that differs from that tag by one character, the item-identification table governs; the differing code is recorded as the maker's batch reference and does not change the asset that was calibrated. Two codes that differ in one character are assumed to belong to two different assets until the register proves otherwise, so the reader does not guess from the more familiar-looking code.

A2. The error of record. The as-found error of record is the largest absolute error measured across the as-found points. It is one number for the calibration, and it is the value the reviewer compares with the tolerance. The sign of each calculated error is kept in the table because the direction of a drift matters to the impact assessment, but the magnitude, not the sign, decides the comparison.

A3. The comparison. The pyrometer conforms when the error of record is less than or equal to the stated tolerance. The comparison is made on the printed numbers exactly, at the precision printed, with no rounding, no interpolation between points and no guard band. A record in which the error of record exceeds the tolerance is out of tolerance and is referred to the quality unit before the pyrometer is returned to service. A figure equal to the tolerance is read as inside.

A4. Dates and units. Dates are read exactly as printed in ISO form. The calibration date is the date the comparison was performed, and the next calibration due date is the date printed for the following interval. Temperature is expressed in degrees Celsius, the unit printed throughout this record, and is not converted to any other scale.

End of record PYR-CAL-2026-0917, page 2 of 2. Held by Engineering Metrology, Fluid-Bed Suite.
"""

CASES = [
    {
        "id": "calibration-0058",
        "queue": "calibration",
        "scenario_class": "controlled",
        "scenario_tag": "ambiguous_unit",
        "document": DOC58,
        "query": "For crane scale certificate HSC-CAL-2026-0567, the capacity and the tolerance appear in kilograms and in pounds; which unit governs acceptance, and what are the asset ID, as-found error, technician and result?",
        "trap": "The load, deviation and tolerance are printed in kg and in lbs, and the appendix makes the kilogram value the one the acceptance comparison must use.",
        "references": [
            {"title": "NIST Special Publication 811, Guide for the Use of the International System of Units (SI)",
             "url": "https://www.nist.gov/pml/special-publication-811",
             "borrowed": "The rule that a quantity is a single value with a stated unit, and the exact conversion between the pound and the kilogram used when one spelling of a quantity is brought into the SI unit."},
            {"title": "NIST Office of Weights and Measures, SI prefixes and unit conventions",
             "url": "https://www.nist.gov/pml/owm/metric-si-prefixes",
             "borrowed": "The convention for writing a unit symbol after a numeric value and the treatment of the kilogram as the base unit of mass in the SI."}
        ],
        "gold": {
            "asset_id": {"value": "CRN-SC-7719", "source": "Asset ID | CRN-SC-7719", "confidence": 0.97},
            "instrument": {"value": "Kern HTS-series electronic crane scale, capacity 1000 kg / 2204.62 lbs", "source": "Kern HTS-series electronic crane scale, capacity 1000 kg / 2204.62 lbs", "confidence": 0.97},
            "standard": {"value": "OIML class M1 test weight set, certificate MTR-2026-0442", "source": "OIML class M1 test weight set, certificate MTR-2026-0442", "confidence": 0.97},
            "calibration_date": {"value": "2026-10-06", "source": "Calibration date | 2026-10-06", "confidence": 0.97},
            "due_date": {"value": "2027-10-06", "source": "Recalibration due | 2027-10-06", "confidence": 0.97},
            "as_found_error": {"value": 0.3, "source": "Largest as-found deviation | 0.3", "confidence": 0.97},
            "tolerance": {"value": 0.5, "source": "Tolerance | \u00b10.5", "confidence": 0.85},
            "result": {"value": "pass", "source": "the governing deviation is 0.3 kg and it is inside the tolerance of \u00b10.5 kg", "confidence": 0.85},
            "technician": {"value": "Selina Groves", "source": "Technician | Selina Groves", "confidence": 0.97}
        }
    },
    {
        "id": "calibration-0059",
        "queue": "calibration",
        "scenario_class": "controlled",
        "scenario_tag": "illegible_stamp",
        "document": DOC59,
        "query": "For dissolved-oxygen certificate DO-CAL-2026-0344 the technician entry is stamped over; what are the asset ID, as-found error, tolerance and result, and what is recorded for the technician?",
        "trap": "An inked stamp bled through the technician name and is transcribed as [illegible], so the technician is null while the printed comparison table still decides the outcome.",
        "references": [
            {"title": "eCFR 21 CFR 211.160 Laboratory controls",
             "url": "https://www.ecfr.gov/current/title-21/part-211/section-211.160",
             "borrowed": "The requirement that instruments be calibrated on a written programme with documented results, which fixes the content a calibration record has to carry."},
            {"title": "eCFR 21 CFR 211.192 Production record review",
             "url": "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-C/part-211/subpart-J/section-211.192",
             "borrowed": "The treatment of an unexplained discrepancy as an item that must be investigated and written up, which frames how a damaged record field is recorded as an open item."}
        ],
        "gold": {
            "asset_id": {"value": "DO-A1-0372", "source": "Asset ID | DO-A1-0372", "confidence": 0.97},
            "instrument": {"value": "Optical dissolved-oxygen meter with luminescent sensor, range 0 to 20 mg/L", "source": "Optical dissolved-oxygen meter with luminescent sensor, range 0 to 20 mg/L", "confidence": 0.97},
            "standard": {"value": "Certified zero-oxygen solution and saturated-air cell, certificate MTR-2026-0518", "source": "Certified zero-oxygen solution and saturated-air cell, certificate MTR-2026-0518", "confidence": 0.97},
            "calibration_date": {"value": "2026-10-20", "source": "Calibration date | 2026-10-20", "confidence": 0.97},
            "due_date": {"value": "2027-10-20", "source": "Recalibration due | 2027-10-20", "confidence": 0.97},
            "as_found_error": {"value": 0.4, "source": "Largest as-found deviation | 0.40", "confidence": 0.97},
            "tolerance": {"value": 0.2, "source": "Tolerance | \u00b10.2", "confidence": 0.85},
            "result": {"value": "fail", "source": "the governing deviation of 0.40 mg/L is larger than the tolerance of \u00b10.2 mg/L", "confidence": 0.85},
            "technician": {"value": None, "source": "the inked stamp over the technician name cannot be read and no name is entered by inference", "confidence": 0.05}
        }
    },
    {
        "id": "calibration-0060",
        "queue": "calibration",
        "scenario_class": "controlled",
        "scenario_tag": "lookalike_part",
        "document": DOC60,
        "query": "For the fluid-bed pyrometer record, which asset tag is the calibration record for, and what was the as-found error against its tolerance?",
        "trap": "The pyrometer cable carries the batch mark PYR-L3-0218, one character from the asset ID of record PYR-L3-0216, so the asset must be read from the item-identification table and the appendix rule.",
        "references": [
            {"title": "ISO/IEC 17025:2017 General requirements for the competence of testing and calibration laboratories",
             "url": "https://www.iso.org/standard/66912.html",
             "borrowed": "The clause 7.8 content of a calibration certificate: unique number, item identification, as-found results and a conformity statement."},
            {"title": "How to read and review a calibration certificate, Acribi",
             "url": "https://acribi.com/learn/calibration-program/calibration-certificate",
             "borrowed": "The as-found test-point layout, the error-equals-reading-minus-reference convention, and the simple-acceptance decision-rule wording."}
        ],
        "gold": {
            "asset_id": {"value": "PYR-L3-0216", "source": "Instrument tag (asset ID of record) | PYR-L3-0216", "confidence": 0.75},
            "instrument": {"value": "Micro-Epsilon CSmicro infrared pyrometer, range -40 to 600 \u00b0C", "source": "Micro-Epsilon CSmicro infrared pyrometer, range -40 to 600 \u00b0C", "confidence": 0.97},
            "standard": {"value": "Blackbody cavity calibrator, certificate BB-CAL-2026-0404", "source": "Blackbody cavity calibrator, certificate BB-CAL-2026-0404", "confidence": 0.97},
            "calibration_date": {"value": "2026-09-15", "source": "Calibration date | 2026-09-15", "confidence": 0.97},
            "due_date": {"value": "2027-09-15", "source": "Next calibration due | 2027-09-15", "confidence": 0.97},
            "as_found_error": {"value": 2.0, "source": "The largest absolute error in the table is 2.0", "confidence": 0.85},
            "tolerance": {"value": 5.0, "source": "the stated tolerance for this pyrometer is 5.0 degrees Celsius", "confidence": 0.97},
            "result": {"value": "pass", "source": "the pyrometer conforms when the error of record is less than or equal to the stated tolerance of 5.0", "confidence": 0.85},
            "technician": {"value": "Nadia Petrova", "source": "Calibrated by | Nadia Petrova", "confidence": 0.97}
        }
    }
]

os.makedirs(OUT, exist_ok=True)
for c in CASES:
    p = os.path.join(OUT, c["id"] + ".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
    print("wrote", p, len(c["document"].split()), "words")
