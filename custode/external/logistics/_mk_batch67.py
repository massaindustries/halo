#!/usr/bin/env python3
"""Batch 67 training cases (returns queue):
  returns-0052 real_fault / wrong_part_number
  returns-0053 clean     / clean_multipage
  returns-0054 clean     / clean_narrative
Writes one JSON per case under cases_train/returns/ and self-checks word counts
and that every gold source is an exact substring of its document.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

REF_MS = {
    "title": "Specify how to dispose of returned items (Dynamics 365 Supply Chain)",
    "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/specify-how-to-dispose-of-returned-items",
    "borrowed": "the split between a reason return code and a disposition code/action, and the codes for scrap, repair, rework and exchange",
}
REF_LUMINA = {
    "title": "Returns and RMAs (Lumina ERP documentation)",
    "url": "https://docs.lumina-erp.com/distribution/returns-and-rmas",
    "borrowed": "the return workflow order (authorise, decide remedy, receive, inspect, disposition, credit) and why the remedy is a separate decision from the reason",
}
REF_NETRAY = {
    "title": "RMA (Return Material Authorization) form template (NetRay)",
    "url": "https://netray.co/tools/rma-return-material-authorization-form-template",
    "borrowed": "the RMA header and line fields (RMA number, original sales order, part and revision, quantity, reason, requested resolution) and the rule that one RMA covers one return shipment",
}

# --------------------------------------------------------------------------- #
# returns-0052  real_fault / wrong_part_number
# --------------------------------------------------------------------------- #
doc52 = """# Return Material Authorization — Kestrel Motion Systems Ltd.

**Return authorization:** RMA-2026-0148
**Issued by:** Kestrel Motion Systems Ltd., Returns Desk, Unit 14 Brindley Park, Birmingham B7 4QT, United Kingdom
**Issued on:** 2026-11-18
**Page:** 1 of 2
**Form:** RMA-07 Rev. 4, effective 2026-05-01

| Header item | Entry on this authorization |
| --- | --- |
| Return authorization | RMA-2026-0148 |
| Account (customer) | Brightwater Instrument Services Ltd. |
| Original sales order | SO-118947 |
| Sales order line | Line 2 |
| Part quoted on the customer request | HX-3074-A |
| Part on the original sales order line | HX-3074-B |
| Date issued | 2026-11-18 |
| Date goods received | 2026-11-19 |
| Return freight paid by | Kestrel Motion Systems Ltd. |
| Contact at the account | M. Fenwick, Stores Supervisor |
| Issuing clerk | R. Deller, Returns Desk |

## 1. Why this authorization was raised

Brightwater Instrument Services Ltd. raised a return request against sales order SO-118947 after a commissioning engineer found that the servo drive supplied would not accept the mounting flange on the customer's test rig. The account's stores supervisor, M. Fenwick, sent the request by email on 2026-11-16 and quoted the drive as part HX-3074-A. The returns desk opened this authorization on the next working morning and booked the shipment against the account.

The account buys drive assemblies in small batches for integration into instrument test stands. The order behind this case, SO-118947, was placed on 2026-10-29 for six servo drives with the flange pattern used on the customer's current rig generation. The order confirmation, the pick list and the commercial invoice for that order all carry the same part number, and it is not the number the customer wrote on the request. That difference is the reason this case is not a plain credit.

## 2. What the customer says happened

In the request email the account describes a drive whose flange bolt circle is a few millimetres narrower than the rig expects. The engineer could not mount the drive without an adapter plate, which is not permitted on the qualification rig. The account therefore asks to return the six drives and to receive the correct ones. The email refers to the drive as HX-3074-A throughout and attaches a photograph of the nameplate.

The nameplate in the photograph is partly worn, and the returns desk could not read the final character with confidence from the image alone. The clerk entered the number the customer gave and left a note on the case to verify it against the carton when the goods arrived. This is normal practice at the desk: a number typed by a customer is never allowed to become the record on its own.

## 3. What our records say

The order behind this case was picked and packed at the Birmingham warehouse on 2026-11-04. The pick confirmation, the packing list and the carton label were produced from the same sales order line and therefore print one part number for all six drives. The invoice raised against the order on 2026-11-05 carries that same number and the same unit price.

| Source in the file | Part number it carries | Comment |
| --- | --- | --- |
| Customer request email, 2026-11-16 | HX-3074-A | typed by the account from the nameplate |
| Sales order SO-118947, line 2 | HX-3074-B | the number quoted and confirmed |
| Pick confirmation, 2026-11-04 | HX-3074-B | generated from the order line |
| Carton label and packing list | HX-3074-B | printed from the same line |
| Commercial invoice, 2026-11-05 | HX-3074-B | number we billed against |

The two numbers differ in one character, and the two parts are physically close cousins: same frame size, same winding, different mounting flange. A storekeeper reading the invoice quickly can take one for the other, which is exactly how the discrepancy survived to the dock. Because the numbers are so close, the desk treats this case under the lookalike rule in the appendix rather than as an open dispute about which drive the account received.

## 4. Reconciliation at goods-in

The shipment arrived on 2026-11-19. Receiving counted six cartons, each with a label printed from line 2 of the sales order. The drives were taken to the inspection bench, photographed and returned to their cartons. The nameplate on each unit matches the number on the carton label and on the sales order line, which settles the question of which part is physically on the dock. The clerk's note from 2026-11-16 is closed on that evidence.

The cartons are undamaged and the drives are unused. The account mounted none of them, because none would fit the rig. The six units can therefore be booked back as saleable stock once the return receipt is posted, and no write-off is needed. The flange on the received drives is the one called for by the order line, so the stock record stays consistent with what was shipped and invoiced.

## 5. The picking error and what it cost

The root cause is a picking error at the warehouse. Two flange variants are stored in adjacent bins, and the picker took the wrong one for the whole line. The pick confirmation was signed off without a second check because the two numbers were read as the same part. Corrective action has been raised with the warehouse supervisor: the bins are being relabelled with the flange pattern in the description, and the two variants will no longer sit next to each other.

A return that comes from our own picking error carries no restocking fee. Under the desk's rule for a picking error, the returned units are credited at the invoiced unit price and a replacement order is raised without charge, so the account is made whole for the quantity that came back. The account's only loss should be the integration delay, which the account management team is handling separately.

## 6. Quantities and value

Six drives were shipped against sales order SO-118947, line 2. All six are being returned on this authorization. The invoiced unit price on the order is 81.60 GBP, and the line was billed at that price. Under the rule above the returned quantity is credited in full, giving a credit of 489.60 GBP on the account once the return receipt is posted and the replacement order is raised.

| Item | Quantity | Unit price | Amount |
| --- | --- | --- | --- |
| Drive returned on this authorization | 6 | 81.60 GBP | 489.60 GBP |
| Restocking fee | 0 | — | 0.00 GBP |
| Credit to the account | 6 | 81.60 GBP | 489.60 GBP |

The credit is shown here as an expected value. It is posted only after the return receipt is completed and the returned units are booked back to stock. Finance reconciles the credit against the original invoice and against the replacement order before the account is advised.

## 7. Handling of the returned goods

Because the cartons are sound and the drives unused, the returned units are booked back to the bin for the part actually received. They need no repair and no rework. The desk flags the case for the picking-error review so the two flange variants can be separated in the warehouse.

## 8. Follow-up with the account

The account has been told, by telephone and in writing, that the correct drives are being picked against a replacement order raised the same day and that the returned units will be credited. A corrected packing list and a fresh delivery note will travel with the replacement. The account does not need to raise a return of its own, to file a claim, or to send the drives a second time.

## Approvals

| Step | Owner | Date | Signature |
| --- | --- | --- | --- |
| Return request accepted | Returns Desk, R. Deller | 2026-11-18 | R. Deller |
| Goods received and counted | Receiving, J. Okoro | 2026-11-19 | J. Okoro |
| Incoming inspection | Quality, S. Aylward | 2026-11-19 | S. Aylward |
| Credit and replacement approved | Customer Service, H. Pell | 2026-11-20 | H. Pell |

## Appendix — Returns Desk procedure RS-04: when a quoted part number disagrees with the sales order line

This appendix is Kestrel Motion Systems' own procedure. It decides which part number is recorded and what the account is owed when a customer's quoted number and our order line do not match.

R1. The part number recorded against a return is the part number on the original sales order line. That line is the number we quoted, the number we invoiced, the number on the carton label and the number in the stock record. A number the customer writes on a return request or in an email is kept as a note on the case and is not used as the returned part.

R2. Where the quoted number and the order line differ by one or two characters, the desk checks the carton label and the packing list before the return receipt is posted. If both carry the sales order line number, no dispute is opened and the line number is recorded.

R3. A return that comes from our own picking error carries no restocking fee. The plant credits the returned units at the invoiced unit price and raises the replacement order without charge, so the account is made whole on the returned quantity.

R4. Where the two numbers differ by more than two characters, or where the goods on the dock do not match the order line, the case is referred to the customer service manager before any credit is posted.
"""

# --------------------------------------------------------------------------- #
# returns-0053  clean / clean_multipage
# --------------------------------------------------------------------------- #
doc53 = """# Return Material Authorization — Meridian Filtration Systems GmbH

**Return authorization:** RMA-2026-0203
**Issued by:** Meridian Filtration Systems GmbH, Returns Desk, Werkstrasse 21, 70599 Stuttgart, Germany
**Issued on:** 2026-11-22
**Page:** 1 of 2
**Form:** RMA-07 Rev. 4, effective 2026-05-01

| Header item | Entry on this authorization |
| --- | --- |
| Return authorization | RMA-2026-0203 |
| Account (customer) | Ostwald Pharmatechnik GmbH |
| Original sales order | SO-119102 |
| Sales order line | Line 1 |
| Article | VX-8890 |
| Description | Stainless filter housing, 10 in, sanitary clamp |
| Quantity shipped | 24 |
| Date issued | 2026-11-22 |
| Date goods received | 2026-11-24 |
| Reported condition | Damaged in transit |
| Carrier damage report | DR-4471 |
| Return freight paid by | Carrier, under the damage report |
| Contact at the account | K. Reuter, Incoming Goods |
| Issuing clerk | P. Neumann, Returns Desk |

## Page 1 — the request as it reached the desk

The account opened a return request on 2026-11-20 after its incoming goods team refused a pallet of filter housings. Ostwald Pharmatechnik buys these housings in pallet quantities for a filling line that runs under an aseptic regime. The housings are washed and sterilised before they are fitted to the line, so a housing that arrives with a bent clamp face cannot be reworked by the account and is of no use on site.

The pallet was carried on a scheduled groupage trailer from Stuttgart to the account's plant outside Basel. The driver signed the delivery note with a note that the outer carton was crushed on one corner and that two bands were loose. The account's goods-in clerk photographed the pallet before it was opened and raised a damage report with the carrier on the same day. The carrier issued report DR-4471 on 2026-11-21 and accepted the claim on the spot, which means the claim is already logged in our own carrier system and does not depend on the account chasing it.

The account asks for the pallet to be taken back and for the line to be credited. It does not ask for a replacement to be sent on this authorization, because the filling line is not scheduled to run again for several weeks and the account would rather hold the credit until the line is rescheduled.

## Page 1 — what the account shipped back

All twenty-four housings from the pallet were returned. The account repacked them in the damaged pallet, added the original delivery note and the carrier's note, and sent the whole pallet back on the return freight account opened for report DR-4471. Nothing was taken from the pallet at the account: the goods-in clerk recorded the pallet as refused on arrival and it was never opened beyond the photograph of the outer carton.

The delivery note carried by the pallet shows the same article and the same quantity that we shipped. There is no question about the identity of the goods and no second number anywhere in the packet. The article on the pallet is the article on sales order SO-119102, line 1, and the quantity is the quantity we invoiced.

The account has told us it holds the pallet at our dock cost and asks us to arrange collection only if we want the goods back. Because the pallet is already on our own account for the carrier claim, no further freight instruction is needed from the account.

The account's own quality team has asked to be told the outcome so that it can close its incoming-goods nonconformance, and it has asked whether the same article can be supplied again once the line is rescheduled. We have confirmed that the article on sales order SO-119102, line 1, is our standard housing and that it is in stock, so the account can order the same article whenever the filling line is ready. The account's nonconformance will be closed with the inspection finding and the carrier report number as soon as the write-off is posted, so that the two records agree.

## Page 2 — receipt, count and inspection

The pallet arrived at our Stuttgart dock on 2026-11-24. Receiving counted twenty-four housings in four trays of six and confirmed that the trays themselves were intact. The housings were taken to the inspection bench because a damaged-in-transit return is opened there, not at the goods-in gate.

At the bench, the inspector recorded a crushed outer carton, two deformed clamp faces and bruising along the barrel of several housings. The gasket seats on the deformed housings were distorted, and a housing whose clamp face is distorted cannot be made leak-tight by any amount of cleaning. The inspector's finding is recorded below.

| Property checked | Finding | Effect on the article |
| --- | --- | --- |
| Outer carton | One corner crushed, two bands loose | none on the article itself |
| Clamp faces | Two deformed beyond the flatness limit | cannot be made leak-tight |
| Barrel surface | Bruising on nine of twenty-four | cosmetic, no breach |
| Gasket seats | Distorted on the deformed units | no seal possible |
| Package seal | Intact, never opened at the account | traceability preserved |

The inspector's conclusion is that the damaged housings cannot be returned to saleable stock. A housing with a distorted clamp face would have to be re-machined, re-passivated and re-certified before it could be sold again, and the cost of that work is more than the value of the article. The barrels with cosmetic bruising alone could be sold as a second-grade item, but a mixed lot cannot be certified for the aseptic use the account buys for.

## Page 2 — the account's credit and the carrier claim

Under our receiving procedure, a damage claim with a carrier report attached is handled on the account without waiting for the carrier to settle with us. The carrier has accepted report DR-4471, so the account is not asked to hold the value while the claim moves through the carrier's system. The units are taken off saleable stock and credited to the account at the invoiced unit price for the full quantity returned.

The invoiced unit price on SO-119102, line 1, is 76.70 EUR. Twenty-four housings were returned, so the credit due to the account is 1840.80 EUR.

| Line | Quantity | Unit price | Amount | Note |
| --- | --- | --- | --- | --- |
| Returned housings, SO-119102 line 1 | 24 | 76.70 EUR | 1840.80 EUR | credited in full |
| Restocking fee | — | — | 0.00 EUR | no fee on a carrier damage claim |
| Net credit to the account | 24 | 76.70 EUR | 1840.80 EUR | posted with the return receipt |

The credit is expected only; it is posted when the return receipt is completed. Finance raises the write-off for the damaged housings against the carrier claim so the cost lands in the right period, and the carrier's acceptance of report DR-4471 is the backing for that write-off. The account management team will tell the account when the credit has been posted so the account can reconcile it against the October invoice.

## Page 2 — handling of the returned goods

The twenty-four housings are removed from saleable stock. The units with deformed clamp faces and distorted gasket seats are written off, and the barrels with cosmetic bruising go into the same write-off rather than into a second-grade lot, because a mixed pallet cannot carry the certification the account's use requires. No unit goes to repair, because the cost of re-machining would not be recovered at resale.

Nothing from the pallet is held in the quarantine location beyond the time it takes to post the receipt, because the condition is already settled by the inspection and by the carrier report. The pallet itself is returned to the pool once it is empty, and the trays are reused by receiving.

Receiving has kept the pallet label and the account's photograph on the case file. The label carries the same article and the same delivery note number as our own copy, and the photograph shows the crushed corner before the pallet was opened, so the condition at the account's dock and the condition at ours can be read side by side without a dispute. The case file is closed once the credit has been posted and the carrier has settled report DR-4471 with us.

## Approvals

| Step | Owner | Date | Signature |
| --- | --- | --- | --- |
| Return request accepted | Returns Desk, P. Neumann | 2026-11-22 | P. Neumann |
| Pallet received and counted | Receiving, L. Ammann | 2026-11-24 | L. Ammann |
| Incoming inspection | Quality, D. Vogel | 2026-11-24 | D. Vogel |
| Credit and write-off approved | Customer Service, F. Baumann | 2026-11-25 | F. Baumann |

## Appendix — Receiving procedure RC-11: handling a damaged-in-transit return

This appendix is Meridian Filtration Systems' own procedure. It decides what is done with the goods and what the account is owed when a return arrives damaged.

R1. A return whose outer carton is crushed, wet or contaminated is opened at the inspection bench and never at the goods-in gate, so that the condition of the article is recorded before the article is handled.

R2. Where incoming inspection records damage that makes the contents unfit for resale and the carrier's damage report is attached to the case, the units are written off. The returned quantity leaves saleable stock, the write-off is posted against the account, and the account is credited in full at the invoiced unit price. No restocking fee applies where a carrier report is attached.

R3. Where no carrier report is attached, the units are held in the quarantine location and no credit is posted until the claim with the carrier is settled.

R4. Where only part of the quantity is unfit, the sound units are booked back to stock and only the unfit units are written off. The sound units are noted on the return receipt with their quantity and condition.
"""

# --------------------------------------------------------------------------- #
# returns-0054  clean / clean_narrative
# --------------------------------------------------------------------------- #
doc54 = """# Return note — Cedarline Medical Components Inc.

**Return authorization:** RMA-2026-0217
**From:** Returns desk, Halden Instruments LLC, 2200 Foundry Road, Dayton, OH 45404, United States
**Written:** 2026-12-01
**Page:** 1 of 1

| Header item | Entry on this note |
| --- | --- |
| Return authorization | RMA-2026-0217 |
| Account (customer) | Cedarline Medical Components Inc. |
| Original sales order | SO-119233 |
| Sales order line | Line 4 |
| Article | MG-40221 |
| Quantity returned | 100 |
| Date issued | 2026-11-27 |
| Date goods received | 2026-12-01 |
| Why it came back | Goods never ordered by the account |
| Contact at the account | A. Whitlock, Materials Manager |
| Issuing clerk | T. Brewer, Returns Desk |

## What happened

This note records a return that did not come from a defect and did not come from a wrong item, and it is written out in full because the account asked for an explanation rather than a plain credit. Cedarline Medical Components is a contract manufacturer that builds instrument subassemblies on a rolling schedule. On 2026-11-25 its materials manager, A. Whitlock, called the returns desk to say that a carton of one hundred grommet bushings had arrived on their dock with a packing list that did not match any purchase order they could find.

The carton carried our name and our account number, and the packing list inside pointed to sales order SO-119233, line 4. Cedarline did open that order, but its line 4 had already been received and closed in October, in a shipment of the same article. The carton in front of them was a second shipment of the same article on the same line, and the account had not ordered it. Cedarline had every right to refuse it, but the materials manager said the carton had been accepted into the goods-in area before anyone checked it against the open order, so the cleanest path was to return it and let us sort out the record.

Halden Instruments supplies small machined components to a number of contract manufacturers, and Cedarline is one of the accounts that buys on a rolling schedule rather than against fixed annual volumes. Its orders are placed week by week, sometimes for a single line of one article, so a carton that arrives out of turn on an account like this is easy to spot but not always easy to trace. That is why the materials manager called rather than simply refusing the pallet.

## What we found against the order

The order behind the packing list is SO-119233, a routine replenishment order for three bushing lines and two other fittings. Line 4 of that order covers one hundred grommet bushings of article MG-40221, and it was shipped, invoiced and closed on 2026-10-14. There is no second purchase order against the article, and no open requirement on the account that the extra carton could have been picked for.

The order itself is unremarkable. SO-119233 was placed on 2026-10-07 for a mix of bushing lines and fittings, priced from the account's standing price list, and it was released, picked, invoiced and closed in the ordinary way. Nothing on the order was short, damaged or disputed, and the October shipment was accepted by the account without a query. The second carton does not belong to any replacement, backorder or free-of-charge shipment either, because the order carried none.

The extra carton was produced at our Dayton warehouse on 2026-11-21 against a picking instruction that named the same line 4. The picker built the shipment a second time because the line had been reopened by a system flag that was cleared by hand but left the line visible to the pick queue. In plain terms, the warehouse shipped the same order line twice. The account did nothing wrong, and the second carton is ours to take back.

| Source in the file | What it shows | Identifies the shipment as |
| --- | --- | --- |
| Account's call, 2026-11-25 | carton arrived, no matching open order | unordered |
| Packing list in the carton | sales order SO-119233, line 4 | the duplicate line |
| Sales order SO-119233, line 4 | closed and invoiced 2026-10-14 | the order that already shipped |
| Warehouse pick instruction, 2026-11-21 | built the same line a second time | the second, unordered shipment |

## What we are doing about it

The returns desk accepted the carton on 2026-11-27 and opened this authorization for the full quantity. Because no order on the account called for the shipment, the goods are treated as an unordered shipment, and the account is not charged for them and carries no restocking fee. The account is credited at the price carried on the shipment that produced the error, which is the unit price on SO-119233, line 4.

That unit price is 24.50 USD, and one hundred bushings came back, so the credit is 2450.00 USD.

| Line | Quantity | Unit price | Amount | Note |
| --- | --- | --- | --- | --- |
| Grommet bushings returned | 100 | 24.50 USD | 2450.00 USD | unordered shipment |
| Restocking fee | — | — | 0.00 USD | none on an unordered shipment |
| Net credit to the account | 100 | 24.50 USD | 2450.00 USD | posted with the return receipt |

The carton was counted at our dock on 2026-12-01 and the bushings are the article on line 4, unused and in their original bags, so they are booked straight back to stock. No inspection beyond the count was needed, because nothing on the carton is in dispute and the article was already released for this account in October.

The warehouse flag that caused the second pick has been closed, and the pick queue is being reviewed for any other line that was left visible after its order shipped. The account management team has written to Cedarline to apologise for the extra handling and to confirm the credit.

## How the duplicate shipment slipped through

The system flag is worth explaining, because it is the whole cause of the case. When line 4 of SO-119233 was closed in October, the flag that keeps a line in the pick queue was cleared by hand rather than by the close routine. The close routine sets several states at once; when it was bypassed, the line stayed visible to the warehouse, and a picker working the queue a month later built it again. Nothing about the second carton was unusual on its face: the same article, the right account, a real sales order line and a packing list printed from the same data. The picker had no way to know that the line had already shipped, and the account had no reason to expect a carton it did not order.

Two other lines on the same order were checked the same day. Both had been closed by the routine and neither had stayed in the queue, so the fault is confined to the one line that was cleared by hand. Nothing else left the warehouse on the strength of that flag.

## What we are changing

The warehouse is being asked to stop clearing pick flags by hand and to run the close routine instead, so that a shipped line cannot stay visible. The pick queue is being reviewed weekly for lines whose orders have already closed, and any line that appears is held from picking until the order is confirmed. The account management team will check the account's open orders before the next scheduled shipment, so that no requirement is duplicated on our side.

None of this is the account's concern and none of it changes what the account is owed. It is written here because the note is meant to explain the return in full and not only to state the credit.

## What we ask the account to do

Nothing. The returned carton is already at our dock and the account does not need to raise a purchase order, a debit note or a claim. The credit above will appear against the account once the return receipt is posted, and it will be shown separately from the October invoice so the account can reconcile both shipments against its own records. If the account later finds an open requirement for the bushings, it can place a fresh order at the usual price, and the picked stock is on the shelf today.

## Approvals

| Step | Owner | Date | Signature |
| --- | --- | --- | --- |
| Return accepted | Returns Desk, T. Brewer | 2026-11-27 | T. Brewer |
| Carton received and counted | Receiving, M. Diaz | 2026-12-01 | M. Diaz |
| Credit approved | Customer Service, R. Iverson | 2026-12-01 | R. Iverson |

## Appendix — Returns Desk procedure RS-07: unordered shipments

This appendix is Halden Instruments' own procedure. It decides what happens to goods an account says it never ordered.

R1. When an account reports that goods arrived that it never ordered, the desk reconciles the shipment against every open order on the account before any credit is discussed.

R2. If no open order matches the shipment, the goods are treated as an unordered shipment, and a return authorization is raised for the full quantity. The account is not charged for the goods and carries no restocking fee.

R3. The goods are booked back for a count, and the account is credited at the price carried on the shipment that produced the error. Where the shipment that produced the error cannot be identified, the credit is taken at the current list price for the article.

R4. A second shipment of a line that has already shipped and been invoiced is an unordered shipment even though the line number on the packing list matches a real order. The match of a line number does not by itself make the shipment ordered.
"""


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def words(doc: str) -> int:
    return len(re.findall(r"\S+", doc))


def gold(fields):
    return {k: {"value": v, "source": s, "confidence": c} for k, v, s, c in fields}


cases = []

cases.append({
    "id": "returns-0052",
    "queue": "returns",
    "scenario_class": "real_fault",
    "scenario_tag": "wrong_part_number",
    "document": doc52,
    "query": "Which part number should this return be recorded against, and what does the account get back?",
    "trap": "The number the customer quoted and the number on our order line differ by a single character, so both look the same on a quick read.",
    "references": [REF_MS, REF_LUMINA, REF_NETRAY],
    "gold": gold([
        ("rma_ref", "RMA-2026-0148", "Return authorization | RMA-2026-0148", 0.97),
        ("customer", "Brightwater Instrument Services Ltd.",
         "Account (customer) | Brightwater Instrument Services Ltd.", 0.97),
        ("original_order", "SO-118947", "Original sales order | SO-118947", 0.97),
        ("item_sku", "HX-3074-B",
         "the part number on the original sales order line", 0.75),
        ("quantity", 6, "The order behind this case, SO-118947, was placed on 2026-10-29 for six servo drives", 0.97),
        ("reason", "wrong_item", "A return that comes from our own picking error carries no restocking fee", 0.97),
        ("disposition", "replace", "raises the replacement order without charge", 0.85),
        ("received_date", "2026-11-19", "Date goods received | 2026-11-19", 0.97),
        ("credit_amount", 489.60, "giving a credit of 489.60 GBP on the account", 0.85),
        ("currency", "GBP", "The invoiced unit price on the order is 81.60 GBP", 0.97),
    ]),
})

cases.append({
    "id": "returns-0053",
    "queue": "returns",
    "scenario_class": "clean",
    "scenario_tag": "clean_multipage",
    "document": doc53,
    "query": "How are the twenty-four filter housings that arrived damaged to be handled, and what is the credit?",
    "trap": "The damage is obvious, but the handling and the amount must be derived from the receiving rule rather than read from a printed field.",
    "references": [REF_LUMINA, REF_MS, REF_NETRAY],
    "gold": gold([
        ("rma_ref", "RMA-2026-0203", "Return authorization | RMA-2026-0203", 0.97),
        ("customer", "Ostwald Pharmatechnik GmbH",
         "Account (customer) | Ostwald Pharmatechnik GmbH", 0.97),
        ("original_order", "SO-119102", "Original sales order | SO-119102", 0.97),
        ("item_sku", "VX-8890", "Article | VX-8890", 0.97),
        ("quantity", 24, "Receiving counted twenty-four housings in four trays of six", 0.97),
        ("reason", "damaged", "Reported condition | Damaged in transit", 0.97),
        ("disposition", "scrap", "the units are written off", 0.85),
        ("received_date", "2026-11-24", "Date goods received | 2026-11-24", 0.97),
        ("credit_amount", 1840.80, "the credit due to the account is 1840.80 EUR", 0.85),
        ("currency", "EUR", "The invoiced unit price on SO-119102, line 1, is 76.70 EUR", 0.97),
    ]),
})

cases.append({
    "id": "returns-0054",
    "queue": "returns",
    "scenario_class": "clean",
    "scenario_tag": "clean_narrative",
    "document": doc54,
    "query": "Why did Cedarline receive a second shipment, and what credit does it get for the returned bushings?",
    "trap": "The packing list matches a real order line, so the return only makes sense once the appendix rule for unordered shipments is applied.",
    "references": [REF_NETRAY, REF_LUMINA, REF_MS],
    "gold": gold([
        ("rma_ref", "RMA-2026-0217", "Return authorization | RMA-2026-0217", 0.97),
        ("customer", "Cedarline Medical Components Inc.",
         "Account (customer) | Cedarline Medical Components Inc.", 0.97),
        ("original_order", "SO-119233", "Original sales order | SO-119233", 0.97),
        ("item_sku", "MG-40221", "Article | MG-40221", 0.97),
        ("quantity", 100, "a carton of one hundred grommet bushings had arrived", 0.97),
        ("reason", "not_ordered", "Why it came back | Goods never ordered by the account", 0.97),
        ("disposition", "refund", "the account is credited at the price carried on the shipment", 0.85),
        ("received_date", "2026-12-01", "Date goods received | 2026-12-01", 0.97),
        ("credit_amount", 2450.00, "so the credit is 2450.00 USD", 0.85),
        ("currency", "USD", "That unit price is 24.50 USD", 0.97),
    ]),
})


def main():
    os.makedirs(OUT, exist_ok=True)
    problems = []
    for c in cases:
        doc = c["document"]
        wc = words(doc)
        print(f"{c['id']}: words={wc}")
        if not (1600 <= wc <= 1900):
            problems.append(f"{c['id']}: word count {wc} outside 1600-1900")
        for name, cell in c["gold"].items():
            src = cell["source"]
            if cell["value"] is not None and squash(src) not in squash(doc) and len(src) < 12:
                problems.append(f"{c['id']}: source not in doc / too short for {name}: {src!r}")
            elif cell["value"] is not None and squash(src) not in squash(doc):
                problems.append(f"{c['id']}: source not found for {name}: {src!r}")
        path = os.path.join(OUT, c["id"] + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(c, fh, ensure_ascii=False, indent=2)
        print(f"  wrote {path}")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  -", p)
    else:
        print("no problems")


if __name__ == "__main__":
    main()
