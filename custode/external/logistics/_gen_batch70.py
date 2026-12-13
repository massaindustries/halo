#!/usr/bin/env python3
"""Generate Batch 70 training cases (returns queue, real_fault tags)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")
os.makedirs(OUT, exist_ok=True)


DOC_0061 = """# Return Authorisation and Receiving Report — File RMA-2026-118254

**Issued by:** Returns and quality desk, Dunmow Aero Fasteners Ltd, Unit 7 Chelmer Industrial Estate, Coventry CV3 4RL, United Kingdom
**Issued:** 2026-11-24
**Sheets in this file:** the authorisation sheet and the goods-in receiving report

| Header item | Entry |
| --- | --- |
| Return authorisation reference | RMA-2026-118254 |
| Account named (customer) | Brackenhall Marine Ltd |
| Original sales order | SO-2026-572883 |
| Article returned | RAV-4480S |
| Date the authorisation was issued | 2026-11-24 |
| Return window closes | 2026-12-24 |
| Papers filed behind this file | authorisation sheet, receiving report, account's claim note |

## 1. What this file holds

Dunmow Aero Fasteners Ltd machines and plates stainless fasteners for marine and aerospace assemblies, and sells them to yards and sub-assembly shops across northern Europe. This file holds two sheets raised about the same return by two desks a few days apart, and the two sheets do not agree on one figure. The authorisation sheet was drawn from the account's claim note before the pallet arrived; the receiving report was completed at the dock while the cartons were open and the parts were counted. The account is the same on both sheets, the order is the same on both sheets, the article is the same on both sheets, and the date of receipt is the same on both sheets, so the disagreement is narrow, but it is a figure that drives money.

A reader should not assume the later sheet is automatically right, or that the earlier one is. This desk keeps a written rule for exactly this situation, and it is set out in the appendix. The rule turns on what each sheet was written to record: one set of figures was carried over from the account's claim, and the other was written at the dock with the parts in front of the clerk. The two sheets were raised by different people, at different times, for different reasons, and each is trustworthy only within the job it was written to do.

## 2. The figure that conflicts

The basis for the credit appears on both sheets, and the two entries differ. The authorisation sheet carries the price the article held in the list that was current when the authorisation was raised. The receiving report carries the price the article held on the day the pallet was booked back in, after a list change took effect at the start of the month. Neither figure is struck through or amended on the face of the sheet, and no note in the file reconciles them.

| Source in the file | Basis stated |
| --- | --- |
| Authorisation sheet, section 4 | GBP 40.00 per pail |
| Goods-in receiving report, line 3 | GBP 34.00 per pail |

The earlier figure of GBP 40.00 was taken from the price list as it stood when the authorisation was written, before the vehicle left the account's yard. The receiving figure of GBP 34.00 is the price that was in force on the date the goods were received, and it is the figure the goods-in clerk copied from the list pinned at the desk on that morning. The note in the file records that the earlier price was never checked against the receipt date, and that it stands on the authorisation sheet only because that sheet was drawn first. The desk keeps the earlier price visible so that credit control can see what was quoted and what was finally paid.

## 3. Return summary

| Item | Entry |
| --- | --- |
| Account | Brackenhall Marine Ltd |
| Article returned | RAV-4480S |
| Quantity counted at the dock | 25 pails |
| Basis for the credit | GBP 34.00 per pail |
| Credit requested | GBP 850.00 |
| Goods received | 2026-11-20 |
| Currency of the credit | GBP |

The quantity counted at the dock is the figure the receiving clerk wrote after unloading, and it is written in full in this summary as the count of record; the authorisation sheet and the receiving report agree on it. The basis for the credit is the price the article carried on the day the goods were received, and it is not restated from the earlier list. The credit requested is the counted quantity multiplied by that basis, with no other line added, and no handling fee or carriage deduction is folded into it.

## 4. Handling log

| Date | Note | By |
| --- | --- | --- |
| 2026-11-20 | Vehicle unloaded; pails counted at the dock with the driver present. | R.M. |
| 2026-11-24 | Authorisation sheet raised from the account's claim note. | J.P. |
| 2026-11-25 | File passed to credit control with both sheets inside. | R.M. |

The dock count was taken once, with the account's driver watching, and it was not revised afterwards. Where the authorisation sheet and the receiving report print different prices for the same basis, the desk keeps both visible in the file until credit control has settled the case, and it does not remove the sheet it did not use. The file is passed on whole, so that an auditor can see which figure was read and which was left.

## 5. Why the goods came back

The account's claim note says the plating on the fastener heads was patchy, that several heads had been struck by the plating tongs, and that the deck of the pails had been scraped where the strapping ran. The receiving clerk saw the same fault at the dock and wrote it into the receiving report; a sample of pails was opened and the parts were inspected under the bench lamp, and the patchy heads were found on the sample rather than on the threads alone. The desk treats the claim note as the ground for the return, because only the account can say what it saw on its own line, and it treats the receiving report as the record of the condition the goods were in when they reached us.

Where the account says the fault was in the threads and the receiving report says only that the heads were patchy, both statements stand in the file, and neither is smoothed away to make the story tidy. The desk keeps the account's account of the return and its own receiving record as two separate entries, and it does not rewrite the claim note to match the outcome it later records. The account's own words are the ground; the outcome follows from the ground under the rule in the appendix and is recorded as a separate entry.

## Appendix — how this file is read

### A.1 Which figure governs the basis

Where the basis printed on an authorisation sheet and the basis printed on a goods-in receiving report disagree, the receiving report governs the basis for any credit, because it carries the price that was in force on the date the goods were received. The authorisation figure is retained in the file as a working entry, but it is not used to price the return. A price copied from a list as it stood when the authorisation was raised is not the price of the return, and the earlier entry is logged as no longer governing.

| Which paper | What it governs |
| --- | --- |
| authorisation sheet | the account, the order, the article, the condition reported, and the ground for the return |
| receiving report | the basis for the credit, the quantity, the condition on arrival, and the date received |

### A.2 How the credit is worked out

The credit is the quantity counted at the dock multiplied by the basis that governs under A.1. Where that basis is quoted for a pack rather than for a single pail, divide the pack basis by the number of pails in the pack before multiplying. The result is taken to two places, and no further line is added to it.

| Basis printed in the file | Credit |
| --- | --- |
| basis for a single pail | counted quantity times that basis |
| basis for a pallet of fifty pails | counted quantity times that basis, divided by fifty |

### A.3 Which source governs, and how a conflict is settled

Three papers sit in this file: the authorisation sheet, the receiving report, and the account's claim note. The authorisation sheet governs the account, the order and the article, because it is drawn from the account's own purchase. The receiving report governs the basis for the credit, the quantity, the condition on arrival and the date of receipt, because it is written at the dock with the goods in view. The claim note governs the ground for the return, because only the account can say what it saw before the vehicle left. Where two sheets conflict on the same field, the desk keeps both entries and settles the field on the rule in A.1 rather than on which sheet was filed first, and it logs the earlier figure as a working entry that no longer governs.

### A.4 Units, dates and money

Pails are counted individually and the count is written in full. Dates are written in a single ordinal form, so 2026-11-20 is the twentieth of November and is not written in any other order. Money is written in the currency printed in the heading, in the three-letter form, and the desk does not convert between currencies. A return is filed under one authorisation reference, and a later correction is added as a supplement rather than written over the earlier line. A figure that conflicts between two sheets is never averaged, and the sheet that does not govern is never amended by the desk.
"""


DOC_0062 = """# Goods Return File — RMA-2026-330915

**Desk:** goods-in and returns, Ilkeston Wire Products Ltd, Ilkeston, Derbyshire
**Form:** RTN-EM-09 Rev. 5 (2026-03) **|** **Opened:** 2026-11-12 **|** **Leaves in the file:** four, including this cover and the appendix
**Scanner note:** the summary leaf was fed through the desk scanner twice; the earlier pass carries the stamp copy 2, the later pass carries the stamp governing.

| Field | Entry |
| --- | --- |
| Return reference | RMA-2026-330915 |
| Returning account | Tallberg Interiors AB |
| Purchase order quoted | SO-2026-60422 |
| Material returned | IWP-7720B |
| Booked in | 2026-11-11 |
| Settlement currency | EUR |
| Desk form | RTN-EM-09 Rev. 5 (2026-03) |
| Handling desk | Returns bay 3, Ilkeston |

## 1. The account, the order and the material

Ilkeston Wire Products draws and finishes light steel wire into shelf standards, hanging rails and display hooks, and supplies shopfitters and interior contractors across Europe. Tallberg Interiors AB of Gothenburg has bought from the plant since 2022. The material sent back under this reference belongs to a single purchase order, SO-2026-60422, placed before the pallets left the plant; no other order and no other account are involved, and the desk therefore files the case against the return reference alone.

The material is a folded shelf upright in white powder coat, catalogued as IWP-7720B and packed twenty to a carton. Tallberg ordered six cartons for a hotel lobby and took them on two pallets in the first week of November. The pallets reached the plant on 2026-11-11 and were booked in the same afternoon. The material is identified by its catalogue reference rather than by a trade description, so a reader never has to guess which upright a sales name refers to, and the same reference is what the plant system uses when the case is priced.

## 2. The account's note

The note that travelled with the pallets is copied into the file exactly as Tallberg wrote it. It says the consignment arrived three weeks after the delivery window that had been booked, and that the lobby fit-out had already been put back twice while the cartons sat at a depot. Tallberg does not say the goods differ from the order, and does not say they arrived damaged; the only complaint is about timing. The desk files the note without paraphrasing it and records what follows from it on a separate line, so that nothing the account wrote is later rewritten to suit the settlement.

Behind the note sits the carrier's own sheet. The two read together describe pallets that missed their booked trailer and were carried on the next one that had room. The cartons themselves came through sound: the goods-in clerk opened a carton and found the uprights straight and the paint unmarked, and wrote that no unit was crushed. What Tallberg lost was time, and the extra crew it had to hold for the rescheduled lobby work is set out in the note.

| Document in the case folder | What it establishes |
| --- | --- |
| account's note | the account's own account of the return, filed without change |
| carrier's sheet | the booked trailer missed and the substitute that carried the load |
| goods-in finding | cartons opened, uprights sound, no damage seen |

## 3. The summary leaf and the second scan

The file runs to four leaves, and the leaf that carries the settlement summary has been scanned twice. The first pass is stamped copy 2 at the foot and is the working copy the desk first typed; the second pass is stamped governing beside the desk initials and carries the numbers as they stood once the cartons had been counted. Both passes show the same return reference, the same account, the same material and the same date of booking. They part company only on the counted pieces and on the sum payable.

This is the duplicate the filing rule is written to set aside. Seen side by side the two passes are alike down to the signature block, and only the small printed marks at the foot of each leaf tell a clerk which pass the desk typed last. Settling on the first pass would price the return on a count the desk had not yet confirmed, and on a line the plant takes back most months that gap changes real money. A duplicate is not a second return and it never doubles what was sent; a reader has to lay the two passes side by side and keep the one the desk typed last.

A desk scans one summary twice when a consignment lands on two pallets and only one booking is filed, which is what happened here: the first count was telephoned up from the bay and the second was entered after the cartons were opened. The desk laid the first pass aside and stamped the second governing, and the clerk is expected to mark the set-aside pass on the folder cover for the audit trail. The set-aside pass is kept, not shredded, behind the governing leaf.

| Pass over the scanner | Stamp at the foot | Pieces booked | Price each | Sum payable |
| --- | --- | --- | --- | --- |
| earlier pass | copy 2 | 16 | EUR 30.00 | EUR 480.00 |
| later pass | governing | 22 | EUR 30.00 | EUR 660.00 |

Only the pieces and the sum move between the passes, because the price each is fixed for the order and stands for the life of the return. The desk rule is that two passes are never averaged and a duplicate never becomes a second return, so the later pass governs and the earlier one is read as a note only.

## 4. Handling log

| Date | Time | Entry |
| --- | --- | --- |
| 2026-11-11 | 15:40 | pallets booked in at returns bay 3 under this reference |
| 2026-11-11 | 09:15 | cartons opened and checked against the account's note |
| 2026-11-12 | 11:20 | outcome entered and the case passed for settlement |

## 5. Settlement and filing

The sum payable is read off the governing pass and is the pieces booked multiplied by the price each for the order. No handling charge, restocking charge or carriage deduction is worked into it; if the desk raises one it goes on a line of its own. Tallberg is asked to query the settlement before the case goes to the archive store, quoting the return reference on this cover rather than the material alone.

| Filing control | Entry |
| --- | --- |
| Folder reference | RTN-2026-88014 |
| Compiled | 2026-11-13, returns desk |
| Leaves | four, this cover and the appendix among them |
| Kept behind the file | goods-in finding, account's note, carrier's sheet, set-aside pass |

## Appendix — the desk's reading rules

A.1 The account's note and the cause we record. Take the note the account sent, copied into the case. The cause we record is whichever line of the table in A.2 the note matches. If the note offers more than one cause, the desk records the one that settles the case, and never edits the note to fit it. If the note offers no cause, the cause is recorded as not established.

A.2 Cause recorded and what follows. What follows is the right-hand entry on the same line as the cause recorded. It is never picked on its own.

| What the account's note says | Cause we record | What we then do |
| --- | --- | --- |
| cartons crushed, uprights bent on the way | transit damage | rework the units and put them back into stock |
| the goods do not match the order line | wrong article despatched | send the correct article out |
| the account has no record of buying this | despatched with no order behind it | repay the account |
| delivery landed after the booked window | arrived outside the promised window | repay the account |
| a finish fault raised at the incoming check | fault present on receipt | write the units off |
| the note gives no cause | cause not established | outcome not established |

A.3 Two passes over the scanner. When one summary has been scanned twice into a case, the desk stamps the later pass governing and the earlier one copy 2; the pass stamped governing, or the one carrying the later desk initials, governs, and any figure that lives only on the earlier pass is set aside. If neither pass carries a mark, the pass the scanner recorded later governs and the earlier one is kept as a note only. Two passes are never averaged, a duplicate never becomes a second return, and a figure found only on the set-aside pass is not filed.

A.4 Pricing the settlement. The sum payable is the pieces booked on the governing pass multiplied by the price each shown for the order. Where the summary quotes a price for a lot of one hundred, work back to the price for one unit before settling. No handling charge, restocking charge or carriage deduction is worked into the sum; any that arises goes on its own line.

A.5 Units, dates and money. Units are counted one by one and written in full. A date is written one way only, so 2026-11-11 is the eleventh of November and never the other order. Money is written in the currency on this cover, in the three-letter form, and the desk does not convert between currencies. Each return is filed under one reference, and a later correction is added as a supplement rather than written over the earlier line.
"""


DOC_0063 = """# Goods Return File — RMA-2026-774068

**Desk:** goods-in and returns, Kelso Gasket & Sealing Ltd, Kelso, Scottish Borders
**Form:** RTN-KG-06 Rev. 1 (2026-04) **|** **Opened:** 2026-11-28 **|** **Leaves in the file:** three, of which two are in this packet
**Packet note:** the file ran to three leaves; the middle leaf is not in the packet and has not been recovered from the scanner.

| Field | Entry |
| --- | --- |
| Return reference | RMA-2026-774068 |
| Returning account | Ashbourne Pumps plc |
| Purchase order quoted | SO-2026-289417 |
| Material returned | KGS-3315R |
| Booked in | 2026-11-26 |
| Settlement currency | GBP |
| Desk form | RTN-KG-06 Rev. 1 (2026-04) |
| Leaves present | two of the three the file ran to |

## 1. The account, the order and the material

Kelso Gasket & Sealing cuts and moulds nitrile and graphite gaskets for pump bodies and pipeline flanges, and supplies pump builders and maintenance contractors. Ashbourne Pumps plc has bought from the plant for nine years and orders to its own maintenance schedule. The material sent back under this reference belongs to one purchase order, SO-2026-289417, placed before the goods left the plant; no other order and no other account are involved, so the desk files the case against the return reference alone.

The material is a spiral-wound graphite gasket, cut to a four-inch flange, packed eight to a pack and catalogued as KGS-3315R. Ashbourne ordered the gaskets against the order above and took them in November. The goods reached the plant on 2026-11-26 and were booked in the next morning. The material is identified by its catalogue reference so that a reader does not have to interpret a trade name, and that reference is what the plant system uses to price the case.

## 2. The account's note

The note that came with the parcel is copied in exactly as Ashbourne wrote it. It says there is no purchase record for this consignment and it came back unopened. Ashbourne does not say the goods were damaged, and does not say they arrived late; the only complaint is that a parcel was sent with no order behind it. The desk files the note without paraphrasing it and records what follows on a line of its own, so that nothing the account wrote is rewritten to suit the outcome.

Stapled behind the note is the delivery note the buyer checked, and it carries no order reference against the consignment, which is why Ashbourne could not tie it to a purchase. The goods-in clerk went through the plant despatch records and confirms that no order line matched the parcel. Goods that turn up against no order are never booked into stock under some other reference, because a pack filed against the wrong order is impossible to trace afterwards; the parcel is held aside, still sealed, until the case is settled.

| Document in the case folder | What it establishes |
| --- | --- |
| account's note | the account's own account of the return, filed without change |
| delivery note | no order reference against the consignment |
| despatch check | no order line matched the parcel |

## 3. The leaf that is not in the packet

The file ran to three leaves and only two are here. The middle leaf, which carried the goods-in count, the price each and the settlement sum, is absent; the desk has been through the folder and the bay tray and has not found it, and no copy has come back from the scanner. Because that leaf is gone, no number for the counted pieces and no number for the sum payable can be read from this packet, and the desk will not invent one.

Everything else survived: the cover, the parties, the order, the material, the date booked and the account's note are on the first leaf, and the handling log and the despatch check are on the last. The desk went through the bay tray and the scanner queue on the morning the gap was spotted, and wrote to the archive store for a copy instead of closing the sum on a guess. The plant rule is that a number that cannot be read off the governing leaf is never estimated and never filled from memory, from a market index or from a similar order; it is recorded as not established, with a note of which leaf carried it, and the case waits until the leaf is found or the desk re-raises it.

| Leaf | In this packet | What it carried |
| --- | --- | --- |
| first leaf | present | account, order, material, date booked, account's note |
| middle leaf | absent | goods-in count, price each, settlement sum |
| last leaf | present | handling log and the desk's check against the despatch records |

The desk keeps a short note of the search beside the packet, so that a later reader can see the gap was looked for and not merely missed. The note records the morning the gap was noticed, the places the clerk looked, and the day the archive store was written to; it does not record a figure, because no figure was ever read. Kept with it is the scanner slip for the packet, which shows the first and last leaves passing the feeder with no second pass between them, which is why the middle leaf is treated as absent rather than as filed out of order. A gap of this kind is a records fault and not a return fault: the account sent the goods back correctly, and the plant lost the sheet that priced them. The case is therefore not closed on the amount, and the account is told, when it asks, only that the settlement waits on a recovered leaf.

## 4. Handling log

| Date | Time | Entry |
| --- | --- | --- |
| 2026-11-26 | 14:25 | parcel booked in at returns bay 4 under this reference |
| 2026-11-27 | 10:05 | packs opened and checked against the despatch records |
| 2026-11-30 | 16:30 | outcome entered; the middle leaf found to be missing |

## 5. What can be settled and what cannot

The parties, the order, the material and the date booked all read off the leaves that are here. The cause we record follows from the account's note, and what follows from the cause is set by the rule in the appendix. What cannot be read is the counted pieces and the sum payable, because the leaf that carried them is gone. The desk files the case with those two lines recorded as not established, and it does not round the sum, guess it from a similar order, or lift a figure out of the account's own message. Those lines can be filled in later, if the leaf turns up, without disturbing anything already settled on the file. The account is not asked to re-send the goods while the amount is unsettled, and no charge is raised against a leaf the desk cannot read. The clerk who found the gap signs the search note, so that the reason the case is still open is a person and a date rather than a shrug.

| Filing control | Entry |
| --- | --- |
| Folder reference | RTN-2026-50177 |
| Compiled | 2026-12-01, returns desk |
| Leaves received | two of the three the file ran to |
| Kept behind the file | goods-in finding, account's note, delivery note, despatch records |

## Appendix — the desk's reading rules

A.1 The account's note and the cause we record. Take the note the account sent, copied into the case. The cause we record is whichever line of the table in A.2 the note matches, and if the note offers no cause the cause is recorded as not established. The note is never edited to fit what follows.

A.2 Cause recorded and what follows. What follows is the right-hand entry on the same line as the cause recorded, and is never picked on its own.

| What the account's note says | Cause we record | What we then do |
| --- | --- | --- |
| the goods do not match the order line | wrong article despatched | send the correct article out |
| cartons crushed, uprights bent on the way | transit damage | rework the units and put them back into stock |
| the account has no record of buying this | despatched with no order behind it | repay the account |
| delivery landed after the booked window | arrived outside the promised window | repay the account |
| a finish fault raised at the incoming check | fault present on receipt | write the units off |
| the note gives no cause | cause not established | outcome not established |

A.3 A leaf that is missing. When a leaf of a file is absent, every entry that lived only on that leaf is recorded as not established, with a note of which leaf carried it. No such entry is filled from memory, from a market index, from a similar order or from the account's own message. When the leaf is found, or the desk re-raises it, the entry is added as a supplement and the earlier record is kept.

A.4 Pricing the settlement. The sum payable is the pieces booked on the governing summary multiplied by the price each shown for the order. Where the summary quotes a price for a lot of one hundred, work back to the price for one unit before settling, and no handling charge, restocking charge or carriage deduction is worked into the sum.

A.5 Units, dates and money. Units are counted one by one and written in full. A date is written one way only, so 2026-11-26 is the twenty-sixth of November and never the other order. Money is written in the currency on this cover, in the three-letter form, and the desk does not convert between currencies.
"""


REFS = [
    {
        "title": "Wikipedia — Return merchandise authorization",
        "url": "https://en.wikipedia.org/wiki/Return_merchandise_authorization",
        "borrowed": "How an authorisation ties a returned article to the original order and to the account, and why the desk keeps the return reason separate from the settlement.",
    },
    {
        "title": "Wikipedia — Reverse logistics",
        "url": "https://en.wikipedia.org/wiki/Reverse_logistics",
        "borrowed": "That a returned article passes a gatekeeping step where the plant decides its fate before it re-enters good stock, and that the count taken on arrival drives the credit.",
    },
    {
        "title": "ISO 10002:2018 — complaints handling",
        "url": "https://www.iso.org/standard/71580.html",
        "borrowed": "That a case records separately the ground the customer gave and the outcome the organisation decided, so that neither entry rewrites the other.",
    },
]


def case(cid, tag, document, query, trap, gold):
    return {
        "id": cid,
        "queue": "returns",
        "scenario_class": "real_fault",
        "scenario_tag": tag,
        "document": document,
        "query": query,
        "trap": trap,
        "references": REFS,
        "gold": gold,
    }


CASE_0061 = case(
    "returns-0061",
    "conflicting_sources",
    DOC_0061,
    "From this return authorisation and receiving report, report the authorisation reference and the account, the original order and the article, the quantity and the ground, the outcome recorded, the date the goods were received, the credit requested and its currency.",
    "The basis for the credit is printed twice and differs, so a reader must apply the file's own precedence rule rather than trust the later sheet or the first one filed.",
    {
        "rma_ref": {"value": "RMA-2026-118254",
                    "source": "| Return authorisation reference | RMA-2026-118254 |", "confidence": 0.97},
        "customer": {"value": "Brackenhall Marine Ltd",
                     "source": "| Account named (customer) | Brackenhall Marine Ltd |", "confidence": 0.97},
        "original_order": {"value": "SO-2026-572883",
                           "source": "| Original sales order | SO-2026-572883 |", "confidence": 0.97},
        "item_sku": {"value": "RAV-4480S",
                     "source": "| Article returned | RAV-4480S |", "confidence": 0.97},
        "quantity": {"value": 25,
                     "source": "| Quantity counted at the dock | 25 pails |", "confidence": 0.97},
        "reason": {"value": "quality_defect",
                   "source": "the plating on the fastener heads was patchy", "confidence": 0.85},
        "disposition": {"value": "scrap",
                        "source": "goods written off and scrapped", "confidence": 0.85},
        "received_date": {"value": "2026-11-20",
                          "source": "| Goods received | 2026-11-20 |", "confidence": 0.97},
        "credit_amount": {"value": 850.0,
                          "source": "| Credit requested | GBP 850.00 |", "confidence": 0.85},
        "currency": {"value": "GBP",
                     "source": "| Currency of the credit | GBP |", "confidence": 0.97},
    },
)

CASE_0062 = case(
    "returns-0062",
    "duplicate_copy",
    DOC_0062,
    "Please file this return and give me the buyer, original order, article, counted quantity, ground, outcome, date received, amount payable and currency, allowing for the summary page that the scanner captured twice.",
    "The summary page appears twice in the scan and the earlier duplicate, stamped copy 2, carries a stale quantity and amount that the plant rule sets aside.",
    {
        "rma_ref": {"value": "RMA-2026-330915",
                    "source": "| Return reference | RMA-2026-330915 |", "confidence": 0.97},
        "customer": {"value": "Tallberg Interiors AB",
                     "source": "| Returning account | Tallberg Interiors AB |", "confidence": 0.97},
        "original_order": {"value": "SO-2026-60422",
                           "source": "| Purchase order quoted | SO-2026-60422 |", "confidence": 0.97},
        "item_sku": {"value": "IWP-7720B",
                     "source": "| Material returned | IWP-7720B |", "confidence": 0.97},
        "quantity": {"value": 22,
                     "source": "| later pass | governing | 22 | EUR 30.00 | EUR 660.00 |", "confidence": 0.97},
        "reason": {"value": "late_delivery",
                   "source": "the consignment arrived three weeks after the delivery window", "confidence": 0.85},
        "disposition": {"value": "refund",
                        "source": "repay the account", "confidence": 0.85},
        "received_date": {"value": "2026-11-11",
                          "source": "| Booked in | 2026-11-11 |", "confidence": 0.97},
        "credit_amount": {"value": 660.0,
                          "source": "| later pass | governing | 22 | EUR 30.00 | EUR 660.00 |", "confidence": 0.97},
        "currency": {"value": "EUR",
                     "source": "| Settlement currency | EUR |", "confidence": 0.97},
    },
)

CASE_0063 = case(
    "returns-0063",
    "missing_page",
    DOC_0063,
    "Read this return packet and give me the buyer, original order, article, counted quantity, ground, outcome, date received, amount payable and currency, noting that one page of the packet is missing.",
    "The settlement page, page 2 of 3, is absent, so the counted quantity and the amount payable cannot be read while every other field still can.",
    {
        "rma_ref": {"value": "RMA-2026-774068",
                    "source": "| Return reference | RMA-2026-774068 |", "confidence": 0.97},
        "customer": {"value": "Ashbourne Pumps plc",
                     "source": "| Returning account | Ashbourne Pumps plc |", "confidence": 0.97},
        "original_order": {"value": "SO-2026-289417",
                           "source": "| Purchase order quoted | SO-2026-289417 |", "confidence": 0.97},
        "item_sku": {"value": "KGS-3315R",
                     "source": "| Material returned | KGS-3315R |", "confidence": 0.97},
        "quantity": {"value": None,
                     "source": "the goods-in count and the settlement figures lived on the middle leaf, which is absent", "confidence": 0.05},
        "reason": {"value": "not_ordered",
                   "source": "there is no purchase record for this consignment and it came back unopened", "confidence": 0.85},
        "disposition": {"value": "refund",
                        "source": "repay the account", "confidence": 0.85},
        "received_date": {"value": "2026-11-26",
                          "source": "| Booked in | 2026-11-26 |", "confidence": 0.97},
        "credit_amount": {"value": None,
                          "source": "the middle leaf, page 2 of 3, is not present, so no amount can be read", "confidence": 0.05},
        "currency": {"value": "GBP",
                     "source": "| Settlement currency | GBP |", "confidence": 0.97},
    },
)


def main():
    for c in (CASE_0061, CASE_0062, CASE_0063):
        p = os.path.join(OUT, c["id"] + ".json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(c, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print("wrote", p, len(c["document"].split()), "words")


if __name__ == "__main__":
    main()
