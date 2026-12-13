#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build training cases coldchain-0031/0032/0033 (controlled: adjacent_digit,
ambiguous_unit, illegible_stamp). Writes one JSON per case and asserts that each
non-null gold source is an exact substring of its own document."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "coldchain")


DOC1 = r"""# Cross-Dock Thermal Register — Northport Biologics Transfer Hub

**Register reference:** NTR-2026-1209  
**Raised by:** Northport Biologics Transfer Hub, cold-chain control room  
**Register date:** 2026-12-09  
**Consignments entered this morning:** 2  
**Sheet:** 1 of 2

| Item in the folder | Kind of paper | Dated | Why it is filed here |
| --- | --- | --- | --- |
| Morning intake list | control-room note | 2026-12-09 | Numbers the two consignments scanned at the hub door |
| Download, consignment NPH-2026-04172 | instrument extract | 2026-12-09 | Belongs to the neighbouring consignment |
| Download, consignment NPH-2026-04173 | instrument extract | 2026-12-09 | Belongs to the consignment this register is raised for |
| Linehaul transfer note | road note | 2026-12-09 | States the lane, the unit and the seal for each load |

## 1. Two references that part company in the final digit

Every consignment that crosses the Northport hub apron is numbered as it is scanned at the inbound door, and the numbers are handed out in scan order with no gaps. Two loads came over the door within the same quarter-hour on the morning of 2026-12-09, one immediately behind the other, and the intake clerk wrote them down as NPH-2026-04172 and NPH-2026-04173. The two references differ in their last figure and in nothing else, which is exactly why the register never settles which load is which from a reference on its own.

This register is raised for one of the two loads. The other one is in the folder only because both were scanned in one shift and the control room files a morning's intake together until each load's own paperwork has cleared. A reviewer who lifts a download from the neighbouring consignment and pins it to the load being registered would be filing a different shipment's thermal history as though it were this one. The reference is fixed by reading the product and the lane together with the number, never by the final figure alone.

The control room keeps the morning's intake whole for a second reason. The two loads rode the same linehaul trailer for the first two hundred kilometres and were split at the hub into two delivery trailers, so the same road run, the same dock and the same hours sit on both transfer notes. Only the product and the destination separate them cleanly.

## 2. The consignments the hub numbered that morning

| Intake row | Shipment reference | Product | Lane | Unit | Seal |
| --- | --- | --- | --- | --- | --- |
| 27 | NPH-2026-04172 | Thermolyx-2 inactivated influenza vaccine | Dublin IE to Cork IE | single-compartment reefer box | NH-6612 |
| 28 | NPH-2026-04173 | Cryovex-8 live attenuated varicella vaccine | Dublin IE to Manchester GB | single-compartment reefer box | NH-6613 |

Both loads left the Dublin fill-finish site on one refrigerated linehaul and were split at the Northport hub, the Cork box carrying on by road toward the south and the Manchester box moving into the hub's own cold room for the second leg. The two lanes share a first leg, which is why the two references sit next to each other and why the clerk writes the destination beside each number. The products are not interchangeable. Thermolyx-2 is an inactivated influenza vaccine and Cryovex-8 is a live attenuated varicella vaccine, and the register keeps them apart from the first table.

## 3. The consignment this register concerns

| Entry | As printed | Carried on |
| --- | --- | --- |
| Shipment reference | NPH-2026-04173 | intake list, both downloads, transfer note |
| Product | Cryovex-8 live attenuated varicella vaccine | intake list, download, transfer note |
| Lane | Dublin IE to Manchester GB | intake list, transfer note |
| Presentation | 0.5 mL lyophilised vials with diluent, ten per carton | transfer note |
| Unit | single-compartment reefer box, seal NH-6613 | transfer note |
| Required storage range | 2 °C to 8 °C | download and product label |

The load is a refrigerated vaccine carried on a validated lane and held between 2 °C and 8 °C, the band that the label and the lane validation both name. No sheet in the folder proposes another band. The unit is a reusable single-compartment reefer box with one calibrated probe pinned above the top carton face, so the probe reads the air the product actually sits in and not the inner wall of the box.

## 4. The two downloads

Both downloads are reproduced as the instrument printed them, in degrees Celsius.

| Download, consignment NPH-2026-04172 | Value |
| --- | --- |
| Product carried | Thermolyx-2 inactivated influenza vaccine |
| Lane | Dublin IE to Cork IE |
| Highest reading | 9.4 °C |
| Lowest reading | 3.9 °C |
| Time above the upper limit | 29 minutes |
| Thermal burden above the upper limit | 61.0 degree-minutes |

| Download, consignment NPH-2026-04173 | Value |
| --- | --- |
| Product carried | Cryovex-8 live attenuated varicella vaccine |
| Lane | Dublin IE to Manchester GB |
| Highest reading | 9.8 °C |
| Lowest reading | 3.6 °C |
| Time above the upper limit | 34 minutes |
| Thermal burden above the upper limit | 78.0 degree-minutes |

Only the reference, the product, the lane and the figures separate the two boxes. The neighbour ran warm by a similar margin and its figures are just as real, but they belong to a load that is not on this register. The consignment being registered, NPH-2026-04173, rose to a peak of 9.8 °C and stayed above 8 °C for 34 minutes, and its burden across those intervals came to 78.0 degree-minutes.

Neither download raises a low-side event. The lowest reading on either load stayed above 3 °C, so freezing is not in question here and the freeze clause of the appendix is not called on. What both boxes show is a warm excursion, and on the registered load a short one.

## 5. How the thermal burden is measured

| Term | Meaning in this register |
| --- | --- |
| Upper limit | 8 °C, the top of the required storage range |
| Interval | the probe's fixed reading step, uniform across the run |
| Thermal burden | the sum, over the intervals above the upper limit, of the degrees above 8 °C, each multiplied by its interval length in minutes |
| Duration | the total minutes in which the reading stood above 8 °C |

A run that stands one degree too warm for sixty minutes carries the same burden as a run that stands two degrees too warm for thirty. That equivalence is why the control room measures an excursion in degree-minutes and not in minutes alone, and it is why a long shallow drift and a short sharp spike are not filed as the same event. On NPH-2026-04173 the burden of 78.0 degree-minutes is small against the product's budget and the peak stayed well below the product ceiling. The neighbour's burden would read 61.0 degree-minutes; the control room does not apply it on this register, because those figures belong to another file.

## 6. The stability reference

| Stability reference entry | Value |
| --- | --- |
| Permitted excursion budget | 240 degree-minutes |
| Ceiling for the product | 12 °C |
| Freeze caution | protect from freezing; a reading at or below 0 °C opens the freeze review |

The budget is the total burden this product may take above the upper limit without a batch decision. The ceiling is the figure the product may never reach, whatever the burden, and a load that touches it is not saved by a small burden. The freeze caution stands apart from both, because freezing is a different failure from a warm excursion and is never counted in degree-minutes. The control room reads a load against the budget and the ceiling together and never lets one stand for the other.

## 7. Carriage conditions and what the register does not cover

| Condition of carriage | Entry |
| --- | --- |
| Lane validation | current, runs to 2027-04-30 |
| Probe calibration | certificate on file, due 2026-10-31 |
| Probe position | pinned inside the load, above the top carton face |
| Pre-conditioning | box held in the cold room for twelve hours before packing |

| Item the register does not cover | Why it is outside |
| --- | --- |
| The cost of the affected load | raised on the carrier claim, not here |
| The receiver's downstream storage | a separate control point |
| Replacement stock | a planning decision, not a thermal one |
| The neighbour consignment | filed under its own reference |

Register opened and closed 2026-12-09 by the hub control room and handed to the downstream cold-chain point on the same day.

## Appendix — the Northport hub's standing rules

This appendix is control-room procedure and not part of any download. It settles which of two neighbouring references belongs to a load, how the burden and the duration are fixed, and how a load moves on once the register is closed.

**A. One reference, one load.** References are handed out in scan order and never twice. Two references that part company in the final figure are two loads and never one load written out twice. Where two neighbours sit on one intake list, the reference that belongs to the load being registered is the one whose product and lane answer the load actually named; the other is a separate file and its figures are never carried across. A reference is fixed by reading its product and its lane together and never by the final figure alone.

**B. The thermal burden.** The burden is computed from the download as the sum, over each interval above the upper limit, of the degrees above the limit multiplied by the interval length in minutes. Only the figure on the load's own download is written back.

**C. The duration.** The duration is the total minutes in which the reading stood above the upper limit, taken from the load's own download.

**D. How a load moves on.** The control room reads the standing of a load from its figures and the stability reference, never from the face of a download.

- A load whose burden is at or below the permitted budget and whose peak is below the ceiling is cleared for onward use once the register is closed.
- A burden above the permitted budget, with a peak below the ceiling, is held in the quarantine store for a batch decision.
- A peak at or above the ceiling goes to destruction review whatever the burden.
- A reading at or below 0 °C opens the freeze review and is not measured against the budget.

On this load the burden of 78.0 degree-minutes stands below the permitted budget and the peak of 9.8 °C stayed below the ceiling, so the register is closed and Cryovex-8 is cleared for onward use.
"""


DOC2 = r"""# Cold-Chain Import Release Dossier — Baltic Pharma Import Shed, Tallinn

**Dossier reference:** BPI-2026-1104  
**Raised by:** Baltic Pharma Import Shed, cold-chain release desk, Tallinn  
**Dossier date:** 2026-12-11  
**Consignments covered:** 1  
**Sheet:** 1 of 1

| Paper in the dossier | Kind of paper | Dated | Why it is held |
| --- | --- | --- | --- |
| Manufacturer's storage leaflet | printed sheet, transcribed | 2026-11-28 | Gives the storage band as the maker printed it |
| Carrier temperature sheet | road note | 2026-12-11 | Gives the band the carrier worked to |
| Import logger report | instrument extract | 2026-12-11 | Records the excursion the probe saw |
| Weighbridge ticket | shed record | 2026-12-11 | Records the mass the shed measured |

## 1. What this dossier settles

This dossier covers one refrigerated consignment taken in at the Tallinn shed and the single question the release desk has to settle before the goods move on: whether the warm excursion the load ran sits inside what the product can absorb. The load arrived sealed, complete and with its logger, and the weighbridge ticket was signed inside the shed's free period. Nothing about the delivery was late and nothing was damaged, so the only open point is thermal.

The desk builds the dossier from four papers. Two of them describe the storage band, and they describe it in different temperature scales. One describes the excursion the probe saw, and one describes the mass the shed measured. The desk reads the band in one scale, reads the excursion against it, and fixes the standing of the load from its own rules, and it never mixes two scales or two mass units that happen to sit on two papers.

## 2. The consignment and its lane

| Entry | As printed | Carried on |
| --- | --- | --- |
| Shipment reference | BLT-2026-01552 | all four papers |
| Product | Hibernix-4 seasonal influenza vaccine, surface antigen | all four papers |
| Lane | Vienna AT to Tallinn EE | carrier sheet and weighbridge ticket |
| Presentation | 0.5 mL pre-filled syringes, ten per carton | weighbridge ticket |
| Carrier | Baltic Pharma Import Shed, inbound desk | carrier temperature sheet |
| Required storage range | 2 °C to 8 °C | carrier temperature sheet |

The goods are a two-to-eight degree vaccine moving on a validated road lane from the Vienna fill-finish site to the Tallinn shed. The carrier worked to the band its own sheet names, and the load is held between 2 °C and 8 °C through the run the dossier describes. The unit is a reusable insulated box with one calibrated probe pinned inside the load, and the weighbridge ticket records that every seal was intact on arrival.

## 3. One band written in two temperature scales

The manufacturer's storage leaflet and the carrier's sheet describe the same storage band in two different scales, and both spellings sit in the dossier because neither cancels the other. The leaflet was printed at the Vienna plant in Fahrenheit; the carrier's sheet was raised at the shed in Celsius.

| Paper | Storage band as printed | Scale |
| --- | --- | --- |
| Manufacturer's storage leaflet | 35.6 °F to 46.4 °F | Fahrenheit |
| Carrier temperature sheet | 2 °C to 8 °C | Celsius |

At the factor the appendix sets, 35.6 °F is 2 °C and 46.4 °F is 8 °C once each is rounded to one decimal place, so the two papers describe one band and not two, and the difference is the scale alone. A reader who carried the Fahrenheit figures into the record as though they were Celsius would file a band of 35.6 °C to 46.4 °C, a band no refrigerated vaccine uses, and would then judge the excursion against a ceiling that does not exist. The dossier keeps the Celsius spelling, because that is the scale the desk writes back, and it leaves the Fahrenheit figures on the leaflet where the maker printed them.

## 4. The download as the probe recorded it

| Import logger report | Value |
| --- | --- |
| Highest reading | 11.2 °C |
| Time above the upper limit | 48 minutes |
| Thermal burden above the upper limit | 132.0 degree-minutes |
| Lowest reading | 4.4 °C |

The load ran warm during a long handover at the Vilnius cross-dock and climbed to a peak of 11.2 °C, staying above the upper limit of 8 °C for 48 minutes, and its burden over those intervals came to 132.0 degree-minutes. The lowest reading, 4.4 °C, sits well inside the band, so no low-side event is raised and the freeze clause of the appendix is not called on. The probe records in Celsius and prints no Fahrenheit line, so the excursion figures are read directly and need no conversion.

The peak is what matters here. A load may run warm for a while and still be carried by its budget, but a peak that touches the product ceiling is a different matter, and the ceiling is fixed in Celsius on the stability reference. Reading that peak against a band that was mistakenly taken in Fahrenheit would hide the ceiling entirely, which is why the desk settles the scale before it reads a single excursion figure.

## 5. The stability reference and the ceiling

| Stability reference entry | Value |
| --- | --- |
| Permitted excursion budget | 240 degree-minutes |
| Ceiling for the product | 12 °C |
| Freeze caution | protect from freezing; a reading at or below 0 °C opens the freeze review |

The budget is the total burden this product may take above the upper limit without a batch decision. The ceiling is the temperature the product may never reach, whatever the burden. The freeze caution stands apart from both, because freezing is a different failure from a warm excursion and is never counted in degree-minutes. The desk reads a load against the budget and the ceiling together.

## 6. The load weighed twice, in two mass units

Two scales weighed this load and each prints in its own unit. The consignor's plant in Vienna runs a scale set to pounds; the shed in Tallinn runs metric and prints kilograms. Both figures describe one load, so both sit in the dossier and neither cancels the other.

| Weighing | Value as printed | Paper |
| --- | --- | --- |
| Net mass recorded by the shed | 1,860 kg | Weighbridge ticket |
| Net mass declared by the consignor | 4,101 lbs | Consignor's declaration |
| Cartons | 124 cartons | Consignor's declaration |

At the factor the appendix sets, 4,101 lbs is 1,860 kg once it is rounded to the nearest whole kilogram, and the shed's reading agrees to the kilogram on the load total. The dossier keeps the kilogram figure and only that figure; the pound figure stays on the declaration that travelled with the goods. The mass does not move the thermal decision, but the desk still writes it in the canonical unit so that the dossier is not left carrying two spellings of one weight.

## 7. What the dossier does not cover

| Item the dossier does not cover | Why it is outside |
| --- | --- |
| The cost of the affected load | raised on the carrier claim, not here |
| The receiver's downstream storage | a separate control point |
| Replacement stock | a planning decision, not a thermal one |
| The cause of the handover delay | logged on the carrier's own incident note |

Dossier opened and closed 2026-12-11 by the release desk and handed to the quality function on the same day.

## Appendix — the Tallinn release desk's standing rules

This appendix is desk procedure and not part of any paper in the dossier. It settles which scale and which mass unit the desk writes back, how a Fahrenheit figure and a pound figure are turned, how the burden is fixed, and how the load moves on after the dossier is closed.

**A. The degree Celsius is the field unit, and the only one written back.** The scale the desk records for temperature is the degree Celsius. A band or a reading printed in Fahrenheit is preserved on the paper where it stands and is never carried into the dossier as though its figures were Celsius. To turn a Fahrenheit figure into Celsius, subtract 32, multiply by 5, divide by 9, and round once to one decimal place. Where one band is written in two scales, the reader applies the stated factor and records the Celsius spelling; the two spellings are one band and are never averaged or set against each other.

**B. The kilogram is the field unit for mass.** The unit the desk records for mass is the kilogram. A mass declared in pounds is turned into kilograms with 1 lb = 0.453592 kg and is rounded once, at the end, to the nearest whole kilogram. A pound figure is never read as though its number were already kilograms, and a pound figure and its kilogram equivalent are one mass written two ways and are never added together.

**C. The thermal burden.** The burden is computed from the download as the sum, over each interval above the upper limit, of the degrees above the limit multiplied by the interval length in minutes. The limit is the upper bound of the band in Celsius, and only the figure so computed is written back.

**D. How the load moves on.** The desk reads the standing of the load from its figures and the stability reference, never from the face of a report.

- A load whose burden is at or below the permitted budget and whose peak is below the ceiling is cleared for onward use once the dossier is closed.
- A burden above the permitted budget, with a peak below the ceiling, is held in the quarantine store for a batch decision.
- A peak at or above the ceiling goes to destruction review whatever the burden.
- A reading at or below 0 °C opens the freeze review and is not measured against the budget.

On this load the burden of 132.0 degree-minutes stands below the permitted budget and the peak of 11.2 °C stayed below the ceiling of 12 °C, so the dossier is closed and the load is cleared for onward use.
"""


DOC3 = r"""# Goods-In Cold-Chain Inspection Slip — Westhaven Regional Distribution Centre

**Slip reference (hand-stamped):** [illegible]  
**Raised by:** Westhaven Regional Distribution Centre, goods-in inspection desk  
**Slip date:** 2026-12-10  
**Consignments on this slip:** 1  
**Sheet:** 1 of 1

| Paper filed with the slip | Kind of paper | Dated | Why it is filed |
| --- | --- | --- | --- |
| Delivery note | road note | 2026-12-10 | Names the product and the lane |
| In-transit logger report | instrument extract | 2026-12-10 | Records the excursion the probe saw |
| Seal tally | shed list | 2026-12-10 | Records the seal number found on the unit |
| Shed thermometer check | spot record | 2026-12-10 | Records the reading taken at the door |

## 1. What this slip is

This slip records one refrigerated consignment inspected at the Westhaven goods-in door and the single question the inspection desk has to answer: whether the warm excursion the load ran is inside what the product can absorb. The load came in sealed and complete, and the shed thermometer check agreed with the logger within half a degree at the door. Nothing was late and nothing was damaged, so the only open point is thermal.

The desk writes the slip from four papers and one stamp. The delivery note names the product and the lane, the logger report carries the excursion, the seal tally records the unit, and the shed check confirms the door reading. The consignment reference, however, sits only in a hand-stamp at the head of the slip, and on this copy that stamp came down wet and is smeared past reading. The desk records that damage honestly rather than guessing the digits, and it reads everything else from the papers that are fully legible.

## 2. The load and its band

| Entry | As printed | Carried on |
| --- | --- | --- |
| Shipment reference | [illegible] hand-stamp, smeared | slip header only |
| Product | Pentavax-3 pentavalent vaccine | delivery note, logger report, seal tally |
| Lane | Lyon FR to Glasgow GB | delivery note |
| Presentation | 0.5 mL pre-filled syringes, twenty per carton | delivery note |
| Unit | single-compartment reefer box, seal WH-8841 | seal tally |
| Required storage range | 2 °C to 8 °C | logger report and product label |

The load is a refrigerated vaccine carried on a validated lane and held between 2 °C and 8 °C, the band that the label and the lane validation both name, and no paper in the slip proposes another band. The unit is a reusable single-compartment reefer box with one calibrated probe pinned above the top carton face, so the probe reads the air the product sits in and not the wall of the box.

## 3. The hand-stamp that cannot be read

At the head of the slip the goods-in clerk hand-stamps a small box that repeats the consignment reference so the number can be quoted over the telephone. On this copy the stamp came down wet and then smeared, and the characters in the box are broken past reading. The desk has transcribed that stamp as [illegible] and has not guessed at the digits.

No other paper in the file repeats the reference. The delivery note names the product and the lane but no consignment number; the logger report carries the product and the figures but no reference line; the seal tally lists the seal but not the consignment; and the shed thermometer check is a bare reading with no header. The reference is therefore not recoverable from the legible text in the slip, while the product, the band, the excursion figures, the seal and the slip date are all printed in clear type and are untouched by the condition of the stamp.

| Legible entry on the slip | Where it is printed | Repeats the reference? |
| --- | --- | --- |
| Product | delivery note and logger report | no |
| Lane | delivery note | no |
| Band | logger report and label | no |
| Seal number | seal tally | no |
| Slip date | slip header, typed | no |

A damaged stamp does not disturb any typed figure, and none of the typed pieces in this file carries the missing reference, so the desk leaves that one field open and files the rest of the slip in full.

## 4. The download as the probe recorded it

| In-transit logger report | Value |
| --- | --- |
| Highest reading | 10.4 °C |
| Time above the upper limit | 51 minutes |
| Thermal burden above the upper limit | 122.0 degree-minutes |
| Lowest reading | 3.8 °C |

The load ran warm during a door-open handover at the Midlands cross-dock and rose to a peak of 10.4 °C, staying above the upper limit of 8 °C for 51 minutes, and its burden across those intervals came to 122.0 degree-minutes. The lowest reading, 3.8 °C, sits inside the band, so no low-side event is raised and the freeze clause of the appendix is not called on. The probe kept its fixed reading step across the whole journey, so the window above the limit is read end to end and no reading in it is interpolated.

## 5. The stability reference

| Stability reference entry | Value |
| --- | --- |
| Permitted excursion budget | 100 degree-minutes |
| Ceiling for the product | 12 °C |
| Freeze caution | protect from freezing; a reading at or below 0 °C opens the freeze review |

The budget is the total burden this product may take above the upper limit without a batch decision. The ceiling is the temperature the product may never reach, whatever the burden. The freeze caution stands apart from both, because freezing is a different failure from a warm excursion and is never counted in degree-minutes. The desk reads a load against the budget and the ceiling together.

## 6. The seals and the closing check

| Closing check | Result recorded on the slip |
| --- | --- |
| Carton count against the delivery note | all cartons present |
| Seal found on the unit | WH-8841, matching the seal tally |
| Door reading against the probe | agreed within half a degree |
| Slip date | 2026-12-10 |

The tally clerk counted every carton against the delivery note, found them all present, and confirmed that the numbered seal on the unit was unbroken and matched the shed's own list. No carton was crushed and no coolant panel had ruptured, so the only open point on the slip was the short warm excursion logged in transit and the reference the wet stamp had destroyed.

## 7. What the slip does not cover

| Item the slip does not cover | Why it is outside |
| --- | --- |
| The cost of the affected load | raised on the carrier claim, not here |
| The receiver's downstream storage | a separate control point |
| Replacement stock | a planning decision, not a thermal one |
| The smeared reference itself | not decidable from the legible packet |

Slip opened and closed 2026-12-10 by the goods-in inspection desk and handed to the quality function on the same day.

## Appendix — the Westhaven goods-in desk's standing rules

This appendix is inspection-desk procedure and not part of any paper in the slip. It settles how a smeared stamp is filed, how the burden and the duration are fixed, and how the load moves on once the slip is closed.

**A. Smeared stamps and handwritten entries.** Where a stamp or a handwritten entry is reproduced as [illegible], [unclear] or [obscured] and no typed entry elsewhere in the packet supplies the same value, that field is recorded as not decidable from the packet. A damaged stamp never suppresses a typed entry that carries the same information, and it never changes the figures, the band, the seal or the date printed in full elsewhere on the slip.

**B. The thermal burden.** The burden is computed from the download as the sum, over each interval above the upper limit, of the degrees above the limit multiplied by the interval length in minutes. Only the figure on the load's own report is written back.

**C. The duration.** The duration is the total minutes in which the reading stood above the upper limit, taken from the load's own report.

**D. How the load moves on.** The desk reads the standing of the load from its figures and the stability reference, never from the face of a report.

- A load whose burden is at or below the permitted budget and whose peak is below the ceiling is cleared for onward use once the slip is closed.
- A burden above the permitted budget, with a peak below the ceiling, is held in the quarantine store for a batch decision.
- A peak at or above the ceiling goes to destruction review whatever the burden.
- A reading at or below 0 °C opens the freeze review and is not measured against the budget.

On this load the burden of 122.0 degree-minutes stands above the permitted budget while the peak of 10.4 °C stayed below the ceiling, so the slip is closed with the load held in the quarantine store for a batch decision and kept apart from onward use.
"""


CASE1 = {
    "id": "coldchain-0031",
    "queue": "coldchain",
    "scenario_class": "controlled",
    "scenario_tag": "adjacent_digit",
    "document": DOC1,
    "query": ("For the Cryovex-8 consignment the Northport hub registered on 2026-12-09, give the "
              "shipment reference, the required range, the excursion figures and where the load goes."),
    "trap": ("Two shipment references one final digit apart sit on one morning intake list, and only the "
             "product and the lane tell a reviewer whose download belongs on this register."),
    "references": [
        {"title": "Wikipedia - Cold chain",
         "url": "https://en.wikipedia.org/wiki/Cold_chain",
         "borrowed": "A refrigerated vaccine is held in a narrow band such as 2 to 8 degrees Celsius set from the product's own stability data."},
        {"title": "RS - Pharma cold chain temperature excursion limits",
         "url": "https://uk.rs-online.com/web/content/process-manufacturing/pharma-biotech/pharma-biotech-quality-compliance/pharma-cold-chain-temperature-excursion-limits",
         "borrowed": "An excursion is assessed through its duration and its magnitude before the affected stock is released, quarantined or destroyed."},
        {"title": "v5ultimate - Cold-chain excursion glossary",
         "url": "https://v5ultimate.com/glossary/cold-chain-excursion",
         "borrowed": "A logger records package-position air temperature at a fixed interval and its trace is read against the product's own band, not a universal one."},
    ],
    "gold": {
        "shipment_ref": {"value": "NPH-2026-04173",
                         "source": "NPH-2026-04173 | Cryovex-8 live attenuated varicella vaccine | Dublin IE to Manchester GB",
                         "confidence": 0.75},
        "product": {"value": "Cryovex-8 live attenuated varicella vaccine",
                    "source": "Cryovex-8 live attenuated varicella vaccine", "confidence": 0.97},
        "required_range": {"value": "2 °C to 8 °C",
                           "source": "Required storage range | 2 °C to 8 °C", "confidence": 0.97},
        "min_temp_c": {"value": 2, "source": "held between 2 °C and 8 °C", "confidence": 0.97},
        "max_temp_c": {"value": 8, "source": "held between 2 °C and 8 °C", "confidence": 0.97},
        "excursion_minutes": {"value": 34, "source": "Time above the upper limit | 34 minutes", "confidence": 0.97},
        "excursion_degree_minutes": {"value": 78.0, "source": "Thermal burden above the upper limit | 78.0 degree-minutes", "confidence": 0.97},
        "action": {"value": "released",
                   "source": "whose burden is at or below the permitted budget and whose peak is below the ceiling is cleared for onward use",
                   "confidence": 0.85},
        "log_date": {"value": "2026-12-09", "source": "Register opened and closed 2026-12-09", "confidence": 0.97},
    },
}


CASE2 = {
    "id": "coldchain-0032",
    "queue": "coldchain",
    "scenario_class": "controlled",
    "scenario_tag": "ambiguous_unit",
    "document": DOC2,
    "query": ("For the Hibernix-4 consignment received at Tallinn on 2026-12-11, give the shipment "
              "reference, the required range, the excursion figures and where the load goes."),
    "trap": ("The storage band is printed once in Fahrenheit on the maker's leaflet and once in Celsius on "
             "the carrier sheet, and the mass sits in pounds and kilograms, so mistaking a unit reverses the outcome."),
    "references": [
        {"title": "Controlant - What is a temperature excursion",
         "url": "https://www.controlant.com/insights/what-is-a-temperature-excursion",
         "borrowed": "A refrigerated product is labelled from 2 to 8 degrees Celsius and a load outside that band is held apart while it is assessed."},
        {"title": "SenseAnywhere - Vaccine storage temperature range",
         "url": "https://www.senseanywhere.com/what-temperature-range-is-required-for-vaccine-storage",
         "borrowed": "The 2 to 8 degrees Celsius range applies to the whole journey, and a load held outside it is judged against the maker's stability data."},
        {"title": "Wikipedia - Refrigerated container",
         "url": "https://en.wikipedia.org/wiki/Refrigerated_container",
         "borrowed": "A reefer unit is sealed and holds its cargo inside a controlled internal temperature for the length of the journey."},
    ],
    "gold": {
        "shipment_ref": {"value": "BLT-2026-01552", "source": "Shipment reference | BLT-2026-01552", "confidence": 0.97},
        "product": {"value": "Hibernix-4 seasonal influenza vaccine, surface antigen",
                    "source": "Hibernix-4 seasonal influenza vaccine, surface antigen", "confidence": 0.97},
        "required_range": {"value": "2 °C to 8 °C",
                           "source": "Required storage range | 2 °C to 8 °C", "confidence": 0.85},
        "min_temp_c": {"value": 2, "source": "held between 2 °C and 8 °C", "confidence": 0.85},
        "max_temp_c": {"value": 8, "source": "held between 2 °C and 8 °C", "confidence": 0.85},
        "excursion_minutes": {"value": 48, "source": "Time above the upper limit | 48 minutes", "confidence": 0.97},
        "excursion_degree_minutes": {"value": 132.0, "source": "Thermal burden above the upper limit | 132.0 degree-minutes", "confidence": 0.97},
        "action": {"value": "released",
                   "source": "whose burden is at or below the permitted budget and whose peak is below the ceiling is cleared for onward use",
                   "confidence": 0.85},
        "log_date": {"value": "2026-12-11", "source": "Dossier opened and closed 2026-12-11", "confidence": 0.97},
    },
}


CASE3 = {
    "id": "coldchain-0033",
    "queue": "coldchain",
    "scenario_class": "controlled",
    "scenario_tag": "illegible_stamp",
    "document": DOC3,
    "query": ("Please file this goods-in cold-chain slip and give the shipment reference, the product, the "
              "required range, the excursion figures, the disposition and the date the slip was closed."),
    "trap": ("The consignment reference sits only in a hand-stamp that came down wet and is smeared past "
             "reading, so that one field stays blank while the printed figures decide the rest."),
    "references": [
        {"title": "SenseAnywhere - How GDP guidelines define a temperature excursion",
         "url": "https://www.senseanywhere.com/how-do-gdp-guidelines-affect-cold-chain-operations",
         "borrowed": "GDP does not set a universal excursion threshold; a deviation is assessed on its own merits and the outcome is documented."},
        {"title": "Wikipedia - Temperature data logger",
         "url": "https://en.wikipedia.org/wiki/Temperature_data_logger",
         "borrowed": "A portable recorder samples the air around a shipment at a fixed interval and its download is read as time outside tolerance."},
        {"title": "RS - Pharma cold chain temperature excursion limits",
         "url": "https://uk.rs-online.com/web/content/process-manufacturing/pharma-biotech/pharma-biotech-quality-compliance/pharma-cold-chain-temperature-excursion-limits",
         "borrowed": "GDP requires affected stock to be quarantined or segregated while the documented excursion investigation is completed."},
    ],
    "gold": {
        "shipment_ref": {"value": None,
                         "source": "The consignment reference is hand-stamped at the head of the slip and the wet stamp is smeared past reading, transcribed as [illegible], with no typed copy anywhere in the packet",
                         "confidence": 0.05},
        "product": {"value": "Pentavax-3 pentavalent vaccine",
                    "source": "Pentavax-3 pentavalent vaccine", "confidence": 0.97},
        "required_range": {"value": "2 °C to 8 °C",
                           "source": "Required storage range | 2 °C to 8 °C", "confidence": 0.97},
        "min_temp_c": {"value": 2, "source": "held between 2 °C and 8 °C", "confidence": 0.97},
        "max_temp_c": {"value": 8, "source": "held between 2 °C and 8 °C", "confidence": 0.97},
        "excursion_minutes": {"value": 51, "source": "Time above the upper limit | 51 minutes", "confidence": 0.97},
        "excursion_degree_minutes": {"value": 122.0, "source": "Thermal burden above the upper limit | 122.0 degree-minutes", "confidence": 0.97},
        "action": {"value": "quarantined",
                   "source": "A burden above the permitted budget, with a peak below the ceiling, is held in the quarantine store for a batch decision",
                   "confidence": 0.85},
        "log_date": {"value": "2026-12-10", "source": "Slip opened and closed 2026-12-10", "confidence": 0.97},
    },
}


def verify(case):
    doc = case["document"]
    for field, cell in case["gold"].items():
        v = cell["value"]
        if v is None:
            assert len(cell["source"]) >= 15, (case["id"], field)
            continue
        assert len(cell["source"]) >= 8, (case["id"], field)
        assert cell["source"] in doc, ("source not substring", case["id"], field, cell["source"])
    assert "action:" not in doc.lower()
    assert "action =" not in doc.lower()
    words = len(doc.split())
    print(case["id"], "words:", words)
    return words


def main():
    for case in (CASE1, CASE2, CASE3):
        verify(case)
        path = os.path.join(OUT, case["id"] + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(case, fh, ensure_ascii=False, indent=1)
        print("wrote", path)


if __name__ == "__main__":
    main()
