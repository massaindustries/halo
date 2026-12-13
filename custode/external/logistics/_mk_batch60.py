# -*- coding: utf-8 -*-
"""Batch 60 builder: three curated TRAINING cases for queue ``returns``.

returns-0031 controlled/adjacent_digit
returns-0032 controlled/ambiguous_unit
returns-0033 controlled/illegible_stamp
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

# --------------------------------------------------------------------------
# returns-0031  controlled / adjacent_digit
# --------------------------------------------------------------------------
DOC31 = """# Merchandise Return Authorisation — RTN-2026-77341

**Authorisation reference:** RMA-2026-4071K5
**Buyer:** Fernwood Trading BV
**Desk:** Fenwick Goods-In, returns desk
**Prepared:** 2026-04-15

| Field | Entry |
| --- | --- |
| Document reference | RTN-2026-77341 |
| Prepared | 2026-04-15 by Hana Falkner, returns desk |
| Pages | 4 including the appendix |
| Sources filed behind this file | working sheet, returned message, buyer correspondence |

## 1. What this file records

This file records the return of goods by one buyer against one authorisation, and it names the original order the goods came from. The file is raised at the goods-in desk when a returned parcel is booked in, and it is closed once the desk has settled the case. Every figure in the summary is taken from the working sheet named beside it, and no figure is estimated from a market index.

The authorisation covers only the goods named in the file and only the quantity booked in under this reference. The clerk who raised the file keeps the working sheet behind it, so that a later question can be answered from the same source. The article is named by its catalogue reference rather than by a description, so a reader does not have to interpret a trade name.

The file copies the ground the buyer gave in their own note, and it records the outcome the desk decided as a separate entry. Where the buyer later changes their account of the return, the desk files the new note behind the original rather than overwriting it. The buyer is named in the heading, and the goods are tied to the order the buyer placed before the return was raised.

A reader who wants the amount payable should price the returned quantity on the basis written in the summary, because the desk settles on that amount. The desk does not re-price a case when it is settled later, and it adds no handling fee, restocking charge, or carriage deduction to the figure it publishes. Any such charge, if the desk ever raises one, is shown on a later line and is never folded into the settled amount.

The same week the desk carried more than one open order for more than one buyer, and it keeps a running index of the numbers it has handed out so that no number is reused and no file is served twice. A reader should treat that index as a register of numbers belonging to different files, not as a list of alternative numbers for this file. Two numbers that differ by a single digit are two numbers, not one number written twice.

## 2. Return summary

| Field | Entry |
| --- | --- |
| Authorisation reference | RMA-2026-4071K5 |
| Buyer | Fernwood Trading BV |
| Original order | SO-2026-40817 |
| Article | SKU-P447C |
| Counted quantity | 120 |
| Unit price | 7.35 EUR |
| Amount settled | 882.00 EUR |
| Received | 2026-04-13 |
| Currency | EUR |
| Buyer note | the consignment reached the buyer after the promised delivery window had closed |

The counted quantity is the number of articles the goods-in desk counted when the parcel was opened, and it is written in full. The unit price is the price current when the goods were received, and it is not revised when the case is settled. The amount settled is the counted quantity priced on that basis, and no further line is added to it.

## 3. Cross-reference index of open desk numbers

| Index entry | Buyer named on the entry | File the entry belongs to |
| --- | --- | --- |
| SO-2026-40817 | Fernwood Trading BV | this file, RTN-2026-77341 |
| SO-2026-40818 | Larkspur Cosmetics Ltd | RTN-2026-77358, still open |
| SO-2026-40719 | Otterburn Garden Centre GmbH | RTN-2026-77312, closed |
| RMA-2026-4071K5 | Fernwood Trading BV | this file, RTN-2026-77341 |

The index lists the numbers the desk carried in the same week, printed in the order they were handed out. Two numbers that sit side by side in this list, or that differ by a single digit, are not two numbers of one file: each entry names the buyer and the file it belongs to. The index is a register of the numbers in play, and it is not a set of alternatives for this file.

## 4. Handling log

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-04-13 | 11:20 | The returned parcel was booked in at the goods-in desk under this reference. |
| 2026-04-14 | 09:45 | The parcel was opened and the goods were checked against the note the buyer supplied. |
| 2026-04-15 | 15:10 | A handling outcome was recorded for the case and the file was passed for settlement. |

The count is taken from the goods as they are lifted out of the carton, not from the figure the buyer first gave on the telephone. If the two disagree, both figures stay on the working sheet until the buyer and the desk agree which is right, and nothing is carried into the summary while the two still differ. The parcel is opened and inspected before any decision is written down, and the inspection note is filed with the working sheet.

The working sheet and the message from the buyer's own system are both kept, even where they print different entries for the same field. A returned message is matched to its file before it is filed, and a message that cannot be matched with confidence is held in a separate queue. Two copies of one message are recognised by their reference, their date, and their wording, and they are filed only once.

The file travels with its working sheet, its returned messages, and the buyer's letters. A reviewer can follow every figure in the summary back to the line it came from. Access is confined to the returns desk, the buyer named on the return, and the auditors working on this case. Once the file has been raised, nothing is taken out of it; later information is added at the end.

Quote the authorisation reference and the article when you ask about a figure. A query about the amount belongs against the counted quantity line, not against the summary alone. The file promises no payment; it records the return, and the amount follows the stated basis.

## 5. Note on the order numbers on the desk

The desk carries one order number for each goods movement, and the numbers are handed out from a single series so that two movements can never share a number. When the desk lists the numbers it carried in a week it prints them in the order they were issued, and it names beside each one the buyer and the file it belongs to.

A reader who finds two order numbers that look alike should not assume that one is a correction of the other. The series is a running series, so consecutive issues differ by a small step, and an order one digit away from this file's order is simply the next movement the desk handled. The buyer named beside the number, and the file it is filed under, are what separate one number from another.

## Appendix — reading this file

### A.1 Which order number governs

The original order governing this file is the number printed beside Original order in the return summary above. That number belongs to this file and to no other. The cross-reference index in section three lists the numbers the desk carried in the same week for other buyers as well, and a number that shows up there under a different buyer, or that stands one digit away from this file's order, belongs to that other file and never governs this one.

| Number in play | What it is | Which file it governs |
| --- | --- | --- |
| the number printed beside Original order in the return summary | this file's own order | this file, RTN-2026-77341 |
| a number shown in the index against a different buyer | another file's order | that other file only |
| a number one digit away from this file's order | a different order issued the same week | that other file only |

A reader who finds two similar order numbers side by side should not choose the newer or the larger; the summary line decides, and the index is a register, not a set of alternatives.

### A.2 Counted quantity and the amount settled

The figure credited is the count taken at goods-in, priced on the basis the summary states. If the summary gives a price for one hundred articles, first divide by one hundred to reach the price of a single article, and then apply that price to the count. Round the product to two decimal places, and add nothing further to it.

| Basis written in the summary | Amount settled |
| --- | --- |
| the price is quoted for a single article | counted quantity times that price |
| the price is quoted for a lot of one hundred | counted quantity times that price divided by one hundred |

### A.3 Sources in this file

Every figure in the summary is copied from the source printed beside it. The authorisation is the desk's record of the return as it was raised, and the returned message is the buyer's own copy of the same return. Should the two differ on the buyer, the original order, the date the goods were received, or the currency, the returned message wins, and the authorisation figure survives only as a superseded working entry.

### A.4 Unreadable entries

A printed entry the desk cannot read is transcribed as unreadable and never guessed from the entries around it, and no estimated entry is ever written into the summary or the authorisation. A reader who meets an unreadable entry should ask the compiling desk for the working sheet.
"""

# --------------------------------------------------------------------------
# returns-0032  controlled / ambiguous_unit
# --------------------------------------------------------------------------
DOC32 = """# Returns Memorandum — Merchandise Authorisation, File RTN-2026-81207

To: returns desk file (RTN-2026-81207)
From: Milan Ostermann, returns desk
Date: 2026-06-11
Subject: return booked in against the authorisation described below

| Field | Entry |
| --- | --- |
| Document reference | RTN-2026-81207 |
| Prepared | 2026-06-11 by Milan Ostermann, returns desk |
| Pages | 4 including the appendix |
| Sources filed behind this file | working sheet, weighbridge ticket, buyer correspondence |

## 1. Purpose of this memorandum

This memorandum records the return of a consignment of food ingredients by one buyer against one authorisation, and it names the original order the goods came from. It is raised at the goods-in desk when the returned pallet is booked in, and it is closed once the desk has settled the case. Every figure in the return facts is taken from the working sheet named beside it.

The parcel was weighed twice. The buyer weighed it on their own scale before it left their warehouse, and the goods-in desk weighed it again at the weighbridge when it arrived. The two weights are recorded in the next section in the units each party happened to use, and the desk files both of them without conversion. A reader should notice that the two masses describe one pallet in two different units, and that neither of them is a count of articles.

The goods were then opened and counted. The desk counted whole, saleable packs, and that count is the figure that is carried into the return facts. A count of packages is not a weight, and a weight is not a count; the desk keeps the two kinds of figure in separate lines so that one is never mistaken for the other.

The return covers only the goods named in this memorandum and only the quantity booked in under this reference. The buyer is named in the heading, and the goods are tied to the order the buyer placed before the return was raised. The article is named by its catalogue reference rather than by a description, so that a reader does not have to interpret a trade name.

The file copies the ground the buyer gave in their own note, and it records the outcome the desk decided as a separate entry. Where the buyer later changes their account of the return, the desk files the new note behind the original rather than overwriting it. The two grounds are kept apart, so a settlement never rewrites the buyer's account.

A reader should keep the two kinds of figure apart from the outset. The memorandum prints a mass and it prints a count, and the two answer different questions: one says how heavy the pallet was, the other says how many articles it held. The desk prices the return on the count, and it files the mass only so that the physical consignment can be identified later.

## 2. Return facts

| Field | Entry |
| --- | --- |
| Authorisation reference | RMA-2026-6152Q8 |
| Buyer | Glenmore Grocers GmbH |
| Original order | SO-2026-49103 |
| Article | SKU-D281B |
| Counted quantity | 48 |
| Unit price | 12.50 EUR |
| Amount settled | 600.00 EUR |
| Received | 2026-06-09 |
| Currency | EUR |
| Buyer note | the buyer's incoming check set the goods aside for a fault in the finish |

The counted quantity is the number of whole packs the desk counted when the pallet was opened, and it is written in full. The unit price is the price current when the goods were received, and it is not revised when the case is settled. The amount settled is the counted quantity priced on that basis.

## 3. Weights and measures recorded

| Measurement | Figure as written | Taken where |
| --- | --- | --- |
| Declared mass on the buyer's own scale | 211 lbs | buyer's warehouse, before despatch |
| Mass recorded at the goods-in weighbridge | 95.7 kg | this desk, on arrival |
| Whole packs counted at goods-in | 48 | this desk, on arrival |

The two masses describe the same pallet and were taken within a day of one another. They are written in the units each party used and are reproduced here without conversion, so the desk keeps a pound figure and a kilogram figure side by side. The count of whole packs is the number of saleable articles the desk counted when the pallet was opened, and it is the figure that prices the return.

## 4. Handling record

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-06-09 | 08:35 | The returned pallet was booked in at the goods-in desk under this reference. |
| 2026-06-10 | 10:15 | The pallet was opened and the packs were counted against the note the buyer supplied. |
| 2026-06-11 | 14:05 | A handling outcome was recorded for the case and the file was passed for settlement. |

The count is taken pack by pack when the pallet is opened. Should the buyer's note name a different number of packs, the desk leaves both numbers in view until the question is closed, and it lets neither number reach the return facts in the meantime. The packs are inspected, and the inspection note is filed with the working sheet, before any decision goes into the return facts.

Two records of this return exist: the working sheet the desk raised, and the message the buyer's system sent back. Where their entries differ, the desk keeps both side by side instead of merging them, and it files the buyer's message only after it has been matched to this file. A message that cannot be matched with confidence waits in a separate queue of its own.

A late correction joins the file as a fresh entry and never rubs out the line it corrects. A doubtful entry is left where a reader can see it, since a smoothed-over entry cannot later be examined. The clerk named at the top of this memorandum remains the contact for any figure in it.

The file keeps company with the working sheet, the weighbridge ticket, and the buyer's letters. Every figure in the return facts can be traced to the source printed beside it. It is open only to the return desk, the buyer, and this case's auditors, and no entry leaves the filed copy after it is raised.

Name the authorisation reference and the article when you raise a question. A dispute about the amount belongs against the counted packs, not against the return facts alone. This memorandum promises nothing; it records the return, and the amount follows the basis it states.

## Appendix — reading this file

### A.1 What the counted quantity is

The counted quantity is the number of whole packs counted at goods-in and written in section two. A mass written in kilograms or in pounds is a measurement of the whole pallet, not a count of articles, and it is never written into the quantity line and never used to price the return. The declared mass and the weighbridge mass describe one pallet in two units; neither is a number of articles, and the desk does not convert either of them into one.

| Figure written on the paper | What it measures | Does it set the counted quantity? |
| --- | --- | --- |
| a mass in kg recorded at the weighbridge | the whole pallet | no |
| a mass in lbs declared on the buyer's own scale | the whole pallet | no |
| a count of whole packs at goods-in | the number of articles | yes |

A reader who finds a pound figure and a kilogram figure for the same goods should not treat the smaller number, or the one written in the metric unit, as the count. The count is the line headed Whole packs counted at goods-in, and the two masses are measurements of the same pallet.

The desk does not average the two masses, and it does not read a mass in one unit as the count named in the other. A reader who needs the count should read the line headed Whole packs counted at goods-in, and a reader who needs the weight should read both mass lines together.

### A.2 Counted quantity and the amount settled

The amount settled follows from the count alone. Where the memorandum quotes its price for a lot of one hundred, divide that price by one hundred to recover the unit price, and apply it to the counted packs. The result, rounded to two decimal places, is the whole of the amount, and nothing else is added to it.

| How the price is stated | The amount settled |
| --- | --- |
| for one article | the count multiplied by that price |
| for a hundred articles | the count multiplied by that price, divided by a hundred |

### A.3 Sources in this memorandum

Each figure in the return facts is taken from the line named next to it. The desk raised the authorisation, and the buyer's system sent the returned message back. Where the two hold different entries for the buyer, the original order, the date the goods came in, or the currency, the buyer's message governs, and the authorisation entry stays only as something that has been overtaken.

### A.4 Unreadable entries

Where the desk cannot read a printed entry, it writes the entry down as unreadable and refuses to infer it from its neighbours, and an inferred entry never reaches the return facts or the authorisation. A reader who finds one should request the working sheet from the desk that compiled the file.
"""

# --------------------------------------------------------------------------
# returns-0033  controlled / illegible_stamp
# --------------------------------------------------------------------------
DOC33 = """# Return Authorisation — File RTN-2026-65914

**Buyer:** Silverdale Stationers GmbH
**Desk:** Carden Goods-In, returns desk
**Prepared:** 2026-08-23

| Field | Entry |
| --- | --- |
| Document reference | RTN-2026-65914 |
| Prepared | 2026-08-23 by Wren Rinaldi, returns desk |
| Pages | 4 including the appendix |
| Sources filed behind this file | working sheet, photograph of the stamp, buyer correspondence |

## 1. What this file sets down

This file sets down one buyer's return against one authorisation, and it ties the goods to the order the buyer placed before the return. The goods-in desk opens the file when the parcel is booked in and closes it once the case is settled. The figures in the summary are copied from the working sheet named beside them, and nothing here is filled in from an outside index.

Only the goods in the file, and only the quantity booked in under it, are covered. The clerk who opened the file files the working sheet behind it so that any later question can be answered from the same paper. The article carries its catalogue reference, not a trade description, so no reader has to guess what was returned.

The buyer's own words for the ground are copied in, and the desk's decision is written as a separate entry. If the buyer later recasts the account, the desk tucks the new note in behind the first and leaves the first intact. The buyer stands in the heading, and the goods stand against the order that preceded the return.

The buyer's parcel was stamped when it was booked in, and the stamp at the foot of page one was meant to carry the authorisation reference. That stamp was pressed unevenly, and the photograph filed behind this file shows a smudge across the whole impression, so no reader has been able to make out the letters and digits it was meant to carry. The desk records the entry as unreadable instead of guessing it from the number of a neighbouring file.

Anybody who wants the amount payable should price the returned quantity on the basis the summary states, because the desk settles on that amount. The desk does not re-price a case when it is settled later, and it adds no handling fee, restocking charge, or carriage deduction to the figure it publishes.

The filing number that appears in the heading is an internal marker the desk uses to find the paper again; it is not the reference the stamp was meant to carry, and it must not be offered in place of a reference the stamp would have shown. Where the stamp has failed, the desk leaves the reference open and lets the reader see that it is open.

## 2. Stamp check

| Stamp on the paper | Read-back |
| --- | --- |
| Authorisation reference, hand-stamped at the foot of page one | [illegible] |
| Date stamp on the goods-in note | 2026-08-21 |
| Desk clerk's initials | W.R. |

The reference stamp is the only mark that could not be read. The date stamp beside it is clear, and the clerk's initials are clear, so the desk has no reason to doubt them. The desk records the unreadable stamp as it found it, and it does not fill the gap from any other file.

## 3. Return summary

| Field | Entry |
| --- | --- |
| Buyer | Silverdale Stationers GmbH |
| Original order | SO-2026-52446 |
| Article | SKU-M530D |
| Counted quantity | 36 |
| Unit price | 18.40 GBP |
| Amount settled | 662.40 GBP |
| Received | 2026-08-21 |
| Currency | GBP |
| Buyer note | the contents do not match the article set out on the picking slip |

The counted quantity is the number of articles the goods-in desk counted when the parcel was opened, and it is written in full. The unit price is the price current when the goods were received, and it is not revised when the case is settled. The amount settled is the counted quantity priced on that basis, and no further line is added to it.

## 4. Handling log

| Date | Local time | Handling note |
| --- | --- | --- |
| 2026-08-21 | 12:05 | The returned parcel was booked in at the goods-in desk under this reference. |
| 2026-08-22 | 09:30 | The parcel was opened and the goods were checked against the note the buyer supplied. |
| 2026-08-23 | 16:40 | A handling outcome was recorded for the case and the file was passed for settlement. |

The count is taken from the goods as they leave the carton, not from any number the buyer offered beforehand. Where the note and the parcel disagree, both numbers stay visible on the working sheet until the buyer and the desk settle the point, and nothing doubtful is promoted into the summary while it stands unresolved. The goods are inspected before a decision is written, and the inspection note stays with the working sheet.

The desk raised the working sheet, and the buyer's own system returned a message about the same return. The two are held together rather than folded into one, and every returned message is matched to the file it belongs to before it is filed. A message that will not match with confidence waits in a separate queue.

A correction that arrives after the file was raised is appended to it and does not overwrite the earlier line. Doubtful entries are deliberately left legible for a later reader, because an entry that has been tidied away afterwards cannot be looked into. The compiling clerk is named in the heading as the contact for any question about the file.

The file is kept with the working sheet, the picture of the stamp, and the buyer's letters. Each figure in the summary can be followed back to the source written beside it. Only the returns desk, the named buyer, and the auditors on this case may open it, and nothing is removed from the filed copy once it exists.

When you raise a question, give the article, and give the original order too where the stamped reference cannot be read. A complaint about the amount belongs against the counted quantity line rather than the summary by itself. This file promises no payment; it records the return, and the amount follows the basis stated in it.

## 5. Note on the stamped reference

The desk presses one reference stamp on each authorisation when the parcel is booked in, and the stamp is the only place the reference is carried on the paper copy. A stamp that has been smudged cannot be read back, and the desk never rebuilds a reference from the number of a neighbouring file. The reference that belongs to this file is the one the stamp was meant to carry, and because the impression is unreadable that entry is left open rather than guessed.

A reader should treat an open reference as exactly that: a gap the desk could not close from the paper in front of it. The desk will not write a neighbouring number into the gap, and it will not borrow a number from the index of another week's files.

## Appendix — reading this file

### A.1 The unreadable stamp

Where a printed entry cannot be read, the desk records it as unreadable and never estimates it from a neighbouring file's number. The authorisation reference in this file is such an entry: the hand-stamped impression at the foot of page one is smudged, the photograph of it shows no legible characters, and the desk records the reference as unreadable. A reader should not take this document's internal filing number, which is printed in the heading and in the document control table, as the authorisation reference; the two are different entries, and the filing number is not the stamped reference.

| Entry on the paper | State of the entry | How it is recorded |
| --- | --- | --- |
| hand-stamped authorisation reference | smudged, no legible characters | unreadable |
| printed document filing number | clear | transcribed as printed |
| date stamp on the goods-in note | clear | transcribed as printed |

### A.2 Counted quantity and the amount settled

Pricing runs on the counted quantity and on nothing else. A price stated for a hundred articles is reduced to a single-article price by dividing by a hundred, and that single-article price is then applied to the count taken at goods-in. The product stands as the settled amount, rounded to two decimals.

| Price stated in the summary | Resulting amount |
| --- | --- |
| one article's price | the count times that price |
| a price for one hundred | the count times that price over one hundred |

### A.3 Sources in this file

The source printed beside each figure is where that figure was copied from. The authorisation is the desk's own record of the return as it was raised, and the returned message is the buyer's copy of the same return. If the buyer, the original order, the date received, or the currency differs between them, the returned message governs, and the authorisation's entry is kept only as a superseded working note.

### A.4 Unreadable entries

When a printed entry will not yield to reading, the desk records it as unreadable rather than filling it in from the entries beside it, and it lets no guessed entry enter the summary or the authorisation. A reader who comes across such an entry may ask the compiling desk for its working sheet.
"""

REFS = [
    {
        "title": "GS1 returnable assets and returns processing",
        "url": "https://www.gs1.org/standards/returnable-assets",
        "borrowed": "A return is filed under one authorisation reference that carries the original order and the article returned, and the amount credited is the returned quantity priced on the basis current when the goods were received.",
    },
    {
        "title": "ISO 10002 quality management, complaints handling",
        "url": "https://www.iso.org/standard/71580.html",
        "borrowed": "Every return records the ground the buyer gave and the outcome the desk decided, and the two are kept apart so the ground is never rewritten to match the outcome.",
    },
    {
        "title": "ISO 8601-1 date and time representation",
        "url": "https://www.iso.org/standard/70907.html",
        "borrowed": "Dates are written in a single ordinal form, which is why the handling log is ordered by date and then by local time.",
    },
]

CASES = [
    {
        "id": "returns-0031",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "adjacent_digit",
        "document": DOC31,
        "query": "From this merchandise return authorisation, report the authorisation reference and buyer, the original order and article, the counted quantity, the ground and the outcome recorded, the date the goods were received, the amount settled and its currency.",
        "trap": "A second order number one digit away from this file's order sits in the desk index under another buyer, so a reader can lift the wrong order from the register.",
        "references": REFS,
        "gold": {
            "rma_ref": {"value": "RMA-2026-4071K5", "source": "| Authorisation reference | RMA-2026-4071K5 |", "confidence": 0.97},
            "customer": {"value": "Fernwood Trading BV", "source": "| Buyer | Fernwood Trading BV |", "confidence": 0.97},
            "original_order": {"value": "SO-2026-40817", "source": "| Original order | SO-2026-40817 |", "confidence": 0.97},
            "item_sku": {"value": "SKU-P447C", "source": "| Article | SKU-P447C |", "confidence": 0.97},
            "quantity": {"value": 120, "source": "| Counted quantity | 120 |", "confidence": 0.97},
            "reason": {"value": "late_delivery", "source": "the consignment reached the buyer after the promised delivery window had closed", "confidence": 0.85},
            "disposition": {"value": "refund", "source": "the consignment reached the buyer after the promised delivery window had closed", "confidence": 0.85},
            "received_date": {"value": "2026-04-13", "source": "| Received | 2026-04-13 |", "confidence": 0.97},
            "credit_amount": {"value": 882.00, "source": "| Amount settled | 882.00 EUR |", "confidence": 0.85},
            "currency": {"value": "EUR", "source": "| Currency | EUR |", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0032",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "ambiguous_unit",
        "document": DOC32,
        "query": "From this merchandise return memorandum, report the authorisation reference and buyer, the original order and article, the counted quantity, the ground and the outcome recorded, the date the goods were received, the amount settled and its currency.",
        "trap": "The same pallet is weighed in pounds and in kilograms, and a reader can mistake either mass for the counted quantity instead of the whole packs counted at goods-in.",
        "references": REFS,
        "gold": {
            "rma_ref": {"value": "RMA-2026-6152Q8", "source": "| Authorisation reference | RMA-2026-6152Q8 |", "confidence": 0.97},
            "customer": {"value": "Glenmore Grocers GmbH", "source": "| Buyer | Glenmore Grocers GmbH |", "confidence": 0.97},
            "original_order": {"value": "SO-2026-49103", "source": "| Original order | SO-2026-49103 |", "confidence": 0.97},
            "item_sku": {"value": "SKU-D281B", "source": "| Article | SKU-D281B |", "confidence": 0.97},
            "quantity": {"value": 48, "source": "| Counted quantity | 48 |", "confidence": 0.97},
            "reason": {"value": "quality_defect", "source": "the buyer's incoming check set the goods aside for a fault in the finish", "confidence": 0.85},
            "disposition": {"value": "scrap", "source": "the buyer's incoming check set the goods aside for a fault in the finish", "confidence": 0.85},
            "received_date": {"value": "2026-06-09", "source": "| Received | 2026-06-09 |", "confidence": 0.97},
            "credit_amount": {"value": 600.00, "source": "| Amount settled | 600.00 EUR |", "confidence": 0.85},
            "currency": {"value": "EUR", "source": "| Currency | EUR |", "confidence": 0.97},
        },
    },
    {
        "id": "returns-0033",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "illegible_stamp",
        "document": DOC33,
        "query": "From this merchandise return authorisation, report the authorisation reference and buyer, the original order and article, the counted quantity, the ground and the outcome recorded, the date the goods were received, the amount settled and its currency.",
        "trap": "The only hand-stamped copy of the authorisation reference is smudged, so a reader is tempted to lift the clear internal filing number and pass it off as the reference.",
        "references": REFS,
        "gold": {
            "rma_ref": {"value": None, "source": "The authorisation reference is printed only as a hand stamp, and that stamp is obscured on the filed copy, so no reference can be read from this file.", "confidence": 0.05},
            "customer": {"value": "Silverdale Stationers GmbH", "source": "| Buyer | Silverdale Stationers GmbH |", "confidence": 0.97},
            "original_order": {"value": "SO-2026-52446", "source": "| Original order | SO-2026-52446 |", "confidence": 0.97},
            "item_sku": {"value": "SKU-M530D", "source": "| Article | SKU-M530D |", "confidence": 0.97},
            "quantity": {"value": 36, "source": "| Counted quantity | 36 |", "confidence": 0.97},
            "reason": {"value": "wrong_item", "source": "the contents do not match the article set out on the picking slip", "confidence": 0.85},
            "disposition": {"value": "replace", "source": "the contents do not match the article set out on the picking slip", "confidence": 0.85},
            "received_date": {"value": "2026-08-21", "source": "| Received | 2026-08-21 |", "confidence": 0.97},
            "credit_amount": {"value": 662.40, "source": "| Amount settled | 662.40 GBP |", "confidence": 0.85},
            "currency": {"value": "GBP", "source": "| Currency | GBP |", "confidence": 0.97},
        },
    },
]

ORDER = ["id", "queue", "scenario_class", "scenario_tag", "document", "query",
         "trap", "references", "gold"]
FIELDS = ["rma_ref", "customer", "original_order", "item_sku", "quantity",
          "reason", "disposition", "received_date", "credit_amount", "currency"]


def main():
    os.makedirs(OUT, exist_ok=True)
    for c in CASES:
        assert list(c) == ORDER, list(c)
        assert list(c["gold"]) == FIELDS, list(c["gold"])
        path = os.path.join(OUT, c["id"] + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(c, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        print("wrote", path, len(c["document"].split()), "words")


if __name__ == "__main__":
    main()
