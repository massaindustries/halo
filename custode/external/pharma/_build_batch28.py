#!/usr/bin/env python3
"""Generate Batch 28 training cases (calibration-0082 .. 0084)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "calibration")


DOC82 = """# Calibration certificate — pressure gauge on the clean-steam header, with a conflicting summary line

Halden Instruments Metrology — accredited calibration laboratory 2287, Unit 11 Kestrel Way, Warrington WA3 6PL. Accredited to ISO/IEC 17025:2017 for pressure calibration. Certificate number CAL-PRG-2026-0517, revision 1, issued 2026-09-11. This certificate may not be reproduced in part without the written approval of the laboratory, and it applies only to the instrument identified below.

## 1. Instrument and job identification

| Field | Entry |
| --- | --- |
| Certificate number | CAL-PRG-2026-0517 |
| Asset ID | PRG-CS-4417 |
| Instrument | Bourdon tube pressure gauge, 0 to 1000 kPa, 100 mm dial |
| Manufacturer and model | Ashcroft 1400, serial 0417-CS |
| Location | Clean-steam header, distribution corridor B |
| Client | Verro Pharma, utilities engineering |
| Work order | WO-2026-30914 |
| Date received | 2026-09-08 |
| Calibration date | 2026-09-08 |
| Interval | 12 months |
| Recalibration due | 2027-09-08 |
| Performed by | [illegible] |

The gauge identified above is fitted to the clean-steam header in corridor B and is read by the utilities team to confirm the header is held at its working pressure before a sterilisation cycle is released. A gauge that reads high can conceal a header that has fallen below its working pressure, so the indication is checked each year against a deadweight tester and the as-found figure is compared with the owner's acceptance limit. The gauge was removed from the header for the visit and returned to it after the readings were taken.

## 2. Reference standard and traceability

| Reference standard | Detail | Certificate | Current to |
| --- | --- | --- | --- |
| Deadweight tester, piston type | 0 to 2000 kPa, oil-filled | DWT-2026-0188 | 2027-03-02 |
| Ambient thermometer | resolution 0.1 degrees | TMP-2026-0665 | 2027-01-19 |

The deadweight tester is the primary reference for this visit. Its piston area and its mass set are traceable to the national pressure standard through its own certificate, which was current on the day of the visit. Because the test masses give the reference pressure directly from a known area and a known mass, the tester needs no reading of its own to be interpreted, and it carries an uncertainty far smaller than the dial of the gauge under test. The piston was levelled and rotated by hand at each point, and the masses were left to come to rest before the gauge was read. The ambient thermometer was used to record the room temperature so that a reviewer can see that the visit was made within the range in which the tester's certificate holds; the room was steady at 21.4 degrees for the whole visit.

## 3. As-found readings

No adjustment was made before the readings below. At each point the deadweight tester was brought to the nominal pressure and the gauge dial was read once the pointer had settled. The error is the dial indication minus the reference pressure.

| Nominal (kPa) | Reference (kPa) | Indication (kPa) | Error (kPa) | Tolerance (kPa) |
| --- | --- | --- | --- | --- |
| 250 | 250.0 | 253.1 | +3.1 | ±10 |
| 500 | 500.0 | 510.7 | +10.7 | ±10 |
| 750 | 750.0 | 758.4 | +8.4 | ±10 |
| 1000 | 1000.0 | 1006.9 | +6.9 | ±10 |

The gauge reads high at every point. The largest error is at the 500 kPa release point. The plant reads the header pressure at the 500 kPa point when it confirms a sterilisation cycle, so that point is the one the instrument register carries, and the other points are recorded so that the shape of the response can be seen.

## 4. The summary line and the conflict

The first page of this certificate carries a summary box that the laboratory fills in from the raw readings and that the review process signs. On this certificate the summary box states the as-found error of record as 7.9 kPa. That figure does not agree with the raw reading at the 500 kPa point in the table above, which is 10.7 kPa. The difference is explained in the laboratory's own notes: the summary box was drafted before the piston was re-levelled and the 500 kPa point was taken a second time, and the earlier draft figure of 7.9 kPa was never cleared from the box. The raw reading now shown for the 500 kPa point was taken after the re-levelling and repeats the second, settled indication.

A supervisor who reads only the summary box would carry 7.9 kPa into the register; a supervisor who reads the raw-data table would carry 10.7 kPa. The two are in conflict, and the appendix of this certificate sets out which one governs a figure that a summary has transcribed from the raw-data table.

## 5. Condition on return, handling and review

The gauge was received in its case with the blowdown cock closed and the dial free of fogging. The pointer moved freely over the full scale and rested against the zero stop before the visit began. It was found sitting about half a division above zero before the first point, which is consistent with the positive errors seen across the range, and this was recorded in the raw-data pack as a zero-offset note rather than corrected before the as-found readings were taken. The case seal was intact and the serial number on the case matched the serial number on the dial.

No adjustment was applied at the laboratory, so the as-found figures are also the as-left figures and no separate as-left list was recorded. The gauge was returned in the condition received, with a fresh due-date label applied to the dial case and the old label removed. The raw-data pack for the visit, including both takes of the 500 kPa point, is filed as RDP-CAL-PRG-2026-0517.

| Role | Function | Entry | Date |
| --- | --- | --- | --- |
| Calibration technician | Performed the readings | [illegible] | 2026-09-08 |
| Reviewer | Checked the raw-data pack | A. Halloran | 2026-09-09 |
| Authorisation | Released the certificate | F. Duarte | 2026-09-11 |

The performed-by entry is smeared: the impression across the signature block is not readable and the printed name field was left blank when the certificate was produced. The booking record for the visit carries only the initials of the analyst who scheduled the header outage, and the raw-data pack is initialled rather than named. No page of this packet repeats the technician's full name, and the reviewer did not write it in the margin of the raw-data sheet.

## 6. Document control and evidence summary

Taken together, the packet shows a gauge whose identity is fixed by the asset label and the serial number, whose reference was current, and whose as-found errors are positive across the range. The one conflict in the packet is the summary box against the raw-data table at the release point, and the appendix is where that conflict is settled so that the register is written from the governing figure rather than from whichever page happened to be read first. The reviewer's note on the packet records that the raw-data sheet, the re-levelling note and the second take of the 500 kPa point were all present when the certificate was authorised.

## Appendix — plant procedure P-MET-241, precedence and the acceptance comparison

1. A summary against the raw data. Where a summary box on a calibration certificate states a figure that conflicts with the raw-data table for the same point and the same visit, the raw-data table governs. A summary is a derived entry and a transcription; the raw-data table is the evidence the visit recorded. Where the raw-data pack shows that a point was taken twice, the take recorded after the final setting of the reference governs, and the earlier take is kept only to show what was set aside.

2. The governing error. The figure carried into the register for a pressure gauge on the clean-steam header is the error at the 500 kPa release point, because that is the point at which the header pressure is confirmed before a sterilisation cycle. Errors at the other points are recorded to show the shape of the response and are not carried into the register field.

3. The acceptance comparison. The magnitude of the governing error is compared with the printed tolerance as a simple acceptance: a magnitude that does not exceed the tolerance is inside it, and a magnitude that exceeds it is outside it. The comparison is made on the printed figures at the precision shown, with no guard band removed for the stated uncertainty, and it is made on the governing figure and not on the figure a summary box happens to carry.

4. Illegible fields. A name or stamp that is smeared beyond reading, and that appears legibly nowhere else in the packet, is recorded as an empty field with the reason noted. Such a field is never rebuilt from an initial, a booking record or a partial mark.

5. What this procedure does not decide. The procedure decides which figure governs and whether the gauge was inside its limit on the day of the visit. It does not decide whether a sterilisation cycle may be released, because that decision rests on the header pressure at the time of the cycle and not on the yearly check recorded here.

End of certificate CAL-PRG-2026-0517, page 3 of 3."""


DOC83 = """# Calibration certificate — temperature data logger, stability chamber SC-2

Ravenscar Metrology — temperature calibration laboratory, Zetland House, Rotherham S60 1BZ. Accredited to ISO/IEC 17025:2017 for temperature calibration. Certificate number CAL-DLG-2026-0821, revision 1, issued 2026-06-19. This certificate applies only to the instrument identified below and may not be reproduced in part without the written approval of the laboratory.

## 1. Instrument and job identification

| Field | Entry |
| --- | --- |
| Certificate number | CAL-DLG-2026-0821 |
| Asset ID | DL-2026-2280 |
| Instrument | Temperature data logger, -20 to 60 degrees, remote probe |
| Manufacturer and model | Rotronic HL-1D, serial 2280-RT |
| Client | Ferrow Pharma, stability suite |
| Work order | WO-2026-30744 |
| Asset register reference | Ferrow asset 2280-RT |
| Date received | 2026-06-16 |
| Calibration date | 2026-06-17 |
| Interval | 12 months |
| Recalibration due | 2027-06-17 |
| Calibrated by | S. Ivarsson |

The logger identified above is one of a pair that records the air temperature inside stability chamber SC-2, a walk-in cabinet used to hold long-term stability samples at 25 degrees. It is read by the stability team to confirm that the chamber stayed inside its alarm band, and its own record is the evidence that a storage interval was held at the required temperature, so its error has to be small compared with the width of that band. The logger was presented with its external probe and its connecting lead, and the same probe was used for every reading below.

## 2. Reference standard and traceability

| Reference standard | Detail | Certificate | Current to |
| --- | --- | --- | --- |
| Platinum resistance thermometer | 4-wire, -60 to 160 degrees | TMP-2026-0224 | 2027-05-30 |
| Reference bath | stirred, uniform to 0.02 degrees | BATH-2026-0091 | 2027-05-30 |

The reference was a four-wire platinum resistance thermometer whose resistance is converted to temperature through its own certificate, and whose chain back to the national temperature standard is quoted on that certificate. It was seated in the stirred bath beside the logger probe so that the two saw the same temperature, and the bath was left at each set point until both the bath and the logger probe had been steady for a full minute. The thermometer certificate was current throughout the visit. The ice point was checked before the run and was found within 0.01 degrees of zero, which is recorded in the raw-data pack.

## 3. As-found readings

No adjustment was made before the readings below. At each set point the measured value is the reading the logger recorded; the error is the measured value minus the bath temperature.

| Set point (degrees) | Bath (degrees) | Logger (degrees) | Error (degrees) | Tolerance (degrees) |
| --- | --- | --- | --- | --- |
| 5 | 5.00 | 5.10 | +0.10 | ±0.5 |
| 25 | 25.00 | 25.27 | +0.27 | ±0.5 |
| 40 | 40.00 | 40.44 | +0.44 | ±0.5 |

The logger reads high at every point, and the error grows with temperature. The chamber is held at 25 degrees for its long-term storage interval, but the instrument register carries the error of largest magnitude, because the alarm band must hold across the whole cabinet range and a point that drifts with temperature is not allowed to be hidden by a smaller error at the storage point.

## 4. Identification — the label and the hand entry

The logger body carries a label reading DL-2026-2280, and the client's asset register holds the same entry against chamber SC-2. In one place the difference is visible: the receipt note filled in by hand at the chamber records the logger as DL-2026-2281, one final character away from the label. That hand entry is the only place the second form appears. No second logger was presented at the laboratory for this visit, and the case that came with the logger held one probe and one lead.

A reader who took the receipt note at face value might look for a logger DL-2026-2281 in the register and fail to find one, or might attribute these readings to a different cabinet. The appendix of this certificate sets out which identifier governs and how a hand entry that differs by a single character is treated.

## 5. Condition, handling and review

The logger was received in its case with the probe seated and the lead coiled, and the case seal was intact. The probe sheath was checked for damage and was found free of dents, and the sensor tip was cleaned before the run. The battery state was recorded so that a reviewer can see that the logger did not lose power during the visit, and the internal clock was compared with the reference clock and found within 12 seconds. The probe was immersed to the depth the procedure fixes, because the value holds only for that immersed geometry. The logger read once the display had stopped changing, and each point was held for a second turn of the bath stirrer before the reading was accepted.

Each set point was approached from below after the bath had been held steady, and the same approach was used at every point so that the readings are comparable one with another. The logger's own data file was downloaded at the end of the visit and the values it holds agree with the display readings written on the raw-data sheet, so the printed table is not a transcription of a stored record that disagrees with it. The logger was left powered for the whole run and its logging interval was left at the factory setting, because the visit checks the indication the logger would give in the chamber and not the interval at which it stores a record. The probe lead was kept clear of the bath heater and the stirrer so that neither could add a small offset of its own.

No adjustment was applied at the laboratory. The logger was returned in the condition received, with a fresh due-date label applied to its case and the old label removed. The raw-data pack for the visit is filed as RDP-CAL-DLG-2026-0821.

| Role | Function | Entry | Date |
| --- | --- | --- | --- |
| Calibration technician | Performed the calibration | S. Ivarsson | 2026-06-17 |
| Reviewer | Checked the file for issue | M. de Vries | 2026-06-18 |
| Authorisation | Released the certificate | K. Aaltonen | 2026-06-19 |

All three entries are legible and dated in the raw-data pack. The receipt note that carries the hand entry is filed with the work order and is retained as the record of what was received at the bench.

## 6. Evidence summary

Taken together, the tables show a logger whose label and register entry agree, whose reference was current, and whose errors are positive and grow with temperature. The single-character difference in the receipt note does not create a second instrument, because the second form appears nowhere in the asset register and the visit covered one logger only. A reader who needs the service history of the cabinet should consult the laboratory record rather than this certificate, which records one visit and the evidence gathered at it.

The shape of the response is itself recorded, because a logger whose error grows steadily with temperature behaves differently from one whose error is flat, and the shape is the first thing the stability team asks about when a chamber begins to read warm. The three points span the range over which the chamber is used, from the cold end of a refrigerated hold to the warm end of an accelerated study, so a reviewer can see the behaviour across the working range rather than at the storage point alone. The reference chain for the visit is complete in the file: the platinum resistance thermometer, the bath and the ice-point check each carry a certificate that was current on the day, and the raw-data sheet records the certificate numbers against the readings they support.

## Appendix — plant procedure P-DLG-014, identification and the acceptance comparison

1. The governing identifier. The asset ID on the instrument body label, matching the client's asset register, is the governing identifier. Where a hand entry differs from the label by a single character, the entry is compared with the register; if it matches no asset there, and no second instrument was presented for the same visit, the label and register entry govern and the hand entry is recorded as a transcription error. Two identifiers one character apart are never treated as two instruments of one visit without a separate presentation record for each.

2. The governing error. The figure carried into the register is the error of largest magnitude among the verified points, with the sign set aside. Errors at points on opposite sides of the set point are not averaged and do not cancel.

3. The acceptance comparison. The magnitude of the governing error is compared with the printed tolerance as a simple acceptance: a magnitude that does not exceed the tolerance is inside it, and a magnitude that exceeds it is outside it. The comparison uses the figures as printed, at the precision shown, with no guard band removed for the stated uncertainty, and the endpoints are inclusive.

4. Units. Temperature is recorded in degrees Celsius exactly as the certificate prints it. The unit kelvin is numerically equal to the Celsius degree for a difference of temperature and is not a second value, so a figure that appears with either spelling is read as the same difference and is not converted.

5. What this procedure does not decide. The procedure decides which identifier governs and whether the logger was inside its limit on the day of the visit. It does not decide whether a particular stability sample may stay in the chamber, because that decision rests on the logger's own record over the whole storage interval and not on the yearly check recorded here.

End of certificate CAL-DLG-2026-0821, page 2 of 2."""


DOC84 = """# Calibration certificate — platform weighing scale, dispensary, with a conversion note

Cobalt Weighing Services — calibration laboratory 8841, Bay 6 Brindley Park, Sheffield S9 2QN. Accredited to ISO/IEC 17025:2017 for mass calibration. Certificate number CWS-CAL-2026-0377, revision 1, issued 2026-04-27. This certificate applies only to the instrument identified below and may not be reproduced in part without the written approval of the laboratory.

## 1. Instrument and job identification

| Field | Entry |
| --- | --- |
| Certificate number | CWS-CAL-2026-0377 |
| Asset ID | SCALE-DSP-2231 |
| Instrument | Platform weighing scale, 0 to 60 kg, 10 g resolution |
| Manufacturer and model | Kern EOS 60K, serial 2231-DS |
| Client | Ferrow Pharma, dispensary |
| Work order | WO-2026-30551 |
| Date received | 2026-04-22 |
| Date of calibration | 2026-04-23 |
| Interval | 12 months |
| Next calibration due | 2027-04-23 |
| Calibrated by | N. Petrov |

The platform scale identified above is used in the dispensary to weigh dispensed raw materials and to check the mass of a filled container before it leaves the room. The scale is read in kilograms on the shop floor, and the plant keeps its acceptance limit for this class of scale in kilograms as well. The scale's own service software was configured for imperial output by the original installer, so the error column of this certificate is printed in pounds while the nomination, the reference reading and the shop-floor limit are metric. That mixed presentation is the reason the appendix adds a conversion rule.

## 2. Reference standards and method

| Reference standard | Detail | Certificate | Current to |
| --- | --- | --- | --- |
| Stainless steel test weights | Class M1, 5 kg to 50 kg, knobbed | WGT-2026-0064 | 2028-01-14 |
| Thermometer | resolution 0.1 degrees | CAL-2026-7712 | 2027-02-09 |

Calibration was by comparison with the Class M1 test weights on a level granite surface in a room held at 20.0 degrees. The weights were allowed to stabilise on the table for the period the laboratory's work instruction requires before any reading was taken, and the scale was exercised to its full capacity and then returned to zero before the first test point. At each point the nominal weight was placed centrally on the platform, the indication was recorded after the display had settled, and the point was repeated once to confirm that the reading held. The thermometer was used to record the room temperature so that a reviewer can see that the visit was made within the range for which the weights hold their assigned values.

## 3. As-found readings

No adjustment was made before the readings below. The error column repeats the service software's imperial output: the error is the indication minus the reference reading, shown in pounds. The shop-floor acceptance limit for this scale is printed in kilograms in the appendix and is applied after conversion.

| Nominal (kg) | Reference (kg) | Indication (kg) | Error (lb) |
| --- | --- | --- | --- |
| 5 | 5.000 | 5.012 | 0.03 |
| 20 | 20.000 | 20.091 | 0.20 |
| 50 | 50.000 | 50.680 | 1.50 |

The scale reads high at every point, and the error grows with the load. The largest as-found error is at the 50 kg point, where the indication runs 0.680 kg above the reference reading; expressed in the unit the certificate prints, that largest error is 1.50 lb, which is 0.68 kg. The plant judges the scale on its largest error, because a container weighed at the top of the range is the case that matters most for the dispensary, so the 50 kg point is the one the register carries. A reader who compared the printed 1.50 directly with a limit written in kilograms, without converting, would be comparing two figures in different units.

The three points span the lower, the middle and the upper part of the range the dispensary uses, from the small quantities weighed when a single raw material is dispensed to the largest filled container the room handles. The middle point is included because it is the point at which the scale is used most often during a working day, and a reviewer who wants to judge how the scale behaves in routine use looks at that point rather than at the extremities. The upper point is included because a scale that is inside its limit at the middle but outside it at the top must still be taken out of service for the containers that sit at the top, and this certificate records each point so that those two cases can be told apart.

## 4. The unit question and the shop-floor limit

The scale carries a shop-floor label applied by the dispensary that repeats the largest as-found error as a note for the operators, and that label is written in the same imperial unit the software uses. The label gives no limit of its own; the limit is the plant's acceptance figure for this class of scale and is kept in the metrology register in kilograms. The distinction matters because the two numbers look deceptively close: a reader who takes the printed 1.50 at face value and sets it against a limit of 1.0 would reach one view, while a reader who converts the figure to kilograms before making the same comparison would reach another. The appendix states the conversion and the limit so that the comparison does not depend on which unit happened to be printed first.

The label applied by the dispensary is a note and not a limit, and it carries no acceptance figure, so it cannot by itself decide whether the scale may stay in use. It repeats the largest as-found error in the unit the service software prints, which is the same unit the operators see on the label beside the platform, and for that reason it is read as a note for the operators and is not treated as the plant's acceptance limit. The limit the plant applies to this class of scale is kept in the metrology register and is written in kilograms, and it is that figure, compared against the converted error, that decides the conformity of the scale on the day of the visit.

## 5. Condition on return, marking and statement of the laboratory

The scale was received with its platform clean and its feet level on the bench, and the platter was checked for freedom from a permanent set. On completion the platform was wiped, the scale was returned to the dispensary bench, and a fresh due-date label was applied beside the shop-floor label.

Before the comparison began the platform was tested off centre as well as at the middle, because a scale can read correctly under a load placed at the centre and still disagree when the same load sits near a corner, and the dispenser does not promise to place a container in the centre of the platter. The load was also placed and lifted three times at the same point so that the repeatability of the indication could be seen; the readings agreed within one division, which is the resolution the display shows. The zero return was checked after each point and the scale came back to zero each time, so the errors recorded below are taken as the scale's response to load and not as a zero that had wandered.

The scale was not adjusted by this laboratory, because adjustment is not part of the comparison requested on the work order, so this certificate describes the as-found condition only. The plant's rule is that a scale found outside its limit must not be used for dispensing until it has been adjusted and re-checked, and that rule is applied by the dispensary and not by this laboratory.

| Role | Function | Entry | Date |
| --- | --- | --- | --- |
| Calibration technician | Performed the calibration | N. Petrov | 2026-04-23 |
| Reviewer | Checked the file for issue | H. Lindqvist | 2026-04-25 |
| Authorisation | Released the certificate | R. Okonkwo | 2026-04-27 |

All three entries are legible and dated in the raw-data pack, which is filed as RDP-CWS-CAL-2026-0377.

## Appendix — plant procedure P-WGH-007, unit precedence and the acceptance comparison

1. Unit precedence and conversion. A figure printed on this certificate in pounds is converted to kilograms before it is compared with any limit, using the exact relation 1 lb = 0.45359237 kg. The largest as-found error of 1.50 lb therefore corresponds to 1.50 multiplied by 0.45359237, which is 0.680 kg, and that converted figure is the one the register carries. A reader must not compare the bare number 1.50 with a limit written in kilograms, because the two figures are then in different units and the comparison has no meaning.

2. The governing error and the limit. The figure that governs acceptance is the as-found error of largest magnitude among the test points, with the sign set aside. The acceptance limit for this class of scale is a maximum permissible error of ±1.0 kg. The comparison is one of simple acceptance with no guard band: if the magnitude of the governing error does not exceed the limit the scale is inside it, and if it exceeds the limit the scale is outside it. Where the governing error is exactly equal to the limit it is treated as inside.

3. What the procedure does not decide. The procedure decides the canonical unit, the governing error and whether the scale was inside its limit in the condition received. It does not decide whether a particular dispensed batch may be released, because that decision rests on the mass the scale gives when the batch is weighed and not on the yearly check recorded here.

4. When the outcome cannot be set. If the unit of a printed figure cannot be resolved, or if the limit cannot be read, the reader must not invent a value and must treat the conformity conclusion as one that cannot be drawn from the record.

End of certificate CWS-CAL-2026-0377, page 2 of 2."""


def case_82():
    return {
        "id": "calibration-0082",
        "queue": "calibration",
        "scenario_class": "compound",
        "scenario_tag": "compound",
        "document": DOC82,
        "query": "For certificate CAL-PRG-2026-0517, the clean-steam header gauge, the summary box and the raw-data table disagree at the release point: which figure governs the as-found error, what is the tolerance, who performed the calibration, and what is the outcome against the limit?",
        "trap": "The summary box states 7.9 kPa while the raw-data table states 10.7 kPa for the same release point, and the technician signature is smeared, so the governing error, the derived verdict and a null technician must all be settled from the appendix rather than read off one page.",
        "references": [
            {
                "title": "Fluke — How to calibrate a pressure gauge",
                "url": "https://www.fluke.com/en-us/learn/blog/calibration/calibrate-pressure-gauge",
                "borrowed": "The arrangement of a gauge under test against a controlled reference and the reading of the indication once it has settled shaped the as-found readings section of this certificate."
            },
            {
                "title": "Fluke — Calibrating at the bench with a deadweight tester",
                "url": "https://www.fluke.com/en-us/learn/blog/calibration/calibrating-at-the-bench-with-deadweight-tester",
                "borrowed": "The choice of a piston deadweight tester as a primary pressure reference and the levelling and rotation of the piston before a reading inform the reference-standard section."
            },
            {
                "title": "Beamex — What is a calibration certificate?",
                "url": "https://blog.beamex.com/what-is-a-calibration-certificate",
                "borrowed": "The separation of the as-found verification from any adjustment, and the certificate fields an accredited laboratory issues, informed the structure and the condition-on-return section."
            }
        ],
        "gold": {
            "asset_id": {"value": "PRG-CS-4417", "source": "| Asset ID | PRG-CS-4417 |", "confidence": 0.97},
            "instrument": {"value": "Bourdon tube pressure gauge, 0 to 1000 kPa, 100 mm dial", "source": "| Instrument | Bourdon tube pressure gauge, 0 to 1000 kPa, 100 mm dial |", "confidence": 0.97},
            "standard": {"value": "Deadweight tester, piston type", "source": "| Deadweight tester, piston type | 0 to 2000 kPa, oil-filled |", "confidence": 0.97},
            "calibration_date": {"value": "2026-09-08", "source": "| Calibration date | 2026-09-08 |", "confidence": 0.97},
            "due_date": {"value": "2027-09-08", "source": "| Recalibration due | 2027-09-08 |", "confidence": 0.97},
            "as_found_error": {"value": 10.7, "source": "| 500 | 500.0 | 510.7 | +10.7 | ±10 |", "confidence": 0.85},
            "tolerance": {"value": 10, "source": "| 500 | 500.0 | 510.7 | +10.7 | ±10 |", "confidence": 0.97},
            "result": {"value": "fail", "source": "it is made on the governing figure and not on the figure a summary box happens to carry", "confidence": 0.85},
            "technician": {"value": None, "source": "The performed-by signature block is smeared beyond reading and no page of the packet repeats the technician's name.", "confidence": 0.05},
        },
    }


def case_83():
    return {
        "id": "calibration-0083",
        "queue": "calibration",
        "scenario_class": "controlled",
        "scenario_tag": "adjacent_digit",
        "document": DOC83,
        "query": "For the stability-chamber data logger CAL-DLG-2026-0821, which asset identifier governs, what is the as-found error of record against the tolerance, and who calibrated it?",
        "trap": "The bench receipt note hand-writes the logger one final character away from the body label and the asset register, so the governing identifier must be settled from the appendix before the readings are attributed to an instrument.",
        "references": [
            {
                "title": "ISO/IEC 17025:2017 General requirements for testing and calibration laboratories",
                "url": "https://www.iso.org/standard/66912.html",
                "borrowed": "The requirement for a unique item identifier and for results recorded before adjustment shaped the identification table and the as-found readings section of this certificate."
            },
            {
                "title": "Beamex — What is a calibration certificate?",
                "url": "https://blog.beamex.com/what-is-a-calibration-certificate",
                "borrowed": "The as-found and as-left logic of a calibration visit, and the fields a certificate carries, informed how the readings and the condition section are separated here."
            },
            {
                "title": "Fluke — ISO/IEC 17025 for calibration labs",
                "url": "https://www.fluke.com/en-us/learn/blog/calibration-software/iso-17025-compliance",
                "borrowed": "The role of traceability to a national standard and the separation of the reference chain from the instrument under test shaped the reference-standard section."
            }
        ],
        "gold": {
            "asset_id": {"value": "DL-2026-2280", "source": "| Asset ID | DL-2026-2280 |", "confidence": 0.75},
            "instrument": {"value": "Temperature data logger, -20 to 60 degrees, remote probe", "source": "| Instrument | Temperature data logger, -20 to 60 degrees, remote probe |", "confidence": 0.97},
            "standard": {"value": "Platinum resistance thermometer", "source": "| Platinum resistance thermometer | 4-wire, -60 to 160 degrees |", "confidence": 0.97},
            "calibration_date": {"value": "2026-06-17", "source": "| Calibration date | 2026-06-17 |", "confidence": 0.97},
            "due_date": {"value": "2027-06-17", "source": "| Recalibration due | 2027-06-17 |", "confidence": 0.97},
            "as_found_error": {"value": 0.44, "source": "| 40 | 40.00 | 40.44 | +0.44 | ±0.5 |", "confidence": 0.85},
            "tolerance": {"value": 0.5, "source": "| 40 | 40.00 | 40.44 | +0.44 | ±0.5 |", "confidence": 0.97},
            "result": {"value": "pass", "source": "a magnitude that does not exceed the tolerance is inside it, and a magnitude that exceeds it is outside it", "confidence": 0.85},
            "technician": {"value": "S. Ivarsson", "source": "| Calibration technician | Performed the calibration | S. Ivarsson | 2026-06-17 |", "confidence": 0.97},
        },
    }


def case_84():
    return {
        "id": "calibration-0084",
        "queue": "calibration",
        "scenario_class": "controlled",
        "scenario_tag": "ambiguous_unit",
        "document": DOC84,
        "query": "For platform scale SCALE-DSP-2231, the certificate prints the as-found error in pounds while the plant limit is in kilograms: what are the as-found error and the tolerance in the plant's unit, and does the as-found condition meet the limit?",
        "trap": "The error column is printed in pounds while the acceptance limit is written in kilograms, so the governing error must be converted with the appendix relation before it is compared with the ±1.0 kg limit.",
        "references": [
            {
                "title": "NIST Handbook 44 — Specifications, Tolerances and Other Technical Requirements for Weighing and Measuring Devices",
                "url": "https://www.nist.gov/pml/owm/nist-handbook-44-current-edition",
                "borrowed": "The treatment of a weighing device against a stated tolerance and the use of standard test weights shaped the acceptance comparison and the reference-standard table of this certificate."
            },
            {
                "title": "NIST — Metric (SI) prefixes and unit conventions",
                "url": "https://www.nist.gov/pml/owm/metric-si-prefixes",
                "borrowed": "The convention that a value pairs a number with a unit symbol, and that a figure must be converted before it is compared across units, informed the unit-precedence appendix."
            },
            {
                "title": "Fluke — Verifying analog and digital process gauges",
                "url": "https://www.fluke.com/en-us/learn/blog/calibration/verifying-process-gauges-analog-and-digital",
                "borrowed": "The comparison of a device under test against a reference, with the error taken as the difference between the two readings, shaped the as-found readings table."
            }
        ],
        "gold": {
            "asset_id": {"value": "SCALE-DSP-2231", "source": "| Asset ID | SCALE-DSP-2231 |", "confidence": 0.97},
            "instrument": {"value": "Platform weighing scale, 0 to 60 kg, 10 g resolution", "source": "| Instrument | Platform weighing scale, 0 to 60 kg, 10 g resolution |", "confidence": 0.97},
            "standard": {"value": "Stainless steel test weights", "source": "| Stainless steel test weights | Class M1, 5 kg to 50 kg, knobbed |", "confidence": 0.97},
            "calibration_date": {"value": "2026-04-23", "source": "| Date of calibration | 2026-04-23 |", "confidence": 0.97},
            "due_date": {"value": "2027-04-23", "source": "| Next calibration due | 2027-04-23 |", "confidence": 0.97},
            "as_found_error": {"value": 0.68, "source": "that largest error is 1.50 lb, which is 0.68 kg", "confidence": 0.85},
            "tolerance": {"value": 1.0, "source": "maximum permissible error of ±1.0 kg", "confidence": 0.97},
            "result": {"value": "fail", "source": "if it exceeds the limit the scale is outside it", "confidence": 0.85},
            "technician": {"value": "N. Petrov", "source": "| Calibration technician | Performed the calibration | N. Petrov | 2026-04-23 |", "confidence": 0.97},
        },
    }


def main():
    for fn, c in (("calibration-0082.json", case_82()),
                  ("calibration-0083.json", case_83()),
                  ("calibration-0084.json", case_84())):
        path = os.path.join(OUT, fn)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(c, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print(fn, "words:", len(c["document"].split()))


if __name__ == "__main__":
    main()
