# -*- coding: utf-8 -*-
import json, os

DOC1 = """# Spot Rate Fax Bundle - Hamburg to Prague Road Movement

**Document no:** SQ-2027-3184  
**Bundle received:** 2026-11-19  
**Desk:** Elbe Cargo Partners, Hamburg rate desk  
**Page:** 1 of 4

| Sheet in the bundle | Copied | Role in the bundle |
|---|---|---|
| Fax transmission sheet | 2026-11-19 | Cover page listing what follows |
| Rate sheet, first copy | 2026-11-06 | Copy taken when the rate was first sent |
| Rate sheet, second copy | 2026-11-17 | Copy re-sent after the base rate was corrected |
| Shipper weight note | 2026-11-17 | Tenders the consignment mass in pounds |

## 1. What this bundle is and why there are two copies

This bundle is the fax file the Hamburg desk keeps for one spot rate on a road movement, together with the shipper's weight note. The rate was sent once on 2026-11-06 and sent again on 2026-11-17 after the desk corrected the base rate. Both copies now sit in the same file, and only the second copy is the live price. A planner who opens the bundle sees the same quotation number printed twice, once with the previous base rate and once with the corrected figure, and has to decide which copy prices the movement.

The quotation number SQ-2027-3184 is printed on both copies and does not change between them. Everything else a planner needs is stable: the shipper, the lane, the equipment, the currency and the surcharge line.

A planner must not build a message by taking one figure from the first copy and another from the second. The two copies describe one movement at two moments, and the appendix says which copy governs. Where the two copies agree, an entry is safe to take from either. Where they disagree, only the second copy is read, and the earlier figure is left out of the reply even when it looks more favourable.

## 2. Parties, lane and equipment

| Entry | Value | Printed on |
|---|---|---|
| Shipper | Weidmann Precision Parts GmbH | Both copies |
| Origin | Hamburg, DE | Both copies |
| Destination | Prague, CZ | Both copies |
| Lane as quoted | Hamburg DE to Prague CZ | Both copies |
| Equipment quoted | 40 ft dry van | Both copies |
| Incoterm of the underlying sale | DAP Prague | Weight note and both copies |
| Currency of the quotation | EUR | Both copies |

The underlying sale is on DAP terms: the shipper delivers to the named place and carries the risk of the road leg until the goods are handed over in Prague. The quotation therefore covers the main road leg and the origin handling, and it stops at the named destination. The shipper named on both copies is the party that asked for the rate, and the weight note of 2026-11-17 is the sheet that tenders the cargo.

The equipment is quoted as an ordinary dry van. The cargo is machined steel components on pallets, strapped and wrapped, and it needs no temperature control, so the dry van is the correct unit of equipment whatever the two copies say about the total. Nothing in the file asks for a flatbed, a reefer or a tanker, and the desk does not read the equipment from the surcharge line.

## 3. The two copies, and the one line that moved

The table below puts the two copies side by side. The first copy is the one dated 2026-11-06; the second copy is the one dated 2026-11-17. Money is shown in euro.

| Line | First copy, 2026-11-06 | Second copy, 2026-11-17 |
|---|---|---|
| Road base rate | EUR 1,798.00 | EUR 1,854.00 |
| Bunker and fuel surcharge | EUR 240.00 | EUR 240.00 |
| Origin handling | EUR 72.00 | EUR 72.00 |
| All-in charge per van | EUR 2,038.00 | EUR 2,094.00 |
| Chargeable weight basis | 16,450 kg | 16,450 kg, tendered as 36,266 lb |
| Term of the quotation | open until withdrawn | open until withdrawn |

The two copies disagree on one line: the base rate. The first copy printed the previous figure of EUR 1,798.00 and carried an all-in charge of EUR 2,038.00; the second copy corrected the base rate to EUR 1,854.00 and the all-in charge to EUR 2,094.00, leaving the surcharge and the handling charge unchanged. The earlier copy stays in the file only so that the change is visible; it is not to be used for pricing the movement.

| Copy note | Desk remark |
|---|---|
| First copy sent | Base rate typed before the correction was approved |
| Second copy sent | Base rate corrected and the rate re-sent to the shipper |
| Origin handling | Unchanged on both copies |
| Surcharge | Unchanged on both copies |

Nothing else on the rate sheet changed between the two copies. The shipper, the lane, the equipment, the currency and the handling charge are identical in both, so the only live question in section 3 is which base rate is read.

## 4. The mass written in two units

The cargo was weighed on the shipper's floor scale, which reports in pounds, and the desk records the same consignment in kilograms because the loading sheet, the customs entry and the invoice all work in kilograms.

| Weight entry | Value as printed | Sheet |
|---|---|---|
| Chargeable weight, metric | 16,450 kg | Second copy |
| Mass as tendered by the shipper | 36,266 lb | Weight note and second copy |
| Pallet count | 20 pallets | Weight note |

The two mass figures describe one consignment. At the conversion the appendix fixes, 36,266 lb is 16,450 kg, and the rate prices the whole van rather than each kilogram, so the two spellings do not create a second conflict. The desk writes only the kilogram figure back to the rate file, and the kilogram figure is the one a downstream system should read. A clerk who pastes the pound figure into a kilogram field records a number more than twice too large, and the appendix forbids it.

## 5. The term of the rate, and its standing

Neither copy fixes a calendar end date. Both copies state the term as open until withdrawn, and no other sheet in the bundle gives a closing date for the rate, so the desk treats the end of the term as unstated.

| File note | Value |
|---|---|
| Term as printed on both copies | open until withdrawn |
| Calendar end date printed anywhere | none |
| Sent to the shipper, acknowledged | yes |
| Counter-signature received | none |
| Refusal in writing | none |

The standing of the quotation is read from the file and not from anything printed on the face of a copy. The rate was sent to the shipper, the shipper acknowledged it, no refusal was logged and no counter-signature was returned, so the desk holds the rate as an open offer to be quoted onward while the term stands, and the term has no printed close. The desk does not read a lapsed term from a missing date, and it does not read a commitment from an acknowledgement alone.

## 6. What the quotation excludes

| Excluded item | Why it is excluded |
|---|---|
| Import duty and VAT at destination | Buyer's account under DAP |
| Unloading at the destination | Raised by the receiving site |
| Cargo insurance | Not part of the carriage price |
| Waiting time beyond two hours | Raised separately if the van is held |
| Storage after delivery | Raised separately by the destination site |

The quotation is a carriage price on one van. It covers the road leg, the origin handling and the bunker adjustment, and it stops when the van is unloaded at the named destination. Anything raised after that point is billed on its own document and is not part of the all-in figure in section 3.

## 7. How the bundle is read as one file

The fax bundle is a file, not a single sheet, and each sheet in it has one job. A rate clerk assembling a reply keeps those jobs apart.

| Sheet | What it is for |
|---|---|
| Transmission sheet | Lists the sheets that follow |
| First copy of the rate sheet | Shows the base rate before the correction |
| Second copy of the rate sheet | Shows the corrected base rate that governs the movement |
| Weight note | Tenders the cargo with the mass in pounds |

A clerk who reads the transmission sheet alone sees only a list; the sheet that prices the movement is the second copy of the rate sheet. A clerk who reads the first copy alone sees the previous price.

## Appendix - copy precedence, canonical unit and term rules

This appendix is the Hamburg desk's own standing procedure. It decides the hard points in this bundle: which copy governs, which unit is canonical, and how an open term is treated.

**A. Copy precedence.** When two copies of one quotation number sit in one file, the copy that carries the later issue date governs every priced entry, and the earlier copy is read as superseded. If the two copies disagree on a line, the later copy's figure is taken and the earlier figure is disregarded, even when the earlier figure is lower. The earlier copy is never used to correct a line on the later copy, and a value is never averaged across the two copies.

**B. Canonical unit of mass.** The canonical unit for mass on this desk is the kilogram. When a mass is tendered in pounds, convert it with 1 lb = 0.453592 kg and round to the nearest whole kilogram, then treat the kilogram figure as the printed weight. Both spellings may stay in the file, but only the kilogram figure is written back to the rate file, and a pound figure is never recorded as though it were kilograms.

**C. Standing of a quotation.** The desk does not print the standing of a quotation on the face of a sheet; it reads it from the file. A rate sent to the shipper and not refused and not counter-signed is read as an open offer, to be quoted onward while its term stands. A counter-signed rate is read as committed, a rate refused in writing as withdrawn, and a rate whose stated term has closed with no counter-signature as lapsed.

**D. Open term.** If the rate states its term as open and no calendar end date is printed on any sheet in the file, the closing date cannot be fixed from the bundle and the end of the term is left undecided rather than guessed from a superseded copy or from the currency of the acknowledgement.
"""

DOC2 = """# Carrier Rate Confirmation - Two References One Digit Apart

**Document no:** RC-2027-6440  
**Confirmation issued:** 2026-11-12  
**Issued by:** True North Freight Services, Montreal desk  
**Page:** 1 of 2

| Sheet in the file | Date | Role |
|---|---|---|
| Issue ledger | 2026-11-12 | Lists the confirmations issued this season |
| Confirmation ...440 | 2026-10-02 | Prices the Calgary movement |
| Confirmation ...449 | 2026-10-02 | Prices a different movement on the same desk |

## 1. What this confirmation is and how references are issued

This file holds the Montreal desk's issue ledger for one shipping season, followed by two confirmations that left the desk on the same morning. Both confirmations carry the same prefix and the same first three digits, and they differ only in the last digit of the reference. The ledger is the desk's control sheet: every confirmation is written there the moment it is issued, in strict sequence, so that no two movements can ever carry the same reference.

| Ledger line | Reference | Issued | Shipper | Lane |
|---|---|---|---|---|
| 268 | RC-2027-6440 | 2026-10-02 | Northgate Mill Supply Ltd. | Montreal CA to Calgary CA |
| 269 | RC-2027-6449 | 2026-10-02 | Northgate Mill Supply Ltd. | Montreal CA to Halifax CA |

The two references sit next to each other because the desk priced two movements for the same shipper on the same morning. That is exactly why a planner must read the lane as well as the reference: the digits alone do not tell the two files apart, and the shipper is the same on both lines. The ledger is kept in the order in which the references were issued, and a later reference never replaces an earlier one unless the desk writes an amendment on the ledger page itself.

## 2. The movement the desk was asked about

The shipper asked for a rate on a road movement from its plant near Montreal to a customer in Calgary. The movement is a single full van of packaged goods, collected at the shipper's dock and delivered to the Calgary site. The desk priced the move per van, with the fuel surcharge shown as its own line rather than folded into the base.

| Entry | Value |
|---|---|
| Shipper | Northgate Mill Supply Ltd. |
| Origin | Montreal, CA |
| Destination | Calgary, CA |
| Lane as quoted | Montreal CA to Calgary CA |
| Equipment quoted | 53 ft dry van |
| Incoterm of the underlying sale | DAP Calgary |
| Currency of the confirmation | CAD |

The second confirmation, reference RC-2027-6449, prices a movement from the same plant to Halifax. It is a different lane and a far shorter haul, and its rate body carries different charge lines. A planner who takes the total from that file and writes it against the Calgary reference would be quoting the wrong movement, so the two files must be kept apart.

## 3. Rate body for reference RC-2027-6440

The lines below are the ones that price the Calgary movement. All money is in Canadian dollars.

| Charge line | Amount |
|---|---|
| Road base rate, dry van | CAD 3,410.00 |
| Fuel surcharge | CAD 395.00 |
| All-in charge per van | CAD 3,805.00 |

| Weight and term | Value |
|---|---|
| Chargeable weight | 17,300 kg |
| Basis of charge | per van, full load |
| Term of the confirmation | ends 2026-10-31 |

The base rate and the fuel surcharge are both printed in Canadian dollars, and the all-in charge is the sum the shipper sees. The confirmation prices the whole van, so the chargeable weight is recorded for the file and for the dock but does not multiply the rate. The term is fixed on the face of this body and ends on 2026-10-31.

## 4. Rate body for reference RC-2027-6449

The second body is included only so the desk can show the two files side by side. It prices the Halifax movement and is not to be read for the Calgary lane.

| Charge line | Amount |
|---|---|
| Road base rate, dry van | CAD 1,180.00 |
| Fuel surcharge | CAD 140.00 |
| All-in charge per van | CAD 1,320.00 |

The reference RC-2027-6449, the Montreal to Halifax lane and the CAD 1,320.00 all-in charge belong to the Halifax file. Nothing in this body states a term that matches the Calgary movement, and the desk keeps it on the ledger page only to show that both references were issued on the same day.

## 5. Standing of the two confirmations

Neither body has been counter-signed, and the desk has logged no refusal against either. The term of the Calgary confirmation has closed: it ended on 2026-10-31, and the desk assembled this file on 2026-11-12, more than a week later.

| File note | Reference it concerns |
|---|---|
| Sent to shipper, acknowledged | RC-2027-6440 |
| Term ended before the file was assembled | RC-2027-6440 |
| Counter-signature received | none on either file |
| Refusal in writing | none on either file |

The desk keeps the file together because two references issued on one day for one shipper can look like one movement. Neither the acknowledgement nor the passage of the term changes which reference prices the Calgary lane; the file is read by matching the reference to its lane and its shipper, and never by the last digit alone.

## 6. Service notes and what the van can carry

The desk wrote the two bodies on one ledger page so that the season's issue sequence is complete, but each body stands alone once it leaves the desk. The notes below belong to the Calgary file.

| Service note | Entry for RC-2027-6440 |
|---|---|
| Collection at origin | Shipper's dock, Montreal |
| Delivery point | Calgary site gate |
| Trailer type | 53 ft dry van, swing doors |
| Temperature control | not requested |
| Tarpaulin or extra straps | not requested |

The two vans are the same type, which is one more reason the references can be swapped by a careless clerk and must be matched by lane. The items below are raised on separate documents and are not part of the all-in figure.

| Excluded item | Why it is excluded |
|---|---|
| Import duty and taxes | Buyer's account under DAP |
| Unloading at destination | Raised by the receiving site |
| Cargo insurance | Not part of the carriage price |
| Detention beyond free time | Raised if the van is held |
| Storage after delivery | Raised separately by the destination site |

The confirmation is a carriage price on one van. It covers the road leg and the fuel surcharge and stops when the van is unloaded at the named destination. Anything raised after that point is billed on its own document.

## 7. Route, transit and access notes

The Calgary lane is a long one, so the desk wrote a short access note on the ledger page beside the two bodies. The note belongs to reference RC-2027-6440 only.

| Access note | Detail for RC-2027-6440 |
|---|---|
| Collection window | 07:00 to 11:00 at the Montreal dock |
| Loading point | Dock leveller, trailer loaded by the shipper |
| Transit plan | Two driving days, single driver |
| Delivery window | 08:00 to 16:00 at the Calgary gate |
| Site restriction | No overnight parking and no drop trailer |

The access note is not a charge line and never enters the all-in figure. The Halifax movement carries its own note on the desk's working sheet, with a shorter transit plan and a different delivery window, so a clerk who reads the window from the wrong body books the wrong appointment. A planner assembling the Calgary reply reads the access note only to learn where and when the van is collected and delivered; the price is read from the rate body, and the two are never merged into one line. The desk keeps the two notes apart for the same reason it keeps the two references apart: they describe two different movements.

## Appendix - reference matching, canonical unit and standing rules

This appendix is the Montreal desk's own standing procedure. It decides the hard points in this file: which reference prices a movement, which unit is canonical, and how the standing of a confirmation is read.

**A. One reference per movement.** Reference numbers are issued in strict sequence and are never reused. Two references that differ only in the last digit are two different movements, never one movement written twice. When two adjacent references appear in one file, the reference that prices the movement is the one whose lane and shipper match the movement asked about; the other reference is a separate file and its figures are never transferred. A reference is matched by reading its lane and its shipper together, never by the last digit alone.

**B. Canonical unit of mass.** The canonical unit for mass on this desk is the kilogram. A mass tendered in pounds is converted with 1 lb = 0.453592 kg and rounded to the nearest whole kilogram. For a full-van move the mass does not change the charge, but the kilogram figure is still the one written back to the file, and a pound figure is never recorded as though it were kilograms.

**C. Standing of a confirmation.** The desk does not print the standing of a confirmation on the face of the sheet; it reads it from the file. A confirmation that has been sent to the shipper and not refused and not counter-signed, while its term is still open, is read as an open offer. Once its stated term has closed with no counter-signature, it is read as lapsed, whatever else the file holds. A counter-signed confirmation is read as committed, and one refused in writing is read as withdrawn.
"""

DOC3 = """# Groupage Rate Quotation - Chicago to Denver Less-Than-Truckload

**Document no:** GR-2027-9051  
**Issued:** 2026-12-01  
**Desk:** Prairie Groupage Services, Chicago rate desk  
**Page:** 1 of 2

| Sheet in the file | Date | Role |
|---|---|---|
| Groupage rate quotation | 2026-12-01 | Prices the movement per 1,000 kg with a minimum |
| Shipper packing note | 2026-11-30 | Tenders the mass in pounds |
| Loading gauge sheet | 2026-12-01 | Records the height in inches and millimetres |
| Terminal weight ticket | 2026-12-01 | Confirms the desk weight at the dock |

## 1. What this quotation covers

This quotation prices one less-than-truckload groupage movement for a shipper of machinery and tooling. The consignment does not fill a trailer, so the desk prices it by mass on a groupage tariff rather than per vehicle: a rate per 1,000 kg applies, with a minimum charge for small tenders. The shipper's packing note tenders the mass in pounds while the desk, the tariff and the invoice all work in kilograms, so the same consignment appears in two unit spellings and a reader has to decide which figure the file keeps.

The movement runs by road from the groupage depot in Chicago to the receiving site in Denver. Collection at the shipper's dock and the line-haul to Denver are shown on separate lines, and the groupage tariff covers the line-haul only. The quotation is issued for a shipper that has bought on DAP terms, so the carriage price ends at the Denver site gate.

## 2. Consignment profile

| Entry | Value |
|---|---|
| Shipper | Cascade Machinery Co. |
| Origin | Chicago, IL |
| Destination | Denver, CO |
| Lane as quoted | Chicago IL to Denver CO |
| Equipment quoted | 53 ft dry van, groupage service |
| Incoterm of the underlying sale | DAP Denver |
| Currency of the quotation | USD |

The equipment is quoted as an ordinary dry van on the groupage service. The cargo is machine tools and jigs on pallets, strapped and blocked, and it needs no temperature control, so the dry van is the correct unit of equipment. Nothing in the file asks for a flatbed or for a tanker, and the desk does not read the equipment from the fuel surcharge line.

## 3. Rate lines

All money is in US dollars. The tariff prices the mass, so the charge lines below are driven by the chargeable weight rather than by the vehicle count.

| Charge line | Amount |
|---|---|
| Minimum charge per shipment | USD 250.00 |
| Groupage rate per 1,000 kg | USD 128.00 |
| Base charge, 10,000 kg at rate | USD 1,280.00 |
| Fuel surcharge | USD 96.00 |
| All-in charge | USD 1,376.00 |

The base charge is the rate per 1,000 kg applied to the chargeable weight, and the fuel surcharge is added to it to give the all-in charge. The minimum charge applies only when the base charge falls below USD 250.00, which does not happen here. The line-haul covers the road leg to Denver; nothing at the destination is included.

## 4. The mass written in two units

The shipper's packing note tenders the palletised cargo with a mass written in pounds, and the terminal weight ticket confirms the same consignment converted to kilograms. The table puts the two spellings side by side.

| Weight entry | Value as printed | Sheet |
|---|---|---|
| Chargeable weight, metric | 10,000 kg | Rate quotation sheet |
| Mass as tendered by the shipper | 22,046 lb | Packing note |
| Terminal weight ticket | 10,000 kg | Terminal weight ticket |

The two figures describe one consignment and one pallet count. The packing note writes the mass in pounds because the shipper's own warehouse scale reports in pounds; the desk and the terminal work in kilograms. At the conversion the appendix fixes, 22,046 lb is 10,000 kg, and the desk records only the kilogram figure. The two spellings are a unit question, not a dispute about the cargo: the pallet count, the commodity and the trailer are the same in every sheet.

The two figures sit on different sheets, and that is deliberate: the packing note belongs to the shipper and travels with the goods, while the desk weight belongs to the forwarder's file. A clerk assembling one message from both must pick one unit for the weight field and say so, rather than carrying the pound figure into a metric field because it happens to be the larger number. Because the tariff prices the mass, a pound figure misread as kilograms would multiply the base charge by more than two, so the unit matters to the price here and not only to the file. The desk keeps the pound figure on the shipper's packing note and the kilogram figure on its own rate sheet, so the two spellings are never confused when the file is read back at invoicing time.

## 5. The loading gauge in two units

The loading gauge sheet records the palletised height of the tallest unit, which the shipper's drawing gives in inches and the desk's sheet gives in millimetres. The loading figure fixes how the pallets are stacked in the groupage trailer; it does not change the mass or the tariff.

| Gauge entry | Value as printed | Sheet |
|---|---|---|
| Overall height, metric | 2,438 mm | Loading gauge sheet |
| Overall height as drawn | 96 in | Shipper drawing |
| Pallet footprint | 1,200 x 1,000 mm | Loading gauge sheet |

The desk records the height once, in millimetres, and leaves the inch figure on the drawing where the shipper wrote it. The two entries describe the same pallet stack, and the appendix fixes the canonical length unit. The gauge is recorded once for loading and is not a charge line, so it never appears in the rate body and never changes the chargeable weight.

## 6. Term and standing

The quotation is valid for a fixed period, and the end of the term is printed on the face of the rate sheet.

| Term and file note | Value |
|---|---|
| Term of the quotation | ends 2027-02-28 |
| Counter-signature received | none |
| Refusal in writing | none |
| File assembled on | 2026-12-01 |

The desk sent the quotation to the shipper and has logged no refusal and no counter-signature. The term has not yet closed on the date this file was assembled, so the quotation is still held open by the desk. Nothing on the face of the sheet states its standing; the desk reads it from the file.

## 7. What the quotation excludes

| Excluded item | Why it is excluded |
|---|---|
| Import duty and taxes | Buyer's account under DAP |
| Unloading at the destination | Raised by the receiving site |
| Cargo insurance | Not part of the carriage price |
| Storage after delivery | Raised separately by the destination site |

The quotation is a carriage price on one groupage movement and stops at the destination site gate. Anything after that point is raised on its own document and is not part of the all-in charge in section 3.

## Appendix - canonical units, conversion and standing rules

This appendix is the Chicago desk's own standing procedure. It decides the hard points in this file: which unit is canonical when a mass or a length is written twice, how the conversions are done, and how the standing of a quotation is read.

**A. Canonical unit of mass.** The canonical unit for mass on this desk is the kilogram. The kilogram figure is the one written back to the file and the one a downstream system reads. A mass printed in pounds is kept in the file as issued, but it is never written into the kilogram field, and a pound figure is never treated as though it were already kilograms.

**B. Conversion of mass.** When a mass is tendered in pounds and a kilogram figure is needed, convert with 1 lb = 0.453592 kg and round the result to the nearest whole kilogram. Apply the conversion to the consignment total, not line by line, so that rounding is done once. A pound figure and its kilogram equivalent describe the same consignment and are never added together.

**C. Canonical unit of length.** The canonical unit for length on this desk is the millimetre. A length drawn in inches is converted with 1 in = 25.4 mm and rounded to the nearest whole millimetre. The gauge is used for loading only and never changes the chargeable weight.

**D. Minimum charge.** The groupage tariff carries a minimum charge per shipment. The minimum applies only when the base charge, the rate per 1,000 kg applied to the chargeable weight, falls below it. The minimum is never added to the base charge, and it is never applied to a consignment whose base charge already exceeds it.

**E. Standing of a quotation.** The desk reads the standing of a quotation from the file and not from the face of the sheet. A quotation that has been sent to the shipper and not refused and not counter-signed is read as an open offer, to be quoted onward while its term is open. A quotation that has been counter-signed is read as committed; one refused in writing is read as withdrawn; and one whose stated term has closed with no counter-signature is read as lapsed.
"""

CASES = [
    {
        "id": "quote-0121",
        "queue": "quote",
        "scenario_class": "compound",
        "scenario_tag": "compound",
        "document": DOC1,
        "query": "Which base rate and all-in charge price the Weidmann van from Hamburg to Prague, and does the rate still stand?",
        "trap": "The same quotation number appears twice as a first and a second copy with different totals, and the term is open with no calendar end date.",
        "references": [
            {"title": "ICC Incoterms 2020 rules", "url": "https://iccwbo.org/business-solutions/incoterms-rules/incoterms-2020", "borrowed": "Under DAP the seller carries the goods to the named place and bears the risk until delivery there."},
            {"title": "ISO 4217 currency codes", "url": "https://www.iso.org/iso-4217-currency-codes.html", "borrowed": "An amount is carried with a three-letter alphabetic currency code such as EUR rather than a symbol."},
            {"title": "UNECE Recommendation 20 unit codes", "url": "https://unece.org/sites/default/files/2023-10/rec20_rev3_Annex3e.pdf", "borrowed": "Units of measure are given a common code and a conversion factor to the SI unit, such as kilogram."}
        ],
        "gold": {
            "quote_ref": {"value": "SQ-2027-3184", "source": "SQ-2027-3184 is printed on both copies", "confidence": 0.97},
            "shipper": {"value": "Weidmann Precision Parts GmbH", "source": "Weidmann Precision Parts GmbH", "confidence": 0.97},
            "lane": {"value": "Hamburg DE to Prague CZ", "source": "Lane as quoted | Hamburg DE to Prague CZ", "confidence": 0.97},
            "equipment": {"value": "dry_van", "source": "40 ft dry van", "confidence": 0.85},
            "chargeable_weight_kg": {"value": 16450, "source": "Chargeable weight, metric | 16,450 kg", "confidence": 0.97},
            "base_rate": {"value": 1854, "source": "EUR 1,854.00", "confidence": 0.97},
            "fuel_surcharge": {"value": 240, "source": "Bunker and fuel surcharge | EUR 240.00", "confidence": 0.97},
            "total_amount": {"value": 2094, "source": "EUR 2,094.00", "confidence": 0.97},
            "currency": {"value": "EUR", "source": "Currency of the quotation | EUR", "confidence": 0.97},
            "validity_date": {"value": None, "source": "both copies state the term as open until withdrawn and no calendar end date is printed", "confidence": 0.05},
            "status": {"value": "quoted", "source": "sent to the shipper, acknowledged, no counter-signature and no refusal", "confidence": 0.85}
        }
    },
    {
        "id": "quote-0122",
        "queue": "quote",
        "scenario_class": "controlled",
        "scenario_tag": "adjacent_digit",
        "document": DOC2,
        "query": "Pull the rate and the term for the Northgate movement from Montreal to Calgary out of this confirmation file.",
        "trap": "Two references differ by one digit and the other one prices a shorter haul, so the lane must be read to pick the right file.",
        "references": [
            {"title": "InstantFlow freight quote template", "url": "https://instantflow.io/blog/logistics-quotation", "borrowed": "A quotation carries its reference, lane, chargeable weight, separately shown surcharges, currency and validity."},
            {"title": "ISO 4217 currency codes", "url": "https://www.iso.org/iso-4217-currency-codes.html", "borrowed": "Amounts are carried with a three-letter alphabetic currency code such as CAD rather than a symbol."},
            {"title": "UNECE Recommendation 20 unit codes", "url": "https://unece.org/sites/default/files/2023-10/rec20_rev3_Annex3e.pdf", "borrowed": "Units of measure are coded per common code with a symbol and a conversion factor to the SI unit."}
        ],
        "gold": {
            "quote_ref": {"value": "RC-2027-6440", "source": "RC-2027-6440 | 2026-10-02 | Northgate Mill Supply Ltd. | Montreal CA to Calgary CA", "confidence": 0.85},
            "shipper": {"value": "Northgate Mill Supply Ltd.", "source": "Northgate Mill Supply Ltd.", "confidence": 0.97},
            "lane": {"value": "Montreal CA to Calgary CA", "source": "Montreal CA to Calgary CA", "confidence": 0.97},
            "equipment": {"value": "dry_van", "source": "53 ft dry van", "confidence": 0.85},
            "chargeable_weight_kg": {"value": 17300, "source": "Chargeable weight | 17,300 kg", "confidence": 0.97},
            "base_rate": {"value": 3410, "source": "CAD 3,410.00", "confidence": 0.97},
            "fuel_surcharge": {"value": 395, "source": "Fuel surcharge | CAD 395.00", "confidence": 0.97},
            "total_amount": {"value": 3805, "source": "CAD 3,805.00", "confidence": 0.97},
            "currency": {"value": "CAD", "source": "Currency of the confirmation | CAD", "confidence": 0.97},
            "validity_date": {"value": "2026-10-31", "source": "ends 2026-10-31", "confidence": 0.97},
            "status": {"value": "expired", "source": "the term has closed with no counter-signature", "confidence": 0.85}
        }
    },
    {
        "id": "quote-0123",
        "queue": "quote",
        "scenario_class": "controlled",
        "scenario_tag": "ambiguous_unit",
        "document": DOC3,
        "query": "Give me the chargeable weight and the all-in charge for the Cascade groupage quotation, and its term end.",
        "trap": "The same consignment is weighed in kilograms and in pounds, and the pound figure must not be read as the kilogram weight the tariff prices.",
        "references": [
            {"title": "DHL chargeable weight guide", "url": "https://www.dhl.com/us-en/home/global-forwarding/freight-forwarding-education-center/calculating-chargeable-weights.html", "borrowed": "A shipment's gross weight is expressed in kilograms while volumetric weight applies a density ratio by mode."},
            {"title": "Maersk air cargo chargeable weight", "url": "https://maersk.com/logistics-explained/transportation-and-freight/2025/03/10/air-cargo-chargeable-weight", "borrowed": "Chargeable weight is the higher of actual and volumetric weight and is the figure the rate is applied to."},
            {"title": "ISO 4217 currency codes", "url": "https://www.iso.org/iso-4217-currency-codes.html", "borrowed": "The US dollar is written with the alphabetic code USD and amounts are carried in that code."},
            {"title": "NIST SI unit conversion guide", "url": "https://www.nist.gov/pml/owm/metric-si-unit-conversions", "borrowed": "An inch is defined as exactly 25.4 millimetres and a pound as 0.45359237 kilograms."}
        ],
        "gold": {
            "quote_ref": {"value": "GR-2027-9051", "source": "GR-2027-9051", "confidence": 0.97},
            "shipper": {"value": "Cascade Machinery Co.", "source": "Cascade Machinery Co.", "confidence": 0.97},
            "lane": {"value": "Chicago IL to Denver CO", "source": "Chicago IL to Denver CO", "confidence": 0.97},
            "equipment": {"value": "dry_van", "source": "53 ft dry van, groupage service", "confidence": 0.85},
            "chargeable_weight_kg": {"value": 10000, "source": "Chargeable weight, metric | 10,000 kg", "confidence": 0.97},
            "base_rate": {"value": 1280, "source": "USD 1,280.00", "confidence": 0.97},
            "fuel_surcharge": {"value": 96, "source": "Fuel surcharge | USD 96.00", "confidence": 0.97},
            "total_amount": {"value": 1376, "source": "USD 1,376.00", "confidence": 0.97},
            "currency": {"value": "USD", "source": "Currency of the quotation | USD", "confidence": 0.97},
            "validity_date": {"value": "2027-02-28", "source": "ends 2027-02-28", "confidence": 0.97},
            "status": {"value": "quoted", "source": "sent to the shipper with no refusal and no counter-signature logged", "confidence": 0.85}
        }
    }
]

HERE = os.path.dirname(os.path.abspath(__file__))
for c in CASES:
    p = os.path.join(HERE, "cases_train", "quote", c["id"] + ".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=2)
    wc = len(c["document"].split())
    print(c["id"], "words:", wc, "->", p)
