#!/usr/bin/env python3
"""Batch 75: returns-0076 missing_page, returns-0077 superseded_revision,
returns-0078 wrong_part_number. Builds the JSON files directly."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

DOC_76 = '''# Return Authorisation — RMA-2026-4471KQ — Thornbury Ceramics Ltd

Page 1 of 4 | Form TC-RTN-11, issue 5, current from 2026-02 | Written up at the returns counter of Thornbury Ceramics Ltd, Kiln Road, Stoke-on-Trent, for the account named below

| Header field | What the sheet prints |
| --- | --- |
| Return authorisation number | RMA-2026-4471KQ |
| Account (customer) | Ravenscar Interiors Ltd |
| Original sales order | SO-2026-51823 |
| Article to be returned | SKU-CW1187 |
| Units authorised for return | 24 |
| Day the goods reached our yard | 2026-10-06 |
| Settlement currency | GBP |
| Set as printed | four pages, numbered page 1 of 4 through page 4 of 4 |
| Sheets in this folder | page 1 of 4, page 2 of 4 and page 4 of 4; the sheet numbered page 3 of 4 is not here |

## 1. The account, the order and the article

Thornbury Ceramics glazes pressed wall tiles at one works and sells them to the contract trade. Ravenscar Interiors Ltd is a shop-fitting and tiling contractor that takes our field tiles for hotel and restaurant schemes. This file covers one return, from one account, against one order line. It is tied to the order named in the header and settles nothing beyond the article and the count printed above, so the counter files it under the authorisation number alone.

The article is a hand-glazed square field tile, 100 mm by 100 mm, packed twelve to a box and catalogued as SKU-CW1187. The account bought against the order shown and had the boxes delivered in the first week of October. The count authorised, twenty-four units, is two boxes, the whole of what the account had left unlaid from that order line. The article is named by its catalogue reference rather than a trade name, so a later reader does not have to interpret a product description to know what came back, and the same reference is used when the case is priced and the credit written up.

## 2. What the sheet numbered page 2 of 4 records

| Entry on page 2 of 4 | As the sheet prints it |
| --- | --- |
| Ground the account stated | a glaze fault across the batch |
| Units the account set aside | 24 |
| Yard condition noted when the boxes were opened | the glaze has crazed and lifted in patches; the tile body underneath is sound |
| What the account asked for | a like-for-like box exchange |
| Inspector who opened the boxes | (signed) H. Mowbray, yard inspection |
| Day the boxes were opened | 2026-10-07 |

The account's ground is a fault it found on opening, not a claim that the boxes were crushed on the road and not a claim that the delivery ran past the promised day. The yard inspector agrees the glaze crazed, and adds the detail the account could not: the pressed body beneath the glaze is unbroken. Nothing on the sheet says the tiles were mis-picked or sent against the wrong order, and nothing says they arrived after the window the account was promised, so the two grounds the counter does not use here are ruled out by the sheet itself.

The account asked for a box exchange. That request is recorded on the same sheet, but it is not the works' ruling on what becomes of the goods; the request is one input to the handling and the yard condition the other. A clerk reading only the request would send fresh boxes at once; a clerk reading only the yard condition would book the goods to the finishing shop. Reading both together, as the appendix requires, fixes the handling this file records.

## 3. The sheet numbered page 3 of 4 is not in this folder

The set ran to four sheets when the counter printed it. Page 3 of 4 carried the money: the price of a single tile, the price of the two boxes, the restocking figure, and the total credit. That sheet is absent from the folder. The counter searched the folder, the counter tray and the scanner queue on the morning the shortfall was noticed, and has not found the sheet or a copy of it.

Every other sheet is present and legible. Because the money appears nowhere else in the set, and no figure for the credit can be read from the sheets that are here, the credit is left undecided. The counter does not estimate it from a neighbouring order, does not take a price off the current tariff card, and does not accept a figure the account offers by telephone. The case is filed with the credit undetermined, and a note names which sheet carried it, so the figure can be added later as a supplement without disturbing any field the surviving sheets already settle.

| Sheet number | In this folder | What the sheet carried |
| --- | --- | --- |
| page 1 of 4 | yes | header, account, order, article, count, receipt date, currency |
| page 2 of 4 | yes | the account's ground, the yard condition, the account's request |
| page 3 of 4 | no | the money: tile price, box price, restocking figure, total credit |
| page 4 of 4 | yes | this works' procedure, printed at the foot of the set |

A sheet that is missing is not the same as a sheet that was never printed. The counter knows the set was four sheets because the surviving sheets read page 1 of 4, page 2 of 4 and page 4 of 4, and page 4 of 4 continues the text of page 2 of 4 across the gap; reconstructing what page 3 of 4 carried is therefore a matter of identifying the one page that breaks the run, not of guessing whether a page existed.

## 4. The yard's stamp and the lane the boxes went to

| Yard entry | What the yard wrote |
| --- | --- |
| Boxes opened | 2 |
| Day the boxes were booked in | 2026-10-06 |
| Booked in by | (signed) H. Mowbray, yard inspection |
| Lane the goods were put in | the re-glaze lane, not the saleable rack |
| Whether the body was checked | the body is sound; only the glaze failed |

The stamp on the surviving sheets records that the two boxes came back on the sixth of October and were signed in the same day. The yard put them in the re-glaze lane because the glaze is the only part that failed and the body is sound. Goods in the re-glaze lane are ours to work on; they are not returned to the saleable rack until the finishing shop has put the glaze right and the inspector has passed them again. Goods the yard judges beyond saving go instead to the waste bay, and the file would say so; this file does not.

## 5. What this file can settle and what it cannot

The account, the order, the article, the count and the day the goods came back are all read from the surviving sheets and are settled. The ground follows from the account's own words on page 2 of 4. The handling follows from the ground and the yard condition together, under the works' rule set out in the appendix. Only the credit is undecided, and for one reason the folder itself shows: the sheet that would have carried it is not present.

| Field the counter will file | Settled or not |
| --- | --- |
| account, order, article, count, receipt date, currency | settled from the surviving sheets |
| ground recorded | settled from the account's words on page 2 of 4 |
| handling recorded | settled from the ground and the yard condition |
| credit | undecided; the sheet that carried it is absent |

A clerk is sometimes tempted to close the money by re-pricing the return at today's rates. The works does not allow that, because a credit is a statement about the order that was placed, not about the price list in force on the day the counter happens to read the file. The undetermined record is kept until the sheet that carried the figure is found, or until the counter prints the set again and the figure can be read from the fresh copy.

## Appendix — this works' rule for reading a return

A.1 Reading a set with a sheet missing. The counter reads the sheets that are present and files every field they carry. A field whose only home was a sheet that is not in the folder is recorded as undetermined, and the record names the sheet that carried it. The counter never fills such a field from memory, from a current price list, from a similar order, or from a figure the account offers over the telephone. When the sheet is found, or the set is printed again, the field is added as a supplement, and the undetermined record is kept beside it.

A.2 The ground the account stated. The ground recorded is the plain description the account gave on page 2 of 4, read against the list below. The counter does not upgrade a glaze complaint into a road claim, and does not record a fault the account never mentioned merely because the yard found one. Where the account states no ground at all, the ground is recorded as undetermined and the handling is left open with it.

| What page 2 of 4 says the account stated | Ground recorded |
| --- | --- |
| a glaze fault across the batch | a finishing fault found on opening |
| a box crushed in transit, tile broken inside | damage on the way to the account |
| boxes that came after the promised day | delivery after the promised day |
| tiles of a pattern the account never ordered | the wrong article supplied |
| boxes the account cannot match to any order | goods sent without an order |

A.3 The handling recorded. The handling is the one line of the list below whose two conditions both hold: the ground recorded, and the yard condition read together with the account's request. Where two lines seem to fit, the yard condition decides, because the yard has the goods in front of it and the counter does not.

| Ground and yard condition | Handling recorded |
| --- | --- |
| a finishing fault, body sound, the finish put right in our shop | the units are put right and return to the rack |
| a finishing fault the shop cannot put right | a fresh box goes to the account |
| a finishing fault, nothing saleable, the account wants its money | the account is paid for the goods |
| damage on the way, goods past saving | the goods are written off |
| the wrong article, goods sound and saleable | the account is paid for the goods |

A.4 Money and currency. The credit filed is the total the settlement sheet prints, already net of the restocking figure the sheet shows; the counter does not recompute a total the sheet prints, and it does not merge two sheets into one total. The currency filed is the currency the money box shows, written as the three-letter ISO 4217 code, and the works does not convert between currencies. Goods worked back to the rack are booked to the same bin they left; goods written off go to the waste bay and are reported on the daily losses sheet.

A.5 Dates and counts. Days are written one way only, year first, so the sixth of October 2026 is written 2026-10-06 and no other way. Tiles are counted singly; two boxes of twelve are counted as twenty-four units and never as boxes alone. The count authorised is the count on the governing sheet and not the count the yard happened to open.
'''

DOC_77 = '''# Return Authorisation — RMA-2026-6035WP — Cawdor Pump & Valve Ltd

Sheet 1 of 1, revision B | Form CPV-RMA-09, issue 4 | Struck at the returns office of Cawdor Pump & Valve Ltd, Forge Bank, Sheffield, for the account named below

| Header field | What this sheet prints |
| --- | --- |
| Return authorisation number | RMA-2026-6035WP |
| Account (customer) | Pentridge Marine Services Ltd |
| Original sales order | SO-2026-77240 |
| Article to be returned | SKU-PMP220 |
| Revision of this sheet | revision B, issued 2026-09-02 |
| Revision kept as history | revision A, issued 2026-08-19, superseded |
| Units authorised on this sheet | 11 |
| Day the goods came back | 2026-09-05 |
| Settlement currency | EUR |
| Sheets in the folder | revision A and revision B of one authorisation |

## 1. The account and the order

Cawdor Pump & Valve makes small cast-iron seawater pumps and their spares for the marine trade. Pentridge Marine Services maintains harbour craft and buys the pump as a spare part rather than as original equipment. This file concerns one return, from one account, against the order shown. The authorisation was struck twice: once when the account first telephoned to report the fault, and again after the account's store had finished checking the whole shelf of pumps that had come from that one order, so that the count on the sheet would match what the store had actually set aside.

The account is named on both sheets in the same way, and the order and the article are likewise the same on both. The return is tied to a single order line, and the counter files it under the authorisation number; it does not split the return into two cases merely because two sheets exist, and it does not raise a second number for the five pumps that were added to the count on the later sheet.

## 2. Why the folder holds two sheets

The counter opened the authorisation on the day the account first reported the fault and issued it as revision A. The account's store then finished checking the rest of the pumps on the shelf, found five more with the same fault, and asked the counter to raise the count. The counter struck the same authorisation again as revision B, on a later date, and marked the first sheet as no longer in force. Both sheets carry the same authorisation number, the same account, the same order and the same article; only the count and the money that follows from it differ between them.

| What sits on both sheets | Revision A (history) | Revision B (in force) |
| --- | --- | --- |
| Return authorisation number | RMA-2026-6035WP | RMA-2026-6035WP |
| Account | Pentridge Marine Services Ltd | Pentridge Marine Services Ltd |
| Original sales order | SO-2026-77240 | SO-2026-77240 |
| Article | SKU-PMP220 | SKU-PMP220 |
| Date the sheet was issued | 2026-08-19 | 2026-09-02 |
| Stamp across the sheet | Superseded by the revision of 2026-09-02 | In force |
| Units authorised | 6 | 11 |
| Credit for the returned units | EUR 1,116.00 | EUR 2,046.00 |

Revision A authorised six pumps and struck a credit of EUR 1,116.00. Revision B authorises eleven pumps and strikes a credit of EUR 2,046.00, because five more pumps from the same shelf were found to carry the same fault after the first sheet was issued. Neither sheet treats the other as a second return: the later sheet replaces the earlier one, and the counter does not add the two counts or the two credits together. The earlier sheet is kept in the folder only so that a later reader can see that the count grew after the account's store had finished checking the shelf.

## 3. The figures that moved

| Money line | Revision B (in force) | Revision A (history) |
| --- | --- | --- |
| Units authorised | 11 | 6 |
| Price used for the credit | the price on the order line for this article | the price on the order line for this article |
| Restocking figure | none charged on a fault of our making | none charged on a fault of our making |
| Total credit | EUR 2,046.00 | EUR 1,116.00 |

The two sheets disagree on the count, and the credit follows the count, so they disagree on the money as well. The account, the order, the article, the fault and the currency are shared between the two sheets and cannot be confused; the only lines the counter has to settle are the count and the figure that follows from it. Adding the two credits would pay the account for six pumps twice over, and preferring the earlier figure would leave five faulty pumps uncredited, so neither shortcut is allowed. The counter reads the count from the governing sheet and works the credit from that count alone.

## 4. What the account reported and what the dock found

| Entry | As recorded |
| --- | --- |
| Ground the account stated | a thread burr left in the port threads |
| Units the account set aside | 11 |
| Dock condition on receipt | the burrs can be dressed off at the bench; the castings and threads are otherwise sound |
| What the account asked for | a fresh pump of the same pattern |
| Inspector | (signed) J. Fenwick, goods-in |

The account's ground is a machining fault it found while fitting the pumps: the thread burr stopped the union nut seating squarely against the port. The dock inspector opened every unit in turn and confirms the burr, but adds the detail the account could not, namely that the burrs will come off at the bench and that the castings and the threads beneath are sound. The account asked for a fresh pump rather than its money back, because it had already pulled the unit from the craft and wanted a working spare in the locker before the next tide.

The fault is a machining fault and not a casting fault. A burr is raised metal left by the second-operation lathe and is confined to the thread; porosity, by contrast, runs through the wall of the casting and cannot be dressed off. The dock inspector's note names the first and rules out the second, so the file is not one of the casting-flaw cases at all, and the recovery the bench can make is the recovery the handling is built on.

## 5. The dock stamp and the return window

| Dock entry | What the dock wrote |
| --- | --- |
| Day the units came back | 2026-09-05 |
| Booked in by | (signed) J. Fenwick, goods-in |
| Units the dock counted | 11 |
| Lane the units went to | the bench lane |
| Window closes | 2026-09-30 |

The stamp records that the eleven pumps came back on 2026-09-05 and were counted in the same day. The units went to the bench lane rather than the saleable rack, because the burrs have not been dressed off yet. A unit in the bench lane is ours to work on and is not put back on the rack until the thread has been dressed and the inspector has passed it. The return window on the governing sheet closes on 2026-09-30, and the goods came back inside it.

## Appendix — how this works reads two sheets of one authorisation

A.1 Which sheet governs. Where a folder holds two revisions of one authorisation, the sheet with the later issue date governs and the earlier sheet is history only. The counter reads every line from the governing sheet, and it does not add the two revisions together, does not prefer the smaller figure because it is the one the account first agreed, and does not treat the two sheets as two returns. A sheet stamped superseded, or otherwise marked as replaced by a later sheet, is read as history and nothing else. Where only the earlier sheet survives in the folder, that sheet governs, because it is the only revision the counter can read at all.

A.2 The count. The count filed is the number of units the governing sheet authorises for return, not the count on the earlier sheet and not the number the dock counted if that differs. A later sheet that raises the count is read as replacing the earlier count outright, never as adding to it.

A.3 The ground and the handling. The ground recorded is the plain description of the fault the account gave, read against the list below. The handling is decided from the ground and the dock condition together, and the account's request decides only where the dock condition leaves the goods saleable.

| Ground and dock condition | Handling recorded |
| --- | --- |
| a machining fault, burrs dressed off at the bench, units saleable | a fresh unit goes to the account |
| a machining fault the bench cannot put right | a fresh unit goes to the account |
| a casting flaw that cannot be recovered | the goods are written off |
| a fault the shop can restore and the account wants the unit back | the unit is put right and sent home |
| the wrong variant, unit sound | the account is paid for the goods |

A.4 The money. The credit filed is the total the governing sheet prints, net of any restocking figure that sheet shows. The counter does not recompute a total the sheet prints and does not merge the two sheets into one total. The currency filed is the currency of the credit box, written as the three-letter ISO 4217 code, and the works does not convert between currencies.

A.5 Dates and counts. Every day is written year first and in one form only; the second of September 2026 is 2026-09-02 and is written no other way. Units are counted singly and the count is written in full, not in words, and not in boxes or packs.
'''

DOC_78 = '''# Return Material Advice — RMA-2026-5518RT — Wrenfield Fasteners Ltd

Sheet 1 of 2 | Form WF-RMA-22, issue 6 | Struck at the returns desk of Wrenfield Fasteners Ltd, Brightside Works, Sheffield, for the account named below

| Header field | What the sheet prints |
| --- | --- |
| Return authorisation number | RMA-2026-5518RT |
| Account (customer) | Marlowe Kitchen Systems Ltd |
| Original sales order | SO-2026-64017 |
| Article code keyed at intake | WF-3381-A |
| Units authorised for return | 400 |
| Day the request was taken | 2026-11-04 |
| Window for the return | closes 2026-12-04 |
| Settlement currency | GBP |
| Sheets in the set | sheet 1 of 2 and sheet 2 of 2 |

## 1. The account and the request

Wrenfield Fasteners draws and threads stainless steel fasteners at one works and sells them to cabinet and shop-fitting manufacturers. Marlowe Kitchen Systems Ltd builds commercial kitchen units and takes our set screws by the thousand. This file covers one return, from one account, against one order line. The request was taken by telephone, and the desk keyed the authorisation while the account's buyer was still on the line, so the header was completed from what the buyer said rather than from anything the desk could read for itself.

The article on the order is a stainless hex set screw, M8 by 30 mm, in the A4 grade the account asked for. The count authorised, four hundred units, is four cartons of one hundred and is the whole of the quantity the account set aside from that order line. The account raised no complaint about the strength of the screws or about the threads, so the file is not a fault case and does not go near the fault bench; it is a case about which article the account actually holds.

## 2. The pre-collection check and the code on the pack

A pre-collection check was made by the carrier's clerk with the account's storeman standing beside the pallet. The cartons were opened in front of both parties, the factory tape was photographed where it had been cut, and the code printed on the pack label was transcribed character by character. The carrier's clerk confirmed that the cartons had not been opened before that check, that the packs showed no handling marks, and that the four cartons each held one hundred unsorted screws in their original moulded trays.

| Entry at the check | As read |
| --- | --- |
| Code printed on the pack label | WF-3381-B |
| Description on the pack label | A4 stainless hex set screw, M8 × 30 |
| Units in the cartons | 400 |
| Condition of the packs | sealed, factory tape unbroken |
| Clerk who read the label | (signed) R. Palgrave, carrier's clerk |

The code keyed into the header at intake and the code read off the pack at the check both describe a hex set screw of the same size and grade of steel; they part company only in the final character. The code keyed at intake came from the account's spoken description and is the weaker of the two readings, because a clerk on the telephone may mishear a variant suffix or take the wrong row from the tray of variants on the wall. The code read off the pack was transcribed character by character with the goods in front of the clerk, and it travels home beside the goods.

## 3. Line authorised for return

| Line | Code read from the pack | Description | Quantity | Unit of measure | Pack condition |
| --- | --- | --- | --- | --- | --- |
| 1 | WF-3381-B | A4 stainless hex set screw, M8 × 30 | 400 | ea | sealed, factory tape intact |

Only one line is authorised on this form. The variant suffix on the pack label does not match the suffix keyed into the header field, and the two codes differ in a single position. The count of four hundred matches the count on the account's original order line for this fastener. The description in the middle column is copied from the works catalogue so that the dock can recognise the item, and it reads the same for both variants, because only the last character of the code tells the two apart on the shelf.

The two codes are close enough that a reader who glances at them can take one for the other. The works keeps them in neighbouring bins under a rule that two codes one character apart must never be merged, so the identity of the article is settled by reading the label and not by reading the header, and by writing the four hundred units against the code that is actually on the packs.

## 4. The receiving block and the money

| Receiving entry | What the dock wrote |
| --- | --- |
| Received at the returns dock | 2026-11-19 |
| Received by | (signed) T. Naylor, goods-in |
| Cartons received | 4 |
| Seal check | intact on all four cartons |
| Credit to account | GBP 1432.00 |

The stamp records that the four cartons came back on 2026-11-19 and were signed in the same day. The account asked, on the reverse of the sheet, that its money be returned against the original invoice rather than that a fresh parcel be sent; it had already bought the variant it needed from another supplier to keep its kitchen line running. The dock checked the packs against the order line, found them sound and saleable, and put them into the saleable rack under the code that is actually on the packs.

## 5. Notes the desk passed to the dock

The desk has written three notes on the foot of the second sheet. First, the goods are to be received against the authorisation number and the sales order together, and not against the account's own reference alone, because the account's reference is not unique across its sites. Second, the receiving clerk is to compare the code on the pack label with the code on the order line and, where the two differ by one character, to record both readings and let the desk correct the header afterwards. Third, the clerk is to keep the goods in the identity-check lane and not the fault lane, because nothing in the account's request points to a fault and the works does not test goods that are merely the wrong variant.

## Appendix — how this desk reads a return that carries two codes

A.1 Which code governs when two appear. Two codes can sit on one advice. The header field, which the clerk types while the account is on the telephone, is the weaker of the two, because a clerk may mishear a variant suffix or take the wrong row from the variant list. The code in the line authorised for return is read from the pack label during the pre-collection check, is transcribed character by character, and travels home beside the goods. Where the two codes differ by one or two characters, the code read from the pack governs, and the desk corrects the header afterwards. The desk does not raise a second authorisation for a suffix that was merely keyed wrong.

A.2 The article and the count. The article filed is the code printed on the pack, and the count filed is the number of units on the order line that the packs match, not the number keyed into the header. The description is copied from the catalogue so that the dock can recognise the item; it never overrides the code.

A.3 The ground the account stated. The ground recorded is the plain description the account gave, read against the list below. The desk does not turn a wrong-variant complaint into a fault claim, and it does not record a fault the account never mentioned merely because a pack looks worn.

| What the account stated | Ground recorded |
| --- | --- |
| the packs carry a variant the order does not name | the wrong article supplied |
| the screws snapped during fitting | a fault in the goods |
| the parcel came after the promised day | delivery after the promised day |
| cartons the account cannot match to any order | goods sent without an order |
| the packing was crushed and the screws loose | damage on the way to the account |

A.4 The handling recorded. The handling is the one line of the list below whose two conditions both hold: the ground recorded, and the condition of the goods as the dock found them.

| Ground and goods condition | Handling recorded |
| --- | --- |
| the wrong article, goods sound and saleable, the account wants its money | the account is paid for the goods |
| the wrong article, goods sound and saleable, the account wants the right article | a fresh parcel goes to the account |
| a fault in the goods, the fault put right on the bench | the units are put right and return to the rack |
| a fault in the goods, beyond saving | the goods are written off |
| damage on the way, goods past saving | the goods are written off |

A.5 Money and currency. The credit filed is the total the receiving block prints, net of any restocking figure the sheet shows; the desk does not recompute a total the sheet prints. The currency filed is the currency of the money box, written as the three-letter ISO 4217 code, and the works does not convert between currencies. Goods that come back to the rack are booked to the bin their code owns, and under no circumstances to the bin of the code keyed wrongly at intake.

A.6 Dates and counts. Every day is written year first and in one form only; the nineteenth of November 2026 is 2026-11-19 and is written no other way. Fasteners are counted singly; four cartons of one hundred are counted as four hundred units and never as cartons alone.
'''

CASE_76 = {
    "id": "returns-0076",
    "queue": "returns",
    "scenario_class": "real_fault",
    "scenario_tag": "missing_page",
    "document": DOC_76,
    "query": "Read this four-sheet return packet and give me the account, order, article, count, ground, handling, receipt date and currency, noting that one sheet of the set is missing.",
    "trap": "The sheet numbered page 3 of 4, which carried the whole money computation, is absent from the folder, so the credit cannot be read while every other field still can.",
    "references": [
        {
            "title": "Wikipedia — Pagination",
            "url": "https://en.wikipedia.org/wiki/Pagination",
            "borrowed": "How a printed set is numbered page x of y, and how a leaf that is absent from a numbered set is recognised by the gap it leaves in the run.",
        },
        {
            "title": "Wikipedia — Return merchandise authorization",
            "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
            "borrowed": "How an authorisation ties a returned article to its original order and carries both the credit for the goods and the fate the plant decides for them.",
        },
        {
            "title": "Microsoft Learn — Disposition and return reason codes",
            "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/disposition-and-return-reason-codes",
            "borrowed": "That the reason a customer gives and the disposition the plant records are separate codes, so neither is silently rewritten to match the other.",
        },
    ],
    "gold": {
        "rma_ref": {"value": "RMA-2026-4471KQ",
                    "source": "Return authorisation number | RMA-2026-4471KQ", "confidence": 0.97},
        "customer": {"value": "Ravenscar Interiors Ltd",
                     "source": "Account (customer) | Ravenscar Interiors Ltd", "confidence": 0.97},
        "original_order": {"value": "SO-2026-51823",
                           "source": "Original sales order | SO-2026-51823", "confidence": 0.97},
        "item_sku": {"value": "SKU-CW1187",
                     "source": "Article to be returned | SKU-CW1187", "confidence": 0.97},
        "quantity": {"value": 24,
                     "source": "Units authorised for return | 24", "confidence": 0.97},
        "reason": {"value": "quality_defect",
                   "source": "Ground the account stated | a glaze fault across the batch", "confidence": 0.85},
        "disposition": {"value": "repair",
                        "source": "the units are put right and return to the rack", "confidence": 0.85},
        "received_date": {"value": "2026-10-06",
                          "source": "Day the goods reached our yard | 2026-10-06", "confidence": 0.97},
        "credit_amount": {"value": None,
                          "source": "the sheet numbered page 3 of 4 carried the whole money computation and is not in this folder",
                          "confidence": 0.05},
        "currency": {"value": "GBP",
                     "source": "Settlement currency | GBP", "confidence": 0.97},
    },
}

CASE_77 = {
    "id": "returns-0077",
    "queue": "returns",
    "scenario_class": "real_fault",
    "scenario_tag": "superseded_revision",
    "document": DOC_77,
    "query": "Please file this return authorisation and give me the account, order, article, count, fault, handling, money to be credited and currency, reading both revisions of the sheet in the folder.",
    "trap": "The folder holds revision A and revision B of one authorisation, the earlier sheet is stamped superseded and carries a stale count and credit, and only the appendix says the later sheet governs.",
    "references": [
        {
            "title": "Wikipedia — Revision control",
            "url": "https://en.wikipedia.org/wiki/Revision_control",
            "borrowed": "How a controlled document keeps an earlier revision as history while exactly one current revision governs, and how a superseded revision is marked so it is not read again.",
        },
        {
            "title": "Wikipedia — Return merchandise authorization",
            "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
            "borrowed": "How a return authorisation is struck against a single original order and carries the count, the credit and the remedy the plant agrees for the returned goods.",
        },
        {
            "title": "Microsoft Learn — Disposition and return reason codes",
            "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/disposition-and-return-reason-codes",
            "borrowed": "That scrapping, replacing, repairing and crediting are distinct dispositions, chosen from the evidence rather than transcribed with the return reason.",
        },
    ],
    "gold": {
        "rma_ref": {"value": "RMA-2026-6035WP",
                    "source": "Return authorisation number | RMA-2026-6035WP", "confidence": 0.97},
        "customer": {"value": "Pentridge Marine Services Ltd",
                     "source": "Account (customer) | Pentridge Marine Services Ltd", "confidence": 0.97},
        "original_order": {"value": "SO-2026-77240",
                           "source": "Original sales order | SO-2026-77240", "confidence": 0.97},
        "item_sku": {"value": "SKU-PMP220",
                     "source": "Article to be returned | SKU-PMP220", "confidence": 0.97},
        "quantity": {"value": 11,
                     "source": "Units authorised on this sheet | 11", "confidence": 0.85},
        "reason": {"value": "quality_defect",
                   "source": "Ground the account stated | a thread burr left in the port threads", "confidence": 0.85},
        "disposition": {"value": "replace",
                        "source": "a fresh unit goes to the account", "confidence": 0.85},
        "received_date": {"value": "2026-09-05",
                          "source": "Day the goods came back | 2026-09-05", "confidence": 0.97},
        "credit_amount": {"value": 2046.0,
                          "source": "Total credit | EUR 2,046.00", "confidence": 0.85},
        "currency": {"value": "EUR",
                     "source": "Settlement currency | EUR", "confidence": 0.97},
    },
}

CASE_78 = {
    "id": "returns-0078",
    "queue": "returns",
    "scenario_class": "real_fault",
    "scenario_tag": "wrong_part_number",
    "document": DOC_78,
    "query": "Which article code should we book on return advice RMA-2026-5518RT when the code keyed into the header and the code on the pack label disagree, and what handling does the works record?",
    "trap": "The header keys article code WF-3381-A while the pack label reads WF-3381-B, a single character apart, and only the appendix says which of the two governs and how the goods are handled.",
    "references": [
        {
            "title": "Wikipedia — Part number",
            "url": "https://en.wikipedia.org/wiki/Part_number",
            "borrowed": "How a manufacturer part number carries a variant suffix, so that two numbers differing in one character name two different articles that must not be merged.",
        },
        {
            "title": "Wikipedia — Return merchandise authorization",
            "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
            "borrowed": "How an authorisation ties a returned article to its original order and stands as the record the desk works from when goods come back.",
        },
        {
            "title": "Microsoft Learn — Disposition and return reason codes",
            "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/disposition-and-return-reason-codes",
            "borrowed": "That a wrong-item return is described by its own reason code and settled by a disposition chosen from the condition of the goods, not copied from the reason.",
        },
    ],
    "gold": {
        "rma_ref": {"value": "RMA-2026-5518RT",
                    "source": "Return authorisation number | RMA-2026-5518RT", "confidence": 0.97},
        "customer": {"value": "Marlowe Kitchen Systems Ltd",
                     "source": "Account (customer) | Marlowe Kitchen Systems Ltd", "confidence": 0.97},
        "original_order": {"value": "SO-2026-64017",
                           "source": "Original sales order | SO-2026-64017", "confidence": 0.97},
        "item_sku": {"value": "WF-3381-B",
                     "source": "Code printed on the pack label | WF-3381-B", "confidence": 0.75},
        "quantity": {"value": 400,
                     "source": "Units authorised for return | 400", "confidence": 0.97},
        "reason": {"value": "wrong_item",
                   "source": "the packs carry a variant the order does not name | the wrong article supplied", "confidence": 0.85},
        "disposition": {"value": "refund",
                        "source": "the account is paid for the goods", "confidence": 0.85},
        "received_date": {"value": "2026-11-19",
                          "source": "Received at the returns dock | 2026-11-19", "confidence": 0.97},
        "credit_amount": {"value": 1432.0,
                          "source": "Credit to account | GBP 1432.00", "confidence": 0.97},
        "currency": {"value": "GBP",
                     "source": "Credit to account | GBP 1432.00", "confidence": 0.97},
    },
}

for case in (CASE_76, CASE_77, CASE_78):
    path = os.path.join(OUT, case["id"] + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(case, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("wrote", path, len(case["document"].split()), "words")
