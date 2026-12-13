#!/usr/bin/env python3
"""Batch 71 training cases: returns-0064, returns-0065, returns-0066."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

DOC64 = """# Vendor return file — RA-2026-55703 (Aldergrove Metalcraft Ltd)

Page 1 of 3 | Return-to-vendor form RTV-07 issue 4 (2026-08) | Raised at the goods-in office, Aldergrove works, on 2026-12-02

| File item | Entry on this page |
| --- | --- |
| Return authorisation | RA-2026-55703 |
| Reissued credit note | CN-2026-1884 |
| Account named | Pennine Rail Supplies Ltd |
| Original sales order | SO-2026-90218 |
| Article returned | SKU-7781-RC |
| Quantity returned | 90 pc |
| Date received | 2026-11-30 |
| Currency | GBP |
| Note on this file | the credit note has been reissued; the first issue is superseded |

## 1 — The account and the goods that came back

Aldergrove Metalcraft Ltd presses rolled-steel fishplates and rail clips for track contractors, and supplies them in bundles to merchants and hire yards around the country. The works holds a stock of the standard fittings so that a merchant who runs short mid-season can be kept working. This file records the return of goods by Pennine Rail Supplies Ltd, a rail merchant that has bought from the works since 2013 and orders against its own seasonal plan. The return is raised against the sales order the merchant placed before the bundles left the yard, and it covers only the article named in the heading and only the quantity booked in under this authorisation. The merchant is named in the heading and the goods are tied to that order, so that the case can be priced against the price list that was in force when the bundles were received.

The article is a punched rail clip, black-finished and heat-treated, catalogued as SKU-7781-RC and shipped in bundles of thirty. The merchant ordered three bundles against the order named in the heading and took delivery in the last week of November. The consignment reached the goods-in office on 2026-11-30 and was booked in the following morning. The article is named by its catalogue code rather than by a trade description, so a clerk never has to decide which finish a description refers to, and the same code is the one the works uses when it reads a price. Nothing else from the order is in the parcel, and the works is not expecting a second return under this number.

| Return line | Entry |
| --- | --- |
| Item code (SKU) | SKU-7781-RC |
| Description | Rail clip, punched, heat-treated |
| Quantity returned | 90 pc |
| Unit price paid | GBP 15.00 |
| Serial block returned | A-2031 to A-2060 |
| Carriage paid by | The works, because the goods travel under our own authorisation |

## 2 — The note that travelled with the parcel

The merchant's own note arrived in the first bundle and is copied into the file without change. It says the clips reached the depot three weeks after the promised window, and that the merchant's fitters had to stand down for two of those days while a promised delivery was awaited. The merchant wants the account settled for the delay. The merchant makes no claim about the condition of the clips, and no claim that they differ from the order; the only complaint is about the date on which the goods reached the depot. The desk files the note and the ground it sets out separately from the outcome, so that a delay is settled as a delay and never rewritten into a fault in the goods.

A copy of the carrier's manifest is filed behind the note. Read together, the two papers show a consignment that sat at a regional hub while a backlog was cleared and then travelled to the depot on a later run. The clips themselves were checked against the drawing at goods-in and found to size, so nothing in the file concerns the material or the workmanship of the article. The customer has not asked for a replacement and has left the resolution to the works, so the merchant copy of the request is marked only to evaluate the return and advise. The office keeps the note, the manifest and the goods-in sheet as the three papers that explain the case.

| Paper filed behind this file | What it shows |
| --- | --- |
| merchant note | the merchant's own wording, filed without change |
| carrier manifest | the hub backlog and the later delivery run |
| goods-in sheet | the clips checked to size, no fault found |

## 3 — The credit note as first issued, and the issue that stands

The credit note has been issued twice. The first issue was typed at the goods-in desk on 2026-12-01, before the price list for the quarter was re-read, and the desk has since stamped that sheet superseded and written void across its foot. The second issue was typed the next morning after the price list had been re-read, and it carries the desk's current stamp. Both issues name the same authorisation, the same merchant, the same order and the same counted quantity; they differ only in the unit price per clip and in the amount that follows from it.

The two sheets are the reason this file is read with care. They look the same at a glance, down to the signature block and the reference in the corner, and only the stamps at the foot tell a clerk which issue the desk stands behind. Settling on the first issue credits the merchant at a rate that the price list no longer held on the day the goods were received, and on a line that is priced again every quarter that difference is large enough to be queried. The superseded sheet is not destroyed; it is kept behind the current issue so that an auditor can see which rate was read and which was left.

| Line on the credit note | First issue, superseded and void | Second issue, current |
| --- | --- | --- |
| Counted quantity, pc | 90 | 90 |
| Unit price per clip | GBP 16.50 | GBP 15.00 |
| Amount credited | GBP 1,485.00 | GBP 1,350.00 |
| Date received | 2026-11-30 | 2026-11-30 |
| Currency | GBP | GBP |

Only the unit price and the amount move between the two issues, because the count was fixed when the bundles were opened and the price list was re-read only afterwards. The desk rule, set out in the appendix, is that the current issue governs and a sheet marked superseded or void is read only as a note. A reader who settles on the first issue credits an amount the price list did not support.

## 4 — Goods-in log

| Date | Time | Entry |
| --- | --- | --- |
| 2026-11-30 | 14:20 | The three bundles were booked in at the goods-in office under this authorisation. |
| 2026-12-01 | 09:05 | The clips were checked to size and found to drawing; the first credit note was typed. |
| 2026-12-02 | 08:40 | The price list was re-read, the first issue was marked superseded, and the file was passed for settlement. |

## 5 — Settlement and file control

The amount credited is read from the current issue of the credit note and is the counted quantity priced at the unit price the price list held for the order. No handling charge, restocking charge or carriage deduction is folded into the amount, and any such charge is shown on a line of its own if the desk raises one. The merchant is asked to query the settlement in writing before the case passes to the archive, quoting the authorisation at the head of this file rather than the article on its own.

| File control | Entry |
| --- | --- |
| File reference | RTV-2026-63418 |
| Prepared | 2026-12-02 by the goods-in office |
| Pages | 3 including the appendix |
| Kept behind this file | goods-in sheet, merchant note, carrier manifest, superseded first issue |

Footnotes: (1) Counts are whole pieces and are written in full. (2) Dates are ISO calendar dates. (3) The authorisation RA-2026-55703 governs every entry in the file.

Signed for the goods-in office: R. Halloran, Returns Clerk
Date: 2026-12-02

## Appendix — returns desk rule set

This appendix is the Aldergrove goods-in office's own rule set. It decides how a return file is read and how the settled entries are chosen.

S1 Which issue governs. Where a credit note has been issued more than once, the current issue governs and every earlier issue marked superseded, void or obsolete is kept only as a note. The stamps at the foot of the sheet, not the order in the folder, decide which issue is current. Two issues are never averaged, a superseded issue never makes a second credit, and a figure that survives only on a superseded issue is not filed.

S2 The ground recorded and the outcome recorded. Read the note the merchant supplied. The ground recorded is whichever row of the table below the note matches, and the outcome recorded is the entry on the same row. The outcome is never chosen independently of the ground, and the note is never rewritten to match the outcome. Where the note sets out no ground at all, the ground is recorded as undetermined and no settlement is posted.

| Wording of the merchant note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| the crate arrived crushed and the contents were dented | transit damage | goods reworked and put back into store |
| the contents are a different article from the order | wrong article supplied | goods exchanged for the ordered article |
| goods that appear on no order of ours | sent without an order | money returned to the account |
| the clips reached the depot after the promised window | delivered after the promised window | money returned to the account |
| a fault in the material or the workmanship as delivered | fault on receipt | goods stripped and written off |
| no ground set out at all | no ground recorded | outcome undetermined |

S3 Pricing the settlement. The amount credited is the counted quantity on the current issue priced at the unit price the price list held for the order. Where a sheet shows a price for a hundred articles, the desk works back to the price for one before the amount is settled, and no handling charge, restocking charge or carriage deduction is folded into the amount.

S4 Units, dates and money. Counts are whole pieces, written in full. Dates are written one way only, so 2026-11-30 is the thirtieth of November and is never written in another order. Money is written in the currency in the heading, in the three-letter form, and the desk does not convert between currencies. A file is filed under one authorisation, and a later correction is added as a supplement rather than written over an earlier line.
"""

DOC65 = """# Goods-in return authorisation RA-2026-61027 — Solent Marine Fittings Ltd

Page 1 of 3 | Goods-in return form GIR-11 issue 2 (2026-03) | Raised at the Solent works goods-in desk on 2026-11-20 for the return named below

| Heading entry | As printed on the heading |
| --- | --- |
| Return authorisation | RA-2026-61027 |
| Account named | Orkney Chandlery Group |
| Original order | SO-2026-77544 |
| Article on the heading | FTG-20484 |
| Quantity returned | 240 pc |
| Credit note | CM-2026-4471 |
| Date received | 2026-11-18 |
| Currency | GBP |

## 1 — The account and the consignment

Solent Marine Fittings Ltd machines brass hose tails, adaptors and skin fittings for the boat trade, and sells them through chandlers and rigging shops by mail order. The works runs two capstan lathes and a plating line, and it keeps the common imperial sizes in stock so that a chandler can be kept supplied through the fitting-out season. This file records the return of goods by Orkney Chandlery Group, a chandler that has bought from the works for four seasons. The return is raised against the sales order the chandler placed before the cartons were dispatched, and it covers one article line and only the quantity booked in under this authorisation.

The consignment came from the order named in the heading and reached the works on 2026-11-18. The cartons were booked in the next morning, and the desk raised this authorisation so that the goods could move under our own number rather than arriving as an unidentified parcel. The account is named in the heading, and the goods are tied to the order the chandler placed, so that the return can be priced against the price list that was in force when the fittings were received. Nothing in the file concerns any other order, and the chandler is not sending a second carton under this number.

The article was ordered and delivered as a brass hose tail for half-inch bore, catalogued against the order and carried on the return line as shown below.

| Return line | Entry |
| --- | --- |
| Item code (SKU) | FTG-20481 |
| Description | Hose tail, brass, 1/2 in bore |
| Quantity returned | 240 pc |
| Unit price paid | GBP 1.30 |
| Reason for return | undersized against the drawing, will not seat to torque |
| Cartons received | 8, each holding 30 fittings |

The code on the return line is the code the chandler quotes and the code the works rang up on the order, and a copy of the order extract is filed behind this authorisation so that the line can be checked without reopening the sales file.

| Order extract | Code on the order line |
| --- | --- |
| Order line 4, hose tail, 1/2 in | FTG-20481 |

## 2 — The heading and the return line disagree

The heading at the top of the form and the line below it do not carry the same code. The clerk who raised the authorisation copied the code from the telephone note, and the note had the last character of the code one digit out; the code that the works actually sold, the code on the order, and the code the chandler quotes are the ones on the return line. The two codes differ by a single character and look almost identical set in the small type the form uses, which is exactly why the desk reads them against the order rather than against the heading alone.

This is the ordinary transposition the goods-in rule exists to catch. A code read from the heading alone sends the clerk to a size the works has never stocked, and the return would be booked against an article that does not exist on the order. The return line, the order extract and the chandler's own note agree on the fitted size, and the heading is the only paper that carries the other code. The rule set in the appendix says which of the two governs when a heading and a line disagree.

## 3 — The note that travelled with the parcel

The chandler's note arrived in the top carton and is copied into the file in the chandler's own words. It says the fittings are undersized against the drawing, will not pull down to torque against a standard tail, and weep at the joint when the engine is run up. The chandler makes no claim that the goods arrived damaged, and no claim that they were sent in error; the complaint is about the workmanship of the article as it came from the works. The desk files the note without paraphrasing it and records the outcome as a separate entry, so that a fault in the goods is settled as a fault in the goods and never as something else.

A bench note from the fitting shop is filed behind the chandler's note. Read together, the two notes show a batch that was turned a few thousandths under size and then plated, so that the thread runs slack and the joint cannot be made tight. The fault is in the article the works sold, not in the way it was handled or stored, and the returned fittings cannot be reworked to a usable size. The shop set eight cartons aside and did not put any of the fittings back into saleable stock.

| Paper filed behind this file | What it shows |
| --- | --- |
| chandler note | the chandler's own wording, filed without change |
| bench note | the batch turned under size and plated |
| goods-in sheet | the eight cartons counted against the return line |

## 4 — The credit note

A credit note was raised with this return and is filed with it. It names the same authorisation, the same chandler and the same order as the heading and the return line, and it carries the counted quantity priced at the price the chandler paid for the fittings.

| Credit note entry | Value |
| --- | --- |
| Credit note | CM-2026-4471 |
| Counted quantity, pc | 240 |
| Unit price paid | GBP 1.30 |
| Amount credited | GBP 312.00 |
| Currency | GBP |

## 5 — Handling log and file control

| Date | Time | Entry |
| --- | --- | --- |
| 2026-11-18 | 15:30 | The eight cartons were booked in at the works under this authorisation. |
| 2026-11-19 | 09:50 | The fittings were checked against the drawing and the fault was confirmed at the bench. |
| 2026-11-20 | 11:10 | A handling outcome was recorded and the file was passed for settlement. |

| File control | Entry |
| --- | --- |
| File reference | GIR-2026-55610 |
| Prepared | 2026-11-20 by the goods-in desk |
| Pages | 3 including the appendix |
| Kept behind this file | goods-in sheet, chandler note, bench note, order extract |

## Appendix — reading rule for a goods-in return

This appendix is the Solent goods-in desk's own rule set. It decides how a return file is read and how the settled entries are chosen.

R1 Which code governs. Where the heading and the return line carry different codes, the code on the return line governs when it agrees with the original order, because the line is the code the customer quotes and the code the works rang up. A heading code that differs from the order line by one or two characters is a transposition of the order code and is not the article; the article is the code the order, the line and the customer all carry. A code that is not on the order and not on the line is not filed.

R2 The ground recorded and the outcome recorded. Read the note the customer supplied. The ground recorded is whichever row of the table below the note matches, and the outcome recorded is the entry on the same row. The outcome is never chosen independently of the ground, and the note is never rewritten to match the outcome. Where the note sets out no ground at all, the ground is recorded as undetermined.

| Wording of the note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| the crate arrived crushed and the contents were dented | transit damage | goods reworked and put back into store |
| the contents are a different article from the order | wrong article supplied | goods exchanged for the ordered article |
| goods that appear on no order of ours | sent without an order | money returned to the account |
| the parcel reached the depot after the promised window | delivered after the promised window | money returned to the account |
| undersized against the drawing and will not seat to torque | fault on receipt | goods stripped and written off |
| no ground set out at all | no ground recorded | outcome undetermined |

R3 Pricing the settlement. The amount credited is the counted quantity on the return line priced at the unit price the customer paid for the order. Where a sheet shows a price for a lot of a hundred, the desk works back to the price for one before the amount is settled, and no handling charge, restocking charge or carriage deduction is folded into the amount.

R4 Units, dates and money. Fittings are counted individually and the count is written in full. Dates are written one way only, so 2026-11-18 is the eighteenth of November and is never written in another order. Money is written in the currency in the heading, in the three-letter form, and the desk does not convert between currencies. A file is filed under one authorisation, and a later correction is added as a supplement rather than written over an earlier line.
"""

DOC66 = """# Return goods authorisation and settlement — RGA-2026-30091

Page 1 of 3 | Customer return form CRN-04 issue 6 (2026-09) | Raised at Wrenfield Paper Mills Ltd, Watford, on 2026-11-16

| Header item | Entry on the authorisation |
| --- | --- |
| Return authorisation | RGA-2026-30091 |
| Issuing mill | Wrenfield Paper Mills Ltd, Otterspool Road, Watford, United Kingdom |
| Account named | Copse & Vine Stationers Ltd |
| Original order | SO-2026-60112 |
| Date received | 2026-11-14 |
| Credit note | CM-2026-5510 |
| Currency | GBP |
| Prepared by | Customer returns desk, distribution office |

## Page 1 — the account and the article

Wrenfield Paper Mills Ltd makes uncoated cartridge and tinted stock for the print and stationery trade, and sells by the box to merchants, offices and stationers through the year. The mill runs one paper machine and a sheeting line, and it holds the standard weights in stock so that a regular account can be kept supplied between runs. This file records the return of goods by Copse & Vine Stationers Ltd, a stationery account that has bought from the mill for eight years. The return is raised against the order the account placed before the pallets left the mill, and it covers one article line and only the quantity booked in under this authorisation.

The article is a boxed ream of cartridge paper, A4, 120 gsm, catalogued as SKU-30991 and shipped in boxes of five reams. The account ordered thirty boxes against the order named in the heading and took delivery on two pallets in the first week of November. The consignment reached the mill's distribution office on 2026-11-14 and was booked in the following morning. The account is named in the header and the goods are tied to that order, so that the case can be priced against the price list in force when the boxes were received.

| Return line | Entry |
| --- | --- |
| Item code (SKU) | SKU-30991 |
| Description | Cartridge paper, A4, 120 gsm, box of 5 reams |
| Quantity returned | 150 box |
| Unit price paid | GBP 8.40 |
| Cartons received | 30 boxes on two pallets |
| Carriage paid by | The mill, because the goods travel under our own authorisation |

## Page 2 — the note, the receiving count and the bench check

The account's own note arrived in the top box and is copied into the file in the account's own words. It says the cartons arrived crushed and the reams were marked at the edges, and that the paper will not feed through the account's copiers without jamming. The account makes no claim that the goods differ from the order, and no claim that they were sent in error; the complaint is about the condition in which the consignment arrived. The desk files the note without paraphrasing it and records the outcome as a separate entry, so that damage in transit is settled as damage in transit and never as something else.

The carrier's note about the pallets is filed behind the account's note. Read together, the two notes describe two pallets stacked badly at the depot and pressed down by a heavier load in the same run. The damage is to the outer cartons and to the reams at the edges, while the inner boxes are sound. The goods-in clerk photographed the crushed cartons and filed the photograph beside the goods-in sheet, because a carton that has been pressed flat is exactly the sort of thing an account and a mill later disagree about.

| Receiving and inspection step | Entry |
| --- | --- |
| Received on dock | 2026-11-14 |
| Boxes received | 30, each holding 5 reams |
| Outer condition | 26 boxes sound; 4 boxes with crushed corners |
| Identity check | Box markings and labels match SKU-30991 on the order |
| Bench check | Feed fault reproduced on 150 of 150 reams checked |
| Bench finding | Edge marking and compressed reams, consistent with the crushed cartons |
| Inspection closed | 2026-11-15 |

The dock count was made against the packing list and the authorisation line together, and every box carried the same item code. The crushed corners did not reach the reams in the inner boxes, but the reams from the four damaged boxes were set aside for the bench, and the bench team treated all of them as one lot. No short shipment was found and no box was missing from the count.

## Page 3 — the exchange and the settlement

The mill holds a like-for-like stock of the same weight and finish, so the account can be kept running while the damaged lot is worked. The distribution office reserves 150 boxes of the standard weight against this line and credits the account for the returned goods at the price the account paid. The credit is raised against the order line for SO-2026-60112 and not against a later invoice, so the account and the order history agree on the line being credited.

| Settlement entry | Value |
| --- | --- |
| Boxes accepted | 150 box |
| Unit price paid | GBP 8.40 |
| Merchandise credit | GBP 1,260.00 |
| Restocking fee | none |
| Like-for-like boxes reserved | 150 |
| Credit note | CM-2026-5510 |
| Ledger date | 2026-11-16 |

The authorisation is closed when the credit is posted and the stock is committed, and the mill files the three pages of this packet together, because the return line, the bench finding and the credit entry describe one movement and must be read as one record.

| Document control | Entry |
| --- | --- |
| Document reference | CRN-2026-47120 |
| Prepared | 2026-11-16 by the customer returns desk |
| Pages | 3 including the appendix |
| Filed behind this file | goods-in sheet, account note, carrier note, photograph |

Footnotes: (1) Quantities are in boxes of five reams. (2) Dates are ISO calendar dates. (3) The authorisation RGA-2026-30091 governs every entry in the packet.

Signed for the returns desk: M. Tenbury, Customer Returns Supervisor
Date: 2026-11-16

## Appendix — settlement procedure for a customer return

This appendix is the Watford distribution office's own procedure. It decides how the pages of one authorisation are read and how the settled entries are chosen.

1. Which page governs. The three pages of one authorisation are read together as one record. The header on page 1 carries the authorisation, the account, the original order and the return line, and those entries are transcribed as printed even when a later page repeats them. The receiving notes on page 2 fill the condition and the count; the settlement on page 3 fills the credit. Where two pages carry the same figure, the one on page 1 governs and the later page is treated as a restatement.

2. The item and the quantity. The SKU filed is the code on the return line, and the quantity is the number of boxes the account returns in the unit shown, not the number ordered. The carton count and the bench record explain the line; they do not change the SKU or the quantity.

3. The ground recorded and the outcome recorded. Read the note the account supplied. The ground recorded is whichever row of the table below the note matches, and the outcome recorded is the entry on the same row. The outcome is never chosen independently of the ground, and the note is never rewritten to match it. Where the note sets out no ground at all, the ground is recorded as undetermined.

| Wording of the account note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| the cartons arrived crushed and the reams were marked | transit damage | goods exchanged from stock |
| the contents are a different article from the order | wrong article supplied | goods exchanged from stock |
| goods that appear on no order of ours | sent without an order | money returned to the account |
| the parcel reached the dock after the promised window | delivered after the promised window | money returned to the account |
| a fault in the paper as it came from the mill | fault on receipt | goods written off and pulped |
| no ground set out at all | no ground recorded | outcome undetermined |

4. Pricing the settlement. The amount credited is the number of boxes accepted priced at the unit price the account paid for the order, with any restocking fee already taken off. Where the mill shows no fee, the credit is the unit price multiplied by the boxes accepted, and the filing does not recompute a total the accounts desk has already printed.

5. Units, dates and money. Boxes are counted individually and the count is written in full. Dates are written one way only, so 2026-11-14 is the fourteenth of November and is never written in another order. Money is written in the currency in the header, in the three-letter form, and the desk does not convert between currencies. An account return is filed under one authorisation, and a later correction is added as a supplement rather than written over an earlier line.
"""

REF = {
    "rma": {
        "title": "Wikipedia — Return merchandise authorization",
        "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
        "borrowed": "That the authorisation is a gatekeeping step where the plant decides the fate of a returned article before it re-enters good stock.",
    },
    "credit": {
        "title": "Wikipedia — Credit note",
        "url": "https://en.wikipedia.org/wiki/Credit_note",
        "borrowed": "That a credit note names the products, quantities and agreed prices and references the original invoice or order it corrects.",
    },
    "ms": {
        "title": "Microsoft Learn — Sales returns (Dynamics 365 Supply Chain)",
        "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/sales-returns",
        "borrowed": "The return sequence of arrival, quarantine inspection and a disposition decided at registration, which sets the credit and the fate of the goods.",
    },
}

CASES = [
    {
        "id": "returns-0064",
        "queue": "returns",
        "scenario_class": "real_fault",
        "scenario_tag": "superseded_revision",
        "document": DOC64,
        "query": "Please file this return and give me the account, original order, article, quantity, ground, outcome, date received, amount credited and currency, allowing for the credit note that was issued twice.",
        "trap": "Two issues of the same credit note sit in the folder, the first marked superseded and void, and only the current issue governs the amount.",
        "references": [REF["credit"], REF["rma"], REF["ms"]],
        "gold": {
            "rma_ref": {"value": "RA-2026-55703", "source": "Return authorisation | RA-2026-55703", "confidence": 0.97},
            "customer": {"value": "Pennine Rail Supplies Ltd", "source": "Account named | Pennine Rail Supplies Ltd", "confidence": 0.97},
            "original_order": {"value": "SO-2026-90218", "source": "Original sales order | SO-2026-90218", "confidence": 0.97},
            "item_sku": {"value": "SKU-7781-RC", "source": "Article returned | SKU-7781-RC", "confidence": 0.97},
            "quantity": {"value": 90, "source": "Quantity returned | 90 pc", "confidence": 0.97},
            "reason": {"value": "late_delivery", "source": "the clips reached the depot after the promised window", "confidence": 0.85},
            "disposition": {"value": "refund", "source": "money returned to the account", "confidence": 0.85},
            "received_date": {"value": "2026-11-30", "source": "Date received | 2026-11-30", "confidence": 0.97},
            "credit_amount": {"value": 1350.0, "source": "GBP 1,350.00", "confidence": 0.97},
            "currency": {"value": "GBP", "source": "Currency | GBP", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0065",
        "queue": "returns",
        "scenario_class": "real_fault",
        "scenario_tag": "wrong_part_number",
        "document": DOC65,
        "query": "Please file this goods-in return and give me the account, original order, article code, quantity, ground, outcome, date received, amount credited and currency.",
        "trap": "The heading and the return line carry codes one character apart, and only the line that matches the original order names the article actually sold.",
        "references": [REF["rma"], REF["ms"], REF["credit"]],
        "gold": {
            "rma_ref": {"value": "RA-2026-61027", "source": "Return authorisation | RA-2026-61027", "confidence": 0.97},
            "customer": {"value": "Orkney Chandlery Group", "source": "Account named | Orkney Chandlery Group", "confidence": 0.97},
            "original_order": {"value": "SO-2026-77544", "source": "Original order | SO-2026-77544", "confidence": 0.97},
            "item_sku": {"value": "FTG-20481", "source": "Item code (SKU) | FTG-20481", "confidence": 0.75},
            "quantity": {"value": 240, "source": "Quantity returned | 240 pc", "confidence": 0.97},
            "reason": {"value": "quality_defect", "source": "undersized against the drawing, will not seat to torque", "confidence": 0.85},
            "disposition": {"value": "scrap", "source": "goods stripped and written off", "confidence": 0.85},
            "received_date": {"value": "2026-11-18", "source": "Date received | 2026-11-18", "confidence": 0.97},
            "credit_amount": {"value": 312.0, "source": "GBP 312.00", "confidence": 0.97},
            "currency": {"value": "GBP", "source": "Currency | GBP", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0066",
        "queue": "returns",
        "scenario_class": "clean",
        "scenario_tag": "clean_multipage",
        "document": DOC66,
        "query": "Please file this customer return packet and give me the account, original order, article, quantity, ground, outcome, received date, credit and currency.",
        "trap": "The outcome is not printed beside any field, so it must follow the bench finding and the ground recorded through the appendix table, not the account note alone.",
        "references": [REF["rma"], REF["credit"], REF["ms"]],
        "gold": {
            "rma_ref": {"value": "RGA-2026-30091", "source": "Return authorisation | RGA-2026-30091", "confidence": 0.97},
            "customer": {"value": "Copse & Vine Stationers Ltd", "source": "Account named | Copse & Vine Stationers Ltd", "confidence": 0.97},
            "original_order": {"value": "SO-2026-60112", "source": "Original order | SO-2026-60112", "confidence": 0.97},
            "item_sku": {"value": "SKU-30991", "source": "Item code (SKU) | SKU-30991", "confidence": 0.97},
            "quantity": {"value": 150, "source": "Quantity returned | 150 box", "confidence": 0.97},
            "reason": {"value": "damaged", "source": "the cartons arrived crushed and the reams were marked", "confidence": 0.85},
            "disposition": {"value": "replace", "source": "goods exchanged from stock", "confidence": 0.85},
            "received_date": {"value": "2026-11-14", "source": "Date received | 2026-11-14", "confidence": 0.97},
            "credit_amount": {"value": 1260.0, "source": "GBP 1,260.00", "confidence": 0.97},
            "currency": {"value": "GBP", "source": "Currency | GBP", "confidence": 0.97},
        },
    },
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for c in CASES:
        p = os.path.join(OUT, c["id"] + ".json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(c, fh, ensure_ascii=False, indent=1)
        print(c["id"], "words", len(c["document"].split()), "->", p)
