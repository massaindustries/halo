#!/usr/bin/env python3
"""Build batch 81 training cases: returns-0094/0095/0096."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

# --------------------------------------------------------------------------
DOC94 = r"""# Structured Return Intake Sheet and Settlement Note — Fenwick Rail Components Ltd

Sheet RS-11, revision 3 (2026-04) · return intake RTR-2026-31874 · Norbury Works goods-in desk · printed 2026-11-30 · page 1 of 1

| Header entry | As filled on the sheet |
| --- | --- |
| Return intake reference | RTR-2026-31874 |
| Account (customer) | Fenwick Rail Components Ltd |
| Account code | FR-3390 |
| Original sales order | SO-2026-70231 |
| Item returned | BRG-TAP-22315 |
| Quantity taken in | 18 ea |
| Intake date | 2026-11-28 |
| Currency of the account | EUR |
| Desk clerk | H. Renard |

## 1. One sheet, one return

The goods-in desk at Norbury Works opens one intake sheet for each parcel that comes back, and closes it on the day the parcel has been counted and the money settled. The sheet covers a single account, a single original order and a single returned item, and every band is present: there is no continuation sheet and no field left for a later page.

The form is printed in bands so that a clerk can lift the reference, the account, the order, the item, the count and the money without reading the prose between the tables. The header band is filled first, from the customer's note and the order history the plant holds on the account; the intake and bench rows at the inspection bench while the cartons are open; the reason and settlement rows last by the accounts desk. Every entry is typed, no line has been struck out, and no field carries a second reading.

| Band on the sheet | What it carries |
| --- | --- |
| Header | reference, account, account code, original order, item, quantity, intake date, currency |
| Intake and bench | the condition of the parcel and the finding made at the bench |
| Reason recorded | the coded ground the account gave for sending the goods back |
| Settlement | unit price, credit raised, restocking charge, credit memo, ledger date |

A clerk works top to bottom, because the sheet is written in the order the work is done: the parcel is counted before it is inspected, and inspected before any money is written. Nothing here is an estimate, and where a paper behind the sheet could not answer a field the desk would have left it open rather than guess; on this return every field is answered.

## 2. The account and the order

Fenwick Rail Components Ltd builds track fittings for regional tram operators and draws our tapered roller bearings against a rolling release. The sale behind this return is its order SO-2026-70231, placed on 2026-10-19 and despatched on 2026-10-27 as a single pallet of eighteen bearings. The account is a credit customer billed in euro, no third party is named, and the order carried the one item line that is coming back.

The account has bought this bearing family for six years under a supply agreement that fixes the item, the unit price and the pallet size, so the desk prices the return from the order history it already holds. No returns allowance is reserved against the account, and this is the only live return Fenwick has open with us.

| Order record | Entry |
| --- | --- |
| Account | Fenwick Rail Components Ltd |
| Sales order | SO-2026-70231 |
| Order placed | 2026-10-19 |
| Despatched from works | 2026-10-27 |
| Item ordered | BRG-TAP-22315, tapered roller bearing, 90 mm bore |
| Quantity ordered | 18 ea |
| Invoice raised | INV-2026-411902 |

## 3. The item and the count

The item filed on the sheet is BRG-TAP-22315, the bearing the account received, and the count taken in is eighteen, the whole pallet. The account has pressed the bearings onto its own shafts and reports a grinding feel and a run-out at the outer race on part of the pallet. The count is not in dispute anywhere in the file: the pallet left here with eighteen cartons carrying one bearing each, the customer sent eighteen cartons back, and the desk weighed the pallet against the despatch record before it opened a single carton.

Bearings are piece goods carried in the canonical unit ea, one bearing to a unit. The count on the sheet is the number of cartons opened and booked, written in full; it is not the number on the original order, although here the two agree. Where a desk counts a part pallet the count would be the smaller figure, because the sheet records what came back and not what was sold.

| Intake line | Entry |
| --- | --- |
| Item code | BRG-TAP-22315 |
| Description | Tapered roller bearing, 90 mm bore, machined brass cage |
| Cartons received | 18, one bearing to a carton |
| Count taken in | 18 ea |
| Packing condition | Sound; no crush and no water ingress |
| Reason code recorded | quality_defect |

## 4. The finding at the bench

The bench mounted the eighteen bearings on a gauge shaft and turned each through a full revolution under a light load, taking a dial reading at the outer race. On twelve the reading sat inside the drawing limit and the bearing ran smooth. On the remaining six the dial moved through more than the permitted run-out and the operator felt a fine grinding, the fault the account reported from its own press.

The cause is ours. The grinding marks sit in a regular pattern on the outer race of the six units and match a drift in the lapping run that left the works in the third week of October, a drift the quality log already records against the lot those six bearings came from. The marks are shallow, the cages and rollers are unmarked, and the bench confirmed the six units can be brought back inside the drawing limit by re-lapping the outer race on our own equipment. No unit is broken beyond rework, and the bench holds no like-for-like pallet to send out in place of these.

| Bench step | Finding |
| --- | --- |
| Received at the bench | 2026-11-28 |
| Units gauged | 18, every unit mounted and turned |
| Units with measurable run-out | 6 |
| Cause found | Grinding marks on the outer race, from our own lapping run |
| Rework possible in our bench | Yes; each unit can be re-lapped and re-balled |
| Like-for-like pallet held in store | none |
| Packing damaged | no |

## 5. The settlement

The accounts desk takes the count the bench booked in and prices it from the order history rather than from any current list, so the return is valued at the price the account actually paid. Eighteen bearings at EUR 96.50 each comes to EUR 1,737.00; no restocking charge is taken because the fault is ours, and no handling fee is added because the goods return to our own bench. The credit is posted against the original order line on the day the parcel was booked in, and the credit memo carries the same number as the intake sheet.

Because the store holds no like-for-like pallet and the fault can be cleared on our own bench, the six units go to the bearing bench for re-lapping rather than being broken down for material recovery, and the account keeps its credit for the full pallet.

| Settlement entry | Value |
| --- | --- |
| Unit price on the order | EUR 96.50 |
| Units booked | 18 ea |
| Credit raised | EUR 1,737.00 |
| Restocking charge | none |
| Credit memo | CM-2026-31874 |
| Ledger date | 2026-11-28 |

Footnotes: (1) Quantities are carried in ea, one bearing to a unit. (2) Dates are written as ISO calendar dates. (3) Both bands of form RS-11 are filed together and no field sits on a separate sheet.

Authorised by: H. Renard, Goods-in Desk
Date: 2026-11-30

## Appendix — Norbury Works procedure for reading a structured return intake sheet

This appendix is our own desk procedure. It fixes which band of the sheet governs a field, how the count is read, how the ground the account gave settles the return, and how the money is priced. It is written so that a clerk who has never seen the return can fill the register from the sheet alone.

N.1 Which band governs. The header band carries the reference, the account, the original order, the item, the quantity, the intake date and the currency, and governs those fields. A later band that repeats a header field restates it and does not overrule it. The intake and bench bands fill the condition of the goods and the finding on them; the reason band the coded ground; the settlement band the money.

N.2 Quantity and unit. The quantity filed is the count of units taken in at the desk, written in full, in the canonical unit of the trade, which for piece goods is ea. The quantity stands against the count that was booked and not against the quantity on the original order, and a bench step that consumes parts does not change it.

N.3 Ground and settlement. The ground recorded is the code printed in the reason band. The settlement is read from that code together with the bench finding, never from the wording of the customer's own note alone, and the two are read as a pair.

| Ground and finding on the sheet | How the return is settled |
| --- | --- |
| a material or workmanship fault of ours, clearable on our own bench, and no like-for-like unit in store | the units are worked on our own bench and the account is credited, and the return is settled as a repair |
| a material or workmanship fault of ours, with a like-for-like unit in store | the units go back to saleable stock and a replacement is despatched, and the return is settled as a replacement |
| goods the account never ordered, sent back unopened | the money is paid back and the stock returns, and the return is settled as a refund |
| goods so far gone that our bench cannot clear them and no replacement is held | the goods are broken down for material recovery and the account is still credited, and the return is settled as a scrap write-off |

N.4 Money. The credit is the count taken in multiplied by the unit price the account paid on the original order, in the currency of the account, with any restocking charge already taken off and no handling fee added. A clerk does not recompute a printed total, and does not net off a fee the sheet does not show.

N.5 Intake date. The intake date is the date the parcel was booked in at the desk, and the date the credit is posted against. Where no booking stamp is on file the intake date is left open rather than borrowed from the customer's note or the order.
"""

# --------------------------------------------------------------------------
DOC95 = r"""# Return Authorisation and Credit Amendment — Hollowbrook Instruments Ltd

File RMA-2026-82047 · returned unit PMP-DIA-1140 · Norbury Works returns desk · first issue 2026-12-01, amendment 2026-12-05

| Piece in the file | Form | Date on the piece | Why it is here |
| --- | --- | --- | --- |
| Return authorisation | RA-1, first issue | 2026-12-01 | Opens the return and fixes the credit |
| Credit amendment | CA-1, single page | 2026-12-05 | Restates the credit on the same reference |
| Customer fault note | inbound letter | 2026-11-29 | States what came back and why |
| Receiving line | cage stamp | 2026-12-02 | Records the parcel at the returns cage |

| Header entry | Entry |
| --- | --- |
| Return authorisation | RMA-2026-82047 |
| Account | Hollowbrook Instruments Ltd |
| Original sales order | SO-2026-91336 |
| Item returned | PMP-DIA-1140 |
| Quantity declared | 12 ea |
| Currency | EUR |
| Reason code | quality_defect |

## 1. One return, two credit figures

This file turns on a single return authorisation whose credit is written down twice. The first figure sits in the credit box of authorisation RMA-2026-82047, dated 2026-12-01; the second sits in credit amendment CA-1, dated 2026-12-05. Both pieces carry the same reference, so the amendment continues the same authorisation rather than opening a new one, and it is filed on top of the first issue and read with it.

The amendment was raised for one reason. When the authorisation was first written the desk priced the credit from the list price current on the day the customer note reached the office. Two days later the clerk found the customer's own copy of the order loose at the back of the folder and saw that the unit price the account had actually been billed was not the list price the desk had taken from the note. The credit was rewritten to the billed price and the amendment was filed over the first issue. The first issue is kept, and not destroyed, as the superseded first figure, so that the movement of the credit stays on record; the amendment does not backdate or erase any line the first issue printed.

No one settles this return by lifting one line from the first issue and another from the amendment. Where the two pieces agree, the line is safe either way; where they part company, only the amendment is read, and the earlier figure is dropped even where it is the larger of the two and would have suited the file better.

## 2. The account and the order

| Entry | As printed | Carried on |
| --- | --- | --- |
| Return authorisation | RMA-2026-82047 | authorisation and amendment |
| Account | Hollowbrook Instruments Ltd | authorisation and note |
| Original sales order | SO-2026-91336 | authorisation and note |
| Item returning | PMP-DIA-1140 | authorisation and note |
| Quantity declared | 12 ea | authorisation and note |
| Money of the credit | EUR | authorisation and amendment |

The sale behind the return is the account's order SO-2026-91336, raised in October against a supply agreement and delivered in the last week of November. The item is a positive-displacement metering pump with a moulded diaphragm head, supplied for the account's dosing skid. It is a standard catalogue line, the account is active, and the order reference on the authorisation agrees with the reference on the account's own fault note.

The agreement lets the account draw against a priced catalogue, and the pump was pulled against one such call-off. The price the call-off carries is the price the account was billed, and it is that billed price, not the desk's current list, that made the amendment necessary. The quantity declared is 12 ea, written the same way on the authorisation and on the note, and pumps of this kind are carried in the canonical unit ea.

## 3. What came back and why

| Return line | Entry |
| --- | --- |
| Item code on the goods | PMP-DIA-1140 |
| Cartons on the pallet | 1 carton, sealed |
| Units in the carton | 12 ea |
| Outer condition | Carton sound, no crush or water damage |
| Reason code declared | quality_defect |

The fault note says the pump heads weep at the diaphragm joint under test pressure, and the account sent the whole carton back rather than fitting any of the units. The desk coded the ground accordingly, and the code travels with the authorisation. The units came back in their original carton, sealed and dry; nothing about the packing is in doubt. The account does not ask for a replacement skid and there is no like-for-like pump head on the store shelf, which the desk recorded when it coded the return.

## 4. The two credit figures

Two credit boxes are reproduced here. The first is the box printed on authorisation RA-1; the second is the box printed on amendment CA-1. Money is in euro.

| Line on authorisation RA-1, 2026-12-01 | Amount |
| --- | --- |
| Units credited | 12 ea |
| Unit price applied | EUR 195.00 |
| Credit before allowance | EUR 2,340.00 |
| Handling allowance | EUR 0.00 |
| Credit value | EUR 2,340.00 |

| Line on amendment CA-1, 2026-12-05 | Amount |
| --- | --- |
| Units credited | 12 ea |
| Unit price applied | EUR 183.75 |
| Credit before allowance | EUR 2,205.00 |
| Handling allowance | EUR 0.00 |
| Credit value | EUR 2,205.00 |

Only the unit price separates the two boxes. The first issue priced the credit at EUR 195.00 a unit against the catalogued list price current on the day the note arrived; the amendment lifted the count of units from a mistake of the desk and then carried the price of the October call-off, which was EUR 183.75 a unit, so the credit value moved to EUR 2,205.00. The count of units did not move between the two pieces, and the amendment restates only the money. The first issue is stamped superseded across its credit box and its value is never used to settle the return.

## 5. Whether the parcel has been booked in

The receiving line for this return is the cage stamp, and the stamp is damaged. The date box on the stamp has been smudged across by a wet spill at the cage, and the digits under the smudge cannot be read on the paper that sits in the file.

| Receiving field | Entry |
| --- | --- |
| Cage stamp | [illegible] — the date is smudged across the box |
| Booking clerk initials | [unclear] |
| Parcel position | returns cage, awaiting booking |
| Credit posting | held until booking |

No other piece in this file prints a booking date for the parcel. The authorisation date, the note date and the amendment date are all present, but none of them is a receiving date, and the desk will not borrow one to fill the gap. Because the cage stamp on the only receiving piece cannot be read, the desk cannot say on what date the parcel was booked into stock, and it leaves the receiving date open rather than guess. The credit figure is settled, but the desk holds it until the cage log carries a legible booking stamp.

## 6. How the return is settled

Three things are read together before anything is posted. The credit value is taken from the governing credit box, which is the amendment once the rule in the appendix has been applied. The ground the account gave, confirmed by the bench, decides how the goods are handled: the pump heads weep under pressure and the store holds no like-for-like head, and the bench has confirmed that the moulded heads cannot be re-lapped or reseated and must be broken down for material recovery. The account is credited for the value all the same. The receiving date stays open until the cage log is legible.

## Appendix — Norbury Works returns desk standing rules

This appendix is our own desk procedure, written so that a clerk can settle a return from the pieces in the file without asking the desk a further question.

N.1 Amendment over first issue. Where an amendment and the authorisation it amends sit in one file, the amendment is the later word and governs every line it restates. A line the amendment does not restate stands as the first issue has it. Where the two pieces disagree, the amendment figure is taken and the earlier figure is dropped; the two are never averaged, and the first issue is never used to overrule the amendment, even where it carries the larger figure.

N.2 Reference and order. The reference that governs a return is the one printed on the authorisation, and the order reference is the one on the authorisation confirmed by the account's own note. A neighbouring number on a working sheet does not govern this return.

N.3 Ground and settlement. The ground recorded is the code printed on the authorisation. The settlement is read from that code together with the bench finding, never from the account's wording alone.

| Ground recorded | How the return is settled |
| --- | --- |
| a fault in the material or workmanship of a unit we supplied, clearable on our own bench, no like-for-like in store | worked on our bench and the account credited; settled as a repair |
| such a fault, with a like-for-like unit in store | stock returns and a replacement is despatched; settled as a replacement |
| goods sent that the account never ordered, returned unopened | money paid back and stock returned; settled as a refund |
| a fault so deep that our bench cannot clear it and no replacement is held | broken down for material recovery and the account credited; settled as a scrap write-off |

N.4 Quantity and unit. Piece goods are carried in the canonical unit ea, and the quantity is the count declared on the authorisation confirmed on the account's note.

N.5 Money. The credit value is the figure in the governing credit box after N.1 has been applied, in the currency printed with it, and no fee the file does not show is netted off.

N.6 Receiving date. The receiving date is the date the parcel is booked into stock, stamped on the returns cage log. Where the stamp is [illegible] and no other present page prints a booking date, the receiving date is left open and the credit is held; an authorisation date or a note date is not accepted in its place.
"""

# --------------------------------------------------------------------------
DOC96 = r"""# Customer Return Authorisation — Palewick Tool and Die Co

Authorisation RMA-2026-91062 · Southgate Depot returns desk · raised 2026-12-03 · account note filed behind

| Header entry | Entry |
| --- | --- |
| Return authorisation | RMA-2026-91062 |
| Account (customer) | Palewick Tool and Die Co |
| Account code | PT-8815 |
| Original sales order | SO-2026-50718 |
| Item returned | DRL-CB-9182 |
| Quantity declared | 40 ea |
| Reason code | not_ordered |
| Currency of the account | EUR |

## 1. Two authorisations one digit apart

The desk raised this authorisation on the same morning as a neighbouring one, and the two references differ in the last digit only. This file is RMA-2026-91062. The neighbouring authorisation is RMA-2026-91063, raised for a different account on the same run. Because both references stand side by side on the desk's day book, and because the two were opened within a minute of each other, a reader who keys on the reference alone can too easily lift the neighbouring one and carry it into this return.

The return itself is unremarkable. The account draws our solid carbide drills against a call-off, a pallet of drills arrived that the account had not ordered on that call-off at all, and the account refused the pallet at its own gate and sent it straight back. The goods are sound, never opened and still in their sealed sleeves, and the account asks for its money back rather than a different size. Everything in the file that decides the return sits on the authorisation and the account's note; the day book is only a working list, and it is the day book that carries the neighbouring reference.

## 2. The account and the order

| Entry | As printed | Carried on |
| --- | --- | --- |
| Return authorisation | RMA-2026-91062 | authorisation and account note |
| Account | Palewick Tool and Die Co | authorisation and account note |
| Original sales order | SO-2026-50718 | authorisation and account note |
| Item returning | DRL-CB-9182 | authorisation and account note |
| Quantity declared | 40 ea | authorisation and account note |
| Money of the account | EUR | authorisation |

The sale behind the return is the account's order SO-2026-50718, a call-off it placed against its frame agreement for the tool room. The item is a solid carbide twist drill, 9.8 mm, in a straight shank, supplied in sleeves of ten, and it is a standard catalogue line the account has run for years. The order reference on the authorisation and the account name agree with the account's own note, and those are the two identifiers the desk uses to tie the return to the sale.

The quantity declared is 40 ea, written the same way on the authorisation and on the note. The drills are piece goods carried in the canonical unit ea, and forty drills came back in four sealed sleeves of ten. The count is not in dispute: the pallet was refused at the account's gate and never opened, and the four sleeves were counted at our dock against the despatch record.

## 3. What came back and why

| Return line | Entry |
| --- | --- |
| Item code on the goods | DRL-CB-9182 |
| Sleeves on the pallet | 4, sealed, ten drills to a sleeve |
| Units on the pallet | 40 ea |
| Outer condition | Pallet intact, sleeves sealed, no crush |
| Reason code declared | not_ordered |

The account's note says the pallet was sent against a call-off that had been cancelled before the despatch date, and that the drills were never ordered on any live call-off at all. The desk coded the ground accordingly, and the code travels with the authorisation. The goods came back sealed in their original sleeves, and because they were never opened and never taken into the account's stores they are good stock the moment they are booked in.

## 4. The day book for that morning

The desk prints one day book each morning for every authorisation opened that day. The sheet for this morning carries four rows, and two of them are the look-alike pair.

| Day book row | Authorisation | Account | Original order |
| --- | --- | --- | --- |
| Row 1 | RMA-2026-91063 | Corran Supplies Ltd | SO-2026-50719 |
| Row 2 | RMA-2026-91062 | Palewick Tool and Die Co | SO-2026-50718 |
| Row 3 | RMA-2026-91064 | Corran Supplies Ltd | SO-2026-50719 |
| Row 4 | RMA-2026-91065 | Palewick Tool and Die Co | SO-2026-52401 |

The neighbouring authorisation RMA-2026-91063 belongs to Corran Supplies Ltd for a different order SO-2026-50719, and it has nothing to do with the drills. It differs from this return's reference by a single trailing digit and sits one row above it, and its order number differs from this return's order by a single trailing digit as well. The day book is a working list for the desk, not a source of record: it prints no account note and no goods line, so it cannot settle anything on its own.

Two rows carry the same account name, Palewick Tool and Die Co, and two rows carry the same account name Corran Supplies Ltd, which is a coincidence of the morning's traffic across two accounts. That coincidence makes the sheet a poor place to match a return, because neither the reference nor the account name is unique on it. The desk therefore matches the return to the authorisation in the file and to the account's note, and never lifts a reference from the day book.

## 5. Receiving

| Receiving field | Entry |
| --- | --- |
| Receiving stamp | booked into stock 2026-12-03 |
| Group | returned goods shelf, main store |
| Booking clerk | S. Oyelaran |
| Parcel position | main store, awaiting return to the drill rack |

Unlike an open return, this one has already been received and booked. The returns cage log carries the booking stamp for 2026-12-03, the morning the pallet was moved from the cage into the main store, and that stamped date is the receiving date for the file. The goods are sound and dry, and they are held on the returned goods shelf only until the credit is posted and the sleeves are returned to the drill rack.

## 6. How the return is settled

Two identifiers are read together. The governing reference is the one on the authorisation in this file and on the account's note, not the neighbouring reference on the day book. The ground the account gave then decides how the goods are handled: the drills were never ordered on a live call-off, so the money is paid back to the account and the sealed stock returns to the rack. The accounting desk prices the return from the order history the plant holds on the account, four sleeves at the call-off price, which comes to EUR 886.00. No restocking charge is taken, because the goods were refused at the account's gate and never used.

The receiving date is the booking date stamped on the cage log, and it is present here, so the file closes at the desk once the credit is posted. The day book stays on the desk and is not filed with the return; only the authorisation and the account's note travel in the packet.

| Settlement entry | Value |
| --- | --- |
| Unit price on the order | EUR 22.15 |
| Units booked | 40 ea |
| Credit raised | EUR 886.00 |
| Restocking charge | none |
| Credit memo | CM-2026-91062 |
| Ledger date | 2026-12-03 |

## Appendix — Southgate Depot returns desk standing rules

This appendix is our own desk procedure. It settles which of the numbers on the papers governs a return, how the ground the account gave drives the handling, and how the money is priced.

N.1 Which reference governs. The reference that governs a return is the one printed on the return authorisation for that account, confirmed by the account's own note. A day book prints one row per authorisation for the morning and is a working list only: a row whose reference differs by a single digit from this authorisation does not govern this return, and neither does a row that happens to share this return's account name or order number.

N.2 Account and order. The account and the order reference are read from the authorisation and confirmed on the account's note. Where a day book matches a return only by account name or only by order number, that match is not used, because both fields can repeat across accounts on the same morning.

N.3 Ground and settlement. The ground recorded is the code printed on the authorisation. The settlement is read from that code together with the condition of the goods, never from the account's wording alone.

| Ground recorded | How the return is settled |
| --- | --- |
| goods sent that the account never ordered, returned unopened | the money is paid back and the sealed stock returns to the rack; settled as a refund |
| goods the account ordered but that arrived as the wrong item | the ordered item is picked and despatched and no money moves; settled as a replacement |
| a fault in the material or workmanship of a unit we supplied, clearable on our bench, no like-for-like in store | worked on our bench and the account credited; settled as a repair |
| a fault so deep that our bench cannot clear it and no replacement is held | broken down for material recovery and the account credited; settled as a scrap write-off |

N.4 Quantity and unit. Piece goods are carried in the canonical unit ea, and the quantity is the count declared on the authorisation confirmed on the account's note.

N.5 Money. The credit is the count booked multiplied by the unit price the account paid on the order, in the currency of the account, with any restocking charge already taken off. Where the return is a swap of goods no credit is raised and no value is recorded.

N.6 Receiving date. The receiving date is the date the pallet is booked into stock, stamped on the returns cage log. Where the return has been booked, the stamped booking date is the receiving date; where no receiving stamp is on file, the receiving date is left open.
"""


def cell(value, source, confidence):
    return {"value": value, "source": source, "confidence": confidence}


cases = []

cases.append({
    "id": "returns-0094",
    "queue": "returns",
    "scenario_class": "clean",
    "scenario_tag": "clean_structured",
    "document": DOC94,
    "query": "Read this structured return intake sheet and report the reference, account, order, item, quantity, ground, settlement, intake date, credit and its currency.",
    "trap": "A clean structured sheet still hides the settlement, so it must be drawn from the recorded ground and the bench finding through the appendix, not from the customer's own note.",
    "references": [
        {"title": "Return merchandise authorization — Wikipedia",
         "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
         "borrowed": "The gatekeeping idea of an authorisation that opens a return and lets the seller diagnose, then refund, replace or repair the goods."},
        {"title": "Specify how to dispose of returned items — Microsoft Learn",
         "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/specify-how-to-dispose-of-returned-items",
         "borrowed": "That a reason return code and a disposition are separate, and that rework, replacement, resale and scrap are distinct outcomes for the returned unit."},
        {"title": "ISO 4217 currency codes",
         "url": "https://www.iso.org/iso-4217-currency-codes.html",
         "borrowed": "Each currency is written as a three-letter alphabetic code, so the euro is carried as EUR on the return."},
    ],
    "gold": {
        "rma_ref": cell("RTR-2026-31874", "Return intake reference | RTR-2026-31874", 0.97),
        "customer": cell("Fenwick Rail Components Ltd", "Account (customer) | Fenwick Rail Components Ltd", 0.97),
        "original_order": cell("SO-2026-70231", "| Original sales order | SO-2026-70231 |", 0.97),
        "item_sku": cell("BRG-TAP-22315", "| Item returned | BRG-TAP-22315 |", 0.97),
        "quantity": cell(18, "Quantity taken in | 18 ea", 0.97),
        "reason": cell("quality_defect", "Reason code recorded | quality_defect", 0.85),
        "disposition": cell("repair", "the units are worked on our own bench and the account is credited, and the return is settled as a repair", 0.85),
        "received_date": cell("2026-11-28", "| Intake date | 2026-11-28 |", 0.97),
        "credit_amount": cell(1737.0, "Credit raised | EUR 1,737.00", 0.97),
        "currency": cell("EUR", "| Currency of the account | EUR |", 0.97),
    },
})

cases.append({
    "id": "returns-0095",
    "queue": "returns",
    "scenario_class": "compound",
    "scenario_tag": "compound",
    "document": DOC95,
    "query": "Which credit figure and ground should we carry for return RMA-2026-82047, and on what date was the parcel booked in?",
    "trap": "A credit amendment supersedes the first issue figure while the only receiving stamp is illegible, so the governing value and a null receiving date must both be settled from the appendix.",
    "references": [
        {"title": "Return merchandise authorization — Wikipedia",
         "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
         "borrowed": "That an authorisation is a gatekeeping point at which the seller diagnoses the returned product and agrees a refund, a replacement or a repair."},
        {"title": "Specify how to dispose of returned items — Microsoft Learn",
         "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/specify-how-to-dispose-of-returned-items",
         "borrowed": "That a disposition action can both scrap an unrecoverable unit and credit the customer for it, so a write-off still carries money."},
        {"title": "GS1 returnable assets and returns processing",
         "url": "https://www.gs1.org/standards/returnable-assets",
         "borrowed": "That a return is filed under a single reference which carries the original order and the article returned, and the quantity taken in."},
    ],
    "gold": {
        "rma_ref": cell("RMA-2026-82047", "| Return authorisation | RMA-2026-82047 |", 0.97),
        "customer": cell("Hollowbrook Instruments Ltd", "| Account | Hollowbrook Instruments Ltd |", 0.97),
        "original_order": cell("SO-2026-91336", "| Original sales order | SO-2026-91336 |", 0.97),
        "item_sku": cell("PMP-DIA-1140", "| Item returned | PMP-DIA-1140 |", 0.97),
        "quantity": cell(12, "Quantity declared | 12 ea", 0.97),
        "reason": cell("quality_defect", "Reason code | quality_defect", 0.85),
        "disposition": cell("scrap", "broken down for material recovery and the account credited; settled as a scrap write-off", 0.85),
        "received_date": cell(None, "the cage stamp is smudged and no readable booking date appears on any page of the file", 0.05),
        "credit_amount": cell(2205.0, "Credit value | EUR 2,205.00", 0.97),
        "currency": cell("EUR", "| Currency | EUR |", 0.97),
    },
})

cases.append({
    "id": "returns-0096",
    "queue": "returns",
    "scenario_class": "controlled",
    "scenario_tag": "adjacent_digit",
    "document": DOC96,
    "query": "Which authorisation and order govern the return of the carbide drills, and how is that return settled?",
    "trap": "A neighbouring authorisation and order, each a single digit away, sit on the morning day book while the authorisation and the account note govern the return.",
    "references": [
        {"title": "Return merchandise authorization — Wikipedia",
         "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
         "borrowed": "That an RMA number opens the reverse-logistics cycle and is the point at which buyer and seller agree a refund, a replacement or a repair."},
        {"title": "ISO 10002:2018 — complaints handling",
         "url": "https://www.iso.org/standard/71580.html",
         "borrowed": "That a return records the ground the customer gave and the outcome the organisation decided, and the ground is never rewritten to fit the outcome."},
        {"title": "Specify how to dispose of returned items — Microsoft Learn",
         "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/specify-how-to-dispose-of-returned-items",
         "borrowed": "That a reason return code and a disposition are chosen together, and that a credit action returns the item to inventory while refunding the customer."},
    ],
    "gold": {
        "rma_ref": cell("RMA-2026-91062", "| Return authorisation | RMA-2026-91062 |", 0.97),
        "customer": cell("Palewick Tool and Die Co", "| Account (customer) | Palewick Tool and Die Co |", 0.97),
        "original_order": cell("SO-2026-50718", "| Original sales order | SO-2026-50718 |", 0.75),
        "item_sku": cell("DRL-CB-9182", "| Item returned | DRL-CB-9182 |", 0.97),
        "quantity": cell(40, "Quantity declared | 40 ea", 0.97),
        "reason": cell("not_ordered", "Reason code | not_ordered", 0.85),
        "disposition": cell("refund", "the money is paid back and the sealed stock returns to the rack; settled as a refund", 0.85),
        "received_date": cell("2026-12-03", "booked into stock 2026-12-03", 0.97),
        "credit_amount": cell(886.0, "Credit raised | EUR 886.00", 0.97),
        "currency": cell("EUR", "| Currency of the account | EUR |", 0.97),
    },
})

os.makedirs(OUT, exist_ok=True)
for c in cases:
    p = os.path.join(OUT, c["id"] + ".json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(c, fh, ensure_ascii=False, indent=1)
    wc = len(c["document"].split())
    print(c["id"], "words", wc, "->", p)
