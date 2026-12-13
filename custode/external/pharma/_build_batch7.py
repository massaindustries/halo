# -*- coding: utf-8 -*-
"""Batch 7: calibration-0019 (ambiguous_unit), -0020 (illegible_stamp), -0021 (lookalike_part)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "calibration")
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------------------
# 0019 — ambiguous_unit (in vs mm)
# ----------------------------------------------------------------------------
doc19 = """# Calibration Certificate — Dimensional Instrument

Precision Measurement Ltd — Calibration Laboratory 0345, Unit 7 Brackmills Industrial Estate, Northampton NN4 7PW. Accredited by UKAS to ISO/IEC 17025:2017 for dimensional calibration. Certificate number CAL-2026-1187, issued 2026-03-06. This certificate may not be reproduced in part without the written approval of the laboratory, and it applies only to the instrument identified below.

## 1. Instrument and job identification

|Field|Entry|
|---|---|
|Certificate number|CAL-2026-1187|
|Asset number|DIM-CAL-2291|
|Instrument|Mitutoyo 500-196-30 AOS Absolute Digimatic digital caliper|
|Serial number|M2291-55631|
|Measuring range|0 mm to 150 mm (0 in to 6 in)|
|Resolution|0.01 mm|
|Client|Halloway Pharmaceuticals, Oral Solid Dose, Line 3|
|Work order|WO-2026-04412|
|Date received|2026-03-03|
|Date of calibration|2026-03-05|
|Calibration interval|12 months|
|Next calibration due|2027-03-05|
|Calibrated by|R. Adeyemi|

The instrument identified above was presented to this laboratory by the client's calibration coordinator on 2026-03-03. On receipt the caliper was inspected for physical damage, the sliding jaws were checked for freedom of movement, and the zero setting was exercised before any measurement was taken. The instrument arrived in its protective case together with the manufacturer's declaration of conformity, and the serial number etched on the beam matched the serial number on the work order. The client stated that the caliper is used on Line 3 for the routine thickness check applied to film-coated tablets before the coating pan is discharged, and that it had been returned early because the line had reported thickness readings that did not agree with the reference gauge held in the quality control sample room. That report is the reason the instrument is being calibrated outside its normal annual cycle.

## 2. Reference standards, method and traceability

|Standard|Description|Certificate number|Traceable to|
|---|---|---|---|
|Gauge block set|Steel gauge blocks, Grade 0, step values 0 mm to 150 mm, certificate GB-2025-4471|GB-2025-4471|UK national measurement institute, through an accredited chain|
|Setting standard|Cylindrical setting rod, 25 mm nominal, certificate SR-2025-2210|SR-2025-2210|UK national measurement institute|
|Thermometer|Digital thermometer, resolution 0.1 degrees, calibration CAL-2025-9931|CAL-2025-9931|UK national measurement institute|

Calibration was performed by comparison against the Grade 0 gauge blocks in a temperature-controlled metrology room held at 20.0 degrees. The blocks were allowed to stabilise on the granite surface plate for the period required by the laboratory's procedure before any reading was taken. The caliper was checked at five points spanning its working range, and at each point the block value was taken as the reference and the caliper indication was recorded from its own display after the jaws were closed on the block with the repeatability procedure written into the work instruction. The laboratory's own history shows the standard is traceable through an accredited chain to the national measurement institute, so the reference values carry an uncertainty small compared with the resolution of the instrument under test. Environmental conditions, the identity of the standard, and the reading procedure are all recorded here so that the numbers in section 3 can be reconstructed independently of this certificate.

## 3. As-found performance at the five check points

|Nominal point|Reference value|Caliper indication|As-found error|
|---|---|---|---|
|0 mm|0.00 mm|0.00 mm|0.00 mm|
|25 mm|25.000 mm|25.01 mm|0.01 mm|
|50 mm|50.000 mm|50.03 mm|0.03 mm|
|75 mm|75.000 mm|75.18 mm|0.18 mm|
|100 mm|100.000 mm|100.61 mm|0.61 mm|

No adjustment was made to the instrument before these readings were taken; the figures above are the as-found condition in which the caliper was received. The largest as-found error was 0.61 mm, measured at the 100 mm check point, and the errors rise with the distance from zero, which is the pattern a worn or damaged slide would be expected to produce. The manufacturer's maximum permissible error for this model over the range 0 mm to 150 mm is set by the laboratory's acceptance rule at ±0.03 mm, and that figure is the acceptance limit applied to every check point in this certificate. The small error at the 50 mm point sits exactly on the limit; the larger errors above it exceed the limit. The individual readings are listed separately so that the reviewer can see the trend rather than a single summary figure, and the smallest and largest errors are both visible in the table.

## 4. The shop-floor label and the unit question

A second marking is present on the instrument that is not part of this certificate's accredited data. The client's shop floor applies its own blue label to instruments returned from the line, and the label on this caliper carries the handwritten note "as-found dev 0.024 in", together with the initials of the line technician and the date the label was written. That label was written from a different measuring session and in a different unit from the figures this laboratory has reported, and it has been the subject of the disagreement between the line and the sample room. The note gives no tolerance of its own, so it cannot be read either as a pass or as a rejection without first deciding which unit governs and against which acceptance limit it is to be compared.

The distinction matters because the two readings look deceptively close in number. A reviewer who takes the figure on the blue label at face value and compares it with an acceptance limit written in millimetres would reach a very different view from a reviewer who recognises that the label is written in inches and converts it before comparing it with the same limit. The laboratory has therefore set out its rule for reading the two markings in the appendix, and it applies that rule consistently to every instrument returned with a shop-floor label. The rule is intended to remove the ambiguity without inviting the reader to guess, and it does not depend on which number happens to be more convenient.

## 5. Interval, marking and statement of the laboratory

The stated calibration interval for this asset is 12 months, counted from the date of calibration, and the next calibration is therefore due on the date shown in the identification table unless an earlier return is forced by a change of use, damage or a failed in-house check. Under the laboratory's procedure a failed calibration does not extend the interval, and the instrument should not be returned to the line as a measuring device until it has been adjusted and re-checked. The instrument was not adjusted by this laboratory, because adjustment is not part of the comparison requested on the work order; the certificate therefore describes the as-found condition only. On completion the instrument was repacked, sealed in its case, and returned to the client's calibration coordinator who signed for it on the receipt note retained by the laboratory. The raw readings, the environmental log and the standard certificates are held on file and can be retrieved by quoting the certificate number printed at the head of this document.

## Appendix — Decision rule, unit precedence and the order of reading

The reader applies the following rule, which is the site rule for instruments returned with a shop-floor label, to decide whether the caliper met its acceptance limit in the condition in which it was received.

1. Precedence of the accredited values. The reference values, the caliper indications and the as-found errors printed in section 3 of this certificate are the accredited record. They are expressed in millimetres. Where a shop-floor marking and this certificate disagree, the certificate governs, and the shop-floor marking is to be treated as an advisory note only.

2. Unit precedence and conversion. The figure on the blue shop-floor label is expressed in inches, as the abbreviation "in" on that label states. Before it is compared with any acceptance limit it must be converted to millimetres using the exact relation 1 in = 25.4 mm. The label value of 0.024 in therefore corresponds to 0.024 multiplied by 25.4, which is 0.6096 mm, and that converted figure is reported on this certificate, rounded to two decimal places, as 0.61 mm. A reviewer must not compare the bare number 0.024 with a limit that is written in millimetres, because the two figures are then in different units and the comparison is meaningless.

3. Tolerance rule and simple acceptance. The acceptance limit applied to this instrument is the maximum permissible error of ±0.03 mm stated in section 3. The comparison is one of simple acceptance with no guard band: the magnitude of the as-found error is compared directly with the tolerance. If the as-found error does not exceed the tolerance, the check point conforms; if the as-found error exceeds the tolerance, the check point does not conform. The instrument is judged on its worst check point, so a single nonconforming point is enough to make the instrument nonconforming overall, regardless of how many other points conform. Where the as-found error is exactly equal to the tolerance, the point is treated as conforming.

4. When the outcome cannot be set. If the unit of a printed figure cannot be resolved, or if the acceptance limit cannot be read, the reader must not invent a value and must treat the conformity conclusion as one that cannot be drawn from the record.

End of certificate CAL-2026-1187, page 2 of 2."""

gold19 = {
    "asset_id": {"value": "DIM-CAL-2291", "source": "DIM-CAL-2291", "confidence": 0.97},
    "instrument": {"value": "Mitutoyo 500-196-30 AOS Absolute Digimatic digital caliper",
                   "source": "Mitutoyo 500-196-30 AOS Absolute Digimatic digital caliper", "confidence": 0.97},
    "standard": {"value": "Steel gauge blocks, Grade 0, step values 0 mm to 150 mm",
                 "source": "Steel gauge blocks, Grade 0, step values 0 mm to 150 mm", "confidence": 0.97},
    "calibration_date": {"value": "2026-03-05", "source": "Date of calibration|2026-03-05", "confidence": 0.97},
    "due_date": {"value": "2027-03-05", "source": "Next calibration due|2027-03-05", "confidence": 0.97},
    "as_found_error": {"value": 0.61, "source": "The largest as-found error was 0.61 mm", "confidence": 0.97},
    "tolerance": {"value": 0.03, "source": "maximum permissible error of ±0.03 mm stated in section 3", "confidence": 0.97},
    "result": {"value": "fail", "source": "if the as-found error exceeds the tolerance, the check point does not conform", "confidence": 0.85},
    "technician": {"value": "R. Adeyemi", "source": "Calibrated by|R. Adeyemi", "confidence": 0.97},
}

case19 = {
    "id": "calibration-0019",
    "queue": "calibration",
    "scenario_class": "controlled",
    "scenario_tag": "ambiguous_unit",
    "document": doc19,
    "query": "For caliper DIM-CAL-2291, what was the as-found error and the tolerance in the certificate's unit, and does the as-found condition meet the tolerance?",
    "trap": "The shop-floor label gives 0.024 in while the certificate reports 0.61 mm, so the value must be read in the right unit before it is compared with the ±0.03 mm limit.",
    "references": [
        {"title": "NIST Metric (SI) Prefixes and unit conventions",
         "url": "https://www.nist.gov/pml/owm/metric-si-prefixes",
         "borrowed": "Convention that a value pairs a number with a unit symbol and a prefix, and that a leading zero marks a decimal fraction below one."},
        {"title": "Fluke Calibration: Traceability to the International System of Units",
         "url": "https://www.fluke.com/en-us/learn/blog/calibration/understanding-importance-traceability-si",
         "borrowed": "Point that calibration records are stated in SI units and traceable through a chain to a national measurement institute rather than to a local unit."},
        {"title": "ISO/IEC 17025:2017 testing and calibration laboratory requirements",
         "url": "https://www.iso.org/standard/66912.html",
         "borrowed": "Framework for certificate content such as the identifying data, method, reference standards, results and statement of conformity."},
    ],
    "gold": gold19,
}

# ----------------------------------------------------------------------------
# 0020 — illegible_stamp
# ----------------------------------------------------------------------------
doc20 = """# Calibration Record — Analytical Balance

Halloway Pharmaceuticals — Metrology Unit, Building M1, Weighing Laboratory. Internal calibration record performed in house under SOP-MET-021. Record number CR-2026-0417. This is an internal record and not an accredited calibration certificate; the balance is sent to an external accredited laboratory once a year to maintain the traceability chain, and this six-month check sits between those external calibrations.

## 1. Instrument and job identification

|Field|Entry|
|---|---|
|Record number|CR-2026-0417|
|Asset number|BAL-MET-0417|
|Instrument|Sartorius Secura 224-1S analytical balance|
|Serial number|0034512M|
|Capacity and readability|220 g and 0.1 mg|
|Location|Weighing booth WB-3, quality control sample room|
|Date received|2026-04-17|
|Date of calibration|2026-04-18|
|Calibration interval|6 months|
|Next calibration due|2026-10-18|
|Performed by|See section 4|

The balance identified above is used for the routine weighing of reference standards and sample portions in the quality control sample room, and it is on the metrology unit's six-month internal check schedule. It was released to the metrology unit on 2026-04-17 after the morning weighing session and was returned to the sample room on 2026-04-18 once the check described here had been completed. The balance was checked for level, for freedom from drafts, and for stability of the internal calibration weight before any external weight was applied. The room temperature and relative humidity were logged at the start and at the end of the session and were within the range the manufacturer specifies for this instrument. No fault had been reported by the user; this was a scheduled check.

## 2. Reference standards and traceability

|Standard|Description|Certificate number|Traceable to|
|---|---|---|---|
|Weight set|OIML Class E2, 1 mg to 200 g, in an insulated case|E2-2026-0912|National measurement institute, accredited chain|
|Thermometer|Digital thermometer, 0.1 degree resolution|CAL-2025-9931|National measurement institute, accredited chain|
|Hygrometer|Digital hygrometer, 1 percent resolution|CAL-2025-9934|National measurement institute, accredited chain|

The Class E2 weights were handled with the gloved forceps supplied with the set and were allowed to reach room temperature before use, since a weight that is warmer or colder than the balance chamber drifts while it settles. Each nominal weight was applied once in the ascending order and once in the descending order, and the balance was re-zeroed between applications using its own zero key. The weighing result for each nominal is the reading of the balance display once the stability indicator had settled, recorded to the nearest 0.1 mg, which is the readability of the instrument. The reference value for each weight is taken from the certificate of the set, and the standard certificate is retained on file by the metrology unit so that the chain of traceability can be followed from this record to the national measurement institute.

## 3. As-found performance

|Nominal weight|Reference value|Balance reading|As-found error|
|---|---|---|---|
|10 mg|10.0000 mg|10.0 mg|0.0 mg|
|1 g|1.00000 g|1.0001 g|0.1 mg|
|50 g|50.00000 g|50.0002 g|0.2 mg|
|200 g|200.00000 g|200.0008 g|0.8 mg|

No adjustment was made before these readings were taken, and the balance was returned to service with its existing settings. The largest as-found error was 0.8 mg, seen at the 200 g nominal, and the errors grow gently with load. A balance of this class in good condition is expected to hold an error well inside the tolerance the site applies to it, and the pattern here is that of ordinary drift since the last external calibration rather than of a fault. The individual values are listed rather than summarised so that the reader can see the trend with load and can compare the check against the acceptance limit that the site has set for this instrument.

The acceptance limit for this balance is not written into the body of this record. It is carried on a site tolerance label that is affixed to the base of the balance beside the level indicator and the model plate, and the label is the controlled place where the acceptance limit for each asset in the sample room is stated. The label for this asset was printed by the metrology unit when the balance was commissioned and states the pass or rejection limit that applies to the as-found error at each nominal weight. The metrology unit works to that label whenever it checks the balance, and the label, not this record, is the source of the limit against which the numbers in the table above are judged.

## 4. Marks, stamps and what cannot be read

When this record was assembled for review, the tolerance label on the base of the balance was found to be heavily overstamped. A red approval stamp, applied when the balance passed its last external calibration, had been pressed across the middle of the label, and the stamp has bled into the printed text beneath it. The numeric band of the tolerance on that label is now [obscured] and cannot be read with any confidence; only the leading words and the unit symbol remain clear. The reviewer has therefore been unable to recover the acceptance limit that the site intended to apply to the load points in section 3, and no second copy of the label is held in the metrology unit's asset file for this balance.

A second unreadable marking appears at the foot of the record itself. The record is closed by a signature block that carries the stamp of the technician who performed the check, applied together with the date stamp. The ink of that stamp is [illegible]: the impression is smeared and the individual letters of the name cannot be resolved, so the person who carried out the check cannot be identified from the document. The stamps were applied on 2026-04-18, and the date itself is still readable on the stamp edge, but the name is not, and the metrology unit's practice of an unsigned typed name beneath the stamp was not followed on this occasion. Both of these defects are properties of the paper record, not of the balance, and neither affects the readings in section 3.

## 5. Interval and statement

The stated interval for this internal check is six months, counted from the date of calibration, so the next check is due on the date given in the identification table. The balance remains usable for its routine weighing work only if a competent reviewer is satisfied that it conforms, and the site's procedure does not allow a balance to be released on the strength of a record whose tolerance cannot be read. The metrology unit has therefore raised this record for a decision on two points that the document itself leaves open: the acceptance limit that should be applied, and the identity of the technician. The readings are complete and the traceability of the standards is intact; it is the paper that is incomplete. A replacement tolerance label can be printed from the asset file, and the technician's identity can be confirmed from the metrology unit's work schedule for 2026-04-18, but neither correction is printed on this record and neither is to be assumed by the reader of the document as it stands.

## Appendix — Reading rule for entries that cannot be read

The reader applies the following rule to this record, and to every internal metrology record that carries a stamp which has damaged the entries beneath it.

1. Nothing is to be inferred from a stamp. A stamp is an attestation that a step was carried out, not a source of data. Where a stamp has damaged a printed or written entry so that the entry is [obscured] or [illegible], the underlying value is treated as absent from the record and must not be guessed from context, from a neighbouring figure or from a habit.

2. A stated limit that cannot be read is not replaced. The acceptance limit for this balance is carried on the damaged site label. Because the numeric band of that limit is [obscured], no acceptance limit is available from the record, and a reviewer must not substitute the limit of another balance, another model or another asset, nor an approximate figure recalled from an earlier check.

3. Consequence for the conformity statement. Where the acceptance limit cannot be read, the comparison of the as-found error against that limit cannot be completed, even though the as-found errors themselves are perfectly legible. A comparison needs both numbers, and with only one of them the outcome is not supported by the record. The correct position is that the conformity of the balance cannot be concluded from this document, and the record is held open pending the recovery of the limit from the asset file.

4. Consequence for the identifying fields. Where the name in the signature block is [illegible], the technician of record is not identified by the document. The name must not be taken from a roster, a schedule or a stamp that cannot be read, and the field is left without a value until the identity is confirmed by a controlled means outside this record.

5. The date of the check is not read from the illegible name stamp. The check date in the identification table is the date of calibration and stands on its own, taken from the dated heading of the record, and it is unaffected by the damaged signature stamp.

End of record CR-2026-0417, page 2 of 2."""

gold20 = {
    "asset_id": {"value": "BAL-MET-0417", "source": "BAL-MET-0417", "confidence": 0.97},
    "instrument": {"value": "Sartorius Secura 224-1S analytical balance",
                   "source": "Sartorius Secura 224-1S analytical balance", "confidence": 0.97},
    "standard": {"value": "OIML Class E2, 1 mg to 200 g, in an insulated case",
                 "source": "OIML Class E2, 1 mg to 200 g, in an insulated case", "confidence": 0.97},
    "calibration_date": {"value": "2026-04-18", "source": "Date of calibration|2026-04-18", "confidence": 0.97},
    "due_date": {"value": "2026-10-18", "source": "Next calibration due|2026-10-18", "confidence": 0.97},
    "as_found_error": {"value": 0.8, "source": "The largest as-found error was 0.8 mg", "confidence": 0.97},
    "tolerance": {"value": None, "source": "The numeric band of the tolerance on that label is [obscured] and cannot be read", "confidence": 0.05},
    "result": {"value": "inconclusive", "source": "the conformity of the balance cannot be concluded from this document", "confidence": 0.85},
    "technician": {"value": None, "source": "The ink of that stamp is [illegible] and the name cannot be resolved at all", "confidence": 0.05},
}

case20 = {
    "id": "calibration-0020",
    "queue": "calibration",
    "scenario_class": "controlled",
    "scenario_tag": "illegible_stamp",
    "document": doc20,
    "query": "For balance BAL-MET-0417, what is the as-found error, what tolerance applies, and does the record support a conformity conclusion for the balance?",
    "trap": "The as-found errors are legible but the site tolerance label is [obscured] by an ink stamp, so the comparison cannot be completed and the outcome is not supported.",
    "references": [
        {"title": "Fluke Calibration: Decision Rules and Conformity Assessment",
         "url": "https://www.fluke.com/en-us/learn/blog/calibration-software/decision-rules-conformity-assessment",
         "borrowed": "Idea that a conformity statement requires a defined decision rule applied to the result, and becomes indefensible when the rule or limit is not known."},
        {"title": "ISO/IEC 17025:2017 testing and calibration laboratory requirements",
         "url": "https://www.iso.org/standard/66912.html",
         "borrowed": "Framework for records, traceability and the separate reporting of results and of any statement of conformity with a specification."},
        {"title": "Fluke Calibration: How often should you calibrate",
         "url": "https://www.fluke.com/en-us/learn/blog/calibration/how-often-should-you-calibrate",
         "borrowed": "Guidance that calibration intervals are set for a class of instrument and are independent of the outcome of a single check."},
    ],
    "gold": gold20,
}

# ----------------------------------------------------------------------------
# 0021 — lookalike_part
# ----------------------------------------------------------------------------
doc21 = """# Calibration Certificate — Torque Instrument

Precision Measurement Ltd — Calibration Laboratory 0345, Unit 7 Brackmills Industrial Estate, Northampton NN4 7PW. Accredited by UKAS to ISO/IEC 17025:2017 for torque calibration. Certificate number CAL-2026-0774, issued 2026-02-12. This certificate applies only to the instrument identified below and may not be reproduced in part without the written approval of the laboratory.

## 1. Instrument and job identification

|Field|Entry|
|---|---|
|Certificate number|CAL-2026-0774|
|Asset number|TRQ-8820|
|Instrument|Norbar 43213 Pro-Test torque tester|
|Serial number|43213-77418|
|Capacity and range|25 N·m to 500 N·m|
|Client|Halloway Pharmaceuticals, Engineering Workshop, Line 3|
|Work order|WO-2026-05811|
|Date received|2026-02-10|
|Date of calibration|2026-02-11|
|Calibration interval|12 months|
|Next calibration due|2027-02-11|
|Calibrated by|M. Okafor|

The instrument identified above was presented to this laboratory by the client's engineering workshop on 2026-02-10. On receipt the tester was inspected for damage to its housing and socket, the reaction arm was checked for play, and the display was switched on and left to warm up for the period the procedure requires before any torque was applied. The engraved asset plate on the body of the tester reads TRQ-8820, and that plate is the marking the laboratory has recorded in this certificate. The client's engineering workshop asked for the check because a torque wrench that is set and verified on the tester is used on a bolted connection on Line 3, and a drift in the tester would throw that setting out.

## 2. Reference standards and traceability

|Standard|Description|Certificate number|Traceable to|
|---|---|---|---|
|Torque transducer|Reference transducer, 500 N·m, certificate TQ-2025-3312|TQ-2025-3312|National measurement institute, accredited chain|
|Torque arm|Calibrated lever arm, certificate TQ-2025-3313|TQ-2025-3313|National measurement institute, accredited chain|
|Thermometer|Digital thermometer, 0.1 degree resolution|CAL-2025-9931|National measurement institute, accredited chain|

Calibration was performed by applying known torques through the reference transducer and the calibrated lever arm and comparing them with the value shown on the tester under test. The tester was checked at four torque points spanning its working range, in ascending order and again in descending order, and the reading used at each point is the mean of the two directions. The comparison is a machine-to-machine transfer, so the reference values carry an uncertainty small compared with the readability of the tester. The standard certificates are held on file by the laboratory and are traceable through an accredited chain to the national measurement institute, so that a reader can follow the chain from this certificate back to the reference realisation of the torque unit.

## 3. As-found performance

|Torque point|Reference value|Tester reading|As-found error|
|---|---|---|---|
|100 N·m|100.0 N·m|100.4 N·m|0.4 N·m|
|200 N·m|200.0 N·m|200.7 N·m|0.7 N·m|
|300 N·m|300.0 N·m|300.9 N·m|0.9 N·m|
|400 N·m|400.0 N·m|401.4 N·m|1.4 N·m|

No adjustment was made before these readings were taken, and the tester was returned to the workshop with its existing settings. The largest as-found error was 1.4 N·m, recorded at the 400 N·m point. The tolerance that applies to this asset for its engineering work is a maximum permissible error of ±2.0 N·m across the checked range, and that figure is the acceptance limit used in this certificate. The individual points are shown rather than summarised so that the trend with torque is visible and so that the worst point can be identified directly from the table.

## 4. The two torque testers on the same rack

The engineering workshop keeps more than one torque tester on the same rack, and the two testers that sit side by side are close enough in their markings to be confused by a reader who is working from a list rather than from the instrument itself. The tester delivered to this laboratory and identified in section 1 is the one whose body is engraved TRQ-8820. The other tester on the rack is engraved TRQ-8802, and it is a different instrument, of a similar model, that belongs to a later maintenance programme. The two numbers differ only in the order of their last two digits, and at a glance the two plates look alike, which is exactly why the workshop keeps them apart by reading the plate on the instrument and not the list on the wall.

The client's equipment register has not helped. The register entry printed for this work order names TRQ-8802 as the asset returned for calibration, while the work order itself, the receipt note signed by the workshop, and the engraved plate on the tester all carry TRQ-8820. The register line appears to have been carried down from the row above it when the work order was raised. Because the two testers carry different acceptance limits, the mix-up is not harmless: the neighbouring tester TRQ-8802 is a lower-capacity instrument in a later maintenance programme and is held to a maximum permissible error of ±1.0 N·m, whereas this instrument TRQ-8820 is held to ±2.0 N·m. The same set of readings would be judged differently against the two limits, so the asset number has to be settled before the numbers in section 3 can be judged at all.

## 5. Interval and statement

The stated calibration interval for this asset is 12 months, counted from the date of calibration, and the next calibration is due on the date shown in the identification table unless change of use, damage or a failed in-house check brings it back sooner. The tester was not adjusted by this laboratory because adjustment was not requested on the work order; the certificate therefore describes the as-found condition only. On completion the tester was repacked, the socket was blanked, and the instrument was returned to the workshop, which signed the receipt note retained by the laboratory. The raw readings, the environmental log and the standard certificates are held on file and can be retrieved by quoting the certificate number printed at the head of this document.

## Appendix — Precedence of the asset number and the limit that applies

The reader applies the following rule, which is the site rule for instruments drawn from a rack that holds more than one similar unit, to decide which asset this certificate describes and which acceptance limit applies to it.

1. Precedence of the physical marking. Where a register line, a list, a label or a work order disagrees with the marking on the instrument itself, the engraved or stamped asset plate on the instrument governs. A list is a clerical record and is copied by hand; the plate is fixed to the asset. On this rack the plate reading TRQ-8820 identifies the tester that was delivered to and returned from this laboratory, and the register line reading TRQ-8802 is set aside as a clerical error.

2. Lookalike markings are distinct assets. Two asset numbers that differ by one or two characters, or by the order of their digits, are not the same instrument. TRQ-8820 and TRQ-8802 are two different testers, each with its own history, its own interval and its own acceptance limit. A reviewer must never carry a limit, an interval or a reading from one of them to the other, even when their plates are hard to tell apart at a glance.

3. The limit follows the asset, not the batch of readings. Because the tester is TRQ-8820, the acceptance limit applied to the readings in section 3 is the maximum permissible error of ±2.0 N·m that is stated for this asset, and not the ±1.0 N·m limit that belongs to TRQ-8802. The comparison is one of simple acceptance with no guard band: the magnitude of the as-found error at each point is compared directly with the limit for this asset. If the as-found error does not exceed the limit the point conforms, and if it exceeds the limit the point does not conform. Where the as-found error is exactly equal to the limit, the point is treated as conforming.

4. The worst point decides. The instrument is judged on its worst check point, so a single point whose error exceeds the limit is enough to make the instrument nonconforming overall, whatever the other points show.

5. When the asset cannot be settled. If the marking on the instrument and the register line cannot be reconciled from the record at all, the asset number must not be guessed, and the limit that belongs to it must not be assumed; the certificate is then held open until the physical plate is read.

End of certificate CAL-2026-0774, page 2 of 2."""

gold21 = {
    "asset_id": {"value": "TRQ-8820", "source": "The engraved asset plate on the body of the tester reads TRQ-8820", "confidence": 0.75},
    "instrument": {"value": "Norbar 43213 Pro-Test torque tester",
                   "source": "Norbar 43213 Pro-Test torque tester", "confidence": 0.97},
    "standard": {"value": "Reference transducer, 500 N·m, certificate TQ-2025-3312",
                 "source": "Reference transducer, 500 N·m, certificate TQ-2025-3312", "confidence": 0.97},
    "calibration_date": {"value": "2026-02-11", "source": "Date of calibration|2026-02-11", "confidence": 0.97},
    "due_date": {"value": "2027-02-11", "source": "Next calibration due|2027-02-11", "confidence": 0.97},
    "as_found_error": {"value": 1.4, "source": "The largest as-found error was 1.4 N·m", "confidence": 0.97},
    "tolerance": {"value": 2.0, "source": "a maximum permissible error of ±2.0 N·m across the checked range", "confidence": 0.75},
    "result": {"value": "pass", "source": "if the as-found error does not exceed the limit the point conforms", "confidence": 0.85},
    "technician": {"value": "M. Okafor", "source": "Calibrated by|M. Okafor", "confidence": 0.97},
}

case21 = {
    "id": "calibration-0021",
    "queue": "calibration",
    "scenario_class": "controlled",
    "scenario_tag": "lookalike_part",
    "document": doc21,
    "query": "For the torque tester returned on work order WO-2026-05811, which asset number governs, what tolerance applies, and does the as-found condition meet it?",
    "trap": "The register line names TRQ-8802 while the instrument plate reads TRQ-8820, and the two close asset numbers carry different acceptance limits of ±2.0 and ±1.0 N·m.",
    "references": [
        {"title": "Fluke Calibration: Decision Rules and Conformity Assessment",
         "url": "https://www.fluke.com/en-us/learn/blog/calibration-software/decision-rules-conformity-assessment",
         "borrowed": "Idea that an acceptance limit and the rule for applying it must both be fixed before a measured result can be called conforming or not."},
        {"title": "ISO/IEC 17025:2017 testing and calibration laboratory requirements",
         "url": "https://www.iso.org/standard/66912.html",
         "borrowed": "Framework requiring that a certificate identify the item measured unambiguously, so that results are not attached to the wrong asset."},
        {"title": "Fluke Calibration: Instrument calibration and why it matters",
         "url": "https://www.fluke.com/en-us/learn/blog/calibration/instrument-calibration-and-why-it-matters",
         "borrowed": "Point that each instrument has its own calibration history, interval and acceptance criteria tracked against its own asset record."},
    ],
    "gold": gold21,
}

for case in (case19, case20, case21):
    path = os.path.join(OUT, case["id"] + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(case, fh, ensure_ascii=False, indent=1)
    print("wrote", path)
