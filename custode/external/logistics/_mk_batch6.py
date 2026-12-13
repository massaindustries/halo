#!/usr/bin/env python3
"""Batch 6 training cases: quote-0016 clean_structured, quote-0017 compound,
quote-0018 adjacent_digit. Writes one JSON per case under cases_train/quote/."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "quote")

doc16 = """# Freight Rate Quotation — Northline Carriers, Inc.

**Document no:** QTN-2026-118442  
**Issued:** 2026-08-24  
**Issued by:** Northline Carriers, Inc., dry freight pricing desk  
**Page:** 1 of 2

| Header item | Entry on the quotation |
| --- | --- |
| Quotation reference | QTN-2026-118442 |
| Issuing carrier | Northline Carriers, Inc., 880 Commerce Drive, Columbus, OH 43215, United States |
| Account named (shipper) | Cascade Timber & Panel Co. |
| Date printed | 2026-08-24 |
| Valid through | 2026-09-15 |
| Prepared by | Dry freight pricing desk, mid-west group |
| Reference lane | Portland, OR, US to Salt Lake City, UT, US |

## 1. Parties, lane and what the quotation covers

Northline Carriers, Inc. issues this quotation to Cascade Timber & Panel Co., which tenders palletised building board from its Portland yard to a distributor in Salt Lake City. The account is named directly in the header; the quotation is addressed to that account and to no broker, forwarder or consignee, and the traffic manager who requested the rate is the only contact recorded on the file. The goods are packed board on standard pallets, tendered as one full truckload, and the shipper loads and seals the trailer at its own dock. No consignee is named because the sale is made to a regional distributor that will re-consign the load after it clears the delivery dock, so the rate stops at the Salt Lake City terminal gate and does not cover any movement beyond it.

The lane is a direct over-the-road run of about 760 loaded miles between Portland, OR, US and Salt Lake City, UT, US. The quotation prices one trailer in one direction. Driving time is expected to fit inside a single driver's permitted hours under the ordinary hours-of-service rules, so no team, relay or second driver is priced, and no intermediate stop is included. The fuel plan for the week beginning 2026-08-18 sits behind the surcharge printed on page 2, and the carrier keeps the right to re-read the weekly index if the load is tendered in a later week inside the validity window.

Because the sale is a plain domestic movement, the quotation is silent on import duty and on customs brokerage. Nothing in the file asks for temperature control, for a flat rack or for tank capacity, and the cargo description is dry building board, so an ordinary covered trailer is the unit of equipment offered.

## 2. The equipment offered

A 53-foot dry van trailer is offered for this movement. The unit is a standard covered van with a roll-up door, a wood floor and cargo control track, suitable for palletised freight that needs no temperature control. The quotation assumes a live load at the Portland dock and a live unload at the Salt Lake City terminal, with not more than one hour of stationary door time at each. A drop, a hook or any additional stop is quoted separately and is not part of this rate.

| Equipment element | Offered on this quotation |
| --- | --- |
| Trailer type | 53-foot dry van trailer |
| Service | Dry freight, no temperature control |
| Loading and unloading | Live load and live unload |
| Cargo control | E-track and strap ties |
| Number of stops | One origin, one destination |

The trailer offered is an ordinary dry box. It is not a refrigerated unit, not a flatbed and not a tank trailer, and the quotation does not extend to a load that must be kept at a set temperature or carried on an open deck.

## 3. Charges, basis and total

Page 2 of 2 carries the charge breakdown. The quotation is built on the chargeable weight tendered, printed here as 18,240 kg, which is the gross weight of the board, the pallets and the packing as it was weighed at the Portland yard. The linehaul itself is a flat base freight amount for the lane rather than a rate per kilogram, so the chargeable weight is used to confirm that the load fits inside the legal gross vehicle weight and the trailer's axle limits, not to multiply a per-kilogram figure.

The base freight is a firm linehaul amount fixed for any tender made inside the validity window. The fuel surcharge is shown separately because it follows the weekly diesel index rather than the linehaul, and it is calculated on the same loaded mileage under the carrier's published fuel schedule for the week named. On this quotation the two charges together make the total shown in the third line of the table. No origin handling, destination handling, detention, layover or lumper charge is included; each is quoted separately if the shipper needs it.

| Charge | Basis printed on the quotation | Amount |
| --- | --- | --- |
| Base freight (linehaul) | 760 loaded miles, flat rate for the lane | USD 2,880.00 |
| Fuel surcharge | Weekly fuel schedule, week of 2026-08-18 | USD 431.00 |
| Total quotation | Base freight plus fuel surcharge | USD 3,311.00 |

The amount column is quoted in US dollars and is the currency the carrier will invoice. The quotation does not convert to any other currency and does not accept payment in a foreign currency at the dock. The reference lane, the equipment and the weight all belong to one movement, so the three charge lines describe the same load and no line belongs to a second trailer or to a backhaul out of Salt Lake City.

## 4. Weight and how it is written

The consignment was weighed at the Portland yard and recorded once, in kilograms. The figure below is the weight the load is priced against and the figure the carrier writes back to its rate file.

| Weight entry | Value as printed |
| --- | --- |
| Chargeable weight | 18,240 kg |
| Basis of charge | Per trailer, full load |
| Volumetric comparison | Not applicable, full truckload |

A flat linehaul does not change the weight figure: the weight is recorded for the file and for the terminal but does not multiply the rate. If the tendered weight rises materially above the figure shown, the carrier will re-quote, because a heavier load shortens the achievable range on one tank of fuel and can change the route and the rest plan.

## 5. Terms, validity and acceptance

The quotation is issued on 2026-08-24 and is valid through 2026-09-15. The base freight is firm inside that window for a tender of the goods and the weight described above; the fuel surcharge is variable and is applied at the rate in effect on the departure date if the load is tendered in a later week. Space is offered subject to availability on the requested pickup day, and the carrier confirms the exact appointment once the shipper accepts.

| Term entry | Entry on the quotation |
| --- | --- |
| Issue date | 2026-08-24 |
| Valid through | 2026-09-15 |
| Fuel surcharge basis | Index in effect on the departure date |
| Confirmation | Once the acceptance block is signed and returned |

The quotation becomes a booking only when the shipper signs the acceptance block at the foot of the final page and returns it before the valid-through date. Until that signature reaches the desk, the document is an offer and not a booking, and no trailer is reserved against it.

## Appendix — filing procedure for this packet

How the lane is read. The lane filed is the origin and destination pair printed in the header, written with the city, the state and the country in the direction of travel. A reference lane that names a terminal or a yard is handling information only when the same city also appears in the origin or the destination; the filing keeps the city pair and never substitutes a yard name for it.

How the equipment code is read. The loader maps the offered trailer wording to one canonical code: dry_van, reefer, flatbed or tanker. A covered van offered for dry freight is filed under the canonical dry van code, whatever trade name the carrier prints for the unit. A unit that must hold a set temperature is filed under the refrigerated code instead, and an open-deck or a tank trailer is filed under its own code.

How the chargeable figure is read. The chargeable weight filed is the tendered gross weight in kilograms printed on the charge page, including pallets and packing and excluding the tare of the trailer. A flat linehaul does not change the figure: the weight is filed as printed even when the linehaul is a flat rate for the lane. The canonical unit for mass on this desk is the kilogram, and a mass tendered in pounds is converted with 1 lb = 0.453592 kg and rounded to the nearest whole kilogram before it is filed.

How the amount is read. The base rate filed is the base freight amount, the fuel surcharge filed is the fuel figure, and the total filed is the printed total. When the carrier shows the total as the sum of the two charges, the filing does not recompute it; the printed total governs.

How the offer is read. The desk does not print the standing of a quotation on the face of the sheet; it reads it from the file. A quotation with a signed acceptance block that reached the desk on or before the valid-through date is filed as committed. A quotation with a written decline on file is filed as withdrawn. A quotation whose valid-through date had already passed when the file was opened, with neither an acceptance nor a decline recorded, is filed as lapsed. A quotation still inside its validity window, with no acceptance and no decline recorded, is filed as an open offer to be quoted onward. Read the block at the foot of the final page together with the valid-through date, and never file an open offer as a booking."""

doc17 = """# Freight Rate Quotation — Consolidated Rate Packet

**Document no:** QP-EU26-3097  
**Packet assembled:** 2026-11-02  
**Compiled by:** Meridian Lanes Forwarding, Genoa rate desk  
**Page:** 1 of 3

| Sheet in packet | Revision | Sheet date | Standing in packet |
| --- | --- | --- | --- |
| Consolidated rate sheet | 1.1 | 2026-10-20 | Earlier sheet, retained for audit |
| Consolidated rate sheet | 2.0 | 2026-10-30 | Current sheet, governs pricing |
| Shipper enquiry | - | 2026-10-16 | Enquiry that opened the file |
| Counter-signature block | - | 2026-10-31 | Returned against the current sheet |

## 1. What this packet contains and why there are two sheets

This packet carries two versions of one freight rate quotation for a single full-container movement, together with the enquiry that opened the file and the counter-signature block the shipper returned. The quotation number QP-EU26-3097 is printed on every sheet and does not change between revisions. A rate clerk who opens the file has to decide which of the two versions prices the movement, and the rest of the packet is written so that decision can be made from the paperwork alone.

The two rate sheets are not the same document twice. The earlier sheet, Revision 1.1 dated 2026-10-20, was issued from the desk pull-down and is now superseded. Revision 2.0 dated 2026-10-30 is the current sheet and governs everything the planner needs. The revision history records what changed and why the earlier sheet is kept in the file: an auditor, the shipper's freight desk and our own cost clerk each need to see how the price moved and the moment the base rate was corrected.

A planner must not build a message by mixing a rate from one sheet with a total from the other. The differences are listed below, and the appendix says which sheet wins. Where the two sheets agree, an entry is safe to take from either. Where they disagree, only the current sheet is read, and the earlier figure is left out of the reply even when it looks more favourable.

## 2. Parties, lane and equipment

| Entry | Value | Printed on |
| --- | --- | --- |
| Shipper | Rheinwerk Maschinenbau GmbH | Both sheets |
| Origin | Genoa, IT | Both sheets |
| Destination | Duisburg, DE | Both sheets |
| Lane as quoted | Genoa IT to Duisburg DE | Both sheets |
| Equipment quoted | 40 ft dry container | Both sheets |
| Incoterm of the underlying sale | CPT Duisburg | Enquiry and both sheets |
| Currency of the quotation | EUR | Both sheets |

The underlying sale is on CPT terms: the shipper pays carriage to the named destination, and risk passes to the buyer when the goods are handed to the first carrier. The quotation therefore covers the main leg only, and terminal handling at the destination is listed separately from the ocean freight line. The shipper named on both sheets is the party that asked for the rate, and the enquiry of 2026-10-16 is the request that opened the file.

The equipment is quoted as a dry box. Nothing in the file asks for temperature control, for a flat rack or for tank capacity, and the cargo description is machinery on skids, so the dry box is the correct unit of equipment whatever the sheets say about the total. The lane runs from the port of Genoa to the port of Duisburg by sea and inland barge, with collection at the shipper's works in the Genoa hinterland and delivery to the Duisburg terminal included in the handling line.

## 3. Rate lines, revision history and the conflict between the sheets

The table below puts the two sheets side by side. The earlier sheet is the one dated 2026-10-20; the current sheet is the one dated 2026-10-30. Money is shown in euro.

| Line | Revision 1.1, 2026-10-20 | Revision 2.0, 2026-10-30 |
| --- | --- | --- |
| Ocean base rate | EUR 2,330.00 | EUR 2,410.00 |
| Bunker and fuel surcharge | EUR 196.00 | EUR 196.00 |
| Terminal handling, origin | EUR 118.00 | EUR 118.00 |
| All-in charge per container | EUR 2,526.00 | EUR 2,606.00 |
| Chargeable weight basis | 21,460 kg | 21,460 kg |
| Term of the quotation | 30 days from issue | 30 days from issue |

The two sheets conflict on one line: the ocean base rate. Revision 1.1 printed EUR 2,330.00 and carried an all-in figure of EUR 2,526.00. Revision 2.0 corrected the base rate to EUR 2,410.00 and the all-in figure to EUR 2,606.00, leaving the surcharge and the handling charge unchanged. The earlier sheet is marked superseded and must not be used for pricing; it is kept only so that the change stays visible to whoever reads the file later.

| Revision history entry | Desk note |
| --- | --- |
| 1.1 issued | First pull-down rate; base rate typed before the barge leg was re-costed |
| 2.0 issued | Base rate corrected; earlier sheet marked superseded and left in the file |
| Enquiry | No rate; records the shipper's enquiry of 2026-10-16 |
| Counter-signature | Returned 2026-10-31 against the current sheet |

Nothing else on either sheet changed. The shipper, the lane, the equipment, the currency, the handling charge and the surcharge are identical in both revisions, so the only live question in this section is which base rate is read. The desk keeps both revisions in one file on purpose, because the shipper's desk has asked in the past why a rate moved between two editions of the same quotation.

## 4. Weight and how it is written

The consignment was weighed once, in kilograms, and the same figure appears on both sheets. Because the quotation prices the whole container rather than each kilogram, the weight does not multiply the rate; it is recorded for the file and for the terminal.

| Weight entry | Value as printed | Sheet |
| --- | --- | --- |
| Chargeable weight | 21,460 kg | Revision 2.0 |
| Gross mass as tendered | 21,460 kg | Enquiry and Revision 2.0 |
| Volumetric comparison | not applicable, full container | Revision 2.0 |

The desk writes only the kilogram figure back to the rate file, and the kilogram figure is the one a downstream system should read. The two sheets agree on the mass, so the weight creates no second conflict.

## 5. Acceptance and the term of the quotation

The shipper returned the counter-signature block, dated 2026-10-31, against the current sheet. The block names the quotation number and the lane, so once the counter-signature is present the desk treats the price as committed for this movement.

| Acceptance field | Entry |
| --- | --- |
| Quotation accepted | QP-EU26-3097 |
| Counter-signed by | Rheinwerk Maschinenbau GmbH |
| Date of counter-signature | 2026-10-31 |
| Term stated on the governing sheet | 30 days from issue |

The governing sheet states the term of the quotation as 30 days from issue, but it does not carry a clean issue date: the date field in the header of Revision 2.0 is damaged where the print head struck the page, and the date on the earlier sheet is not the start of the term for the current sheet. No other sheet in the packet fixes a calendar end date for the quotation, and the desk will not guess one from a superseded sheet.

## 6. Charges and terms excluded from the quotation

| Excluded item | Why it is excluded |
| --- | --- |
| Import duty and VAT at destination | Buyer's account under CPT |
| Destination terminal handling | Billed by the Duisburg terminal to the consignee |
| Cargo insurance | Not part of the carriage price under CPT |
| Demurrage and detention | Raised separately if the box overstays free time |

The quotation is a carriage price, not a door-to-door price. It covers the ocean and barge leg, the origin handling charge and the bunker adjustment, and it stops at the destination terminal gate. Anything that happens to the box after that point is raised on its own invoice and is not part of the figure in section 3.

## Appendix — precedence, canonical unit and term rules

This appendix is the Genoa desk's own standing procedure. It decides the hard points in this packet: which sheet governs, which unit is canonical, how the standing of a quotation is read, and how the term is dated.

**A. Revision precedence.** When two revisions of the same quotation number sit in one file, the highest-numbered current revision governs every priced entry, and any earlier sheet is read as superseded. If the two revisions conflict on a line, the current revision's figure is taken and the earlier figure is disregarded, even when the earlier figure is lower. A superseded sheet is never used to correct a line on the current sheet, and a value is never averaged across the two.

**B. Canonical unit of mass.** The canonical unit for mass on this desk is the kilogram. A mass tendered in pounds is converted with 1 lb = 0.453592 kg and rounded to the nearest whole kilogram before it is filed. Both spellings may stay in the file, but only the kilogram figure is written back to the rate file, and a mass tendered in pounds is never recorded as though it were kilograms.

**C. Standing of a quotation.** The desk does not print the standing of a quotation on the face of the sheet; it reads it from the file. A quotation whose quoted price has been counter-signed by the shipper is treated as committed, even while the terms of carriage are unchanged. A quotation with no counter-signature is read as an open offer. A quotation whose stated term has closed with no counter-signature is read as lapsed, and a quotation the shipper has refused in writing is read as withdrawn.

**D. Dating the term.** The term runs from the issue date of the governing revision. If that date is damaged, missing or printed only on a superseded sheet, the end of the term cannot be fixed from the packet, and the validity end is left undecided rather than guessed from the earlier sheet. An approximate term taken from a superseded sheet is not acceptable."""

doc18 = """# Quotation Register Extract — Hamburg Rate Desk

**Document no:** QR-DE26-5521  
**Register printed:** 2026-11-06  
**Desk:** Meridian Lanes Forwarding, Hamburg rate desk  
**Page:** 1 of 2

| Sheet in extract | Date | Role |
| --- | --- | --- |
| Quotation register page | 2026-11-06 | Lists the references issued on the lane |
| Rate body, reference 5521 | 2026-11-04 | Prices the Zurich movement |
| Rate body, reference 5522 | 2026-11-04 | Prices a different movement on the same desk |

## 1. What this extract is and how references are issued

This extract is the register page the Hamburg desk keeps for one shipping season, followed by the rate bodies for two quotations that were issued on the same day. Both quotations carry the same prefix and differ only in the last digit of the reference. The register is the desk's control sheet: every quotation is written here the moment it leaves the desk, in strict sequence, so that no two movements can ever carry the same reference.

| Register line | Reference | Issued | Shipper | Lane |
| --- | --- | --- | --- | --- |
| 208 | QR-DE26-5521 | 2026-11-04 | Nordwind Lebensmittel GmbH | Hamburg DE to Zurich CH |
| 209 | QR-DE26-5522 | 2026-11-04 | Nordwind Lebensmittel GmbH | Hamburg DE to Milan IT |

The two references sit next to each other because the desk priced two movements for the same shipper on the same morning. That is exactly why a planner must read the lane as well as the reference: the digits alone do not tell the two files apart. The register is kept in the order in which the references were issued, and a later reference never replaces an earlier one unless the desk writes an amendment on the register page itself.

The desk issues a reference for every rate it gives out, whether the shipper takes it or not, so a busy morning can leave several references a digit apart. The sequence number in the left column is the register's own running count and has nothing to do with the reference; it only shows the order in which the references were written. When two references that sit side by side on the register are later pulled from the file, the lane printed on each register line, and the lane on the rate body behind it, are the only reliable way to tell which movement a figure belongs to.

## 2. The movement the desk was asked about

The shipper asked for a sea rate on a refrigerated container from its cold store near Hamburg to an inland terminal at Zurich. The movement is a single full container of chilled product, collected at the shipper's works and delivered to the Zurich terminal. The desk priced the move per container, with the reefer premium included in the ocean line rather than added later.

| Entry | Value |
| --- | --- |
| Shipper | Nordwind Lebensmittel GmbH |
| Origin | Hamburg, DE |
| Destination | Zurich, CH |
| Lane as quoted | Hamburg DE to Zurich CH |
| Equipment quoted | 40 ft reefer container |
| Incoterm of the underlying sale | CPT Zurich |
| Currency of the quotation | EUR |

The second quotation on the register, reference QR-DE26-5522, prices a road movement from the same cold store to Milan. It is a different lane and a different mode, and its rate body has no ocean line at all. A planner who took the total from that file and wrote it against the Zurich reference would be quoting a road price for a sea movement, so the two files must be kept apart.

The desk priced the Zurich movement as a single full container because the shipper tenders one temperature-controlled box at a time and has no consolidation to offer. The rate is built on the box, not on the kilogram, and the reefer premium for holding a chilled set-point across the crossing sits inside the ocean line. The movement is quoted port to inland terminal, so the shipper arranges and pays for the pre-carriage to Hamburg and for the inland leg beyond Zurich, and the quotation stops at the terminal named.

## 3. Rate body for reference 5521

The lines below are the ones that price the Zurich movement. All money is in euro.

| Charge line | Amount |
| --- | --- |
| Ocean base rate, reefer | EUR 2,240.00 |
| Bunker and fuel surcharge | EUR 268.00 |
| All-in charge per container | EUR 2,508.00 |

| Weight and term | Value |
| --- | --- |
| Chargeable weight | 13,960 kg |
| Basis of charge | per container, full box |
| Term of the quotation | ends 2026-11-30 |

The base rate and the surcharge are both printed in euro, and the all-in charge is the sum the shipper sees. The quotation prices the whole container, so the chargeable weight is recorded for the file and for the terminal but does not multiply the rate. The term of the quotation is fixed on the face of this body and ends on 2026-11-30.

The rate body carries the whole price for the Zurich file: the ocean line, the surcharge and the all-in figure. Nothing on the body is shared with the second quotation, and the body does not name the other reference. A clerk who needs the price for the Zurich movement reads this body alone and never carries across a figure from the Milan body, even when the two totals look similar.

## 4. Rate body for reference 5522

The second body is included here only so the desk can show the two files side by side. It prices a road movement and is not to be read for a sea lane.

| Charge line | Amount |
| --- | --- |
| Road base rate, reefer | EUR 1,020.00 |
| Road toll surcharge | EUR 71.00 |
| All-in charge per container | EUR 1,091.00 |

The reference QR-DE26-5522, the road rate and the road surcharge belong to the Milan file. Nothing in this body states an ocean base rate, a bunker adjustment or a term that matches the Zurich movement, and the desk keeps it on the register page only to show that both references were issued.

## 5. Standing of the two quotations

Refused in writing by the shipper in a message the desk logged, the second quotation never became a live price. The quotation for the Zurich lane, by contrast, was sent to the shipper and acknowledged, and the desk has no refusal against it. Neither body has been counter-signed, and neither has passed its stated term, so the desk reads both from the file rather than from anything printed on the face of the sheet.

The desk keeps the two files together only because the same shipper asked for both rates on the same morning. Each file is read on its own: the register line names the movement, the rate body prices it, and the file note records what the shipper did with it. Because the Zurich file was never refused and never counter-signed, and its stated term has not yet closed, the desk reads it as a live offer and not as a booking.

| File note | Reference it concerns |
| --- | --- |
| Sent to shipper, acknowledged | QR-DE26-5521 |
| Refused in writing by shipper | QR-DE26-5522 |
| Counter-signature received | none on either file |
| Term yet to close | both files |

## 6. Charges the quotation does not cover

| Excluded item | Why it is excluded |
| --- | --- |
| Import duty and VAT at destination | Buyer's account under CPT |
| Pre-carriage to Hamburg | Arranged and paid by the shipper |
| Inland leg beyond Zurich | Billed by the consignee's forwarder |
| Demurrage and detention | Raised separately if the box overstays free time |

The quotation is a carriage price between the named ports and terminals, not a door-to-door price. It covers the ocean leg and the reefer premium, and it stops at the Zurich terminal gate. Anything raised after that point belongs on its own invoice and is not part of the all-in figure in section 3.

## Appendix — reference sequence, unit and standing rules

This appendix is the Hamburg desk's own standing procedure. It decides the hard points in this extract: which reference prices a movement, which unit is canonical, and how the standing of a quotation is read.

**A. One reference per movement.** Reference numbers are issued in strict sequence and are never reused. Two references that differ only in the last digit are two different movements, never one movement written twice. When two adjacent references appear in one extract, the reference that prices the movement is the one whose lane and mode match the movement asked about; the other reference is a separate file and its figures are not transferred. A reference is matched by reading its lane and its shipper together, never by the last digit alone.

**B. Canonical unit of mass.** The canonical unit for mass on this desk is the kilogram. A mass tendered in pounds is converted with 1 lb = 0.453592 kg and rounded to the nearest whole kilogram before it is filed. For a full-container move the mass does not change the charge, but the kilogram figure is still the one written back to the file, and a pound figure is never recorded as though it were kilograms.

**C. Standing of a quotation.** The desk does not print the standing of a quotation on the face of the sheet; it reads it from the file. A quotation that has been sent to the shipper and not refused is read as an open offer, to be quoted onward. A quotation the shipper has refused in writing is read as withdrawn, whatever else the file holds. A quotation that has been counter-signed is read as committed, and a quotation whose stated term has closed with no counter-signature is read as lapsed."""

case16 = {
    "id": "quote-0016",
    "queue": "quote",
    "scenario_class": "clean",
    "scenario_tag": "clean_structured",
    "document": doc16,
    "query": "File this dry van quotation and give me the account, lane, equipment, chargeable weight, base rate, fuel surcharge, total, currency, validity date and whether the offer still stands.",
    "trap": "The charges must be read from the printed total and the offer's standing derived from the empty acceptance block and the valid-through date.",
    "references": [
        {"title": "UPS chargeable weight calculator",
         "url": "https://www.ups.com/us/en/supplychain/freight/chargeable-and-volumetric-weight-calculator",
         "borrowed": "The chargeable weight is the greater of the actual weight and the dimensional weight, so a full load is priced on the weight that governs."},
        {"title": "ISO 4217 currency codes",
         "url": "https://www.iso.org/iso-4217-currency-codes.html",
         "borrowed": "Amounts are carried with a three-letter alphabetic currency code such as USD rather than a symbol."},
        {"title": "Fuel surcharge calculator: per mile and all-in rate",
         "url": "https://ltlcalc.com/fuel-surcharge-calculator",
         "borrowed": "A truckload fuel surcharge follows a weekly diesel index and is shown apart from the flat linehaul rather than folded into it."},
    ],
    "gold": {
        "quote_ref": {"value": "QTN-2026-118442", "source": "QTN-2026-118442", "confidence": 0.97},
        "shipper": {"value": "Cascade Timber & Panel Co.", "source": "Cascade Timber & Panel Co.", "confidence": 0.97},
        "lane": {"value": "Portland, OR, US to Salt Lake City, UT, US", "source": "Portland, OR, US to Salt Lake City, UT, US", "confidence": 0.97},
        "equipment": {"value": "dry_van", "source": "53-foot dry van trailer", "confidence": 0.97},
        "chargeable_weight_kg": {"value": 18240, "source": "18,240 kg", "confidence": 0.97},
        "base_rate": {"value": 2880, "source": "USD 2,880.00", "confidence": 0.97},
        "fuel_surcharge": {"value": 431, "source": "USD 431.00", "confidence": 0.97},
        "total_amount": {"value": 3311, "source": "USD 3,311.00", "confidence": 0.97},
        "currency": {"value": "USD", "source": "USD 2,880.00", "confidence": 0.97},
        "validity_date": {"value": "2026-09-15", "source": "Valid through | 2026-09-15", "confidence": 0.97},
        "status": {"value": "quoted", "source": "sent to the shipper and acknowledged, no decline on the file", "confidence": 0.85},
    },
}

case17 = {
    "id": "quote-0017",
    "queue": "quote",
    "scenario_class": "compound",
    "scenario_tag": "compound",
    "document": doc17,
    "query": "Which base rate and all-in charge should we carry for the Genoa to Duisburg movement, and when does this quotation lapse?",
    "trap": "An earlier superseded sheet conflicts with the current sheet on the base rate, and the governing sheet's issue date is damaged, so the term end cannot be fixed.",
    "references": [
        {"title": "Bunker adjustment factor (BAF) explained",
         "url": "https://www.delpagroup.com/en/blog/la-presion-del-combustible-vuelve-como-proteger-el-margen-antes-de-que-sea-tarde",
         "borrowed": "The bunker adjustment factor is a fuel surcharge billed per container, shown either on top of the base rate or inside an all-in rate."},
        {"title": "Incoterms 2020 rules (ICC)",
         "url": "https://iccwbo.org/business-solutions/incoterms-rules/incoterms-2020",
         "borrowed": "CPT places the main carriage and export formalities on the seller while risk passes to the buyer at the first carrier."},
        {"title": "UNECE Recommendation 20 units of measure",
         "url": "https://unece.org/sites/default/files/2023-10/rec20_rev3_Annex3e.pdf",
         "borrowed": "Units of measure are coded per common code with a representation symbol and a conversion factor to SI, such as the kilogram."},
    ],
    "gold": {
        "quote_ref": {"value": "QP-EU26-3097", "source": "QP-EU26-3097", "confidence": 0.97},
        "shipper": {"value": "Rheinwerk Maschinenbau GmbH", "source": "Rheinwerk Maschinenbau GmbH", "confidence": 0.97},
        "lane": {"value": "Genoa IT to Duisburg DE", "source": "Genoa IT to Duisburg DE", "confidence": 0.97},
        "equipment": {"value": "dry_van", "source": "40 ft dry container", "confidence": 0.85},
        "chargeable_weight_kg": {"value": 21460, "source": "21,460 kg", "confidence": 0.97},
        "base_rate": {"value": 2410, "source": "EUR 2,410.00", "confidence": 0.97},
        "fuel_surcharge": {"value": 196, "source": "EUR 196.00", "confidence": 0.97},
        "total_amount": {"value": 2606, "source": "EUR 2,606.00", "confidence": 0.97},
        "currency": {"value": "EUR", "source": "Currency of the quotation | EUR", "confidence": 0.97},
        "validity_date": {"value": None, "source": "issue date of the governing sheet is damaged and the earlier date does not start the term", "confidence": 0.05},
        "status": {"value": "accepted", "source": "counter-signed acceptance, dated 2026-10-31", "confidence": 0.85},
    },
}

case18 = {
    "id": "quote-0018",
    "queue": "quote",
    "scenario_class": "controlled",
    "scenario_tag": "adjacent_digit",
    "document": doc18,
    "query": "Pull the rate and term for the Nordwind Lebensmittel sea movement from Hamburg to Zurich out of this register extract.",
    "trap": "Two references differ by one digit and one of them prices a road movement, so the lane and the mode must be read to pick the right file.",
    "references": [
        {"title": "UN/LOCODE code list by country and territory",
         "url": "https://unece.org/trade/cefact/unlocode-code-list-country-and-territory",
         "borrowed": "Locations are coded as a five-character United Nations code combining a country code and a place code for a port or city."},
        {"title": "ISO 4217 currency codes",
         "url": "https://www.iso.org/iso-4217-currency-codes.html",
         "borrowed": "Amounts are carried with a three-letter alphabetic currency code such as EUR rather than a symbol."},
        {"title": "Incoterms 2020 rules (ICC)",
         "url": "https://iccwbo.org/business-solutions/incoterms-rules/incoterms-2020",
         "borrowed": "CPT places the main carriage on the seller while risk passes to the buyer at the first carrier, so the quotation covers the main leg."},
    ],
    "gold": {
        "quote_ref": {"value": "QR-DE26-5521", "source": "QR-DE26-5521 | 2026-11-04 | Nordwind Lebensmittel GmbH | Hamburg DE to Zurich CH", "confidence": 0.85},
        "shipper": {"value": "Nordwind Lebensmittel GmbH", "source": "Nordwind Lebensmittel GmbH", "confidence": 0.97},
        "lane": {"value": "Hamburg DE to Zurich CH", "source": "Hamburg DE to Zurich CH", "confidence": 0.97},
        "equipment": {"value": "reefer", "source": "40 ft reefer container", "confidence": 0.97},
        "chargeable_weight_kg": {"value": 13960, "source": "13,960 kg", "confidence": 0.97},
        "base_rate": {"value": 2240, "source": "EUR 2,240.00", "confidence": 0.97},
        "fuel_surcharge": {"value": 268, "source": "EUR 268.00", "confidence": 0.97},
        "total_amount": {"value": 2508, "source": "EUR 2,508.00", "confidence": 0.97},
        "currency": {"value": "EUR", "source": "Currency of the quotation | EUR", "confidence": 0.97},
        "validity_date": {"value": "2026-11-30", "source": "ends 2026-11-30", "confidence": 0.97},
        "status": {"value": "quoted", "source": "sent to the shipper and acknowledged, no refusal on the file", "confidence": 0.85},
    },
}

for case in (case16, case17, case18):
    path = os.path.join(OUT, case["id"] + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(case, fh, ensure_ascii=False, indent=1)
    print(case["id"], len(re.findall(r"\S+", case["document"])), "words ->", path)
