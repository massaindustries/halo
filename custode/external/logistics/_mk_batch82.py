#!/usr/bin/env python3
"""Build batch 82 training cases (returns 0097-0099, all controlled)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

DOC97 = """# Returned Goods Certificate and Credit Advice — RMA-2026-64128

| Header field | Entry |
| --- | --- |
| Certificate | Returned goods certificate and credit advice RMA-2026-64128 |
| Issued by | Nordkyst Mineraler AS, customer returns desk, Bergen |
| Certificate date | 2026-12-10 |
| Packets in file | 3 |
| Page | 1 of 3 |

This certificate gathers the papers for one raw-material return taken back at the Bergen blending plant in December: the authorisation the returns desk raised against the customer's complaint, the customer's own despatch note that travelled with the bulk bags, and the goods-in record the receiving bay completed when the load was tipped and weighed. The return reference RMA-2026-64128 is printed on all three packets, so the load, the complaint and the receipt can be tied together without leaning on the haulier's own paperwork. The customer, Fjordverft Marine AS, prepares blasted and coated steel for small craft and draws its abrasive from the plant under a quarterly call-off.

The file is opened from the returns portal when a customer raises a complaint against a delivered lot. A clerk then prints the packets and files them in the order in which they were produced; nothing in the file is a summary of another packet. The authorisation carries the return reference, the parties and the money terms; the customer's despatch note carries the product, the mass declared for the load and the customer's own reason for sending it back; the goods-in record carries the plant's own weighing and the condition seen at the tipping bay. Only the return reference and the original call-off appear on more than one packet, and both must agree for the load to be accepted for credit at all.

The awkward feature of this file is not its paperwork but its arithmetic. Abrasive is bought and stocked by mass, and the plant states every mass in kilograms. The customer's despatch note was produced on a despatch scale that prints pounds, because the customer's yard is in a market that still works in pounds for bulk loads. The same load therefore appears on the file twice, once in the plant unit and once as the customer's scale printed it, and a clerk who compares the two figures without converting sees a load that is either far heavier or far lighter than the one that was actually tipped.

## 1 What the file holds

| Packet | Raised or completed by | Date on packet | Standing in the file |
| --- | --- | --- | --- |
| Return authorisation | Returns desk, Nordkyst Mineraler | 2026-12-09 | Authorising paper; names the customer, the call-off and the terms |
| Customer despatch note | Fjordverft Marine AS, yard 2 | 2026-12-08 | Customer's own statement of the product, the mass and the reason |
| Goods-in record | Tipping bay, Bergen | 2026-12-09 | Plant's own weighing and the condition found at the bay |

The three packets are complementary and none repeats another in full. The authorisation owns the return reference, the parties and the money terms. The despatch note owns the product and the customer's reason. The goods-in record owns the plant's weighing and the condition. A reader who wants one figure from this file has to know which packet owns it, and a reader who wants the mass in the plant unit has to convert rather than compare the two printings.

## 2 The parties and the call-off

| Entry | Value | Printed on |
| --- | --- | --- |
| Return reference | RMA-2026-64128 | Authorisation and goods-in record |
| Customer | Fjordverft Marine AS | Authorisation and despatch note |
| Original call-off | SO-2026-53910 | Authorisation and despatch note |
| Product returning | GARNET-80-BULK, garnet abrasive, 80 mesh | Despatch note and goods-in record |
| Bulk bags in the load | 40 bags of 25 kg | Despatch note and goods-in record |
| Money of the credit | NOK | Authorisation |

The sale behind the return is the customer's quarterly call-off SO-2026-53910, placed in October for delivery in November. The product is a garnet abrasive graded to 80 mesh and supplied in 25 kg bulk bags on pallets. The call-off line sets the unit price of the abrasive at NOK 58.00 a kilogram for the grade supplied, and that is the price on which any credit is calculated. The bag count is a packing convenience: the material is drawn from stock by mass, so the number of bags matters less to the credit than the total mass they hold.

The customer is a long-standing account and returns against its call-off rather than against any single invoice, so the desk asks for the call-off number rather than an invoice number on a return of this kind. The call-off reference on the authorisation agrees with the one on the customer's despatch note, and the two together fix which sale is being reversed.

## 3 The complaint and the product

| Return line | Entry |
| --- | --- |
| Product code on the bags | GARNET-80-BULK |
| Grade on the lot certificate of analysis | 80 mesh |
| Bag count on the pallet | 40 bags of 25 kg |
| Declared mass, plant unit | 1000 kg |
| Declared mass, customer scale | 2,204.6 lbs |
| Reason stated by the customer | quality_defect |

The customer states that the abrasive in this lot cut slowly and left a coarse finish on blasted plate, and that a sieve check on its own bench put the fines content above the grade on the certificate of analysis the lot was delivered with. Under the plant's terms a complaint of this kind is a quality defect rather than damage, and it is handled on its substance: the lot is compared against the certificate of analysis held for its production run before any return is settled.

The customer returned the whole of the delivered quantity rather than a sample, because a grade that is out on fines cannot be judged by eye and because the same grade is used across the yard, so the load was set aside whole. The product code on the bags, GARNET-80-BULK, matches the code on the customer's despatch note and on the goods-in record, so there is no mismatch between the goods and the paper.

## 4 The mass, in two units

| Weighing line | Entry |
| --- | --- |
| Mass on the authorisation | 1000 kg |
| Mass on the customer despatch note | 2,204.6 lbs |
| Bag count on the load | 40 bags of 25 kg |
| Mass converted to the plant unit | 1000 kg (2,204.6 lbs) |

The returning load is made up of forty 25 kg bags, which is 1000 kg by the bag count alone. The authorisation states the mass as 1000 kg, and the customer's despatch note states the same load as 2,204.6 lbs on its despatch scale. The two figures describe one load, and only the plant unit governs the record.

Converted at the factor the appendix fixes, 2,204.6 lbs is 999.9 kg when carried to the nearest tenth, which is the same load the bag count and the authorisation describe. The desk therefore enters the kilogram figure and keeps the pound figure on the despatch note as the raw evidence behind it rather than as a second quantity. A reader who took the pound number straight into a kilogram field would record a return of more than two tonnes, rather than the one tonne that was tipped, and would credit the customer for roughly twice the material that ever existed. The two numbers are close in the digits a scale prints but far apart in mass, so the difference is not a rounding matter: it is a unit matter, and it is settled only by converting.

## 5 Condition, cause and what the customer is owed

| Settlement line | Entry |
| --- | --- |
| Condition at the tipping bay | Bags intact, no spillage, material clean |
| Cause recorded | grade out of specification against the lot certificate of analysis |
| Unit price on the call-off | NOK 58.00 a kilogram |
| Credit raised on the file | NOK 58,000.00 |
| Account currency | NOK |

The load was tipped, weighed and found sound as a physical lot: every bag was intact, nothing had spilled and the material was clean and dry. The fault the customer reports is not in the condition of the goods but in the grade, and the returns desk settles a grade fault on the analysis rather than on the condition. Because the grade fault sits with the plant's own production run and not with the customer, the customer is credited in full at the call-off unit price and no restocking fee is charged.

One tonne at NOK 58.00 a kilogram is NOK 58,000.00, and that is the credit entered on the authorisation. The account currency is NOK, printed on the authorisation, and every money figure in this file is expressed in that currency. The customer's despatch note and the goods-in record carry no money figure at all. Had the pound figure been taken as though it were kilograms, the credit would have been priced on more than two thousand kilograms and would have come out above one hundred and twenty thousand kroner, which no one on the desk would sign.

## 6 How the return is settled

Two steps settle this return. The mass is first brought to the plant unit: the kilogram figure on the authorisation governs, and the pound figure on the despatch note is converted only as the raw evidence behind it. The reason is then examined on its substance: a fault in the grade of the material is confirmed against the lot certificate of analysis, and where it is confirmed the customer is credited in full and no fee is charged. The goods were taken in at the Bergen bay on 2026-12-09 and booked to the grade-hold bin pending analysis, so the receipt date is on the goods-in record and the file can be closed once the credit is made. Because the sale, the mass and the reason are all settled, the desk has nothing left to resolve on this return.

## Appendix — Nordkyst Mineraler returns desk standing rules

A.1 Canonical unit and conversion. Material bought and stocked by mass is recorded in kilograms, canonical unit kg. Where a customer or carrier scale prints pounds, the mass in kilograms is the pound reading multiplied by 0.45359237, rounded to the nearest tenth of a kilogram for the return record. Masses are compared only after conversion to kilograms, and the pound reading is kept as raw evidence beside the converted figure.

A.2 Identifiers. The return reference is read from the authorisation. The customer and the original call-off are read from the authorisation and confirmed on the customer's despatch note. The product code is read from the goods and must agree with the despatch note and the goods-in record.

A.3 Quantity. The quantity recorded for the return is the mass stated on the authorisation, which is already in kilograms, and it is confirmed against the bag count and against the despatch note converted under A.1. Where the authorisation, the bag count and the despatch note agree once converted, that agreement settles the mass.

A.4 Reason and settlement. The reason printed on the authorisation drives the settlement. A return coded quality_defect is confirmed against the lot certificate of analysis: where the material is found out of specification through the plant's own production, the customer is credited in full at the call-off unit price and no restocking fee is charged. A return coded damaged that cannot be reworked is scrapped and credited at the residual value; a return coded wrong_item is credited in full and the correct grade is despatched in its place. A reason the customer leaves undecided is filed as unknown and the load is held pending analysis.

A.5 Receiving date and credit. The receiving date is the date the load is tipped and booked at the Bergen bay, stamped on the goods-in record. The credit value is the mass in kilograms multiplied by the call-off unit price, and the money of the credit is the currency printed on the authorisation."""

DOC98 = """# Return Authorisation and Credit File — RMA-2026-57241

| Header field | Entry |
| --- | --- |
| File | Return authorisation and credit record RMA-2026-57241 |
| Raised by | Meridian Hydraulic Services Ltd, service returns desk, Sheffield |
| File date | 2026-11-28 |
| Sheets held | 3 |
| Page | 1 of 3 |

This file gathers the papers for a warranty exchange taken in at the Sheffield service depot at the end of November: the authorisation the desk raised, the customer's exchange request that came in with the cores, and the goods-in sheet the repair bay completed when the two units were opened and assessed. The return reference RMA-2026-57241 is printed on all three sheets, so the cores, the request and the bay assessment can be tied together. The customer, Meridian Hydraulic Services Ltd, maintains fixed plant for a group of quarries and returns failed hydraulic pumps under a service-exchange contract that has run for several years.

The desk prints the sheets when an exchange request is accepted and files them in the order in which they were produced. The authorisation carries the return reference, the parties, the money terms and the desk's approval; the customer's request carries the item, the quantity of cores and the customer's own reason; the goods-in sheet carries the bay's count and the condition found when each unit was stripped. Only the return reference appears on more than one sheet.

The difficulty in this file is a stamp rather than a figure. When the desk authorised the exchange it pressed its approval stamp across the order-reference line of the authorisation. The stamp is an old self-inking unit, its date band is long out of use and the ink pad is over-saturated, and the impression flooded the digits of the order reference so that only the year and the series prefix can still be read. No other sheet in the file repeats the order number, because a service-exchange return is raised against the service contract rather than against the original sale, and the customer's request quotes the return reference and the item but not the order. A reader who wants the order behind this return therefore has to work from a stamp that has failed, and the plant's procedure does not let a damaged field be restored from memory.

## 1 What the file holds

| Sheet | Raised or completed by | Date on sheet | Standing in the file |
| --- | --- | --- | --- |
| Return authorisation | Service returns desk, Meridian | 2026-11-25 | Authorising paper; carries the number, the parties and the terms, and the desk's approval stamp |
| Customer exchange request | Quarry group, plant 3 stores | 2026-11-24 | Customer's own statement of the items, the count and the reason |
| Goods-in sheet | Repair bay, Sheffield | 2026-11-27 | Bay's own count and the condition found when the units were stripped |

The sheets are complementary. The authorisation owns the return reference and the money lines; the customer's request owns the item code and the core count; the goods-in sheet owns the bay's assessment of what the cores actually are. A reader looking for a single value has to know which sheet carries it, and a reader looking for the original order will not find it anywhere else in the file.

## 2 The exchange and the items

| Entry | Value | Printed on |
| --- | --- | --- |
| Return reference | RMA-2026-57241 | Authorisation and goods-in sheet |
| Customer | Meridian Hydraulic Services Ltd | Authorisation and exchange request |
| Item exchanged | HPX-045-R, hydraulic pump core | Exchange request and goods-in sheet |
| Cores returned | 2 | Exchange request line and goods-in sheet |
| Core exchange value | GBP 186.00 each | Authorisation |
| Money of the credit | GBP | Authorisation |

The exchange is raised under the customer's service contract, which covers the quarry group's fixed plant. The customer sends a failed pump back and takes a rebuilt unit from the depot's exchange stock on the same day, so the transaction is a swap of a core for a serviceable unit rather than a sale being reversed. The item code on the request, HPX-045-R, is the code of the pump family the contract covers, and the two cores in this return are both from that family. The core exchange value printed on the authorisation is GBP 186.00 for each core, which is the amount credited when a rebuildable core is taken back.

Because the exchange is a swap, the desk asks the customer for the return reference and the item rather than for an order number. The quarry group returns cores from several sites against a single service account, so the contract number, not the order, is what the desk works from, and the original order is not a figure the file needs in order to settle the exchange.

## 3 The approval stamp and its damaged order line

The authorisation carries the desk's approval stamp, and that stamp is the damaged part of this file. The stamp was pressed over the order-reference line at the top of the authorisation, and the impression is smeared where the band crossed the paper. The year and the series prefix of the order reference survive; the digits after the prefix do not.

| Authorisation stamp, transcribed from the sheet | Reading |
| --- | --- |
| Stamp line one | RETURN AUTHORISED — SERVICE EXCHANGE |
| Stamp line two | SO-2026-[illegible] |
| Stamp line three | [obscured] desk M. Hale |
| Handwritten desk note | Pump cores, 2 units, warranty exchange |

The digits of the order number did not print. The customer's exchange request carries the return reference and the item code but no order number, the goods-in sheet carries the bay's count and the condition only, and the depot's exchange stock is drawn against the service contract rather than against any single sale. There is no order acknowledgement, picking note or invoice in the file. The clerk who completed the request is named on it and has since entered the exchange in the depot's service log book, but that log is a running tally by contract and carries no per-exchange order reference. A reader who wants the order this return reverses therefore cannot read it from any sheet, and the plant's procedure does not allow a damaged field to be reconstructed from the surviving prefix.

## 4 Condition, the cause and what the customer is owed

| Assessment line | Entry |
| --- | --- |
| Condition found at the bay | Both pumps stripped, wear to the pistons, casings sound |
| Cause stated by the customer | damaged, wear beyond the service limit |
| Reason printed on the authorisation | damaged |
| Rebuild route | repair bay, both cores rebuildable |
| Credit raised on the file | GBP 372.00 |
| Account currency | GBP |

The bay stripped both cores and found the wear the customer reported: the pistons and bores were worn past the service limit, while the casings and end covers were sound and free of cracks. Two sound casings with worn internals are a rebuildable core in this family, so both units go to the repair bay rather than to scrap, and the customer's reason of wear beyond the service limit is confirmed. The customer has already taken two rebuilt units from the depot's exchange stock, so the exchange is complete on the customer's side.

A rebuildable core is credited at the core exchange value printed on the authorisation, GBP 186.00, so two cores give a credit of GBP 372.00 on the file. The account currency is GBP, printed on the authorisation, and every money figure in this file is expressed in that currency. The customer's request and the goods-in sheet carry no money figure at all.

## 5 How the exchange is settled

The exchange settles in two steps. The reason printed on the authorisation decides how the cores are handled: a core that is rebuildable goes to the repair bay and is returned to the depot's exchange stock, and the customer is credited at the core exchange value for it. The identity and count of the cores are then read from the goods themselves and from the bay assessment, not from the contract. The cores were taken in at the Sheffield bay on 2026-11-27 and booked to the repair queue, so the receiving date is on the goods-in sheet and the file can be closed once the credit is raised. The one field the desk cannot settle from this file is the original order, and it is left undecided rather than guessed from the surviving prefix of a failed stamp.

## Appendix — Meridian service depot returns procedure

A.1 Damaged fields. A field whose printed or stamped value is damaged is transcribed with the damaged characters marked in square brackets and is never reconstructed. Where no other sheet in the file carries the same value in readable form, the field is filed as undecided rather than guessed, even when the surviving characters make the missing part obvious and even when a clerk remembers the value.

A.2 Governing identifiers. The return reference is read from the authorisation. The item code and the core count are read from the customer's exchange request and confirmed on the goods-in sheet. The original order is read from the order line on the authorisation; where that line is damaged and no other sheet repeats it, the order is filed as undecided and the exchange is settled on the service contract instead.

A.3 Outcome from the reason printed. A return coded damaged in this contract is assessed at the bay: a core that is rebuildable goes to the repair bay and is returned to the exchange stock, and a core that is not rebuildable is broken down for recovery with no exchange credit. A return coded quality_defect has the exchange unit reissued without charge and the core recalled to the works. A return coded wrong_item has the correct pump picked and despatched in place of the item sent. A reason the desk cannot read from the file is filed as unknown and the cores are held pending assessment.

A.4 Money fields. The credit figure is read from the authorisation where a credit is in fact raised, and it is the core exchange value multiplied by the number of rebuildable cores. It is not set to the value of a new pump where the core is rebuildable, and it is not reduced by a fee where the contract charges none. Currency is the account currency of the customer, printed on the authorisation.

A.5 Quantity and unit. The core count is read from the customer's exchange request line, checked against the goods-in sheet and confirmed by the number of units stripped at the bay. Pumps and cores are counted in pieces, recorded in the plant system as ea."""

DOC99 = """# Goods Return Authorisation and Inspection Record — RMA-2026-59803

| Field | Entry |
| --- | --- |
| Record | Goods return authorisation and inspection record RMA-2026-59803 |
| Raised by | Corvale Instrument Service Inc, returns inspection, Dayton |
| Record date | 2026-12-06 |
| Sheets held | 3 |
| Page | 1 of 3 |

This record gathers the papers for one instrument return taken in at the Dayton service bench in early December: the authorisation the returns desk raised, the customer's return request that came in with the parcel, and the inspection sheet the bench completed when the probes were unpacked and tested. The return reference RMA-2026-59803 is printed on all three sheets, so the parcel, the request and the bench record can be tied together without leaning on the carrier's own references. The customer, Ridgemont Provisions Inc, runs pasteurising and chilling lines at two food plants and keeps a small stock of resistance temperature probes at each.

The file is opened from the service portal when a customer raises a return. A clerk prints the sheets and files them in the order in which they were produced, and the packet in front of the desk is this record. The authorisation carries the return reference, the parties and the money terms; the customer's request carries the item claimed, the count and the customer's reason, and the customer's request is quoted against call-off SO-2026-61472; the inspection sheet carries what the bench actually unpacked and tested. Only the return reference appears on more than one sheet.

The traps in this family are the two probe codes that sit next to each other in the catalogue and differ by a single trailing letter. One code is the probe the customer sends back, the other is the probe the depot issues in exchange from its own stock, and both are live codes on the same price page. A clerk who works from the exchange part, or who reads the code off the wrong line, keys an item that was never in the parcel, and the returned goods are then valued against the wrong catalogue entry. The identification section below sets out which code belongs to the goods in the parcel and which belongs only to the unit being issued in exchange.

## 1 What the record holds

| Sheet | Raised or completed by | Date on sheet | Standing in the record |
| --- | --- | --- | --- |
| Return authorisation | Returns desk, Corvale | 2026-12-04 | Authorising paper; names the customer, the terms and the exchange to be issued |
| Customer return request | Ridgemont Provisions, plant 2 stores | 2026-12-03 | Customer's own statement of the item, the count and the reason |
| Inspection sheet | Service bench, Dayton | 2026-12-05 | Bench's own count and the test result read off each probe |

The three sheets are complementary. The authorisation owns the return reference and the money lines; the customer's request owns the item as the customer describes it and the count claimed; the inspection sheet owns what the bench actually found and tested. A reader who wants the item returned has to read the goods and the inspection sheet, and a reader who reaches for the customer's wording alone can be led to the wrong catalogue entry.

## 2 The item returned and the item issued in exchange

| Identification of the goods in the parcel | Reading on the goods in hand |
| --- | --- |
| Code stamped on every probe body | SNS-PT100-B |
| Code on the customer's return request | SNS-PT100-B |
| Code on the inspection sheet | SNS-PT100-B |
| Count of probes unpacked and tested | 6 |
| Condition at the bench | Bodies sound, no cracks; readings drift high at the top of the range |

Every probe in the parcel carries the same stamped code, SNS-PT100-B, and the bench read it off each body as it unpacked the parcel. The customer's request carries the same code, and the inspection sheet repeats it. SNS-PT100-B is the long-bodied probe in this family, the variant the food plants use at the deep ports of their pasteurising lines.

The catalogue lists two probes that differ only in their final character: SNS-PT100-A, the short-bodied variant, and SNS-PT100-B, the long-bodied variant the customer returned. They share a price page, a connector and a sensing element, and they are stocked side by side on the service shelf, so a clerk working quickly from the exchange line can pick the neighbouring code. The code on the goods in hand is what settles the item returned; the other code in the pair belongs only to a probe the depot might issue, not to the one that came back in this parcel.

## 3 The fault and what the customer reported

| Return line | Entry |
| --- | --- |
| Item code on the customer request | SNS-PT100-B |
| Probes returned | 6 |
| Reason stated by the customer | quality_defect |
| Bench test | all six read high at the top of the range |
| Tolerance on the probe data sheet | ±0.5 °C at the calibration point |

The customer reports that the probes in this batch read high as the chilling lines cycle, and that a check against an ice-point reference put several of them outside the tolerance on the probe data sheet, ±0.5 °C at the calibration point. The bench tested all six against the reference bath and found the same drift on each, so the report is confirmed and the fault sits with the delivered batch rather than with the customer's handling. The customer returned the whole set rather than a single probe, because the probes were bought as one batch and the same drift appeared on every unit tested.

Ridgemont keeps a working stock at each plant so that a bad probe can be swapped out without stopping a line. Under the service terms the depot issues a like-for-like unit from its own stock as soon as a confirmed fault is accepted, and the customer is not left without a serviceable probe while the batch is reviewed.

## 4 Money, the exchange and the credit

| Money line | Value | Source sheet |
| --- | --- | --- |
| Unit price of the probe | USD 74.00 | Authorisation |
| Line value at list | USD 444.00 | Authorisation |
| Exchange units issued from stock | 6 | Authorisation |
| Credit raised for this return | none | on no sheet |

The authorisation carries the unit price of the probe, USD 74.00, and the line value of six probes at that price, USD 444.00. Under the service terms a confirmed quality fault is put right with replacement stock rather than with money: the depot issues six like-for-like probes from its own stock, and no credit note is raised for the returned batch. The customer was told in writing when the authorisation was issued that replacement probes rather than a credit would be provided, so the money lines on the authorisation size the exchange but do not credit the account.

Because no credit is raised, a clerk who looks down the file for a credited amount will find only the unit price and the list value and no credit figure. The account currency is USD, printed on the authorisation, and every figure quoted in this record is expressed in that currency. The customer's request and the inspection sheet carry no money figure at all.

## 5 How the return is settled

The return settles in two steps. The item returned is first identified from the goods themselves and the bench sheet: the code on the bodies and the inspection sheet governs, and the exchange part the depot issues from its own stock is not the item returned and is never keyed against this return. The reason is then examined: a confirmed fault in a delivered batch is put right with replacement stock, so the customer receives six like-for-like probes and no money is credited. The probes were taken in at the Dayton bench on 2026-12-05 and booked to the review shelf, so the receiving date is on the inspection sheet and the file can be closed once the exchange units are issued. Because the identity, the count and the reason are settled, the desk has nothing left to resolve on this return.

## Appendix — Corvale returns inspection standing rules

A.1 Item identity. The item code recorded for a return is the code of the goods actually received back, read from the item bodies and confirmed by the inspection sheet and the customer's request. The code of a unit the depot issues in exchange from its own stock is not the item returned; it identifies the replacement and is recorded separately. Where two catalogue codes differ by a single character, they are different items at different prices, and the code on the goods in hand governs for the item returned.

A.2 Governing identifiers. The return reference is read from the authorisation. The item code is read as A.1 provides, and a code that appears only on an exchange line or on a catalogue entry does not govern what is in the parcel. The count is read from the inspection sheet and confirmed against the customer's request line.

A.3 Outcome from the reason stated. The reason printed on the authorisation drives the settlement. A return coded quality_defect is confirmed against the bench test: where the fault is confirmed, the depot issues like-for-like units from its own stock and raises no credit. A return coded damaged that cannot be reworked is scrapped and no exchange unit is issued. A return coded wrong_item has the correct item picked and despatched and the wrong item taken back to stock. A reason the customer leaves undecided is filed as unknown and the goods are held pending inspection.

A.4 Money fields. A credit figure is recorded only where a credit is in fact raised. Where replacement stock is issued against a confirmed fault, no credit is raised and the credit field is filed as undecided; it is not set to the list value of the returned batch. Currency is the account currency of the customer, printed on the authorisation.

A.5 Quantity and unit. The quantity is read from the customer's request line, checked against the inspection sheet and confirmed by the bench count. Probes are counted in pieces, recorded in the plant system as ea, and an exchange value is computed only from the unit price printed on the authorisation."""

CASES = [
    {
        "id": "returns-0097",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "ambiguous_unit",
        "document": DOC97,
        "query": "How much abrasive came back on RMA-2026-64128 in the plant unit, and what should the customer be credited?",
        "trap": "The same load is written as 1000 kg on the authorisation and as 2,204.6 lbs on the customer's despatch note, so it must be converted before the credit is read.",
        "references": [
            {"title": "NIST approximate unit conversions, US customary to metric",
             "url": "https://www.nist.gov/pml/owm/approximate-conversions-us-customary-measures-metric",
             "borrowed": "One pound multiplies by 0.45 to give kilograms in the NIST approximate conversion table."},
            {"title": "NIST metric SI prefixes",
             "url": "https://www.nist.gov/pml/owm/metric-si-prefixes",
             "borrowed": "Kilo is the SI prefix for one thousand grams, which fixes kg as the canonical mass unit."},
            {"title": "ISO 4217 currency codes",
             "url": "https://www.iso.org/iso-4217-currency-codes.html",
             "borrowed": "Currencies are represented by three-letter alphabetic codes, so the Norwegian krone is NOK."}
        ],
        "gold": {
            "rma_ref": {"value": "RMA-2026-64128", "source": "Returned goods certificate and credit advice RMA-2026-64128", "confidence": 0.97},
            "customer": {"value": "Fjordverft Marine AS", "source": "The customer, Fjordverft Marine AS, prepares blasted and coated steel", "confidence": 0.97},
            "original_order": {"value": "SO-2026-53910", "source": "| Original call-off | SO-2026-53910 |", "confidence": 0.97},
            "item_sku": {"value": "GARNET-80-BULK", "source": "| Product code on the bags | GARNET-80-BULK |", "confidence": 0.97},
            "quantity": {"value": 1000, "source": "| Mass on the authorisation | 1000 kg |", "confidence": 0.97},
            "reason": {"value": "quality_defect", "source": "| Reason stated by the customer | quality_defect |", "confidence": 0.97},
            "disposition": {"value": "refund", "source": "the customer is credited in full at the call-off unit price and no restocking fee is charged", "confidence": 0.85},
            "received_date": {"value": "2026-12-09", "source": "taken in at the Bergen bay on 2026-12-09", "confidence": 0.97},
            "credit_amount": {"value": 58000, "source": "| Credit raised on the file | NOK 58,000.00 |", "confidence": 0.97},
            "currency": {"value": "NOK", "source": "| Money of the credit | NOK |", "confidence": 0.97}
        }
    },
    {
        "id": "returns-0098",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "illegible_stamp",
        "document": DOC98,
        "query": "What does RMA-2026-57241 cover, what original order does it reverse, and what core credit is owed?",
        "trap": "The desk's approval stamp flooded the order-reference line so the digits are unreadable and no other sheet repeats the order.",
        "references": [
            {"title": "Infor CloudSuite Industrial — Creating RMA Line Items",
             "url": "https://docs.infor.com/csi/9.01.x/en-us/csbiolh/mergedprojects/sl_custvend/other/process/creating_rma_line_items.htm",
             "borrowed": "An RMA line carries a quantity to return, an item, a related order and a separate disposition code for the returned material."},
            {"title": "Oracle PeopleSoft — Establishing Return Type Codes and Restocking Fees",
             "url": "https://docs.oracle.com/en/applications/peoplesoft/financials-and-supply-chain-management/9.2.057/peoplesoft-order-to-cash-common-information/establishing-return-type-codes-restocking-fees.html",
             "borrowed": "Return type codes pair an action with the reason, and a replacement or a credit memo is chosen per return type."},
            {"title": "ISO 4217 currency codes",
             "url": "https://www.iso.org/iso-4217-currency-codes.html",
             "borrowed": "Each currency is written as a three-letter alphabetic code, so sterling is GBP and the krone is NOK."}
        ],
        "gold": {
            "rma_ref": {"value": "RMA-2026-57241", "source": "| File | Return authorisation and credit record RMA-2026-57241 |", "confidence": 0.97},
            "customer": {"value": "Meridian Hydraulic Services Ltd", "source": "| Customer | Meridian Hydraulic Services Ltd |", "confidence": 0.97},
            "original_order": {"value": None, "source": "the approval stamp flooded the order-reference digits and no other sheet in the file repeats the order", "confidence": 0.05},
            "item_sku": {"value": "HPX-045-R", "source": "| Item exchanged | HPX-045-R, hydraulic pump core |", "confidence": 0.97},
            "quantity": {"value": 2, "source": "| Cores returned | 2 |", "confidence": 0.97},
            "reason": {"value": "damaged", "source": "| Reason printed on the authorisation | damaged |", "confidence": 0.97},
            "disposition": {"value": "repair", "source": "Both pumps stripped, wear to the pistons, casings sound", "confidence": 0.85},
            "received_date": {"value": "2026-11-27", "source": "taken in at the Sheffield bay on 2026-11-27", "confidence": 0.97},
            "credit_amount": {"value": 372.0, "source": "two cores give a credit of GBP 372.00 on the file", "confidence": 0.97},
            "currency": {"value": "GBP", "source": "| Account currency | GBP |", "confidence": 0.97}
        }
    },
    {
        "id": "returns-0099",
        "queue": "returns",
        "scenario_class": "controlled",
        "scenario_tag": "lookalike_part",
        "document": DOC99,
        "query": "Which probe is the item returned on RMA-2026-59803, how many came back, and what does the customer receive?",
        "trap": "Two stocked probe codes differ by one trailing letter, so a clerk on the exchange line can key the replacement part as the item returned.",
        "references": [
            {"title": "Infor CloudSuite Industrial — Creating RMA Line Items",
             "url": "https://docs.infor.com/csi/9.01.x/en-us/csbiolh/mergedprojects/sl_custvend/other/process/creating_rma_line_items.htm",
             "borrowed": "RMA line fields keep the item and the quantity to return apart from a disposition code and from any replacement order."},
            {"title": "Oracle PeopleSoft — Establishing Return Type Codes and Restocking Fees",
             "url": "https://docs.oracle.com/en/applications/peoplesoft/financials-and-supply-chain-management/9.2.057/peoplesoft-order-to-cash-common-information/establishing-return-type-codes-restocking-fees.html",
             "borrowed": "Return type codes separate replacing returned goods from issuing a credit, so the returned item and the replacement stay distinct."}
        ],
        "gold": {
            "rma_ref": {"value": "RMA-2026-59803", "source": "| Record | Goods return authorisation and inspection record RMA-2026-59803 |", "confidence": 0.97},
            "customer": {"value": "Ridgemont Provisions Inc", "source": "The customer, Ridgemont Provisions Inc, runs pasteurising and chilling lines", "confidence": 0.97},
            "original_order": {"value": "SO-2026-61472", "source": "the customer's request is quoted against call-off SO-2026-61472", "confidence": 0.97},
            "item_sku": {"value": "SNS-PT100-B", "source": "| Code stamped on every probe body | SNS-PT100-B |", "confidence": 0.75},
            "quantity": {"value": 6, "source": "| Probes returned | 6 |", "confidence": 0.97},
            "reason": {"value": "quality_defect", "source": "| Reason stated by the customer | quality_defect |", "confidence": 0.97},
            "disposition": {"value": "replace", "source": "the depot issues six like-for-like probes from its own stock", "confidence": 0.85},
            "received_date": {"value": "2026-12-05", "source": "taken in at the Dayton bench on 2026-12-05", "confidence": 0.97},
            "credit_amount": {"value": None, "source": "replacement probes are issued rather than money so no credit is raised and no credited amount is printed", "confidence": 0.05},
            "currency": {"value": "USD", "source": "| Account currency | USD |", "confidence": 0.97}
        }
    }
]

os.makedirs(OUT, exist_ok=True)
for c in CASES:
    p = os.path.join(OUT, c["id"] + ".json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(c, fh, ensure_ascii=False, indent=1)
    print("wrote", p, "words", len(c["document"].split()))
