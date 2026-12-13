import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "billinganomaly")

DOC1 = """# Larkmere Water - Commercial consumption reconciliation

| Item | Entry |
| --- | --- |
| Account reference | LKW-2216470 |
| Supply point | Unit 4, Millbrook Trade Park, Larkmere |
| Meter serial at the service point | MW-2258914 |
| Reconciliation period | 2026-04-01 to 2026-06-30 |
| Days in the period | 91 |
| Rate class | Commercial, metered |
| Packet page | 1 of 4 |
| Prepared by | Revenue assurance desk, Larkmere Water |

## 1. Why this reconciliation was raised

The revenue assurance desk opens a reconciliation whenever a meter exchange, a change of tenant, or a shared visit by the field team could have written the wrong meter against an account. Millbrook Trade Park was re-metered in one visit at the start of April: the contractor exchanged the meters at Unit 4 and Unit 6 on the same morning and recorded both jobs on one combined sheet. The two serials on that sheet differ by the last digit, and the desk has kept the two exchange records together in this packet ever since, so that a reviewer can confirm which serial belongs to this account before the quarter is charged. The readings, the period and the expected volume for the class are each printed once and are not in dispute; the only question the packet raises is which of the two serials the account uses.

## 2. The account and the two meters

Unit 4 is a light-industrial unit with a single metered connection on the boundary. It held the same tenant through the period and the tenant did not change, so the desk has no reason to expect a step in use. The unit draws water for a small wash bay, for staff amenities and for a goods-in hose, and its use is modest and steady across a quarter. Unit 6, two doors along, is a similar unit and was re-metered on the same visit. The two units share a boundary strip and were once served from a single connection, which is why the contractor combined jobsheet lists the two exchanges on adjacent lines and prints the two serials one under the other.

| Meter | Serial | Service point | Exchange date |
| --- | --- | --- | --- |
| Meter at this account | MW-2258914 | Unit 4, Millbrook Trade Park | 2026-04-03 |
| Meter at the neighbouring unit | MW-2258913 | Unit 6, Millbrook Trade Park | 2026-04-03 |

The asset register holds one serial against each supply point: MW-2258914 against Unit 4 and MW-2258913 against Unit 6. The exchange certificate for this job repeats the serial MW-2258914 and carries the signature of the technician who sealed the new meter on the Unit 4 rising main. The combined jobsheet is the record for the whole visit; it sits on top in the packet and carries the neighbouring serial on its second line. Nothing else about the two jobs is alike. The two units have separate accounts, separate registers and separate tenants, and the readings taken in April belong to whichever meter each unit register sits on. The appendix states which record governs when two serials that differ by one character both appear in a packet.

## 3. Register readings for the period

The register readings for the account meter are set out below, taken at the quarter boundaries and recorded in cubic metres.

| Reading | Register value | Date |
| --- | --- | --- |
| Opening register | 5,204.0 cubic metres | 2026-04-01 |
| Closing register | 5,341.0 cubic metres | 2026-06-30 |
| Movement for the period | 137.0 cubic metres | 91 days |

The opening reading is the closing reading of the previous quarter, carried forward without a change. The closing reading was taken at the meter face on the routine route and agreed with the figure the walk-by receiver collected on the same visit. The period runs from 2026-04-01 to 2026-06-30 and holds 91 days. The movement for the period is the closing value less the opening value, and no reading in the table was estimated and no access was refused. The neighbouring unit register appears in the Unit 6 file but is not transcribed here, because the appendix does not allow a reading that was taken from a serial other than the account meter.

## 4. The expected volume for the class and season

The expected volume is built by the desk from the account own history at the same season, then adjusted for the trading days in the quarter. The extract used for this period is set out below.

| Basis | Volume for the period | Daily average |
| --- | --- | --- |
| Account history, same season | 130.0 cubic metres | 1.43 cubic metres per day |

The figure is the median of the same April-to-June quarter over the three preceding years, moved for any recorded change of tenant or rate class and rounded to one decimal place. It is a figure from the account own past and not a figure for the trade park as a whole, so a quiet year at Unit 4 does not move it, and a busy year at Unit 6 cannot borrow it. Where a quarter is longer or shorter than the basis the desk scales the figure by the days in the period; here the period and the basis are the same length, so the figure of 130.0 cubic metres is applied as printed. The extract is refreshed once a year and carries only the rate classes the desk handles, and a reviewer may not interpolate between classes or carry a row written for another unit.

## 5. The comparison for the period

| Quantity | Value |
| --- | --- |
| Movement for the period | 137.0 cubic metres |
| Expected volume for the period | 130.0 cubic metres |
| Variance against the expected volume | 5.4% |

The variance is the movement less the expected volume, divided by the expected volume and written as a percentage. A variance of 5.4% sits inside the desk ordinary band for a commercial unit, and the appendix fixes the band and says what follows from it.

## 6. Reviewer notes filed with the packet

The reviewer who assembled the packet left two short notes on the filing sheet. The first repeats that the account meter is the one held against this supply point in the asset register, that is the serial ending in 4, and that the serial ending in 3 belongs to Unit 6 and not to this account. The second records that the readings in the table are the account meter own and that the movement and the expected volume are both stated in cubic metres, so no conversion is needed for this quarter.

The packet keeps both exchange records deliberately, so that a reviewer sees the two serials one above the other and checks the asset register rather than the page that happens to sit on top. The Unit 6 file is cross-referenced in the packet index, so the neighbouring job can be confirmed without leaving the account folder. Nothing in the readings suggests a fault at Unit 4: the two values follow one another in the ordinary way, the movement is a little above the account own past but well inside the band, and the meter was sealed on exchange. The only step that could make this account wrong is writing the neighbouring serial into the record, and the appendix rule exists to prevent exactly that.

## 7. Sign-off and filing

| Sign-off | Name and role |
| --- | --- |
| Metering technician | D. Aveyard, Field Metering |
| Revenue assurance reviewer | S. Okonkwo, Revenue Assurance |

The exchange certificate carries the technician signature and the filing sheet is signed by the reviewer who checked the serial against the asset register. The signed packet was filed in the account folder and copied to the trade park file.

## Appendix - Larkmere Water procedure for meter exchange and commercial reconciliation

A1. Which serial governs. Where two meter serials that differ by a single character both appear in a packet, the serial held against the account supply point in the asset register governs. A serial that belongs to another supply point, or that appears only on a combined jobsheet for a shared visit, is not the account meter and must not be written into the account record. The reviewer matches the supply point, not the serial that appears nearest on the page.

A2. Movement for the period. The movement for a period is the closing register value less the opening register value, computed on the account meter readings only and recorded in cubic metres. Where the register in the packet sits on a serial that is not the account meter, the reading is not used and a fresh read is requested.

A3. The expected volume and the band. The expected volume is taken from the account own history at the same season, and the variance is the movement less the expected volume, divided by the expected volume, times one hundred, rounded to one decimal place. A variance no greater than ten per cent of the expected volume, either side, is a normal quarter and the account is billed on the account meter readings. A variance above ten per cent places the quarter in the upper band and a variance below ten per cent places it in the lower band, and a quarter in either band is examined before any charge is prepared.

A4. Transcription. The account reference, the supply point, the account meter serial, the period and the rate class are transcribed exactly as printed in the header. The register values and the expected volume are transcribed in cubic metres as printed.

Signature: Revenue Assurance Manager, Larkmere Water
"""

DOC2 = """# Northaven Water - Consumption and allowance statement

| Statement detail | Value |
| --- | --- |
| Account reference | NWA-3302417 |
| Supply point | Gatehouse, 22 Corran Road, Northaven |
| Meter serial | MTR-4Q8B2D |
| Statement period | 2026-07-01 to 2026-09-30 |
| Days in the period | 92 |
| Rate class | Commercial, metered |
| Service pipe bore | 25 mm |
| Prepared by | Revenue assurance desk, Northaven Water |

## 1. Purpose of this statement

The desk issues this statement whenever the register fitted at a property records its volume in one unit and the allowance held for the class is written in another. The register at 22 Corran Road prints its cumulative volume in imperial gallons on the register face, because the meter is an older pattern that has not been changed since installation. The allowance schedule for the rate class, by contrast, is stated in cubic metres, which is the unit the company keeps for every account. Neither figure is wrong; the two simply count the same water differently, and the difference in size between the two numbers is large enough that reading one as the other gives a badly wrong comparison. The statement sets out the readings, the allowance and the comparison, and the appendix gives the unit the account record keeps and the conversion between the two.

## 2. The account and its meter

The account serves a small gatehouse and a yard on Corran Road through a single metered connection with a service pipe of 25 mm bore. The pipe was sized when the connection was laid and has not been changed, and its bore is recorded for context only and does not affect how any figure is treated. The property has been continuously occupied through the period and its use has been steady, so the desk expects a quarter close to the account own past rather than to the use of any neighbour. The meter register is read at the period boundaries, and the register face prints its cumulative volume in imperial gallons, which is why the readings in the next section are given in that unit. The rate class printed at the head of the statement is the class the asset register carries for the property, and it is the class the desk uses to pick the allowance row. The desk keeps the meter identity, the account reference and the period together at the head of the statement so that the readings taken in the quarter can always be traced back to the register they came from. The connection is domestic in form but is rated as commercial because the property is used partly for business, which is why the allowance is drawn from the commercial schedule rather than from the household table. The property sits at the end of a short private lane and is the only connection on that lane, so no neighbouring use can be confused with this account and no shared-supply question arises here.

## 3. The register readings, recorded in imperial gallons

| Reading | Volume | Date |
| --- | --- | --- |
| Opening register | 118,430 imperial gallons | 2026-07-01 |
| Closing register | 121,070 imperial gallons | 2026-09-30 |
| Movement for the period | 2,640 imperial gallons | 92 days |

The period runs from 2026-07-01 to 2026-09-30 and holds 92 days. The movement for the period is the closing register value less the opening register value, in imperial gallons. Neither value was estimated and no access was refused, so both readings were taken at the account own meter face. The register was read on the routine route and the walk-by receiver agreed with the figure at the face on the same visit.

## 4. The allowance, stated in cubic metres

| Rate class | Allowance for the period | Daily average |
| --- | --- | --- |
| Commercial, metered | 10.0 cubic metres | 0.11 cubic metres per day |

The allowance is a figure from the account own history at the same season, adjusted for the trading days in the period and rounded to one decimal place. It is stated in cubic metres, which is the unit the company keeps for the account record, and it is refreshed once a year from the account own metered history. Where a period is longer or shorter than the basis the desk scales the allowance by the days in the period; here the period and the basis match, so the allowance of 10.0 cubic metres is applied as printed. A reviewer must not enter a register figure in imperial gallons beside an allowance in cubic metres without converting first, because the two numbers are not on the same scale.

## 5. The comparison for the period

| Quantity | Value |
| --- | --- |
| Movement for the period, canonical | 12.00 cubic metres |
| Allowance for the period | 10.0 cubic metres |
| Variance against the allowance | 20.0% |

The register movement has been converted to the canonical unit before it was entered beside the allowance. One imperial gallon equals 4.54609 litres, so one imperial gallon equals 0.00454609 cubic metres and the movement of 2,640 imperial gallons equals 12.00 cubic metres to two decimal places. A variance of 20.0% sits above the desk upper tolerance for the class, and the appendix gives the conversion, the tolerance and what follows from the band.

## 6. Reviewer notes filed with this statement

The reviewer left two notes on the filing sheet. The first repeats that the register face prints imperial gallons, that the allowance is stated in cubic metres, and that the register movement must be converted before it is placed beside the allowance. The second records that the unit the account record keeps is the cubic metre, so the figure written into the record is the converted one and not the raw gallon figure.

The reviewer's own check was that the converted figure was rounded once and once only: the movement in imperial gallons was converted, rounded to two decimal places, and that single figure was then used for the variance, so no second rounding crept in between the conversion and the comparison. A further note records that the raw gallon figures are kept on the register page for audit and are never overwritten, so that a later reader can repeat the conversion and reach the same cubic-metre figure. The reviewer also confirmed that the canonical unit is the one written into the account record, because a record that mixed gallons and cubic metres would be unusable the next time the account was compared with its allowance.

A neighbouring connection on Corran Road appears in the road file but is not transcribed here, because the appendix requires the account own readings. The statement keeps the register page and the allowance page together so the two units can be seen side by side, which is the whole reason the unit question is visible at all. Nothing in the readings suggests a fault at the meter: the two values follow one another in the ordinary way and the meter was read at both boundaries. The step that could make the account wrong is carrying the raw gallon figure into a field that expects cubic metres, and the appendix exists to prevent exactly that.

## 7. Sign-off and filing

| Sign-off | Name and role |
| --- | --- |
| Reading technician | M. Ferreira, Field Metering |
| Revenue assurance reviewer | A. Lindqvist, Revenue Assurance |

The register page carries the technician signature and the filing sheet is signed by the reviewer who checked the unit against the register face and the allowance. The signed statement was filed in the account folder and copied to the road file.

## Appendix - Northaven Water procedure for unit conversion and consumption

A1. Canonical unit. The unit the account record keeps is the cubic metre. Where a register face prints its cumulative volume in imperial gallons, the reading is transcribed in imperial gallons on the register page and the movement for the period is converted to cubic metres before it is written into the account record. One imperial gallon equals 4.54609 litres, which is 0.00454609 cubic metres.

A2. Conversion of the movement. The movement for the period is the closing register value less the opening register value, both in imperial gallons, multiplied by 0.00454609 and rounded to two decimal places to give cubic metres. A reviewer must not write the raw gallon figure into a field that expects cubic metres and must not treat a gallon figure as though it were already in cubic metres.

A3. The allowance and the tolerance. The variance is the converted movement less the allowance, divided by the allowance, times one hundred, rounded to one decimal place. A variance within ten per cent of the allowance, either side, is a normal quarter and the account is billed on the converted movement. A variance above ten per cent is an upper band quarter; the account is investigated before any charge is prepared, because an unexplained high quarter may point to a leak or a fault. A variance below ten per cent is a lower band quarter and the account is examined before it is charged.

A4. Transcription. The account reference, the supply point, the meter serial, the period and the rate class are transcribed exactly as printed in the header. The allowance is transcribed in cubic metres as printed. The canonical movement is written in cubic metres after conversion.

Signature: Revenue Assurance Manager, Northaven Water
"""

DOC3 = """# Brambleford Water - Revenue assurance consumption review

| Review detail | Entry |
| --- | --- |
| Review reference | BRA-2026-1187 |
| Account reference | BWA-7714820 |
| Meter serial | MTR-2D6F9K |
| Supply point | 9 Fenway Crescent, Brambleford |
| Billing period | 2026-08 |
| Rate class | Commercial, metered |
| Review page | 1 of 3 |
| Prepared by | Revenue assurance unit, Brambleford Water |

## 1. Purpose and scope

This review is raised by the revenue assurance unit for one account over one billing period. It sets out the account, the meter and the two boundary readings behind the period charge, then the expected volume the account would ordinarily use at this season, so a reader can follow the arithmetic from the register to the comparison. The review is compiled before the charge is prepared and keeps the field card, the register page and the account register together in one file. The account is a commercial unit on a continuous metered connection, read on a monthly route and checked at the meter face on every second visit. No change of occupier, meter exchange or alteration to the connection falls inside the period.

## 2. Account and meter identification

| Field | Entry |
| --- | --- |
| Account reference | BWA-7714820 |
| Meter number | MTR-2D6F9K |
| Billing period | 2026-08 |
| Property served | 9 Fenway Crescent, Brambleford |
| Rate class | Commercial, metered |
| Register unit at the face | cubic metres |

The account reference and the meter number are read from the account register and the metering extract, and the two agree. The billing period is the calendar month named in the extract. The property is a small workshop and store served by a single metered connection that has been in service for eight years and has not been resized.

## 3. Register readings for the period

| Register | Reading | How the reading was obtained |
| --- | --- | --- |
| Opening | 9,412.0 cubic metres | opening read carried forward from the previous period |
| Closing | 9,5[illegible].5 cubic metres | closing read applied by a reading stamp at the meter face |

The opening reading is the closing reading of the previous period and was carried forward without a change; it is printed cleanly and agrees with the figure held in the metering system. The closing reading was applied at the meter face with the unit reading stamp, which prints the date and the cumulative volume onto the register card in one impression. On this card the stamp has taken twice: the first impression is faint and the second is set a little to one side, so the middle positions of the closing volume are overprinted and cannot be read with confidence, while the leading digits and the final decimal are clear. The digit count is plain, but the smeared middle positions cannot be read, so the exact closing volume is not available from this card.

Because the closing reading cannot be read, the register movement for the period cannot be stated, and the period volume that depends on it cannot be worked out here. The unit does not fill the gap with an estimate and does not carry the previous closing figure forward as though it were this period closing reading. The procedure the unit follows is set out in the appendix.

## 4. Period volume and comparison

| Quantity | Value | Unit |
| --- | --- | --- |
| Register movement | cannot be stated | cubic metres |
| Period consumption | cannot be stated | cubic metres |
| Expected volume | 88.0 | cubic metres |
| Variance from the expected volume | cannot be stated | per cent |

The expected volume is built from the account own history at the same season and does not depend on the damaged stamp. It is printed above so a reader can see what the period would have been compared against had the closing reading been legible. The appendix gives how the expected volume is built and what follows when a period cannot be worked out.

## 5. How the expected volume was built

The expected volume is the median of the same calendar month over the three preceding years, adjusted for any recorded change of rate class and rounded to one decimal place. For this account the three preceding Augusts moved between 84.0 and 91.0 cubic metres, and the recorded history sits at 88.0 cubic metres. No weather adjustment is applied, and no allowance is made for any draw by a neighbouring unit, because that unit is separately metered and carries its own history.

The difference between the metered volume and the expected volume is written as a percentage of the expected volume. The period charge follows from where that difference sits against the band in the appendix. Where the metered volume cannot be stated, the difference cannot be stated either.

## 6. Meter integrity and reading context

The field card records a steady service and no complaint from the occupier. The meter stands at the boundary of the property and has not been disturbed since the previous check; the seal on the meter body is intact and the register window is clear. So far as it can be read at all, the closing reading continues the sequence of the previous period without a backward step, which rules out a rolled register or a reversed pair of readings. The unit recorded no repair to the service pipe and no draw for a mains flush at this property during the month.

## 7. Compilation checks

| Check | Outcome |
| --- | --- |
| Account reference | BWA-7714820 agrees between the extract and the account register |
| Meter number | MTR-2D6F9K agrees between the extract and the field card |
| Billing period | 2026-08 agrees between the extract and the field card |
| Opening reading | 9,412.0 printed cleanly and agrees with the metering system |
| Closing reading | middle positions of the reading stamp overprinted, not readable with confidence |
| History basis | three preceding Augusts used for the expected volume |

## 8. Summary for the desk

The account, the meter and the period each come from the source named beside them. The expected volume is the account own seasonal history. The period volume cannot be worked out from this card, because the closing reading stamped at the meter face is damaged. What is done with a period whose register entry cannot be read is set out in the appendix, and until that step is taken the period is not placed against the expected band.

Signature: ____________________   Revenue officer, Brambleford revenue assurance unit

Date signed: 2026-09-04

## Appendix - reading this review

### A.1 The register and the period volume

The register at the boundary of a period is read in whole cubic metres with its fraction to one decimal place and kept in the metering system. The period volume is the later boundary reading less the earlier, with nothing changed by hand. Where a figure is wanted from a card whose stamp cannot be read, the unit does not reconstruct it from the digits that stand around the smear.

### A.2 The expected volume and the band

The expected volume for a period is built from the account own history at the same season. The difference between the metered volume and the expected volume is written as a percentage of the expected volume: the metered volume less the expected volume, divided by the expected volume, times one hundred, rounded to one decimal place.

| Size of the difference from the expected volume | Band position recorded |
| --- | --- |
| greater than plus 10.0 per cent | above the expected band |
| within plus or minus 10.0 per cent | at the expected band |
| smaller than minus 10.0 per cent | below the expected band |

| Band position recorded | Follow-up recorded |
| --- | --- |
| at the expected band | the period is charged as the register reads |
| above the expected band | the period is looked at again before any charge is raised |
| below the expected band | the period is charged from the account own past |

### A.3 Damaged and unreadable entries

Where a register reading, a meter-face stamp or any other printed entry cannot be read, the unit transcribes the damaged part inline as [illegible] and leaves every entry that depends on it blank. An estimate is never written into the register table, the volume table or the summary, and no value from another month is copied in to stand for the missing reading. A damaged closing reading therefore leaves the period volume and the difference blank, and the period is referred for a fresh read at the meter before any charge is prepared. Until that fresh read is in the metering system, the unit records that the band position is not decided on this card rather than forcing it into one position.

### A.4 Source of each entry

Each entry in the summary is taken from the source named beside it. The register table is the metering record for the period and governs the volume. Where a provisional summary and the metering extract disagree on the account, the meter or the period, the metering extract governs and the provisional figure is kept only as a superseded entry.

Signature: Revenue Assurance Manager, Brambleford Water
"""

REFS_1 = [
    {"title": "Ofwat - metered customers and applying for metered charges",
     "url": "https://www.ofwat.gov.uk/households/your-water-bill/metering/",
     "borrowed": "How a metered bill is built from a standing charge plus a volumetric charge based on measured use, and that a higher-than-usual metered bill may point to a leak to look into."},
    {"title": "NIST Handbook 44 - Water Meters (Section 3.36)",
     "url": "https://www.nist.gov/pml/owm/nist-handbook-44-current-edition",
     "borrowed": "The legal-metrology convention that a water meter register is read in whole units and that a meter carries a permanent identity against its service point."},
    {"title": "AWWA Water Loss Control",
     "url": "https://www.awwa.org/Resources-Tools/Resource-Topics/Water-Loss-Control",
     "borrowed": "The habit of keeping the customer meter register as the record of volume and treating unbilled consumption as an apparent loss behind the meter."},
]

REFS_2 = [
    {"title": "Ofwat - metered customers and applying for metered charges",
     "url": "https://www.ofwat.gov.uk/households/your-water-bill/metering/",
     "borrowed": "That a metered charge is volumetric and is based on measured use, so the unit a register is read in must be carried correctly into the charge."},
    {"title": "NIST Handbook 44 - Appendix C, General Tables of Units of Measurement",
     "url": "https://www.nist.gov/pml/owm/nist-handbook-44-current-edition",
     "borrowed": "The conversion factor between the imperial gallon and the litre (4.54609 litres to the imperial gallon), used for the canonical volume in the statement."},
    {"title": "AWWA Water Loss Control",
     "url": "https://www.awwa.org/Resources-Tools/Resource-Topics/Water-Loss-Control",
     "borrowed": "The water-audit habit of comparing measured use against a modelled allowance and reporting the gap as a performance band."},
]

REFS_3 = [
    {"title": "NIST Handbook 44 - Water Meters (Section 3.36)",
     "url": "https://www.nist.gov/pml/owm/nist-handbook-44-current-edition",
     "borrowed": "That a damaged or unclear meter indication is not to be guessed, and that the register reading taken between two boundaries is the basis of the volume supplied."},
    {"title": "Ofwat - your water bill",
     "url": "https://www.ofwat.gov.uk/households/your-water-bill/",
     "borrowed": "The framing of a metered charge under a charges scheme and that a disputed or unreadable charge is queried with the company before it is raised."},
    {"title": "AWWA Water Loss Control",
     "url": "https://www.awwa.org/Resources-Tools/Resource-Topics/Water-Loss-Control",
     "borrowed": "The practice of treating an unreadable or unbilled meter movement as a gap to be resolved with a fresh read rather than estimated."},
]

CASES = [
    {
        "id": "billinganomaly-0031",
        "queue": "billinganomaly",
        "scenario_class": "controlled",
        "scenario_tag": "adjacent_digit",
        "document": DOC1,
        "query": "For account LKW-2216470, which meter serial belongs to Unit 4 and what is the quarter movement against the expected volume?",
        "trap": "Two meter serials one digit apart appear in the packet and only the serial held against this supply point is the account meter.",
        "references": REFS_1,
        "gold": {
            "account": {"value": "LKW-2216470", "source": "| Account reference | LKW-2216470 |", "confidence": 0.97},
            "meter_id": {"value": "MW-2258914", "source": "| Meter serial at the service point | MW-2258914 |", "confidence": 0.97},
            "period": {"value": "2026-04-01 to 2026-06-30", "source": "| Reconciliation period | 2026-04-01 to 2026-06-30 |", "confidence": 0.97},
            "consumption_m3": {"value": 137.0, "source": "| Movement for the period | 137.0 cubic metres |", "confidence": 0.97},
            "expected_m3": {"value": 130.0, "source": "| Account history, same season | 130.0 cubic metres |", "confidence": 0.97},
            "variance_pct": {"value": 5.4, "source": "| Variance against the expected volume | 5.4% |", "confidence": 0.85},
            "flag": {"value": "normal", "source": "is a normal quarter and the account is billed", "confidence": 0.85},
            "action": {"value": "bill", "source": "the account is billed on the account meter readings", "confidence": 0.85},
        },
    },
    {
        "id": "billinganomaly-0032",
        "queue": "billinganomaly",
        "scenario_class": "controlled",
        "scenario_tag": "ambiguous_unit",
        "document": DOC2,
        "query": "For account NWA-3302417, what is the statement movement in the canonical unit and how does it compare with the allowance?",
        "trap": "The register face records volume in imperial gallons while the allowance is stated in cubic metres, so the movement must be converted first.",
        "references": REFS_2,
        "gold": {
            "account": {"value": "NWA-3302417", "source": "| Account reference | NWA-3302417 |", "confidence": 0.97},
            "meter_id": {"value": "MTR-4Q8B2D", "source": "| Meter serial | MTR-4Q8B2D |", "confidence": 0.97},
            "period": {"value": "2026-07-01 to 2026-09-30", "source": "| Statement period | 2026-07-01 to 2026-09-30 |", "confidence": 0.97},
            "consumption_m3": {"value": 12.0, "source": "| Movement for the period, canonical | 12.00 cubic metres |", "confidence": 0.85},
            "expected_m3": {"value": 10.0, "source": "| Commercial, metered | 10.0 cubic metres |", "confidence": 0.97},
            "variance_pct": {"value": 20.0, "source": "| Variance against the allowance | 20.0% |", "confidence": 0.85},
            "flag": {"value": "high", "source": "a variance above ten per cent is an upper band quarter", "confidence": 0.85},
            "action": {"value": "investigate", "source": "the account is investigated before any charge is prepared", "confidence": 0.85},
        },
    },
    {
        "id": "billinganomaly-0033",
        "queue": "billinganomaly",
        "scenario_class": "controlled",
        "scenario_tag": "illegible_stamp",
        "document": DOC3,
        "query": "For account BWA-7714820 in period 2026-08, what is the period consumption against the expected volume and how should the period be handled?",
        "trap": "The closing register reading was applied by a stamp that overprinted itself and cannot be read, so the period volume and the band position cannot be stated.",
        "references": REFS_3,
        "gold": {
            "account": {"value": "BWA-7714820", "source": "| Account reference | BWA-7714820 |", "confidence": 0.97},
            "meter_id": {"value": "MTR-2D6F9K", "source": "| Meter number | MTR-2D6F9K |", "confidence": 0.97},
            "period": {"value": "2026-08", "source": "| Billing period | 2026-08 |", "confidence": 0.97},
            "consumption_m3": {"value": None, "source": "the closing reading inside the reading stamp is damaged so the period volume cannot be stated", "confidence": 0.05},
            "expected_m3": {"value": 88.0, "source": "| Expected volume | 88.0 |", "confidence": 0.97},
            "variance_pct": {"value": None, "source": "the difference cannot be worked out while the closing reading is unreadable", "confidence": 0.05},
            "flag": {"value": "unknown", "source": "the band position is not decided on this card", "confidence": 0.85},
            "action": {"value": "investigate", "source": "referred for a fresh read at the meter before any charge is prepared", "confidence": 0.85},
        },
    },
]

os.makedirs(OUT, exist_ok=True)
for c in CASES:
    p = os.path.join(OUT, c["id"] + ".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
    print("wrote", p, "words", len(c["document"].split()))
