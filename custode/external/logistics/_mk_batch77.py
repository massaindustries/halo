#!/usr/bin/env python3
"""Emit the three Batch 77 training cases (returns-0082/0083/0084)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

DOC82 = """# Goods Return File — Northbay Provisions Ltd, authorisation RMA-2026-33905

Page 1 of 3 | Form RTN-DR-11 Rev. 3 (2026-06) | Opened at the Fenwick Cold Stores returns bay on 2026-07-14

| Header item | Entry on the file |
| --- | --- |
| Return authorisation | RMA-2026-33905 |
| Account named | Northbay Provisions Ltd |
| Original order | SO-2026-62741 |
| Article code | SKU-W318K |
| Authorisation opened | 2026-07-14 |
| Currency of the order | GBP |
| Opened by | Returns bay, cold stores, shift B |

## 1. Why this file exists

Fenwick Cold Stores keeps bulk food ingredients in a temperature-controlled warehouse and ships them out in lined drums. Northbay Provisions Ltd, a distributor that supplies bakery and confectionery makers across the north, took delivery of a pallet of malted syrup in the last week of June. Part of that delivery came back, and this file records the return. It names the account, the order the goods were shipped against and the article itself, so that the case can be settled without a second look at the picking records.

The file covers one article only and one movement only. The account is named in the header block, and the goods are tied to the order it placed before despatch, which is what lets the desk price the return from the price book in force when the drums left the rack. The article is carried by its catalogue code rather than by a trade description, so a reader does not have to decide which grade of syrup a word on the note refers to.

The warehouse opened this file on the morning the pallet was booked back in. Nothing here is an estimate: every figure below was copied from a named paper, and the desk keeps those papers behind the file so that a later question can be answered from the source rather than from memory.

## 2. What the account reported

The account's quality controller wrote a short note that travelled on the pallet. The note says the intake check set four drums aside because the sealing film on those packs had split by the time they were opened, and the syrup under the split had drawn moisture from the air. The account does not say the wrong article arrived, and it does not say the drums were damaged by the carrier; the complaint is about the state of the goods as they came out of our own warehouse.

| Paper filed behind this file | What it carries |
| --- | --- |
| account note | the account's own wording, copied without change |
| intake inspection sheet | the four drums set aside and the split seal found on each |
| carrier docket | the collection scan and the pallet count at the account's door |

The desk does not paraphrase the note and does not write the account's complaint into the outcome line. The ground the account gave and the outcome the desk settled are two separate entries, and the second is decided by the plant procedure in the appendix, not by the wording the account chose.

## 3. The summary, and the revision that was superseded

The summary sheet was typed twice. The first typing is marked Revision 2, and a clerk has since pressed a superseded stamp across its head. The second typing is marked Revision 3 and carries a current stamp. Both revisions name the same authorisation, the same account, the same order, the same article, the same booked mass and the same date of receipt. They part company on the price and on the amount, because Revision 2 was typed from a price list that was replaced before the goods arrived.

| Line on the summary | Revision 2 — superseded | Revision 3 — current |
| --- | --- | --- |
| Mass booked in | 18.14 kg | 18.14 kg |
| Unit price per kilogram | GBP 3.10 | GBP 2.95 |
| Amount payable | GBP 56.23 | left for posting after inspection |
| Date received | 2026-07-13 | 2026-07-13 |
| Currency | GBP | GBP |

A reader who settles on Revision 2 prices the return at a rate our price list no longer held when the drums left the rack, and the difference is real money on a line that moves most weeks. Revision 2 is not thrown away; it stays behind Revision 3, stamped superseded, so that a reviewer can see which rate was read and which was left. A superseded sheet never prices a return and never changes the booked mass.

## 4. The mass returned, and the units it was written in

The pallet was weighed twice. The account weighed it on its own platform before the carrier collected it, and our goods-in bay weighed it again on arrival.

| Measurement | Figure as written | Taken where |
| --- | --- | --- |
| Mass declared on the account's note | 18 kg | the account's own scale, before despatch |
| Mass read at the goods-in weighbridge | 40.0 lb | this bay, on arrival |

The two figures describe the same pallet and were taken within a day of one another. They are written in the units each party happened to use, and the desk files both as written. The booked mass in section three is the arriving figure expressed in kilograms, which the weighbridge software prints to two decimal places; the round number on the account's note is a declaration and not the booked mass.

## 5. Handling log

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-07-13 | 16:40 | The pallet was booked in at the goods-in bay under this reference. |
| 2026-07-14 | 09:05 | The four drums were opened and the split seals were checked against the account sheet. |
| 2026-07-14 | 15:30 | Revision 2 was stamped superseded, Revision 3 was made current, and the file was passed for settlement. |

The goods were checked before any outcome was written, and the inspection note is filed with the working sheet. Where the account's count and the bay's count disagree, both stay visible until the difference is closed; here they agree, so nothing is carried forward as a query. The clerk who typed both revisions is named on the working sheet, so a question about the price has a person to answer it.

## 6. Document control

| Control entry | Value |
| --- | --- |
| File reference | RTN-2026-50118 |
| Prepared | 2026-07-15 by the returns desk |
| Pages | 3 including the appendix |
| Held behind this file | account note, inspection sheet, carrier docket, superseded Revision 2 |

## Appendix — Fenwick Cold Stores procedure for reading a return file

This appendix is our own bay procedure. It decides which paper governs when the file carries more than one, how a mass and its unit are booked, and how the outcome is read from the ground the account gave.

### A.1 Which revision governs

Where one summary is stamped current and another is stamped superseded, the current sheet governs and the superseded sheet is read only as a note.

| Situation on the file | What governs |
| --- | --- |
| one sheet stamped current, one stamped superseded | the current sheet |
| two sheets with no stamp at all | the later typing, read with its revision letters |
| a figure that survives only on a superseded sheet | not booked, unless the current sheet repeats it |

The stamps and the revision letters decide, not the order in which the pages were filed. Two revisions are never averaged, and a superseded sheet never makes a second return.

### A.2 Which figure is the booked mass

The booked mass is the arriving mass read at our weighbridge and written in kilograms. A mass the account declared on its own scale is kept as written, but it is a declaration and not the booked figure. Where the weighbridge prints pounds, the desk converts at 1 lb = 0.45359237 kg and rounds the result to two decimal places before booking it.

| Figure on the paper | What it is | Is it the booked mass? |
| --- | --- | --- |
| mass in kilograms read at the weighbridge | the arriving mass | yes |
| a round mass the account wrote in kilograms | an account declaration | no |
| a mass written in pounds | the arriving mass in another unit | only after the conversion above |

### A.3 Ground recorded and outcome recorded

The ground recorded is whichever row of the table matches the account's note, and the outcome recorded is the entry on the same row. The outcome is never chosen on its own, and the note is never rewritten to match it.

| Wording of the account note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| the intake check set the packs aside for a fault in the goods as supplied | quality defect | written off and filed as scrap, where no replacement is held and nothing can be reworked |
| a fault our own bay can clear and bring back to specification | quality defect | reworked and filed as repair |
| a like-for-like article of the same grade is on the shelf | quality defect | credited and a replacement committed, filed as replace |
| the cartons were crushed and the contents bent in transit | transit damage | reworked in our own bay and filed as repair |
| the contents differ from the article on the order | wrong article supplied | exchanged and filed as replace |
| the goods were sent with no order behind them | sent without an order | money paid back and filed as refund |
| the note sets out no ground at all | no ground recorded | not decided |

### A.4 A line that is not posted

Where the current revision leaves a line for later posting and no settlement sheet is filed behind it, that line is recorded as not decided. The figure that survives only on the superseded revision is never used to fill it, because a superseded sheet cannot price a return.
"""

DOC83 = """# Goods-in Return Docket — Calderbank Fixings Ltd, file GI-2026-40218

Page 1 of 4 | Form RX-7 (2026-02) | Raised at the Camden Wharf distribution centre on 2026-05-28

| Docket entry | Value |
| --- | --- |
| Docket reference | GI-2026-40218 |
| Account named | Calderbank Fixings Ltd |
| Order the goods came from | SO-2026-60457 |
| Article code | SKU-T904M |
| Counted quantity | 240 ea |
| Date received | 2026-05-27 |
| Currency of the order | EUR |
| Raised by | Goods-in desk, Camden Wharf, aisle 4 |

## 1. What this docket records

Camden Wharf takes in returns for a wholesaler that distributes threaded fasteners to builders' merchants and small fabricators. The return recorded here came back from Calderbank Fixings Ltd, a merchant that holds a standing account with the wholesaler and orders in box quantities. A parcel of one article was refused at the merchant's intake and sent back to us, and this docket is the desk record of that movement.

The docket names the account, the article and the order the goods were shipped against, so that the line can be settled against the price list that was in force at despatch. The article is named by its catalogue code and not by a trade description, because several near-identical fastener codes share a single merchant catalogue page and a description would not tell a reader which one was sent.

Every figure on the docket was copied from a paper that is filed behind it: the merchant's own note, the desk's counting sheet and the carrier's delivery record. The desk does not estimate a figure when a paper is missing; it leaves the line open and says so on the working sheet.

The wholesaler keeps a standing price book for each merchant and revises it only when the supplier changes a rate, so the price on an order is the price that was in force when the goods left the rack. A docket does not carry a second price for the same line, and the desk does not reach for a later rate to fill a gap. The account named is the name the wholesaler holds on its own ledger, not the trading name a carrier may use on a delivery record, so the two can be matched without writing to the merchant.

## 2. The return summary

| Field | Entry |
| --- | --- |
| Docket reference | GI-2026-40218 |
| Account | Calderbank Fixings Ltd |
| Order the goods came from | SO-2026-60457 |
| Article | SKU-T904M |
| Counted quantity | 240 ea |
| Unit price | 2.45 EUR |
| Amount settled | 588.00 EUR |
| Received | 2026-05-27 |
| Currency | EUR |
| Account note | the parcel arrived with two cartons crushed and the fixings inside bent out of line |

The counted quantity is the number of individual fasteners the desk counted when the cartons were opened, written in full. The unit price is the price for a single fastener that was current on the despatch date, and it is not revised when the case is settled. The amount settled is the counted quantity priced on that basis, with no handling fee, restocking charge or carriage deduction folded into it.

## 3. Numbers the desk carried the same week

The desk hands out one docket number for each movement and one order number for each order, from a single running series for each, so that two movements can never share a number. When a week is busy the numbers sit close together and a reader may see two that differ by a single digit.

| Number in the register | Account named beside it | File it belongs to |
| --- | --- | --- |
| SO-2026-60457 | Calderbank Fixings Ltd | this docket, GI-2026-40218 |
| SO-2026-60458 | Corran Supplies Ltd | GI-2026-40219, still open |
| SO-2026-60412 | Halberd Tools Ltd | GI-2026-40188, closed |
| GI-2026-40218 | Calderbank Fixings Ltd | this docket, still open |
| GI-2026-40219 | Corran Supplies Ltd | still open |

Each row names the account it belongs to and the file it is filed under. Two numbers that differ by a single digit are two numbers for two movements, not one number written twice, and neither is corrected by the other. The register is a list of the numbers the desk carried, not a set of alternatives for this docket.

## 4. Handling log

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-05-27 | 11:15 | The parcel was booked in at the goods-in desk under this reference. |
| 2026-05-28 | 08:50 | The cartons were opened and the fasteners were counted against the merchant's note. |
| 2026-05-28 | 14:20 | An outcome was recorded for the case and the file was passed for settlement. |

The fasteners are counted when the cartons are opened, and the counted quantity is written in full. Where the merchant's note and the counted parcel disagree, the desk keeps both counts visible until the difference is closed. The goods are inspected before any outcome is written, and the inspection note is filed with the counting sheet.

A docket is opened when the parcel is booked in and closed when the desk has settled the case, and the two events are recorded in local time on the handling log. Nothing is written into the log before the goods have been counted, so the order of the entries follows the order of the work. Where a later paper changes a figure, the earlier entry stays as it was and the change is added below it, so a reviewer can see both the first reading and the correction.

## 5. Document control

| Control entry | Value |
| --- | --- |
| File reference | GI-2026-40218 |
| Prepared | 2026-05-28 by the goods-in desk |
| Pages | 4 including the appendix |
| Held behind this file | merchant note, counting sheet, carrier record |

## Appendix — Camden Wharf procedure for reading a goods-in return docket

This appendix is our own desk procedure. It fixes which of the numbers on a docket governs, how the quantity and the amount are read, and how the outcome follows the ground the account gave.

### A.1 Which order governs this docket

The order governing this docket is the number printed beside Order the goods came from in the summary in section two. That number belongs to this file and to no other.

| Number on the paper | What it is | Does it govern this docket? |
| --- | --- | --- |
| the number beside Order the goods came from in the summary | this docket's own order | yes |
| a number in the week's register against another account | another movement's order | no |
| a number that differs from the docket's order by a single digit | a different order issued the same week | no |
| a number beside another docket's reference | another file's entry | no |

A reader who finds two similar order numbers side by side does not pick the newer or the larger; the summary line decides, and the register is a list of numbers, not a set of alternatives.

### A.2 Counted quantity and the amount settled

The quantity booked is the count of individual articles made at the desk when the cartons were opened, and it is written in full. The amount settled is that count multiplied by the unit price for the order, rounded to two decimal places, and no further line is added to it.

| Basis written in the summary | Amount settled |
| --- | --- |
| the price is for a single article | counted quantity times that price |
| the price is quoted for a box of one hundred | counted quantity times that price, divided by one hundred |

### A.3 Ground recorded and outcome recorded

The ground recorded is whichever row of the table matches the account's note, and the outcome recorded is the entry on the same row. The outcome is never chosen on its own, and the note is never rewritten to match it.

| Wording of the account note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| outer cartons crushed and the articles inside bent, with no fault in the material itself | transit damage | goods reworked in our own bay and filed as repair |
| a fault in the finish or the material of the goods as supplied | quality defect | written off and filed as scrap, unless a like-for-like unit is on the shelf, in which case credited and filed as replace |
| the contents differ from the article on the order | wrong article supplied | exchanged for the ordered article and filed as replace |
| goods sent that the account never ordered and sent back unopened | sent without an order | money paid back and filed as refund |
| reached the account after the promised delivery window | delivered after the window | money paid back and filed as refund |
| the note sets out no ground at all | no ground recorded | not decided |

### A.4 Units, money and corrections

Articles are counted individually and the count is written in full. Money is written in the currency of the order in the three-letter form, and the desk does not convert between currencies. Dates are written in a single ordinal form, so 2026-05-27 is the twenty-seventh of May and is not written in any other order. A correction received after the docket was raised is added as a further entry rather than written over the earlier line, so that a doubtful figure stays visible.
"""

DOC84 = """# Bulk Return Weigh Note — Aurandale Foods Ltd, authorisation RMA-2026-71184

Page 1 of 3 | Form BW-04 (2026-01) | Raised at the Harrowfield bulk store on 2026-08-20

| Header item | Entry on the note |
| --- | --- |
| Return authorisation | RMA-2026-71184 |
| Account named | Aurandale Foods Ltd |
| Original order | SO-2026-81342 |
| Article code | SKU-K552F |
| Date received | 2026-08-19 |
| Currency of the order | EUR |
| Raised by | Bulk store goods-in, weighbridge 2 |

## 1. What came back

Harrowfield bulk store holds liquid and semi-liquid food ingredients in drums and ships them out by road tanker and pallet. Aurandale Foods Ltd, a maker of sauces and dressings, ordered a lot of glucose syrup in lined drums and took delivery in the second week of August. Four drums from the lot came back, and this note records the return of that part of the delivery.

The note names the account, the article and the order the goods were shipped against. The article is a bulk syrup sold by mass rather than by unit, and it is carried by its catalogue code so that a reader does not have to interpret the grade a trade name suggests. The return covers only the article named in the header and only the mass booked in under this reference.

The store opened this note when the drums were weighed back in. Every figure on the note is copied from a paper filed behind it, or computed by the rule in the appendix and then written in full; the store does not estimate a figure when a paper is missing.

A bulk store prices a return by mass rather than by pack, because a drum is filled to a nominal weight and the actual weight varies a little from drum to drum. The account is billed for the mass that arrives back, not the mass it declared, and the weighbridge reading is the one the store can defend if the case is ever queried. The article code on the note is the code under which the syrup was picked, so a reader can trace the lot back without reading a trade description.

## 2. The return summary

| Field | Entry |
| --- | --- |
| Authorisation | RMA-2026-71184 |
| Account | Aurandale Foods Ltd |
| Original order | SO-2026-81342 |
| Article | SKU-K552F |
| Quantity | 49.90 kg |
| Unit price | 0.62 EUR per kg |
| Amount settled | EUR 30.94 |
| Received | 2026-08-19 |
| Currency | EUR |
| Account note | the intake check set the drums aside because the delivered syrup had begun to ferment in the pack |

The quantity filed is the mass of the returned syrup in the unit the store books it in, written to two decimal places. The unit price is the price per kilogram for the order, and it is not revised when the case is settled. The amount settled is the quantity priced at that rate.

The unit price is filed to the same number of places as the price book shows, and the amount is worked out from it without a separate conversion step. Where a price is quoted per pound, the store converts the rate before it multiplies, so the amount rests on a kilogram figure either way. The note carries no handling charge, no restocking fee and no carriage deduction; the amount settled is the priced return alone.

## 3. The two weighings

The load was weighed twice. The account weighed it on its own platform before the drums were collected, and the store weighed it again at the weighbridge on arrival. The two figures are written in the units each party used and are filed here as written.

| Measurement | Figure as written | Taken where |
| --- | --- | --- |
| Net mass declared on the account's note | 110.0 lb | the account's own platform, before despatch |
| Net mass read at the goods-in weighbridge | 49.90 kg | this store, weighbridge 2, on arrival |

The two figures describe the same load and were taken within a day of one another. They are written in different unit spellings because each party recorded the load in the unit it works in, and the store files both rather than overwriting one with the other. The quantity booked in section two is the arriving mass in the unit the store books, and the account's declaration is kept as written.

## 4. Handling log

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-08-19 | 10:25 | The four drums were booked in at the bulk store under this reference and weighed. |
| 2026-08-20 | 09:10 | The drums were opened and the syrup was checked against the account's note and the specification. |
| 2026-08-20 | 15:40 | An outcome was recorded for the case and the note was passed for settlement. |

The drums are weighed when they are booked in, and the arriving mass is written in full. Where the account's declaration and the weighbridge reading disagree, the store keeps both visible until the difference is closed. The goods are checked before any outcome is written, and the inspection note is filed behind the note.

## 5. Document control

| Control entry | Value |
| --- | --- |
| File reference | BW-2026-61109 |
| Prepared | 2026-08-21 by the bulk store goods-in |
| Pages | 3 including the appendix |
| Held behind this note | account note, weighbridge ticket, inspection note |

## Appendix — Harrowfield bulk store procedure for reading a weigh note

This appendix is our own store procedure. It decides which of two spellings of a mass is booked, how the amount is worked out, and how the outcome follows the ground the account gave.

### A.1 Which figure is the quantity, and in which unit

The quantity booked is the arriving mass read at our weighbridge and written in kilograms. A mass the account declared on its own platform is kept as written, but it is a declaration and is not the booked quantity. Where a weight is written in pounds, the store converts at 1 lb = 0.45359237 kg and rounds the result to two decimal places before booking it.

| Figure on the paper | What it is | Is it the booked quantity? |
| --- | --- | --- |
| mass in kilograms read at our weighbridge | the arriving mass | yes |
| net mass in pounds declared on the account's note | the same load in another unit | only after the conversion above |
| a count of drums or packs | a number of containers, not a mass | no |

The two spellings describe one load. A reader must not book the pound figure as it stands, and must not treat the number of drums as the quantity; the booked quantity is the arriving mass in kilograms.

### A.2 Ground recorded and outcome recorded

The ground recorded is whichever row of the table matches the account's note, and the outcome recorded is the entry on the same row. The outcome is never chosen on its own, and the note is never rewritten to match it.

| Wording of the account note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| the intake check set the goods aside for a fault in the material as supplied, with nothing on the shelf to replace it | quality defect | written off and filed as scrap |
| a fault our own bay can bring back to specification | quality defect | reworked and filed as repair |
| a like-for-like article of the same grade is on the shelf | quality defect | credited and a replacement committed, filed as replace |
| the drums were dented and weeping at the seam in transit | transit damage | reworked in our own bay and filed as repair |
| the contents differ from the article on the order | wrong article supplied | exchanged and filed as replace |
| goods sent with no order behind them | sent without an order | money paid back and filed as refund |
| the note sets out no ground at all | no ground recorded | not decided |

### A.3 How the amount settled is worked out

The amount settled is the booked quantity multiplied by the unit price for the order, rounded to two decimal places, and no further line is added to it. Where a price is quoted per pound rather than per kilogram, the store converts the price to a rate per kilogram at the same factor before the amount is worked out.

| Basis written on the note | Amount settled |
| --- | --- |
| price quoted per kilogram | booked quantity times that rate |
| price quoted per pound | booked quantity times that rate, with the rate first converted at 1 lb = 0.45359237 kg |

### A.4 Corrections and undecided lines

A correction received after the note was raised is added as a further entry rather than written over the earlier line, so a doubtful figure stays visible. Where a line cannot be decided from the papers filed behind the note, it is left as not decided rather than filled from a neighbouring figure or from a declaration the account made on its own scale.
"""

CASES = [
    {
        "id": "returns-0082",
        "queue": "returns",
        "scenario_class": "compound",
        "scenario_tag": "compound",
        "document": DOC82,
        "query": "File this bulk-syrup return and report the authorisation, account, original order, article, booked quantity, ground, outcome, date received, credit and currency, allowing for the revision that was superseded and for the two ways the mass was written.",
        "trap": "The superseded revision still carries an amount and a price the current revision has replaced, while the pallet mass is written once in kilograms and once in pounds, so a reader can book a stale figure or the wrong unit.",
        "references": [
            {"title": "Wikipedia — Return merchandise authorization",
             "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
             "borrowed": "That an authorisation is a gatekeeping point which ties a returned article to the order it came from and to the outcome the two sides agreed."},
            {"title": "Wikipedia — Reverse logistics",
             "url": "https://en.wikipedia.org/wiki/Reverse_logistics",
             "borrowed": "That returned goods pass a disposition decision at intake, where the residual value of the article decides whether it is reworked, replaced or written off."},
            {"title": "ISO 10002:2018 — complaints handling",
             "url": "https://www.iso.org/standard/71580.html",
             "borrowed": "That a case records the ground the customer gave and the outcome the organisation decided as two separate entries, so neither rewrites the other."},
        ],
        "gold": {
            "rma_ref": {"value": "RMA-2026-33905", "source": "Return authorisation | RMA-2026-33905", "confidence": 0.97},
            "customer": {"value": "Northbay Provisions Ltd", "source": "Account named | Northbay Provisions Ltd", "confidence": 0.97},
            "original_order": {"value": "SO-2026-62741", "source": "Original order | SO-2026-62741", "confidence": 0.97},
            "item_sku": {"value": "SKU-W318K", "source": "Article code | SKU-W318K", "confidence": 0.97},
            "quantity": {"value": 18.14, "source": "Mass booked in | 18.14 kg", "confidence": 0.85},
            "reason": {"value": "quality_defect", "source": "the intake check set the packs aside for a fault in the goods as supplied", "confidence": 0.85},
            "disposition": {"value": "scrap", "source": "written off and filed as scrap, where no replacement is held and nothing can be reworked", "confidence": 0.85},
            "received_date": {"value": "2026-07-13", "source": "Date received | 2026-07-13", "confidence": 0.97},
            "credit_amount": {"value": None, "source": "the current revision leaves the amount for posting after inspection and no settlement sheet is filed behind it", "confidence": 0.05},
            "currency": {"value": "GBP", "source": "Currency of the order | GBP", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0083",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "adjacent_digit",
        "document": DOC83,
        "query": "From this goods-in return docket, report the docket reference and account, the original order and article, the counted quantity, the ground and the outcome recorded, the date received, the amount settled and its currency.",
        "trap": "The week's register lists an order number one digit away from this docket's order under another account, so a reader can lift the neighbouring number instead of the one beside the summary.",
        "references": [
            {"title": "GS1 — returnable assets and returns processing",
             "url": "https://www.gs1.org/standards/returnable-assets",
             "borrowed": "That a return is filed under one reference which carries the original order and the article returned, and that the amount credited is the returned quantity priced at the rate in force when the goods were received."},
            {"title": "ISO 10002:2018 — complaints handling",
             "url": "https://www.iso.org/standard/71580.html",
             "borrowed": "That every return records the ground the customer gave and the outcome the organisation decided, and that the ground is never rewritten to fit the outcome."},
            {"title": "Wikipedia — Reverse logistics",
             "url": "https://en.wikipedia.org/wiki/Reverse_logistics",
             "borrowed": "That a returned article is inspected at intake and its residual value decides whether it is put back into stock, reworked or written off."},
        ],
        "gold": {
            "rma_ref": {"value": "GI-2026-40218", "source": "Docket reference | GI-2026-40218", "confidence": 0.97},
            "customer": {"value": "Calderbank Fixings Ltd", "source": "Account named | Calderbank Fixings Ltd", "confidence": 0.97},
            "original_order": {"value": "SO-2026-60457", "source": "Order the goods came from | SO-2026-60457", "confidence": 0.97},
            "item_sku": {"value": "SKU-T904M", "source": "Article code | SKU-T904M", "confidence": 0.97},
            "quantity": {"value": 240, "source": "Counted quantity | 240 ea", "confidence": 0.97},
            "reason": {"value": "damaged", "source": "the parcel arrived with two cartons crushed and the fixings inside bent out of line", "confidence": 0.85},
            "disposition": {"value": "repair", "source": "goods reworked in our own bay and filed as repair", "confidence": 0.85},
            "received_date": {"value": "2026-05-27", "source": "Date received | 2026-05-27", "confidence": 0.97},
            "credit_amount": {"value": 588.0, "source": "Amount settled | 588.00 EUR", "confidence": 0.97},
            "currency": {"value": "EUR", "source": "Currency of the order | EUR", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0084",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "ambiguous_unit",
        "document": DOC84,
        "query": "From this bulk return weigh note, report the authorisation and account, the original order and article, the quantity, the ground and the outcome recorded, the date received, the amount settled and its currency.",
        "trap": "The same load is weighed as 110.0 lb on the account's platform and 49.90 kg at our weighbridge, so a reader can book the pound declaration, or the number of drums, instead of the arriving mass in kilograms.",
        "references": [
            {"title": "Wikipedia — Return merchandise authorization",
             "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
             "borrowed": "That an authorisation ties a returned article to the order it came from and lets the vendor settle the case once the goods are diagnosed at intake."},
            {"title": "NIST — Special Publication 811, guide for the use of SI units",
             "url": "https://www.nist.gov/pml/special-publication-811",
             "borrowed": "That the pound is defined against the kilogram by an exact factor, 1 lb = 0.45359237 kg, so a pound reading converts to a kilogram figure at that ratio."},
            {"title": "ISO 10002:2018 — complaints handling",
             "url": "https://www.iso.org/standard/71580.html",
             "borrowed": "That a case keeps the ground the customer gave apart from the outcome the organisation decided, so a settlement never rewrites the customer's account of the fault."},
        ],
        "gold": {
            "rma_ref": {"value": "RMA-2026-71184", "source": "Return authorisation | RMA-2026-71184", "confidence": 0.97},
            "customer": {"value": "Aurandale Foods Ltd", "source": "Account named | Aurandale Foods Ltd", "confidence": 0.97},
            "original_order": {"value": "SO-2026-81342", "source": "Original order | SO-2026-81342", "confidence": 0.97},
            "item_sku": {"value": "SKU-K552F", "source": "Article code | SKU-K552F", "confidence": 0.97},
            "quantity": {"value": 49.9, "source": "Quantity | 49.90 kg", "confidence": 0.85},
            "reason": {"value": "quality_defect", "source": "the intake check set the drums aside because the delivered syrup had begun to ferment in the pack", "confidence": 0.85},
            "disposition": {"value": "scrap", "source": "written off and filed as scrap", "confidence": 0.85},
            "received_date": {"value": "2026-08-19", "source": "Date received | 2026-08-19", "confidence": 0.97},
            "credit_amount": {"value": 30.94, "source": "Amount settled | EUR 30.94", "confidence": 0.97},
            "currency": {"value": "EUR", "source": "Currency of the order | EUR", "confidence": 0.97},
        },
    },
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for c in CASES:
        p = os.path.join(OUT, c["id"] + ".json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(c, fh, ensure_ascii=False, indent=1)
        print(p, len(c["document"].split()), "words")


if __name__ == "__main__":
    main()
