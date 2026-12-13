#!/usr/bin/env python3
"""Batch 69 training cases: returns-0058, returns-0059, returns-0060."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

DOC58 = """# Return Merchandise Authorisation — RMA-2026-63220

Page 1 of 3 | Returns desk form RA-12 issue 2 (2026-03) | Opened at Custode Plant 3 goods-in on 2026-11-04

| Header field | Entry |
| --- | --- |
| RMA file | RMA-2026-63220 |
| Customer | Ravensburg Oberflächentechnik GmbH |
| Customer account | RO-3391 |
| File opened | 2026-11-04 |
| Returns desk | Custode Plant 3, goods-in office |
| Pieces in file | 3 |

| Piece | Form | Date on the piece | Why it is here |
| --- | --- | --- | --- |
| Return authorisation | RA-12, first issue | 2026-11-04 | Opens the return for this customer |
| Customer return note | inbound letter, one page | 2026-11-02 | States what came back and why |
| Carrier collection docket | transport copy | 2026-11-04 | Records the weight of the parcel as collected |

## 1. One weight, two spellings

This return is measured by mass rather than by the piece, because the goods are a blasting grain supplied in sealed twenty-five kilogram sacks and the plant both buys and stocks the material by weight. The return authorisation records the returning mass in kilograms. The carrier docket that travelled with the parcel records the same mass in pounds, because the collection scale at the customer's works prints pounds. Neither figure is an error: they are two spellings of one weight, and a clerk who reads the pound figure straight into a kilogram field records a return of roughly twice the material the pallet actually holds.

The plant working unit for this grain is the kilogram. The authorisation states the mass in kilograms, and the customer's own note repeats the kilogram figure that the customer weighed on its floor scale. The carrier docket is the only piece that prints pounds, and it prints them beside a metric figure so that the two readings can be reconciled on the docket itself. The desk therefore converts the pound reading before it compares anything, and it keeps the pound figure as raw collection evidence behind the kilogram line rather than as a second quantity.

## 2. The customer and the order

| Entry | As printed | Carried on |
| --- | --- | --- |
| RMA number | RMA-2026-63220 | authorisation and customer note |
| Customer | Ravensburg Oberflächentechnik GmbH | authorisation and customer note |
| Original sales order | SO-2026-61408 | authorisation and customer note |
| Article returning | ABR-F36-25K | authorisation and customer note |
| Quantity declared | 24 kg | authorisation and customer note |
| Money of the credit | EUR | authorisation |

The sale behind the return is the customer's original order SO-2026-61408. The article is a fused alumina blasting grain of grade F36, bought at the customer's works to strip scale from steel plate before priming. It is drawn against a call-off for the customer's cabinet line and supplied in twenty-five kilogram sacks on a shrink-wrapped pallet. The order reference and the customer name on the authorisation agree with the customer's own return note, and those are the two identifiers the desk uses to tie the return to the sale.

The call-off behind the order fixed the price of the grain at EUR 4.20 a kilogram, and that is the price the credit is priced on. The sack format is a packing convenience only: the material is drawn from stock by mass, so the number of sacks matters less to the credit than the total mass they hold. Both the authorisation and the customer note state the mass in kilograms, which is the form the desk compares and the form the credit uses.

## 3. What came back and why

| Return line | Entry |
| --- | --- |
| Item code on the goods | ABR-F36-25K |
| Sacks on the pallet | 24 sacks of twenty-five kilograms |
| Quantity declared | 24 kg |
| Outer condition | Three sacks split along a seam, grain spilled into the carton |
| Return reason code | damaged |

The customer note says that the pallet arrived with three sacks split along a seam and that the spilled grain was swept back into the carton by the customer's own staff, where it mixed with floor grit and picked up moisture before the carton was closed again. The desk coded the return accordingly, and the reason code travels with the authorisation. Grain that has been contaminated in this way cannot be screened back to grade, because the foreign grit and the moisture change the cut of the material and the customer's cabinet would throw a poor finish.

| Mass line | Entry |
| --- | --- |
| Sacks counted | 24 sacks of twenty-five kilograms |
| Mass stated on the authorisation | 24 kg |
| Mass on the customer note | 24 kg |
| Mass on the carrier docket | 52.9 lbs |
| Warehouse converted mass | 24 kg (52.9 lbs) |

The carrier docket states the collected mass as 52.9 lbs. Converted at the factor the appendix fixes, 52.9 lbs is 24.0 kg, which agrees with the kilogram figure on the authorisation and on the customer note. The desk therefore writes the kilogram figure into the return record and keeps the pound figure on the docket as the raw collection evidence. A reader who took 52.9 straight into a kilogram field would credit a return of more than twice the material on the pallet. The two digits a scale prints sit close together, but in mass they are far apart, so the difference is a matter of units and is settled only by converting.

## 4. Receiving and the credit

| Receiving field | Entry |
| --- | --- |
| Receiving stamp | booked into stock 2026-11-05 |
| Booking reference | CAGE-2026-90417 |
| Handling | material recovery, grain not re-sellable |
| Credit line | EUR 100.80 against order SO-2026-61408 |

The pallet was received on 2026-11-05 and booked into the returns cage under booking reference CAGE-2026-90417. Because the grain is a damaged consumable, it cannot go back to sellable stock; it is passed to material recovery and taken out of the drawable inventory. The credit raised against the order is EUR 100.80, being the returned mass of 24 kg at the order price of EUR 4.20 a kilogram. The credit is written in euro, and the kilogram mass is the quantity the credit is priced on. Had the pound figure been used, the credit would have been priced on more than fifty kilograms and come out above two hundred euro, which no one on the desk would sign.

## 5. How the return is settled

Two steps settle the return. The mass is first brought to the plant unit: the kilogram figure on the authorisation governs, and the pound figure on the docket is converted only as the raw evidence behind it. The reason code then decides how the goods are handled, and a damaged consumable that cannot be screened back to grade goes to material recovery with the customer credited for its value. The receiving date is the cage booking date of 2026-11-05, and it is present on the cage log, so the file can be closed once the booking and the credit are made.

| Check | Reading |
| --- | --- |
| Order versus authorisation, customer | the two papers agree |
| Order versus authorisation, article code | the two papers agree |
| Authorisation versus docket, mass unit | kilograms against pounds, one conversion needed |
| Count versus stated mass, sacks | twenty-four sacks hold twenty-four kilograms |

The count line is an independent check on the mass: twenty-four sacks of twenty-five kilograms hold six hundred kilograms of material, so the customer returned one sack's worth short of the pallet's rated load and the kilogram figure describes the material actually weighed rather than the pallet's nominal capacity. That reading rules out the heavier pound figure once more and leaves no doubt which one belongs in the record.

## Appendix — Custode Plant 3 returns desk standing rules

A.1 Canonical unit and conversion. Material bought and stocked by weight is recorded in kilograms, canonical unit kg. Where a carrier or customer scale prints pounds, the mass in kilograms is the pound reading multiplied by 0.45359237, rounded to the nearest tenth of a kilogram for the return record. Quantities are compared only after conversion to kilograms, and the pound reading is kept as raw evidence beside the converted figure.

| Scale prints | Factor | Reads as |
| --- | --- | --- |
| kilograms | none needed | as printed |
| pounds | x 0.45359237 | kilograms, to one decimal |
| ounces | x 0.0283495231 | kilograms, to one decimal |

A.2 Identifiers. The RMA number, the customer and the order reference are read from the authorisation and confirmed on the customer note. The item code is read from the goods line and from the carton label, which must agree. Where any of the four disagrees between the two papers, the customer note governs the customer and the authorisation governs the reference and the order.

A.3 Quantity. The quantity is the mass stated on the authorisation, which is already in kilograms. Where the authorisation and the customer note agree in kilograms, that agreement settles the claimed mass; the pound figure on the docket is converted only to confirm it under A.1.

A.4 Ground and handling. The reason code printed on the authorisation drives how the goods are handled. A return coded not_ordered is credited to the customer and the sound stock is returned to sellable storage. A return coded wrong_item is held against the customer account and the correct article is picked and despatched in its place. A return coded quality_defect goes to the rework line. A return coded damaged cannot be screened back to grade and is passed to material recovery, with the customer credited for the value. A return coded late_delivery is settled with a credit for the delay and no change to the stock. Where the reason code cannot be read, the handling is held open.

A.5 Receiving date and credit. The receiving date is the date the pallet is booked into stock, stamped on the returns cage log. The credit value is the mass in kilograms multiplied by the order unit price, and the money of the credit is the currency printed on the authorisation.
"""

DOC59 = """# Returned Goods Note — Hartley Analytical Instruments Ltd

Page 1 of 3 | Counter form CN-14 issue 1 (2026-06) | Raised at the Carden returns counter on 2026-09-17

Hartley Analytical Instruments Ltd sent back eight pH probes from a sales order placed earlier in the month. The parcel reached the bench on 2026-09-16 and was opened the following morning. This note sets down what was inside the parcel, what the counter could read from the paper that travelled with it, and how the account's claim was taken and priced.

| Control block | Entry |
| --- | --- |
| Counter file number | CN-2026-70155 |
| Account | Hartley Analytical Instruments Ltd |
| Counter clerk | M. Oduya |
| Note raised | 2026-09-17 |
| Sheets in the note | three |
| Papers filed with the note | goods-in tally, photograph of the label, the account's letter |

## 1. The parcel and what it held

The account makes up laboratory benches and buys its probes from the counter's stock against a standing order. Eight probes were in the foam-lined carton that came back, each sealed in its own sleeve and none of them opened at the account. The counter weighed the carton, checked the count and set the eight probes on the inspection bench before this note was typed.

| Contents of the parcel | Reading |
| --- | --- |
| Article returned | PH-3201-X |
| Probes counted in the box | 8 |
| Packaging | one foam-lined carton, taped, no sign of crushing |
| Condition of the goods | glass clean, cable intact, no crack |
| Account's ground | the connector in the box is not the one the order called for |

The account's letter says the probes carry a connector that will not mate with the bench the order was raised for. Nothing in the letter complains about the glass, the cable or the calibration, and the counter found none of those at fault. On the desk's reading the probe simply belongs to a different build, so the account has sent back an article it cannot use rather than a faulty one.

## 2. The label that travelled with the parcel

Every parcel is identified by a gummed label the counter applies when the box is booked in. On this box the label sits at the top left of the lid, and it is the only place the authorisation's own number was printed. Damp has reached the label in transit: the ink across the number has run into the paper, the first and last characters have met, and the photograph filed with this note shows a mark that no clerk has been able to read back. The counter has recorded that entry as it found it and has written no number into the gap.

The rest of the box is legible. The carrier's barcode strip is clear, but it carries the carrier's own consignment code and not an authorisation number, so it cannot stand in for the label. The counter's file number is stencilled on the flap in a separate hand, and that number is a shelf mark the counter uses to find the box again; it is not the number the label was meant to show, and a reader must not publish it as one.

| Mark on the box | Reading |
| --- | --- |
| Gummed authorisation label, top left of the lid | [illegible] |
| Carrier's barcode strip | clear; the carrier's own consignment code, not an authorisation |
| Counter file number stencilled on the flap | CN-2026-70155 |
| Goods-in date stamp beside the label | 2026-09-15 |

The date stamp beside the label is clear and reads 2026-09-15, the day the box reached the counter. The clerk's initials are clear too. Only the authorisation number is lost, and the counter treats a lost number as lost rather than borrowing the number of another authorisation raised the same week.

## 3. The account, the order and the price

| Pricing block | Entry |
| --- | --- |
| Account | Hartley Analytical Instruments Ltd |
| Sales order | SO-2026-71145 |
| Article returned | PH-3201-X |
| Probes counted in the box | 8 |
| Price of one probe | 76.50 GBP |
| Settled amount | 612.00 GBP |
| Goods received at the bench | 2026-09-16 |
| Currency | GBP |

The eight probes are priced at the price the counter held for this order, 76.50 GBP each, and eight times 76.50 GBP is 612.00 GBP. The account has made no claim on the price; the only question it raised is which article it should have been sent. The settled amount is the counted quantity priced on the order basis and carries no handling, restocking or carriage charge, because the counter folds no such charge into a return.

## 4. The account's preference and what the counter will do

The account's letter asks for the probe the order named rather than its money back, and it says its bench is waiting for the part so that a build can go out. The returned goods are sound and can be sold again without rework, so there is nothing to repair and nothing to write off. Reading the ground together with the account's own preference, the counter answers with that article in place of the returned goods, and the two spare probes held in the counter's stock are enough to answer the account without a wait.

The counter does not confuse the ground with the handling. The letter's complaint is about which article was sent, and the desk's own decision, to send the article the order named, is recorded on a line of its own. A later reader can see both entries and need not infer one from the other.

## 5. Bench log

| Date | Time | Entry |
| --- | --- | --- |
| 2026-09-15 | 10:55 | The box reached the counter and was booked in under the counter file number. |
| 2026-09-16 | 09:20 | The box was opened; eight probes were counted and set on the inspection bench. |
| 2026-09-17 | 14:30 | The note was typed, the account's preference was read, and the file was passed for settlement. |

## 6. File control

The note is kept with the goods-in tally, the photograph of the label and the account's letter. Each figure stands where a reader can follow it back to the paper it was taken from. Only the counter, the named account and the auditors on this case may open the note, and nothing is taken out of the filed copy once it exists. A question about the amount should quote the article and the sales order, because the authorisation number itself cannot be read from the box; a question about the missing number should ask the counter for its working sheet.

## Appendix — counter rules for a return

### A.1 When a printed mark cannot be read

Where a printed mark will not yield to reading, the counter records the entry as not determined and does not infer it from any other paper. The authorisation number on this box is such a mark: the gummed label has been spoiled by damp, the photograph of it shows no legible characters, and the counter leaves the number open. The counter file number stencilled on the flap is a shelf mark and is not the authorisation number; a reader must not take it in place of the lost number, and a neighbouring authorisation's number must not be borrowed either.

| Entry on the box | State of the entry | Recorded as |
| --- | --- | --- |
| gummed authorisation label | spoiled by damp, no legible characters | not determined |
| counter file number on the flap | clear | transcribed as printed |
| goods-in date stamp | clear | transcribed as printed |

### A.2 How a settled amount is worked out

The settled amount is the counted quantity multiplied by the price held for the order. Where a price is printed for a bundle or for a hundred articles, it is reduced to a single-article price first and that price is applied to the count taken at the counter. The result is rounded to two decimals.

| Price as printed | Amount settled |
| --- | --- |
| one article | count times the price |
| one hundred articles | count times the price, divided by one hundred |

### A.3 Which paper governs

Each figure in the note is copied from the paper named beside it. The counter's sheet is the desk's own record of the return as raised, and the message the account's system returned is the account's copy of the same return. Where the two disagree on the account, the sales order, the date received or the currency, the message the account returned governs, and the counter's own entry is kept only as a note.

### A.4 Ground and handling kept apart

The account's ground and the counter's handling are recorded on separate lines and neither is rewritten to match the other. A return the account marks as the wrong article is answered with the article the order named when the box is sound and the account asks for it, and with money when the account asks for a credit instead. Where the ground cannot be read, the handling is held open.
"""

DOC60 = """# Return Docket — RA-2026-66120 (Selby Instruments Ltd)

Page 1 of 4 | Bench suppose returns form RB-05 issue 2 (2026-04) | Raised at the Carden bench on 2026-08-07

| Field | Entry on this docket |
| --- | --- |
| Return authorisation | RA-2026-66120 |
| Account named | Selby Instruments Ltd |
| Account number | SI-8842 |
| Original sales order | SO-2026-84337 |
| Article on our order line | TRD-5521-M |
| Counted by the bench | 15 |
| Goods received | 2026-08-05 |
| Currency | GBP |

## 1. The account and the goods that came back

Selby Instruments Ltd assembles environmental monitors and fits them with pressure transmitters of a range the bench keeps in stock. The account has bought from the bench since 2014 and orders against its own build schedule. This docket records the return of a transmitter that reached the account in a mixed consignment and did not match the order. The return is raised against the sales order the account placed before the goods left the bench, and it covers only the article named on the order line and only the quantity booked in under this authorisation.

The account reported that the transmitter in the carton carried a mating thread and a signal range that did not belong to the article it had ordered, and that its own assembly would not accept the part. The bench checked the returned goods against the order line and confirmed the account's reading before the docket was raised. The article is named by its catalogue code rather than by a trade description, so a clerk never has to decide which finish or which range a description refers to, and the same code is the one the bench reads when it prices the return.

| Return line | Entry |
| --- | --- |
| Article keyed at intake | TRD-5524-M |
| Article on the order line | TRD-5521-M |
| Description on the order | pressure transmitter, 0 to 16 bar, 4 to 20 mA |
| Counted by the bench | 15 |
| Unit price on the order | GBP 98.00 |
| Carriage paid by | the bench, because the goods travel under our own authorisation |

## 2. Two codes one digit apart

The intake bay keys every returned part on the day it is opened, and the code it keyed for this parcel reads one digit away from the code on the order line. The two codes look the same at a glance and differ only in the fourth digit after the dash: the order line names TRD-5521-M, and the intake sheet names TRD-5524-M. The account's own packing slip repeats the code on the order, and the goods themselves carry the same code moulded into the body of the transmitter, so the two documents that travel with the article agree with the order and only the intake keying disagrees.

A clerk who prices the return on the intake code names and prices an article the account never ordered, and the repair bay would then test the returned goods against the wrong specification. The bench reads the order line as the governing code because that is the code the sale was made on, and it treats the intake code as a keying slip to be corrected rather than a second article. The moulded code on the goods is the third witness: it agrees with the order line, so the intake sheet is the only paper that stands alone.

| Witness | Code shown | Agrees with the order line |
| --- | --- | --- |
| Order line on the sales order | TRD-5521-M | yes |
| Account packing slip | TRD-5521-M | yes |
| Code moulded on the returned goods | TRD-5521-M | yes |
| Intake bay keying | TRD-5524-M | no |

## 3. What came back and why

The account's note says the transmitter in the carton does not match the article the order named, and that its build could not use it. The desk coded the return accordingly, and the reason code travels with the authorisation. The goods themselves are undamaged: the threads are clean, the body is unmarked, and the bench found no fault in the finish or the signal range of the part as returned. The only complaint is that the part is not the one on the order, so there is nothing to repair and the handling question is only whether the account wants its money back or a like-for-like transmitter sent in place.

| Return field | Entry |
| --- | --- |
| Item code read from the goods | TRD-5521-M |
| Condition on return | undamaged, threads clean, body unmarked |
| Buyer note | the part is not the one the order named |
| Account preference | a like-for-like transmitter, to keep the build schedule |

The account left the resolution open but said it wanted a like-for-like transmitter to keep its build schedule running, and it asked for the replacement rather than a credit. The bench holds the ordered part in stock, so the replacement can be picked at once. The account made no claim on price and no claim about the condition of the goods.

## 4. Receiving and the credit

| Receiving field | Entry |
| --- | --- |
| Received at the bench | 2026-08-05 |
| Booking reference | CAGE-2026-77360 |
| Handling | replacement transmitter picked and despatched |
| Credit authorised | GBP 1,470.00 against order SO-2026-84337 |

The parcel was received at the bench on 2026-08-05 and booked under reference CAGE-2026-77360. The credit authorised against the order is GBP 1,470.00, being the fifteen transmitters at the order price of GBP 98.00 each. Because the account asked for a like-for-like part and the returned goods are saleable, the file is settled by a replacement rather than by money; the credit line records the value the replacement offsets. The credit is written in sterling, and the ordered quantity is the quantity the credit is priced on. Had the intake code been carried into the pricing, the clerk would have named and priced a different part and the bench would have sent the account the wrong replacement a second time.

## 5. How the return is settled

Two steps settle this return. The article code is first brought back to the order: where the intake keying differs from the order line by one or two characters, the order line governs and the intake sheet is corrected. The account's preference then decides how the goods are handled, and an account that asks for the article it ordered, on goods that are saleable, is answered with a replacement. The receiving date is the bench booking date of 2026-08-05, and it is present on the booking log, so the file can be closed once the replacement is despatched and the credit is recorded.

| Check | Reading |
| --- | --- |
| Order line versus account packing slip | the two papers agree |
| Order line versus code on the goods | the two agree |
| Order line versus intake keying | one digit apart, intake to be corrected |
| Condition on return | saleable, no fault found |

## 6. Papers filed behind this docket

| Paper | Held as | Until |
| --- | --- | --- |
| Return authorisation RA-05 | bench record of the return as raised | archived after settlement |
| Account packing slip | the account's own wording | archived after settlement |
| Intake bay keying sheet | raw intake evidence | corrected, then archived |
| Booking slip | the bench booking | archived after settlement |

The four papers are kept together so that a later question can be answered from the same file. The order line and the moulded code are the two that fix the article; the packing slip confirms the account's own reading; the intake sheet is kept because it is the only paper that shows what the bay keyed, and it is kept after correction so that the correction itself can be seen.

## Appendix — bench standing rules for returned goods

B.1 Which code governs. When the code keyed at intake and the code on the order line differ by one or two characters, the order line governs, because that is the code the sale was made on. The intake sheet is corrected to the order code and the correction is noted beside the original keying. A code that differs by more than two characters is treated as a different article and the file is held for the desk.

| Difference between the two codes | Treatment |
| --- | --- |
| none | as keyed |
| one or two characters | order line governs, intake corrected |
| more than two characters | different article, file held for the desk |

B.2 Reading the article. The article is read from the order line and confirmed on the packing slip and on the code moulded into the goods. The three must agree before the return is priced. Where the goods carry no moulded code, the packing slip and the order line are read together.

B.3 Ground and handling. The reason code printed on the authorisation drives how the goods are handled. A return coded wrong_item on goods that are saleable, where the account asks for the article it ordered, is answered with a like-for-like replacement. A return coded wrong_item where the account asks for its money back is settled with a credit. A return coded not_ordered is credited to the account and the goods are returned to sellable storage. A return coded quality_defect goes to the rework bay. A return coded damaged goes to the scrap store.

B.4 Receiving date and credit. The receiving date is the date the parcel is booked in at the bench. The credit value is the counted quantity multiplied by the order unit price, and the money of the credit is the currency printed on the authorisation.
"""

CASES = [
    {
        "id": "returns-0058",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "ambiguous_unit",
        "document": DOC58,
        "query": "For this merchandise return, report the authorisation reference, the customer and the original order, the article and the mass returned in the plant unit, the ground and the handling, the date received, and the amount and currency of the credit.",
        "trap": "The same mass is printed in kilograms on the authorisation and in pounds on the carrier docket, so it must be converted to the canonical unit before the credit is read.",
        "references": [
            {"title": "Pound (mass) — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/Pound_(mass)",
             "borrowed": "The international avoirdupois pound is defined as exactly 0.45359237 kilograms, which is the exact factor our desk applies to a scale reading in pounds."},
            {"title": "Kilogram — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/Kilogram",
             "borrowed": "The kilogram is the SI base unit of mass, which fixes kg as the canonical unit our warehouse records weighed goods in."},
            {"title": "Return merchandise authorization — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
             "borrowed": "An RMA is the gatekeeping document that ties a returned product to the buyer and the original sale, which is why a returns file carries a reference, a customer and an order."},
        ],
        "gold": {
            "rma_ref": {"value": "RMA-2026-63220", "source": "| RMA file | RMA-2026-63220 |", "confidence": 0.97},
            "customer": {"value": "Ravensburg Oberflächentechnik GmbH", "source": "| Customer | Ravensburg Oberflächentechnik GmbH |", "confidence": 0.97},
            "original_order": {"value": "SO-2026-61408", "source": "| Original sales order | SO-2026-61408 |", "confidence": 0.97},
            "item_sku": {"value": "ABR-F36-25K", "source": "| Article returning | ABR-F36-25K |", "confidence": 0.97},
            "quantity": {"value": 24, "source": "| Quantity declared | 24 kg |", "confidence": 0.97},
            "reason": {"value": "damaged", "source": "| Return reason code | damaged |", "confidence": 0.97},
            "disposition": {"value": "scrap", "source": "A return coded damaged cannot be screened back to grade and is passed to material recovery", "confidence": 0.85},
            "received_date": {"value": "2026-11-05", "source": "booked into stock 2026-11-05", "confidence": 0.97},
            "credit_amount": {"value": 100.8, "source": "| Credit line | EUR 100.80 against order SO-2026-61408 |", "confidence": 0.85},
            "currency": {"value": "EUR", "source": "| Money of the credit | EUR |", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0059",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "illegible_stamp",
        "document": DOC59,
        "query": "From this returned goods note, report the authorisation reference and the account, the sales order and the article, the counted quantity, the ground and the handling recorded, the date the goods were received, and the settled amount and its currency.",
        "trap": "The only gummed label carrying the authorisation number has been spoiled by damp, so a reader is tempted to lift the clear counter file number and publish it as the reference.",
        "references": [
            {"title": "Return merchandise authorization — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
             "borrowed": "A return authorisation is the record that ties a returned product to the buyer and the original sale, so its reference is an identifier and not an internal shelf mark."},
            {"title": "Data quality — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/Data_quality",
             "borrowed": "An unreadable or missing entry is a recognised data-quality failure whose remedy is to record it as missing rather than to infer a value from the entries beside it."},
            {"title": "ISO 8601 — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/ISO_8601",
             "borrowed": "Dates are written in one ordinal form, which is why the bench log is ordered by date and then by local time."},
        ],
        "gold": {
            "rma_ref": {"value": None, "source": "The authorisation number is printed only on the gummed label, and damp has made the label illegible, so no number can be read from this box.", "confidence": 0.05},
            "customer": {"value": "Hartley Analytical Instruments Ltd", "source": "| Account | Hartley Analytical Instruments Ltd |", "confidence": 0.97},
            "original_order": {"value": "SO-2026-71145", "source": "| Sales order | SO-2026-71145 |", "confidence": 0.97},
            "item_sku": {"value": "PH-3201-X", "source": "| Article returned | PH-3201-X |", "confidence": 0.97},
            "quantity": {"value": 8, "source": "| Probes counted in the box | 8 |", "confidence": 0.97},
            "reason": {"value": "wrong_item", "source": "the connector in the box is not the one the order called for", "confidence": 0.85},
            "disposition": {"value": "replace", "source": "the counter answers with that article in place of the returned goods", "confidence": 0.85},
            "received_date": {"value": "2026-09-16", "source": "| Goods received at the bench | 2026-09-16 |", "confidence": 0.97},
            "credit_amount": {"value": 612.0, "source": "| Settled amount | 612.00 GBP |", "confidence": 0.85},
            "currency": {"value": "GBP", "source": "| Currency | GBP |", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0060",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "lookalike_part",
        "document": DOC60,
        "query": "Settle this return docket and tell me the account, the original order, the article that governs the return, the counted quantity, the ground, the date received, the amount authorised and its currency.",
        "trap": "The intake bay keyed a code one digit away from the one on the order line, and only a reader who goes back to the order, the packing slip and the goods lifts the right article.",
        "references": [
            {"title": "Part number — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/Part_number",
             "borrowed": "A part number is an identifier a manufacturer assigns to a distinct item, so two near-identical numbers denote two different items and must not be swapped."},
            {"title": "Stock keeping unit — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/Stock_keeping_unit",
             "borrowed": "The SKU on the order line is the identifier a warehouse prices and picks by, which is why the order code governs a return."},
            {"title": "Levenshtein distance — Wikipedia",
             "url": "https://en.wikipedia.org/wiki/Levenshtein_distance",
             "borrowed": "A one-character difference between two codes is the confusion a human reader makes, which is why our desk measures how far apart two codes are before it trusts one."},
        ],
        "gold": {
            "rma_ref": {"value": "RA-2026-66120", "source": "| Return authorisation | RA-2026-66120 |", "confidence": 0.97},
            "customer": {"value": "Selby Instruments Ltd", "source": "| Account named | Selby Instruments Ltd |", "confidence": 0.97},
            "original_order": {"value": "SO-2026-84337", "source": "| Original sales order | SO-2026-84337 |", "confidence": 0.97},
            "item_sku": {"value": "TRD-5521-M", "source": "| Article on our order line | TRD-5521-M |", "confidence": 0.75},
            "quantity": {"value": 15, "source": "| Counted by the bench | 15 |", "confidence": 0.97},
            "reason": {"value": "wrong_item", "source": "the part is not the one the order named", "confidence": 0.85},
            "disposition": {"value": "replace", "source": "the account wanted a like-for-like transmitter, so the file is settled by a replacement", "confidence": 0.85},
            "received_date": {"value": "2026-08-05", "source": "| Goods received | 2026-08-05 |", "confidence": 0.97},
            "credit_amount": {"value": 1470.0, "source": "| Credit authorised | GBP 1,470.00 against order SO-2026-84337 |", "confidence": 0.85},
            "currency": {"value": "GBP", "source": "| Currency | GBP |", "confidence": 0.97},
        },
    },
]

for c in CASES:
    p = os.path.join(OUT, c["id"] + ".json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(c, fh, ensure_ascii=False, indent=1)
    print("wrote", p, len(c["document"].split()), "words")
