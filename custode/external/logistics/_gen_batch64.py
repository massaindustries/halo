# -*- coding: utf-8 -*-
"""Generate batch 64 training cases for the returns queue."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------
# returns-0043  compound / compound
# ---------------------------------------------------------------------------
doc43 = """# Return Authorisation and Credit File - Polyamide Granulate

| Header field | Entry |
| --- | --- |
| RMA file | RMA-2026-84015 |
| Customer | Oosterveld Compounds BV |
| Customer account | OC-6620 |
| File opened | 2026-11-06 |
| Returns desk | Custode Plant 3, receiving office |
| Pieces in file | 4 |

| Piece | Form | Date on the piece | Why it is here |
| --- | --- | --- | --- |
| Return authorisation | first issue, sheet 1 | 2026-11-06 | Opens the return and carries the first reason code |
| Return authorisation | corrected issue, sheet 1 | 2026-11-13 | Re-codes the same return after the gate inspection |
| Customer return note | inbound letter, one page | 2026-11-04 | States what the customer says came back and why |
| Goods-in inspection slip | one page | 2026-11-13 | Records the condition found when the pallet was opened |

## 1. One authorisation whose reason is written down twice

This file turns on a single return authorisation whose reason code is written down on two issues. The first issue, sheet dated 2026-11-06, was raised from the customer's own note and coded the return as damage suffered in transit. The corrected issue, sheet dated 2026-11-13, was drawn after the pallet was opened at the gate and a manufacturer's defect was found on the granulate itself. Both sheets carry the same authorisation number, RMA-2026-84015, so the corrected sheet continues the same return rather than opening a fresh one, and the two are read together.

| Sheet | Issue | Sheet date | Standing in this file |
| --- | --- | --- | --- |
| Return authorisation | first issue | 2026-11-06 | Earlier issue, now superseded by the corrected sheet below |
| Return authorisation | corrected issue | 2026-11-13 | Current sheet, governs this file after the gate inspection |

The first issue was not destroyed. It stays behind the corrected sheet so that the movement of the reason code stays on the record and an auditor can see why the return was re-coded. The corrected issue does not pretend the first issue never printed its line; it restates the reason and leaves the rest of the sheet as it stood.

No one settles this return by taking the item and the quantity from one issue and the reason from the other where the two part company. The two issues agree on everything except the reason code, so the only line that has to be resolved is the reason, and the rule in the appendix decides which issue is read.

## 2. The customer, the order and the item

| Entry | As printed | Carried on |
| --- | --- | --- |
| RMA number | RMA-2026-84015 | both issues |
| Customer | Oosterveld Compounds BV | both issues |
| Original sales order | SO-2026-70318 | both issues and the customer note |
| Item on the order line | PA-GF30-NAT-25 | original sales order |
| Item on the pallet label | PA-GF30-NAT-26 | handwritten label on the pallet |
| Quantity declared | 960 kg | both issues and the customer note |
| Money of the account | EUR | both issues |

The sale behind the return is the customer's original order SO-2026-70318, drawn in October against a frame agreement and delivered at the end of that month. The item is a glass-filled polyamide granulate, natural colour, supplied in twenty-kilogram bags for the customer's injection moulding line. It is a standard stock line and the customer account is active.

The order line names PA-GF30-NAT-25, the natural grade the plant extrudes on the compounding line. The handwritten label tied to the pallet names PA-GF30-NAT-26, a black masterbatch-carrying grade the plant sells to a different trade. The two references sit one character apart and a clerk reading the label alone can carry the wrong code into the return. The desk does not settle a return on the strength of a label written by hand at the customer's works; the item is the one the original order actually shipped, and a label one character away is treated as a transcription slip to be corrected, not as a second line to be credited.

## 3. What came back and why

| Return line | Entry |
| --- | --- |
| Item code on the order | PA-GF30-NAT-25 |
| Bags on the pallet | 48 bags, sealed |
| Mass per bag | 20 kg |
| Total mass | 960 kg |
| Outside condition | Bags sound, no crush or water damage |
| Reason on the first issue | damaged |
| Reason on the corrected issue | quality_defect |

The customer's note claimed the granulate had been damaged on the road, and the desk opened the return on that footing. When the pallet was opened at the gate the bags were found whole and dry, but the granulate in the top bags was discoloured in streaks right through the pellets, which is a fault that is made at the compounding line and cannot be caused by a journey in a dry box. The goods-in inspection slip records the discolouration, and the desk withdrew the first reason code and re-coded the return to reflect the defect it had actually found.

The mass is not in dispute. Forty-eight sealed bags of twenty kilograms each came back, and the same figure, 960 kg, is written on both issues of the authorisation and on the customer's own note.

## 4. The credit for the return

| Line on the authorisation | Amount |
| --- | --- |
| Mass credited | 960 kg |
| Unit price applied | EUR 3.15 |
| Credit value | EUR 3,024.00 |

Only one credit box sits in this file, on the corrected issue, because the reason was re-coded before any money was posted. The unit price is the price on the September call-off the customer actually paid, and the credit stands at EUR 3,024.00 on the returning mass. The figure is held, not posted, until the pallet is booked.

## 5. Whether the goods have been booked in

The file carries no receiving stamp. The returns cage log page, which would carry the date the pallet was booked into stock, is not in this packet, and no present page prints a goods-received date for the granulate.

| Receiving field | Entry |
| --- | --- |
| Receiving stamp | none on file |
| Cage log page | not in packet |
| Parcel position | returns transit cage, awaiting booking |
| Credit posting | held until booking |

The desk holds the credit ready but has not posted it, because the pallet is still in the returns transit cage and has not been booked into stock. No goods-received date exists on any present page, and the desk will not borrow the file-open date or the inspection date, since neither is a receiving date. Until the cage log is stamped the return stays open even though the reason and the credit figure are settled.

## 6. How the return is settled

Two things are read together before the credit can move. The reason code is taken from the issue that governs the file once the appendix rule is applied, and the item is the code the original order shipped, confirmed against the pallet label. The reason then decides how the goods are handled: the fault is in the material itself, so the granulate is not fit to re-enter sellable stock and the credit is raised on the returning mass. The credit is held until the cage log carries a booking stamp.

## Appendix - Custode Plant 3 returns desk standing rules

A.1 Later issue over earlier. Where a corrected issue and the first issue of one authorisation sit in one file, the corrected issue is the later word and governs every line it restates. A line the corrected issue does not restate stands as the first issue has it. Where the two disagree, the corrected figure is taken and the earlier figure is dropped; the two are never averaged, and a superseded issue is never used to overrule the corrected one.

A.2 Item reference. The item that governs a return is the code on the original sales order for that customer, and a label written at the customer's works does not override it. Where a pallet label names a code that differs from the order line by a single character, the label is read as a transcription slip and the order line governs. A code that stands on no line of the original order is never credited as a separate item.

A.3 Quantity and unit. Granulate is carried in the canonical unit kg, and the quantity is the total mass declared on the authorisation and confirmed on the customer note. Where the mass is written per bag, the total is the bag mass multiplied by the number of bags, and the money of the account is the currency printed with it.

A.4 Reason and handling. The reason code on the governing issue drives how the goods are handled. A return coded quality_defect is withdrawn from sale: the granulate is scrapped and the customer is credited in full on the returning mass. A return coded damaged in transit cannot be reworked and is broken down for material recovery, with the customer refunded for the value. A return coded not_ordered is credited to the customer and the sound stock is returned to sellable storage. A return coded wrong_item is held against the customer account and the correct item is picked and despatched in its place. A return coded late_delivery is settled with a credit for the delay and no change to the stock. Where the reason code cannot be read, the handling is held open.

A.5 Receiving date. The receiving date is the date the pallet is booked into stock, stamped on the returns cage log. Where no receiving stamp is on file and no present page prints a booking date, the receiving date is left open and the credit is held. A file-open date or an inspection date is not accepted as a receiving date.

A.6 Credit posting. A credit whose receiving date is still open is held, not posted, until the cage log carries a booking stamp.
"""

gold43 = {
    "rma_ref": {"value": "RMA-2026-84015", "source": "RMA file | RMA-2026-84015", "confidence": 0.97},
    "customer": {"value": "Oosterveld Compounds BV", "source": "Customer | Oosterveld Compounds BV", "confidence": 0.97},
    "original_order": {"value": "SO-2026-70318", "source": "Original sales order | SO-2026-70318", "confidence": 0.97},
    "item_sku": {"value": "PA-GF30-NAT-25", "source": "Item on the order line | PA-GF30-NAT-25", "confidence": 0.75},
    "quantity": {"value": 960, "source": "Quantity declared | 960 kg", "confidence": 0.97},
    "reason": {"value": "quality_defect", "source": "Reason on the corrected issue | quality_defect", "confidence": 0.85},
    "disposition": {"value": "scrap", "source": "the granulate is scrapped and the customer is credited in full on the returning mass", "confidence": 0.85},
    "received_date": {"value": None, "source": "the returns cage log page carrying the booking date is not in this packet", "confidence": 0.05},
    "credit_amount": {"value": 3024, "source": "Credit value | EUR 3,024.00", "confidence": 0.97},
    "currency": {"value": "EUR", "source": "Money of the account | EUR", "confidence": 0.97},
}

refs43 = [
    {"title": "GS1 US guidance for saleable return transactions",
     "url": "https://documents.gs1us.org/adobe/assets/deliver/urn:aaid:aem:3d6c454f-5826-4b95-9e2a-7c290ba91975/GS1-US-Best-Practice-Guidance-for-the-Handling-of-Saleable-Return-Transactions.pdf",
     "borrowed": "Return handling separates goods that can re-enter sellable stock from those that must be withdrawn, salvaged or destroyed."},
    {"title": "ISO 4217 currency codes",
     "url": "https://www.iso.org/iso-4217-currency-codes.html",
     "borrowed": "Each currency is written as a three-letter alphabetic code, so the euro is EUR and sterling is GBP."},
    {"title": "Return merchandise authorization form template",
     "url": "https://www.signnow.com/template/return-merchandise-authorization-form",
     "borrowed": "An RMA form pairs an authorisation number with the original order, the item code and a stated reason for the return."},
]

# ---------------------------------------------------------------------------
# returns-0044  controlled / adjacent_digit
# ---------------------------------------------------------------------------
doc44 = """# Return Merchandise Authorisation - Hydraulic Filter Elements

| Header field | Entry |
| --- | --- |
| RMA file | RMA-2026-61127 |
| Customer | Marlowe Fluid Power Ltd |
| Customer account | MF-3092 |
| File opened | 2026-10-27 |
| Returns desk | Custode Plant 3, receiving office |
| Pieces in file | 3 |

| Piece | Form | Date on the piece | Why it is here |
| --- | --- | --- | --- |
| Return authorisation | RMA-1, first issue | 2026-10-27 | Opens the return for this customer |
| Customer return note | inbound letter, one page | 2026-10-24 | States what came back and why |
| Despatch run sheet | desk printout | 2026-10-27 | Lists the day's authorisations in one pass |

## 1. Two authorisations one digit apart

The desk raised this authorisation on the same morning as a neighbouring one, and the two numbers differ in the last digit alone. This file is RMA-2026-61127. The neighbouring authorisation is RMA-2026-61126, raised for another customer on the same run within the same hour. Because both numbers are printed side by side on the despatch run sheet, and because the two authorisations were opened in one sitting, a reader who keys on the number alone can lift the neighbouring number from the run sheet and carry it into this return.

The return itself is unremarkable. Marlowe Fluid Power drew filter elements against a call-off, the elements arrived with the pleats crushed, and the customer returned the damaged set rather than accepting redespatch of the same line. The goods are not reworkable to the corrosion specification the customer buys to, so the return runs to a money settlement rather than a swap. What decides the return is the authorisation in this file and the customer's own note; the run sheet is only a working list, and it is the run sheet that carries the look-alike number.

## 2. The customer and the order

| Entry | As printed | Carried on |
| --- | --- | --- |
| RMA number | RMA-2026-61127 | authorisation and customer note |
| Customer | Marlowe Fluid Power Ltd | authorisation and customer note |
| Original sales order | SO-2026-70955 | authorisation and customer note |
| Item returning | HF-88210 | authorisation and customer note |
| Quantity declared | 150 ea | authorisation and customer note |
| Money of the account | GBP | authorisation |

The sale behind the return is the customer's original order SO-2026-70955, drawn against a call-off and delivered in the last week of October. The item is a hydraulic filter element with a synthetic pleated medium, supplied for the customer's offshore power packs. It is a standard stock line and the customer account is active.

The order reference on the authorisation and the account name agree with the customer's own return note, and those are the two identifiers the desk uses to tie the return to the sale. The quantity declared is 150 ea, written the same way on the authorisation and on the customer note. The goods are piece goods and are carried in the canonical unit ea.

## 3. What came back and why

| Return line | Entry |
| --- | --- |
| Item code on the goods | HF-88210 |
| Units in the carton | 150 ea |
| Outer condition | Carton sound, no crush or water damage |
| Medium condition | Pleats crushed across the full stack |
| Reason code | damaged |

The customer note says the elements were crushed on the road: the carton arrived sound on the outside, but the pleats inside were flattened across the stack and the elements cannot be fitted into the housings they were bought for. The desk coded the return accordingly, and the reason code travels with the authorisation. The elements are sound in every other respect, but a crushed pleat pack cannot be certified to the customer's specification, and the plant does not resell a filter element whose medium has been compressed.

## 4. The despatch run sheet

The desk prints one run sheet each morning for every authorisation opened that day. The sheet for this morning carries four rows, and two of them are the look-alike pair.

| Run sheet row | RMA number | Customer | Original order |
| --- | --- | --- | --- |
| Row 1 | RMA-2026-61126 | Calder Hydraulics Co | SO-2026-70954 |
| Row 2 | RMA-2026-61127 | Marlowe Fluid Power Ltd | SO-2026-70955 |
| Row 3 | RMA-2026-61133 | Marlowe Fluid Power Ltd | SO-2026-69021 |
| Row 4 | RMA-2026-61134 | Ashcombe Pumps Ltd | SO-2026-70955 |

The neighbouring authorisation RMA-2026-61126 belongs to Calder Hydraulics Co for a different order SO-2026-70954, and it has nothing to do with the filter elements. It differs from this return's number by a single trailing digit and sits one row above it, and its order number differs from this return's order by a single trailing digit too. The run sheet is a working list for the desk, not a source of record, and it prints no customer note and no goods line, so it cannot settle anything on its own.

Row 4 shows a second customer, Ashcombe Pumps Ltd, sharing this return's order number SO-2026-70955, a coincidence of numbering across two accounts. That coincidence makes the sheet a poor place to match a return, because neither the number nor the order is unique on the sheet. The desk therefore matches the return to the authorisation in the file and to the customer note, and never lifts the number from the run sheet.

## 5. Receiving and the credit

| Receiving field | Entry |
| --- | --- |
| Receiving stamp | booked into stock 2026-10-30 |
| Group | returned goods shelf, quarantine store |
| Booking clerk | R. Halvorsen |
| Parcel position | quarantine store, awaiting destruction |

Unlike an open return, this one has already been received and booked. The returns cage log carries the booking stamp for 2026-10-30, the morning the carton was moved from the cage into the quarantine store, and that stamped date is the receiving date for the file.

| Credit line | Amount |
| --- | --- |
| Units credited | 150 ea |
| Unit price applied | GBP 7.90 |
| Credit value | GBP 1,185.00 |

The credit is the order price of the returned units, 150 at GBP 7.90, and it is raised against the account that carried the original sale. No freight allowance and no handling charge are added, so the credit stands at GBP 1,185.00. The reason code then decides how the goods are handled, and the goods here are not reworkable, so the customer is made whole in money and the elements are withdrawn.

## 6. How the return is settled

Two identifiers are read together. The governing RMA number is the one on the authorisation in this file and on the customer note, not the neighbouring number on the run sheet. The reason code then decides how the goods are handled: the elements were damaged on the road and cannot be certified, so the customer is refunded the value of the returned units and no replacement is despatched. The receiving date is the booking date stamped on the cage log, and it is present here, so the file is closed at the desk once the credit is posted.

## Appendix - Custode Plant 3 returns desk standing rules

A.1 Governing number. The number that governs a return is the one printed on the return authorisation, confirmed by the customer note. A run sheet prints a row per authorisation for the day and is a working list only; a row whose number differs by a single digit from the authorisation does not govern this return, and neither does a row that happens to share this return's order number.

A.2 Customer and order. The customer and the order reference are read from the authorisation and confirmed on the customer's note. Where a run sheet matches a return only by customer name or only by order number, that match is not used, because both fields can repeat across accounts.

A.3 Quantity and unit. Piece goods are carried in the canonical unit ea, and the quantity is the count declared on the authorisation and confirmed on the customer note.

A.4 Reason and handling. The reason code printed on the authorisation drives how the goods are handled. A return coded damaged in transit cannot be reworked and is broken down for material recovery, with the customer refunded the value of the returned units. A return coded wrong_item is held against the customer account and the correct item is picked and despatched in its place. A return coded not_ordered is credited to the customer and the sound stock is returned to sellable storage. A return coded quality_defect goes to the rework line. A return coded late_delivery is settled with a credit for the delay and no change to the stock. Where the reason code cannot be read, the handling is held open.

A.5 Receiving date. The receiving date is the date the pallet is booked into stock, stamped on the returns cage log. Where the return has been booked, the stamped booking date is the receiving date; where no receiving stamp is on file, the receiving date is left open.

A.6 Credit value. The credit value is the figure in the credit box, being the returned quantity multiplied by the unit price on the order, in the currency of the account.
"""

gold44 = {
    "rma_ref": {"value": "RMA-2026-61127", "source": "RMA file | RMA-2026-61127", "confidence": 0.75},
    "customer": {"value": "Marlowe Fluid Power Ltd", "source": "Customer | Marlowe Fluid Power Ltd", "confidence": 0.97},
    "original_order": {"value": "SO-2026-70955", "source": "Original sales order | SO-2026-70955", "confidence": 0.97},
    "item_sku": {"value": "HF-88210", "source": "Item code on the goods | HF-88210", "confidence": 0.97},
    "quantity": {"value": 150, "source": "Quantity declared | 150 ea", "confidence": 0.97},
    "reason": {"value": "damaged", "source": "Reason code | damaged", "confidence": 0.97},
    "disposition": {"value": "refund", "source": "the customer refunded the value of the returned units", "confidence": 0.85},
    "received_date": {"value": "2026-10-30", "source": "booked into stock 2026-10-30", "confidence": 0.97},
    "credit_amount": {"value": 1185, "source": "Credit value | GBP 1,185.00", "confidence": 0.97},
    "currency": {"value": "GBP", "source": "Money of the account | GBP", "confidence": 0.97},
}

refs44 = [
    {"title": "ISO 4217 currency codes",
     "url": "https://www.iso.org/iso-4217-currency-codes.html",
     "borrowed": "A currency is recorded as a three-letter alphabetic code, so the pound sterling is GBP."},
    {"title": "GS1 General Specifications",
     "url": "https://ref.gs1.org/standards/genspecs",
     "borrowed": "Identifiers are issued in strict sequence so that no two records can ever share one reference."},
    {"title": "GS1 US guidance for saleable return transactions",
     "url": "https://documents.gs1us.org/adobe/assets/deliver/urn:aaid:aem:3d6c454f-5826-4b95-9e2a-7c290ba91975/GS1-US-Best-Practice-Guidance-for-the-Handling-of-Saleable-Return-Transactions.pdf",
     "borrowed": "A returned item is matched to the original order before its condition or value is settled."},
]

# ---------------------------------------------------------------------------
# returns-0045  controlled / ambiguous_unit
# ---------------------------------------------------------------------------
doc45 = """# Return Merchandise Authorisation - Rubber Process Oil

| Header field | Entry |
| --- | --- |
| RMA file | RMA-2026-52268 |
| Customer | Brentmoor Tyres Ltd |
| Customer account | BT-5140 |
| File opened | 2026-11-18 |
| Returns desk | Custode Plant 3, receiving office |
| Pieces in file | 3 |

| Piece | Form | Date on the piece | Why it is here |
| --- | --- | --- | --- |
| Return authorisation | RMA-1, first issue | 2026-11-18 | Opens the return and states the mass in kilograms |
| Customer return note | inbound letter, one page | 2026-11-15 | States the mass as weighed on the customer's own scale |
| Carrier collection docket | transport copy | 2026-11-18 | Records the mass struck when the drum was collected |

## 1. One quantity written in two units

This return is measured by mass rather than by piece, because the goods are a process oil supplied to the customer in a sealed drum and the plant buys and stocks this material by weight. The return authorisation records the returning mass in kilograms. The customer's own note records the same mass in pounds, because the scale at the customer's site is graduated in pounds. Neither writing is wrong; they are two spellings of one weight, and a reader who compares the two figures without converting sees a return that is either far too heavy or far too light.

The plant working unit for process oil is the kilogram. The authorisation states the returning mass in kilograms and the customer note states the same consignment in pounds, and the two spellings travel together in the file so that the audit trail shows how each party weighed the drum. What has to be settled is which spelling the desk books, and that is what the appendix fixes.

## 2. The customer and the order

| Entry | As printed | Carried on |
| --- | --- | --- |
| RMA number | RMA-2026-52268 | authorisation and customer note |
| Customer | Brentmoor Tyres Ltd | authorisation and customer note |
| Original sales order | SO-2026-48031 | authorisation and customer note |
| Item returning | RPO-220 | authorisation and customer note |
| Quantity declared | 226.8 kg | authorisation |
| Money of the account | EUR | authorisation |

The sale behind the return is the customer's original order SO-2026-48031, drawn in September against a supply agreement and delivered in mid-November. The item is a naphthenic rubber process oil of a stated viscosity grade, supplied in a two-hundred-litre drum for the customer's mixing room. The order reference on the authorisation and the account name agree with the customer's own note, and those are the two identifiers the desk uses to tie the return to the sale.

The customer took the drum into stock and found that it could not be run: the drum was printed with a different viscosity grade from the one the order named, and the customer's compound cannot use the heavier oil. The material itself is sound, dry and sealed, so the drum is good stock once it is matched back to the grade the order carried.

## 3. What came back and why

| Return line | Entry |
| --- | --- |
| Item code on the drum | RPO-220 |
| Grade on the order | RPO-220, light naphthenic |
| Grade printed on the drum | RPO-320, heavy naphthenic |
| Mass on the customer note | 500 lbs |
| Mass on the collection docket | 226.8 kg |
| Reason code | wrong_item |

The customer note says the drum carried the wrong grade: the order named the light grade and the drum was printed with the heavy one, and the customer's mixing room cannot use the heavier oil. The desk coded the return accordingly, and the reason code travels with the authorisation. The material is sound and the drum is whole, so the goods are saleable the moment they are matched back to the light grade, and the customer wants the grade it ordered rather than money.

## 4. The quantity in two spellings

| Quantity entry | Value as printed | Where it is written |
| --- | --- | --- |
| Mass on the customer note | 500 lbs | customer return note |
| Mass on the collection docket | 226.8 kg | carrier collection docket |
| Mass on the authorisation | 226.8 kg | return authorisation |
| Drums in the return | 1 drum | carrier collection docket |

The customer wrote 500 lbs because its own platform is graduated in pounds; the collection scale struck 226.8 kg for the same filled drum at the kerbside. At the conversion the appendix fixes, 500 lbs is 226.8 kg, so the two figures are one mass and not two. The desk books the return in kilograms, because the works' stock, its costing and its return files are kept in kilograms, and it never books the pound figure beside the kilogram figure.

## 5. How the two spellings are kept

| Entry | Written back to the file |
| --- | --- |
| Customer's pound figure | kept on the note for the audit trail |
| Collection kilogram figure | booked as the quantity of the return |
| Drum count | not used as the booked quantity |

Both spellings stay in the file so that the audit trail shows how the customer and the collection scale each recorded the consignment. Only the kilogram figure is written into the return and into the credit, and the drum count is a count of packages rather than a quantity of material and is never booked as the quantity.

Where a desk is tempted to write both figures on the same line, the rule forbids it, because a single quantity field carrying two different numbers cannot be summed, costed or reconciled against the stock ledger. The pound figure is a note on how the customer weighed the drum, not a second quantity, and the desk cites that note rather than copying its number into the return. The collection docket and the authorisation therefore carry the same kilogram mass, and the return is booked from those two papers with the customer's own note beside them, so a later reader can see the pound spelling without mistaking it for a second consignment.

## 6. Receiving and how the return is settled

| Receiving field | Entry |
| --- | --- |
| Receiving stamp | booked into stock 2026-11-21 |
| Group | returned oils bay, main store |
| Booking clerk | T. Iversen |
| Parcel position | main store, awaiting pick of the correct grade |

This return has already been received and booked. The returns cage log carries the booking stamp for 2026-11-21, the morning the drum was moved from the cage into the returned oils bay, and that stamped date is the receiving date for the file. The drum is sound and is held while the plant picks the light grade to despatch.

The return is then settled by reading the reason code with the receiving state. The drum carries the wrong grade, and the goods are sound, so the plant matches the material back to the grade the order named and despatches the correct grade against the same account. Because this is a swap of goods, no credit note is raised in this file and no cash changes hands. The receiving date is present, so the file is closed at the desk once the replacement drum is despatched.

## Appendix - Custode Plant 3 returns desk standing rules

A.1 Canonical unit of quantity. The desk books a quantity of oil in kilograms. Where a mass is written in pounds, the desk converts it with 1 lb = 0.453592 kg, rounds to one decimal place, and treats the kilogram figure as the quantity of the return. Both spellings may stay in the file, but only the kilogram figure is written back, and a drum count is a count of packages that never becomes the booked quantity.

A.2 Customer and order. The customer and the order reference are read from the authorisation and confirmed on the customer's note, and those are the identifiers that tie a return to its sale.

A.3 Reason and handling. The reason code printed on the authorisation drives how the goods are handled. A return coded wrong_item is held against the customer account and the correct item is picked and despatched in its place, so the customer is made whole by a replacement despatch rather than by a cash credit. A return coded damaged in transit cannot be reworked and is broken down for material recovery, with the customer refunded for the value. A return coded not_ordered is credited to the customer and the sound stock is returned to sellable storage. A return coded quality_defect goes to the rework line. A return coded late_delivery is settled with a credit for the delay and no change to the stock. Where the reason code cannot be read, the handling is held open.

A.4 Receiving date. The receiving date is the date the drum is booked into stock, stamped on the returns cage log. Where the return has been booked, the stamped booking date is the receiving date; where no receiving stamp is on file, the receiving date is left open.

A.5 Credit value. A credit value is recorded only where a credit note is raised for the return. Where the customer asks for the same item and the return is settled by despatching a replacement, no credit note is raised and no credit value is recorded.
"""

gold45 = {
    "rma_ref": {"value": "RMA-2026-52268", "source": "RMA file | RMA-2026-52268", "confidence": 0.97},
    "customer": {"value": "Brentmoor Tyres Ltd", "source": "Customer | Brentmoor Tyres Ltd", "confidence": 0.97},
    "original_order": {"value": "SO-2026-48031", "source": "Original sales order | SO-2026-48031", "confidence": 0.97},
    "item_sku": {"value": "RPO-220", "source": "Item code on the drum | RPO-220", "confidence": 0.97},
    "quantity": {"value": 226.8, "source": "226.8 kg", "confidence": 0.85},
    "reason": {"value": "wrong_item", "source": "Reason code | wrong_item", "confidence": 0.97},
    "disposition": {"value": "replace", "source": "made whole by a replacement despatch rather than by a cash credit", "confidence": 0.85},
    "received_date": {"value": "2026-11-21", "source": "booked into stock 2026-11-21", "confidence": 0.97},
    "credit_amount": {"value": None, "source": "settled by despatching a replacement, no credit note is raised and no credit value is recorded", "confidence": 0.05},
    "currency": {"value": "EUR", "source": "Money of the account | EUR", "confidence": 0.97},
}

refs45 = [
    {"title": "NIST approximate unit conversions",
     "url": "https://www.nist.gov/pml/owm/approximate-conversions-us-customary-measures-metric",
     "borrowed": "One international avoirdupois pound equals exactly 0.45359237 kilograms in the NIST conversion tables."},
    {"title": "BIPM SI brochure",
     "url": "https://www.bipm.org/en/publications/si-brochure",
     "borrowed": "The SI brochure fixes the international definitions of the base units that a returns desk converts between."},
    {"title": "ISO 4217 currency codes",
     "url": "https://www.iso.org/iso-4217-currency-codes.html",
     "borrowed": "Each currency is written as a three-letter alphabetic code, so the euro is EUR."},
]

# ---------------------------------------------------------------------------

cases = [
    {"id": "returns-0043", "queue": "returns", "scenario_class": "compound",
     "scenario_tag": "compound", "document": doc43,
     "query": "Which issue of the authorisation governs the returned granulate, and how is that return settled?",
     "trap": "A corrected issue supersedes the first reason code while a pallet label one character from the order line sits in the file and no receiving stamp fixes the date.",
     "references": refs43, "gold": gold43},
    {"id": "returns-0044", "queue": "returns", "scenario_class": "controlled",
     "scenario_tag": "adjacent_digit", "document": doc44,
     "query": "Which authorisation and order govern the return of the hydraulic filter elements, and how is it settled?",
     "trap": "A neighbouring authorisation and order, each a single digit away, sit on the run sheet while the authorisation and the customer note govern the return.",
     "references": refs44, "gold": gold44},
    {"id": "returns-0045", "queue": "returns", "scenario_class": "controlled",
     "scenario_tag": "ambiguous_unit", "document": doc45,
     "query": "What quantity should we book for the returned process oil, and how is the return settled?",
     "trap": "The returning mass is written in pounds on the customer note and in kilograms on the plant papers, and the two spellings describe one consignment.",
     "references": refs45, "gold": gold45},
]

for c in cases:
    path = os.path.join(OUT, c["id"] + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(c, fh, ensure_ascii=False, indent=2)
    print(c["id"], len(c["document"].split()), "words")
print("written to", OUT)
