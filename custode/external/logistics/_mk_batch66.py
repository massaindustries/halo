#!/usr/bin/env python3
"""One-off builder for Batch 66 returns cases (0049-0051)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")
os.makedirs(OUT, exist_ok=True)

DOC49 = """# Returns authorisation RMA-2026-4H7D2F — Copperfield Outfitters GmbH

Page 1 of 4 | Form RTN-GBR-08 Rev. 3 (2026-01) | Raised at the goods-in desk of Calder Vale Components Ltd on 2026-10-06 for the return named below

| Header item | Entry on the authorisation |
| --- | --- |
| Authorisation reference | RMA-2026-4H7D2F |
| Buyer | Copperfield Outfitters GmbH |
| Original order | SO-2026-48120 |
| Article returned | SKU-K284M |
| Date received | 2026-10-05 |
| Currency | EUR |
| Raised by | Goods-in desk, returns bay 2 |
| Summary in this file | captured twice; the later capture is marked governing |

## 1. The buyer, the order and the article

Calder Vale Components Ltd presses steel storage brackets and shelving uprights for the trade, and sells them to outfitters and shop fitters across Europe. This file records the return of goods by Copperfield Outfitters GmbH, a shop-fitting supplier that has bought from the plant for six years and orders on its own terms. The return is raised against the order the buyer placed before the goods left the plant, and it covers only the article named in the heading and only the quantity booked in under this reference. Nothing in the file concerns any other order or any other buyer, and the desk files it under the authorisation reference alone.

The article is a folded steel shelf bracket, finished in a powder coat, supplied in cartons of ten and catalogued as SKU-K284M. The buyer ordered four cartons against the order named in the heading, for a fit-out of a department store, and the goods were despatched by pallet in the first week of October. The return reaches the plant on 2026-10-05 and is booked in the next morning. The article is named by its catalogue reference rather than by a trade description, so that a reader does not have to work out which bracket a trade name refers to, and that same reference is the one the plant system uses when it prices the return.

The buyer is named in the heading, and the goods are tied to the order the buyer placed. A returns desk that loses the link between a return and its original order cannot price the settlement, and cannot see whether the buyer has sent the same article back before; the link is therefore filed before the case is settled.

## 2. What the buyer wrote on the note

The buyer note travelled in the carton and is copied into the file in the buyer's own words. The note says that the outer cartons were crushed in transit and the frames inside were bent. The buyer makes no claim that the goods differ from the order, and no claim that they were sent in error; the complaint is about the condition in which the consignment arrived. The desk does not paraphrase the note and does not rewrite it to match the outcome it later records; the note and the outcome are kept as separate entries, so that a settlement never rewrites the buyer account.

The carrier note about the pallet is filed behind the buyer note. Read together, the two notes describe a consignment that was stacked badly at the depot and pressed down by a heavier pallet in the same load. The damage is to the cartons and to the outermost brackets, while the inner cartons are sound. The goods-in clerk photographs the crushed cartons and files the photograph beside the goods-in sheet, because a carton that has been pressed flat is exactly the sort of thing a buyer and a plant later disagree about.

| Item filed behind this file | What it shows |
| --- | --- |
| buyer note | the buyer own wording, filed without change |
| carrier note | the pallet stacked badly at the depot, weight on top |
| goods-in photograph | the crushed outer cartons as they arrived |

## 3. The summary as it was scanned, and the page that appears twice

The file runs to four pages, but the page that carries the summary has been captured twice by the desk scanner. The earlier capture is stamped copy 2 at the foot of the sheet, and it is a duplicate of the working copy the desk first typed. The later capture is stamped governing beside the desk initials, and it carries the figures as they stood after the goods were counted. Both captures carry the same authorisation reference, the same buyer, the same article and the same date received; they disagree only in the counted quantity and in the amount payable.

This is precisely the duplicate the plant filing rule exists to set aside. The two captures look identical at a glance, down to the signature block and the reference, and only the small printed marks at the foot of each sheet tell the clerk which one the desk typed last. Reading the earlier capture prices the return at a quantity the desk had not yet confirmed, and on a stock line that is returned in most months the difference is large enough to matter. The duplicate is not a second return and it never doubles the quantity described; a reader must compare the two captures line by line and keep the one the desk typed last.

A busy desk captures the same summary twice when a carton is booked in on two pallets and only one booking is filed, which is what happened here: the first count was telephoned from the bay and the final count was entered after the cartons were opened. The desk set the earlier capture aside and stamped the later one governing, and the clerk is expected to note the set-aside capture on the file cover for the audit trail. The set-aside capture is not destroyed; it is retained behind the governing sheet and marked, so that an auditor can see which figures were read and which were left.

| Line on the summary | Earlier capture, stamped copy 2 | Later capture, stamped governing |
| --- | --- | --- |
| Counted quantity, pieces | 30 | 24 |
| Unit price per piece | EUR 18.00 | EUR 18.00 |
| Amount payable | EUR 540.00 | EUR 432.00 |
| Date received | 2026-10-05 | 2026-10-05 |
| Currency | EUR | EUR |

Only the quantity and the amount move between the two captures, because the unit price is fixed for the order and holds for the life of the return. The desk rule is that a duplicate never makes a second return and never doubles the quantity, so the later capture governs and the earlier one is read only as a note. A reader who settles on the earlier capture credits a quantity of goods that the goods-in count never confirmed.

## 4. The handling log

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-10-05 | 15:40 | The returned pallet was booked in at the goods-in desk under this reference. |
| 2026-10-06 | 09:15 | The cartons were opened and the goods were checked against the buyer note. |
| 2026-10-07 | 11:20 | A handling outcome was recorded for the case and the file was passed for settlement. |

## 5. Settlement and document control

The amount payable is read from the governing capture and is the counted quantity priced at the unit price for the order. No handling fee, restocking charge or carriage deduction is folded into the amount, and any such charge is shown on a later line if the desk raises one. The buyer is asked to query the settlement before the case passes to the archive store, quoting the authorisation reference in the heading rather than the article alone.

| Document control | Entry |
| --- | --- |
| Document reference | RTN-2026-71402 |
| Prepared | 2026-10-08 by the returns desk |
| Pages | 4 including the appendix |
| Filed behind this file | goods-in sheet, buyer note, carrier note, set-aside capture |

## Appendix — how this plant reads a return

A.1 The buyer note and the ground recorded. Read the note the buyer supplied, copied in the summary. The ground recorded is whichever line of the left-hand table in A.2 the note matches. Where the note sets out more than one ground, the ground the desk records is the one that governs the settlement, and the note itself is never rewritten to match it. Where the note sets out no ground at all, the ground is recorded as undetermined.

A.2 Ground recorded and outcome recorded. The outcome recorded is the right-hand entry on the same line as the ground recorded. The outcome follows from the ground and is never chosen independently of it.

| Wording of the buyer note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| outer cartons crushed, frame inside bent | transit damage | goods reworked and put back into stock |
| contents differ from the article on the order | wrong article supplied | goods exchanged for the ordered article |
| no purchase record and sent back unopened | sent without an order | money paid back to the buyer |
| reached the buyer after the promised window | delivered after the window | money paid back to the buyer |
| set aside at the incoming check for a finish fault | finish fault on receipt | goods written off and scrapped |
| sent back with no ground set out | no ground recorded | outcome undetermined |

A.3 Duplicated captures. Where the same summary has been captured twice into a file, the desk stamps the later capture governing and the earlier one copy 2; the capture stamped governing, or the one with the later desk initials, governs, and every figure that survives only on the earlier duplicate is set aside. Where neither capture carries a mark, the capture the scanner recorded later governs, and the earlier one is kept only as a note. Two captures are never averaged, a duplicate never makes a second return, and a figure that appears only on the set-aside capture is not filed.

A.4 Pricing the settlement. The amount payable is the counted quantity in the governing capture priced at the unit price shown for the order. Where the summary shows a price for a lot of one hundred, the desk works back to the price for a single article before the amount is settled. No handling fee, restocking charge or carriage deduction is folded into the amount; any such charge is shown on a line of its own.

A.5 Units, dates and money. Pieces are counted individually and the count is written in full. Dates are written in a single ordinal form, so 2026-10-05 is the fifth of October and is not written in any other order. Money is written in the currency printed in the heading, in the three-letter form, and the desk does not convert between currencies. A return is filed under one authorisation reference, and a later correction is added as a supplement rather than written over the earlier line.
"""

DOC50 = """# Returns authorisation RMA-2026-9C2K5T — Ingleby Sports SA

Page 1 of 3 | Form RTN-IB-04 Rev. 2 (2025-11) | Raised at the goods-in desk of Pennine Works Ltd on 2026-09-19 for the return named below

| Header item | Entry on the authorisation |
| --- | --- |
| Authorisation reference | RMA-2026-9C2K5T |
| Buyer | Ingleby Sports SA |
| Original order | SO-2026-31407 |
| Article returned | SKU-T914B |
| Counted quantity, pieces | 12 |
| Date received | 2026-09-18 |
| Currency | GBP |
| Raised by | Goods-in desk, returns bay 1 |
| Pages in this packet | 2 of 3; page 3 of 3 is not present |

## 1. The buyer, the order and the article

Pennine Works Ltd presses aluminium track fittings and lid stays for outdoor equipment, and sells them to sporting-goods wholesalers. This file records the return of goods by Ingleby Sports SA, a wholesale customer that buys the plant fittings for its own assembly line. The return is raised against the order the buyer placed before the goods were shipped, and it covers only the article named in the heading and only the quantity booked in under this reference. The buyer is named in the heading, and the goods are tied to that order so that the desk can price the settlement without searching the order file again.

The article is an anodised aluminium lid stay, supplied in packs of six and catalogued as SKU-T914B. The buyer ordered the stays against the order named in the heading and took delivery in September. The order was shipped whole and nothing in this file concerns any other order or any other buyer, so the desk files the case under the authorisation reference alone. The parcel reached the goods-in desk on 2026-09-18 and was booked in the following morning. The article is named by its catalogue reference rather than by a description, so that a reader does not have to interpret a trade name, and that same reference is the one the plant system uses when the case is priced.

## 2. What the buyer wrote on the note

The buyer note arrived with the parcel and is copied into the file in the buyer's own words. The note says that the contents do not match the article set out on the picking slip. The buyer does not claim that the goods were damaged, and does not claim that they arrived after the promised window; the complaint is that the wrong article was supplied against the order. The desk files the note without paraphrasing it, and it records the outcome as a separate entry, so that the note is never rewritten to fit the settlement.

The picking slip the buyer refers to is stapled behind the note, and it shows the article the buyer expected, which is not the one in the parcel. The goods-in clerk compared the packs in the parcel with the order line and confirms the mismatch. A wrong article is not put into stock under the article it should have been, because a pack filed under the wrong reference later becomes impossible to trace; the parcel is held aside until the case is settled.

| Item filed behind this file | What it shows |
| --- | --- |
| buyer note | the buyer own wording, filed without change |
| picking slip | the article the buyer expected against the order |
| goods-in note | the packs received, checked against the order line |

## 3. The page that is missing from this packet

The file as it was prepared ran to three pages, and the packet handed to the desk holds only two of them. The page carrying the settlement figures, page 3 of 3, is not present; the desk has searched the folder and the bay tray and has not found it, and no copy has been recovered from the scanner. The missing page is the one that would have carried the unit price and the total amount payable, so no figure for the amount can be read from this packet and none can be confirmed here.

The rest of the file is complete and legible: the heading, the parties, the order, the article and the counted quantity are all present, the buyer note is present, and the handling log is present. Only the settlement page is absent. The desk searched the bay tray and the scanner queue on the morning the shortfall was noticed, and it wrote to the archive store for a copy rather than close the amount on a guess. This plant rule is that a figure which cannot be read from the governing page is never estimated and never filled from memory or from a market index; the entry is recorded as undetermined, with a note saying which page carried it, and the case waits until the page is found or the desk re-raises it.

| Page | Present in this packet | What the page carries |
| --- | --- | --- |
| page 1 of 3 | yes | heading, parties, order, article, counted quantity, buyer note |
| page 2 of 3 | yes | handling log and the desk check against the order |
| page 3 of 3 | no | settlement figures, unit price and amount payable |

## 4. The handling log

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-09-18 | 14:25 | The parcel was booked in at the goods-in desk under this reference. |
| 2026-09-19 | 10:05 | The packs were opened and checked against the picking slip and the order line. |
| 2026-09-22 | 16:30 | An outcome was recorded for the case, and the settlement page was found to be missing. |

## 5. What the desk can settle and what it cannot

The parties, the order, the article, the counted quantity and the date received can all be read from the pages that are present. The ground recorded follows from the buyer note, and the outcome follows from the ground under the rule in the appendix. What cannot be read is the amount payable, because the page that carried it is absent. The desk files the case with that entry recorded as undetermined, and it does not round the amount, guess it from a similar order, or carry over a figure from the buyer own message. That one entry can be filled in later, when the page is found, without disturbing any field that is already settled.

| Document control | Entry |
| --- | --- |
| Document reference | RTN-2026-26038 |
| Prepared | 2026-09-23 by the returns desk |
| Pages received | 2 of the 3 the file ran to |
| Filed behind this file | goods-in note, buyer note, picking slip, order line |

## Appendix — how this plant reads a return

A.1 The buyer note and the ground recorded. Read the note the buyer supplied, copied in the summary. The ground recorded is whichever line of the left-hand table in A.2 the note matches, and where the note sets out no ground the ground is recorded as undetermined. The note is never rewritten to match the outcome.

A.2 Ground recorded and outcome recorded. The outcome recorded is the right-hand entry on the same line as the ground recorded, and it is never chosen independently of the ground.

| Wording of the buyer note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| contents differ from the article on the notice | wrong article supplied | goods exchanged for the ordered article |
| outer cartons crushed and frame inside bent | transit damage | goods reworked and put back into stock |
| no purchase record and sent back unopened | sent without an order | money paid back to the buyer |
| reached the buyer after the promised window | delivered after the window | money paid back to the buyer |
| set aside at the incoming check for a finish fault | finish fault on receipt | goods written off and scrapped |
| sent back with no ground set out | no ground recorded | outcome undetermined |

A.3 A page that is missing. Where a page of a file is absent, every entry that lived only on that page is recorded as undetermined, with a note saying which page carried it. No such entry is filled from memory, from a market index, from a similar order, or from a figure in the buyer own message. When the page is found, or when the desk re-raises it, the entry is added as a supplement, and the earlier undetermined record is kept.

A.4 Pricing the settlement. The amount payable is the counted quantity in the governing summary priced at the unit price shown for the order. Where the summary shows a price for a lot of one hundred, the desk works back to the price for a single article before the amount is settled, and no handling fee, restocking charge or carriage deduction is folded into the amount.

A.5 Units, dates and money. Pieces are counted individually and the count is written in full. Dates are written in a single ordinal form, so 2026-09-18 is the eighteenth of September and is not written in any other order. Money is written in the currency printed in the heading, in the three-letter form, and the desk does not convert between currencies.
"""

DOC51 = """# Returns authorisation RMA-2026-7B3M9R — Fernwood Trading BV

Page 1 of 3 | Form RTN-HV-06 Rev. 1 (2026-05) | Raised at the goods-in desk of Harwood Veneer Works Ltd on 2026-11-03 for the return named below

| Header item | Entry on the authorisation |
| --- | --- |
| Authorisation reference | RMA-2026-7B3M9R |
| Buyer | Fernwood Trading BV |
| Original order | SO-2026-77213 |
| Article returned | SKU-R607Y |
| Date received | 2026-11-02 |
| Currency | EUR |
| Raised by | Goods-in desk, returns bay 3 |
| Summary in this file | two revisions, A and B; revision A is superseded |

## 1. The buyer, the order and the article

Harwood Veneer Works Ltd presses and veneers cabinet doors and drawer fronts for kitchen manufacturers, and supplies them flat-packed to the trade. This file records the return of goods by Fernwood Trading BV, a distributor that holds the plant stock for kitchen fitters in the Low Countries. The return is raised against the order the buyer placed before the goods were shipped, and it covers only the article named in the heading and only the quantity booked in under this reference. The buyer is named in the heading, and the goods are tied to that order so that the case can be priced against the price book in force when the goods were received.

The article is a veneered cabinet door front, supplied in packs of six and catalogued as SKU-R607Y. The buyer ordered the fronts against the order named in the heading and took delivery at the end of October. The order was despatched complete and no other order or buyer appears anywhere in the file, so the desk indexes the case by the authorisation reference alone. The parcel reached the goods-in desk on 2026-11-02 and was booked in the next morning. The article is named by its catalogue reference rather than by a trade description, so that a reader does not have to work out which finish a description refers to.

## 2. What the buyer wrote on the note

The buyer note arrived with the parcel and is copied into the file in the buyer's own words. The note says that the buyer's incoming check set the goods aside for a fault in the varnish finish. The buyer does not claim that the wrong article was supplied, and does not claim that the goods arrived damaged in transit; the complaint is about the finish of the article as it came from the plant. The desk files the note without paraphrasing it, and it records the outcome as a separate entry, so that a finish fault is settled as a finish fault and not as something else.

The buyer inspection sheet is filed behind the note, and it lists the door fronts set aside and the run of the finish where the fault shows. The goods-in clerk checked a sample against the sheet and agrees that the faces carry a bloom under the lacquer. A finish fault is not put back into good stock, because the bloom will not settle out and the article would be sold again; the packs are held aside until the case is settled.

| Item filed behind this file | What it shows |
| --- | --- |
| buyer note | the buyer own wording, filed without change |
| buyer inspection sheet | the door fronts set aside and the fault found |
| goods-in note | the sample checked at the bay against the sheet |

## 3. The summary, and the revision that was superseded

The file holds the summary twice, once as it was first typed and once as it was corrected. The first typing is marked Revision A, and the desk has since stamped it superseded. The second is marked Revision B, and it is stamped current; it is the revision history line that tells a reader which of the two governs. Both revisions carry the same authorisation reference, the same buyer, the same order, the same article, the same date received and the same counted quantity. They disagree only in the unit price, because Revision A was typed before the price book was re-read and Revision B was typed after it.

This is exactly the kind of superseded sheet the plant filing rule exists to set aside. The two revisions look identical at a glance, down to the signature block and the reference, and only the revision letters and the desk stamps tell the clerk which one is current. Settling on Revision A prices the return at a rate the price book no longer held when the goods were received, and on a stock line that moves every week the difference is large enough to matter. Revision A is not destroyed; it is retained behind Revision B and marked superseded, so that an auditor can see which rate was read and which was left. The desk keeps both sheets in one folder, the superseded one underneath, so that the two revisions are read together and never in isolation. A superseded revision never makes a second return and never changes the counted quantity.

| Line on the summary | Revision A, superseded | Revision B, current |
| --- | --- | --- |
| Counted quantity, pieces | 36 | 36 |
| Unit price per piece | EUR 14.25 | EUR 12.75 |
| Amount payable | EUR 513.00 | EUR 459.00 |
| Date received | 2026-11-02 | 2026-11-02 |
| Currency | EUR | EUR |

Only the unit price and the amount move between the two revisions, because the counted quantity was fixed when the packs were booked in and the price book was re-read only afterwards. The desk rule is that the current revision governs and every revision marked superseded or obsolete is read only as a note. A reader who settles on Revision A credits an amount the price book did not support.

## 4. The handling log

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-11-02 | 13:50 | The parcel was booked in at the goods-in desk under this reference. |
| 2026-11-03 | 09:40 | The packs were opened and the finish was checked against the buyer sheet. |
| 2026-11-05 | 15:10 | The summary was corrected, Revision A was marked superseded, and the case was passed for settlement. |

## 5. Settlement and document control

The amount payable is read from the current revision and is the counted quantity priced at the unit price for the order. No handling fee, restocking charge or carriage deduction is folded into the amount. The buyer is asked to query the settlement before the case passes to the archive store, quoting the authorisation reference in the heading rather than the article alone.

| Document control | Entry |
| --- | --- |
| Document reference | RTN-2026-58371 |
| Prepared | 2026-11-06 by the returns desk |
| Pages | 3 including the appendix |
| Filed behind this file | goods-in note, buyer note, inspection sheet, superseded revision A |

## Appendix — how this plant reads a return

A.1 Ground recorded and outcome recorded. Read the note the buyer supplied. The ground recorded is whichever row of the table below the note matches, and the outcome recorded is the entry on the same row; the outcome is never chosen independently of the ground, and the note is never rewritten to match it. Where the note sets out no ground, the ground is recorded as undetermined.

| Wording of the buyer note | Ground recorded | Outcome recorded |
| --- | --- | --- |
| incoming check set the goods aside for a finish fault | finish fault on receipt | goods written off and scrapped |
| outer cartons crushed and frame inside bent | transit damage | goods reworked and put back into stock |
| contents differ from the article on the order | wrong article supplied | goods exchanged for the ordered article |
| no purchase record and sent back unopened | sent without an order | money paid back to the buyer |
| reached the buyer after the promised window | delivered after the window | money paid back to the buyer |
| sent back with no ground set out | no ground recorded | outcome undetermined |

A.2 Superseded revisions. Where two revisions of the same summary sit in one file, the later revision governs and every revision marked superseded or obsolete is retained only as a note; the revision letters and the desk stamps, not the position in the folder, decide which is current. Two revisions are never averaged, a superseded revision never makes a second return, and a figure that survives only on the superseded revision is not filed.

A.3 Pricing the settlement. The amount settled is the counted quantity in the current revision priced at the unit price for the order. Where the summary shows a price for a lot of one hundred, the desk works back to the price for a single article before the amount is settled, and no handling fee, restocking charge or carriage deduction is folded into the amount.

A.4 Units, dates and money. Pieces are counted individually and the count is written in full. Dates are written in a single ordinal form, so 2026-11-02 is the second of November and is not written in any other order. Money is written in the currency printed in the heading, in the three-letter form, and the desk does not convert between currencies. A return is filed under one authorisation reference, and a later correction is added as a supplement rather than written over the earlier line.
"""

REFS_RMA = {
    "title": "Wikipedia — Return merchandise authorization",
    "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
    "borrowed": "How an authorisation ties a returned article to the original order, the ground the buyer gave and the outcome the two sides agreed.",
}
REFS_RL = {
    "title": "Wikipedia — Reverse logistics",
    "url": "https://en.wikipedia.org/wiki/Reverse_logistics",
    "borrowed": "That a returned article passes a gatekeeping step where the plant decides its fate before it re-enters good stock.",
}
REFS_ISO = {
    "title": "ISO 10002:2018 — complaints handling",
    "url": "https://www.iso.org/standard/71580.html",
    "borrowed": "That a case records separately the ground the customer gave and the outcome the organisation decided, so neither rewrites the other.",
}

CASES = [
    {
        "id": "returns-0049",
        "queue": "returns",
        "scenario_class": "real_fault",
        "scenario_tag": "duplicate_copy",
        "document": DOC49,
        "query": "Please file this return and give me the buyer, original order, article, counted quantity, ground, outcome, date received, amount payable and currency, allowing for the summary page that the scanner captured twice.",
        "trap": "The summary page appears twice in the scan and the earlier duplicate, stamped copy 2, carries a stale quantity and amount that the plant rule sets aside.",
        "references": [REFS_RMA, REFS_RL, REFS_ISO],
        "gold": {
            "rma_ref": {"value": "RMA-2026-4H7D2F", "source": "Authorisation reference | RMA-2026-4H7D2F", "confidence": 0.97},
            "customer": {"value": "Copperfield Outfitters GmbH", "source": "Buyer | Copperfield Outfitters GmbH", "confidence": 0.97},
            "original_order": {"value": "SO-2026-48120", "source": "Original order | SO-2026-48120", "confidence": 0.97},
            "item_sku": {"value": "SKU-K284M", "source": "Article returned | SKU-K284M", "confidence": 0.97},
            "quantity": {"value": 24, "source": "Counted quantity, pieces | 30 | 24", "confidence": 0.97},
            "reason": {"value": "damaged", "source": "the outer cartons were crushed in transit and the frames inside were bent", "confidence": 0.85},
            "disposition": {"value": "repair", "source": "goods reworked and put back into stock", "confidence": 0.85},
            "received_date": {"value": "2026-10-05", "source": "Date received | 2026-10-05", "confidence": 0.97},
            "credit_amount": {"value": 432.0, "source": "Amount payable | EUR 540.00 | EUR 432.00", "confidence": 0.97},
            "currency": {"value": "EUR", "source": "Currency | EUR", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0050",
        "queue": "returns",
        "scenario_class": "real_fault",
        "scenario_tag": "missing_page",
        "document": DOC50,
        "query": "Read this return packet and give me the buyer, original order, article, counted quantity, ground, outcome, date received and currency, noting that one page of the packet is missing.",
        "trap": "The settlement page, page 3 of 3, is absent from the packet, so the amount payable cannot be read while every other field still can.",
        "references": [REFS_RMA, REFS_ISO, REFS_RL],
        "gold": {
            "rma_ref": {"value": "RMA-2026-9C2K5T", "source": "Authorisation reference | RMA-2026-9C2K5T", "confidence": 0.97},
            "customer": {"value": "Ingleby Sports SA", "source": "Buyer | Ingleby Sports SA", "confidence": 0.97},
            "original_order": {"value": "SO-2026-31407", "source": "Original order | SO-2026-31407", "confidence": 0.97},
            "item_sku": {"value": "SKU-T914B", "source": "Article returned | SKU-T914B", "confidence": 0.97},
            "quantity": {"value": 12, "source": "Counted quantity, pieces | 12", "confidence": 0.97},
            "reason": {"value": "wrong_item", "source": "the contents do not match the article set out on the picking slip", "confidence": 0.85},
            "disposition": {"value": "replace", "source": "goods exchanged for the ordered article", "confidence": 0.85},
            "received_date": {"value": "2026-09-18", "source": "Date received | 2026-09-18", "confidence": 0.97},
            "credit_amount": {"value": None, "source": "the settlement page, page 3 of 3, is absent from this packet, so no amount can be read", "confidence": 0.05},
            "currency": {"value": "GBP", "source": "Currency | GBP", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0051",
        "queue": "returns",
        "scenario_class": "real_fault",
        "scenario_tag": "superseded_revision",
        "document": DOC51,
        "query": "File this return and report the buyer, original order, article, counted quantity, ground, outcome, date received, amount payable and currency, allowing for the two revisions of the summary both in the folder.",
        "trap": "Two revisions of the same summary sit in one folder, the older one marked superseded, and only the current revision governs the amount payable.",
        "references": [REFS_RL, REFS_RMA, REFS_ISO],
        "gold": {
            "rma_ref": {"value": "RMA-2026-7B3M9R", "source": "Authorisation reference | RMA-2026-7B3M9R", "confidence": 0.97},
            "customer": {"value": "Fernwood Trading BV", "source": "Buyer | Fernwood Trading BV", "confidence": 0.97},
            "original_order": {"value": "SO-2026-77213", "source": "Original order | SO-2026-77213", "confidence": 0.97},
            "item_sku": {"value": "SKU-R607Y", "source": "Article returned | SKU-R607Y", "confidence": 0.97},
            "quantity": {"value": 36, "source": "Counted quantity, pieces | 36 | 36", "confidence": 0.97},
            "reason": {"value": "quality_defect", "source": "the buyer's incoming check set the goods aside for a fault in the varnish finish", "confidence": 0.85},
            "disposition": {"value": "scrap", "source": "goods written off and scrapped", "confidence": 0.85},
            "received_date": {"value": "2026-11-02", "source": "Date received | 2026-11-02", "confidence": 0.97},
            "credit_amount": {"value": 459.0, "source": "Amount payable | EUR 513.00 | EUR 459.00", "confidence": 0.97},
            "currency": {"value": "EUR", "source": "Currency | EUR", "confidence": 0.97},
        },
    },
]

for case in CASES:
    doc = case["document"]
    assert "## Appendix" in doc, case["id"]
    for name, cell in case["gold"].items():
        v = cell["value"]
        if v is None:
            assert len(cell["source"]) >= 15, (case["id"], name)
        else:
            assert cell["source"] in doc, (case["id"], name, cell["source"])
    nc = len(doc.split())
    print(case["id"], "words", nc, "tables", sum(1 for l in doc.splitlines() if l.strip().startswith("|")))
    with open(os.path.join(OUT, case["id"] + ".json"), "w", encoding="utf-8") as fh:
        json.dump(case, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
print("written")
