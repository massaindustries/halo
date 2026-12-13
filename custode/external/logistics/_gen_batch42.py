# -*- coding: utf-8 -*-
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "quote")

doc0124 = """# LTL Freight Quotation — Palletised Beverage Concentrates, Regional Lane

| Header entry | Entry on the quotation sheet |
| --- | --- |
| Form | Carrier rate sheet, a single printed page, collected at the carrier's regional tariff desk |
| Quotation number | LTL-2026-3374 |
| Issuing carrier | Trentvale Distribution Ltd, Midlands tariff desk |
| Account quoted | Hallow Vale Beverages Ltd |
| Date of issue | 2026-08-12 |
| Cargo ready date | 2026-08-24 |
| Date this copy was read | 2026-09-09 |
| Sheet | Page 1 of 1 |

This sheet is the price a regional carrier hands a soft-drinks maker when a part-load of palletised concentrate has to travel between two of its depots. The carrier prints the lane, the consignment and the charge lines in plain type. The one field that is not machine-printed is the small validation box at the foot of the page, where the desk presses a rubber stamp to record the day the price stops applying. On this copy that stamp is damaged past reading, so the file gives no usable lapse date. Every other entry is crisp and is transcribed below exactly as the sheet presents it.

## 1. The account, the lane and the basis of the price

| Party or place | Entry on the sheet |
| --- | --- |
| Account quoted | Hallow Vale Beverages Ltd |
| Account address | Unit 7, Fenton Industrial Estate, Stoke-on-Trent, GB |
| Carrier desk | Trentvale Distribution Ltd, Midlands tariff desk |
| Lane | Stoke-on-Trent, GB to Glasgow, GB |
| Movement | Inland road, part-load, depot to depot |
| Pricing basis | Per pallet space, minimum six pallet spaces |

The account that asked for the price is Hallow Vale Beverages Ltd, a bottling business that concentrates fruit syrups at its Stoke works and ships them onward to a contract filler in Scotland. The carrier's own desk in the Midlands quoted the movement, and the sheet names that desk and no other office. The lane runs from the account's Stoke-on-Trent despatch yard to a distribution depot the filler uses on the south side of Glasgow, a road distance of roughly three hundred and sixty kilometres that fits inside a single driver's day.

The pricing basis printed under the lane is the part of the sheet a reader must not overlook. The carrier bills this lane by the pallet space and sets a floor of six spaces, so a consignment smaller than six spaces is charged as if it filled six. The account's load is above that floor. The price covers the linehaul and the fuel surcharge and nothing else; collection from the yard, waiting time beyond the free period, tail-lift work and the return of empty pallets are all outside it and would be quoted on a separate line if the account asked for them.

## 2. The consignment and the weight the price is built on

| Consignment detail | Entry on the sheet |
| --- | --- |
| Goods | Soft-drink concentrate, bag-in-box in cartons |
| Product code | HVB-CONC-118 |
| Package count | 14 pallet spaces |
| Gross weight | 8,740 kg |
| Volume | 15.4 cbm |
| Trailer offered | dry_van (general-purpose curtain-sided trailer) |

The goods are drums of fruit concentrate packed as bag-in-box cartons, stacked on fourteen standard pallet spaces. The whole consignment weighs 8,740 kg and measures 15.4 cbm, and the carrier bills it on the spaces it occupies rather than on the weight, because the lane is priced per pallet. The gross weight is printed all the same so the despatch clerk can confirm the load sits well under the trailer's legal limit and so the depot can plan the forklift work.

The trailer the carrier offers is a general-purpose curtain-sided unit, written on the sheet in the plant system's own shorthand, dry_van. The concentrate is a shelf-stable liquid that needs no temperature control and is not dangerous goods, so no reefer and no tank trailer are relevant, and the load is not an open-deck one that a flatbed would carry. The equipment line therefore classifies cleanly and is filed without a query.

## 3. The charge lines

| Charge | Basis on the sheet | Amount |
| --- | --- | --- |
| Base carriage | Part-load rate for the lane, per pallet space | GBP 1,290.00 |
| Fuel surcharge | Carrier's weekly diesel index | GBP 232.00 |
| Quoted total | Base carriage plus fuel surcharge | GBP 1,522.00 |

The base carriage is the linehaul charge for the fourteen spaces on this lane. The fuel surcharge sits on its own line because it follows the carrier's published diesel index rather than the linehaul, and the carrier reviews it each week, so a figure taken from an older week would be stale. The quoted total is the sum of the two lines above it, and the sheet folds no other amount into it. All three figures sit in the pound-sterling box and the carrier invoices the account in that currency at the depot gate.

A reader who expects the total to be built from the gross weight would be wrong here, because this lane is sold by the pallet space and the weight is printed for the load plan only. It is equally wrong to add a charge the sheet marks as included or shows as a local charge outside the linehaul; the sheet prints one such line, origin loading at the Stoke yard, and flags it as already inside the base carriage, so it does not move the total. The three lines in the box therefore describe a single movement and a single trailer.

## 4. The validation stamp at the foot of the page

The foot of the sheet carries a small box that the tariff desk stamps by hand rather than prints, and the box holds the date on which the quoted price lapses. On this copy the stamp came down wet, and then the page was stacked against the next sheet before the ink had dried, so the impression smeared across the box. What reaches the reader is a broken block of ink with no legible day, month or year in it, and the transcription at the head of this document records that box only as [illegible].

No other document in the file repeats the lapse date in type. The covering note from the carrier names the desk and the lane but carries no date line; the account's own enquiry gives the cargo ready date of 2026-08-24 but says nothing about how long the price holds; and the depot's booking sheet, filed behind, quotes the lane and the account without a lapse date of its own. The date on which the price stops applying is therefore not recoverable from any legible entry in the packet, while the lane, the consignment figures, the charge lines, the currency and the issue date are all printed in full and are untouched by the state of the stamp.

## 5. What the file shows about acceptance

The folder holds the account's enquiry, the carrier's covering note and this sheet, and nothing else of substance. The account's traffic office has not returned a signed acceptance and has not sent a written refusal, and no purchase order referring to this lane sits in the file. The carrier's record shows the sheet was left at the desk once and discussed on the telephone afterwards, and a conversation is not a signed acceptance under any reading this office uses. The file is open at a point where a price was offered, but neither side has put a signature on it and the damaged stamp leaves the lapse date unreadable.

## Appendix — How the despatch office reads a part-load quotation

A.1 Several versions of one quotation. If a file holds more than one version of the same sheet, the newest one governs and any figure belonging to an older version that has been replaced is set aside when the price is worked out. An earlier rate kept only as a paper trail does not price the load. When a file holds a single sheet, that sheet stands on its own.

A.2 Building the total from the lines. The base carriage and the fuel surcharge are taken from the charge lines and summed to give the quoted total. The total is worked out, never copied: if a sheet's printed total disagrees with the sum of its own lines, the lines win and the printed figure is read as a typing slip. A line the sheet marks as included, or shows as a local charge outside the linehaul, is left out of the total.

A.3 Rewriting the equipment line. The trailer line is put into the despatch system's own vocabulary. A general-purpose enclosed or curtain-sided trailer is filed as dry_van; a temperature-controlled trailer as reefer; an open-decked trailer as flatbed; a bulk-liquid tank trailer as tanker. When the trailer line names nothing that sorts into one of these, the field is written unknown. Weights are kept in kilograms and money in the three-letter code printed in the charge box.

A.4 A stamp or a hand-written entry that cannot be read. When a stamp or a hand-written entry is copied down as [illegible], [unclear] or [obscured], and no typed entry anywhere in the file gives the same value, the field is written as not decidable from the file. A damaged stamp never buries a typed entry that carries the same value, and it never disturbs the figures, codes or dates printed in full elsewhere on the sheet.

A.5 Whether an offer still stands. An offer is written as accepted once the account returns a signed acceptance before the price lapses, as declined once a written refusal is on file, as expired once the lapse date is behind the date the file is read and no acceptance is on file, and as quoted when neither an acceptance nor a refusal is on file and the price has not yet lapsed. When the sheet carries no readable lapse date and neither an acceptance nor a refusal is on file, the offer is written unknown. A spoken acknowledgement is never an acceptance.
"""

doc0125 = """# Flatbed Freight Quotation — Structural Panels, Cross-Country Lane

| Field on the sheet | Entry |
| --- | --- |
| Rate document | Carrier load sheet and rate offer, two printed pages plus a stock extract behind them |
| Quote reference | FLT-2026-9120 |
| Carrier | Ridgeline Heavy Haul Inc., central dispatch |
| Customer | Ridgeline Precast Ltd |
| Issued | 2026-05-06 |
| Freight ready | 2026-05-18 |
| Copy read on | 2026-05-20 |
| Sheets | Page 1 of 2 |

This offer is what a heavy-haul carrier gives a precast yard before a full flatbed of structural panels goes out on a long north-south run. It covers one trailer in one direction on an open deck, and it puts the linehaul and the fuel charge on separate lines so the customer can see what part of the price follows the diesel market. A one-page stock extract from the yard's culture catalogue rides behind the offer, and it carries a panel reference that looks almost exactly like the one this load is priced on. The two references are described below, because a clerk who reads the bundle quickly can key the wrong one against the offer.

## 1. The customer, the run and how the price is set

| Item | Entry on the sheet |
| --- | --- |
| Customer | Ridgeline Precast Ltd |
| Customer yard | 1450 Abbott Drive, Omaha, NE, US |
| Delivery point | Jobsite laydown area, Denver, CO, US |
| Run | Omaha, NE, US to Denver, CO, US |
| Distance band | 800 to 850 loaded miles |
| Service | One open-deck trailer, live load, live unload |
| Price basis | Flat amount for the run, one trailer |

The customer is Ridgeline Precast Ltd, which casts wall and floor panels in Omaha and delivers them to construction sites across the plains. The carrier's central dispatch quoted the run from the Omaha yard to a laydown area at a job near Denver, a direct highway move of between eight hundred and eight hundred and fifty loaded miles. The offer prices one trailer in one direction, with the customer loading and the receiver unloading at both live docks, and it carries no drop, hook, liftgate or extra stop.

The price basis is a flat amount for the run, not a rate per mile, and the sheet states plainly that the amount holds for a single trailer tendered inside the window it names. The carrier sets a flat figure because the run is short enough that the mileage band is tight and both ends are known; a per-mile construction would add nothing the flat price does not already say. Tarping, permits for the width of the panels, and any waiting beyond the free time at either dock sit outside the flat amount and would be quoted separately.

## 2. The load, the deck and the panel reference

| Load detail | Entry on the sheet |
| --- | --- |
| Goods | Precast concrete wall panels, timber-cradled |
| Panel reference on the offer | RGP-PANEL-5320 |
| Panel reference in the stock extract | RGP-PANEL-5326 |
| Panels | 12 |
| Gross weight | 21,600 kg |
| Footprint | Two tiers on the deck, strapped |
| Deck | flatbed (open-deck trailer, no sides) |

The load is twelve precast concrete wall panels, cradled in timber and strapped in two tiers on an open deck. The panels are heavy and irregular and must be loaded from above, so the trailer is a flat, open-decked unit with no roof and no sides; the sheet records that equipment in the yard's own shorthand, flatbed. Neither a curtain-sided dry van nor a temperature-controlled box would take this freight, and the panels are not a liquid that a tank trailer would carry.

The panel reference is where the bundle trips a hurried reader. The offer prints the reference RGP-PANEL-5320, the deepest of the two panel depths the yard stocks, and that is the reference this load is priced and picked on. The stock extract filed behind the offer, printed for a recent stocktake, lists both RGP-PANEL-5320 and a shallower panel, RGP-PANEL-5326, on the same rack, the two references differing only in their last digit. The shallower panel is not on this order, is not in the twelve-panel load, and must not be keyed against this offer. A reader who lifts the wrong reference off the extract would price a lighter panel line that is not in the trailer.

## 3. The charge lines

| Charge | Basis on the sheet | Amount |
| --- | --- | --- |
| Linehaul | Flat amount for the Omaha-to-Denver run, one trailer | USD 3,150.00 |
| Fuel charge | Carrier's weekly diesel index for the tendered week | USD 610.00 |
| Offered total | Linehaul plus fuel charge | USD 3,760.00 |

The linehaul is the flat charge for the run, printed as its own line. The fuel charge follows the carrier's weekly diesel index rather than the linehaul, so it can be read and reviewed whenever the pump price moves, and it is shown on the same loaded distance as the run. The offered total is the sum of the two lines and includes nothing else. The currency is the United States dollar, printed in the charge box, and it applies to all three figures there; a destination handling line inside the same box is marked as included and so does not change the total.

It is a mistake to build the total from the gross weight on this lane. The carrier sells the run by the trailer, and the 21,600 kg figure sits on the sheet for the strapping plan and for the state's bridge and axle limits, not as a multiplier. It is an equal mistake to add a line the sheet flags as already inside the linehaul. The three lines describe one trailer and one direction, and no line belongs to a second trailer or to a return run.

## 4. Validity and whether the offer was taken

The offer names a validity box, set in type rather than in a stamp, that reads valid until 2026-05-29, and it was issued on 2026-05-06, so the price held through most of May. This copy was read on 2026-05-20, inside the window. The customer's yard has countersigned nothing on the offer, and no purchase order naming this run sits in the file, so the price is still open. The carrier's dispatch log shows the offer was e-mailed once and answered by a telephone call about scheduling, and a call about scheduling is not a written acceptance of the price.

The stock extract behind the offer carries no validity of its own, because it is an internal counting sheet and was never sent to the carrier; it does not extend or shorten this price. What the file settles, then, is a live offer that no one has yet signed. The lapse date and the absence of any signature together decide the standing of the offer, and the two lookalike panel references are kept apart by reading the last digit of the reference against the offer line before any panel is picked.

The dispatcher's own habit is to settle the bundle in a fixed order: read the header, then the run, then the charge box, and only then look at the loose sheets filed behind the offer. Read that way, the price and the load are fixed before the eye ever reaches the stock extract, and the extract can only ever confirm a reference the offer has already named. The reverse order, in which the extract is read first, is what puts the wrong panel reference in front of a clerk.

## Appendix — How the yard reads a flatbed load offer

A. Reading order. Read the header first, then the run, then the charge box, and only then the loose sheets filed behind the offer. A stock extract, a counting sheet or a catalogue page that rides behind an offer is not part of the price and cannot change a line on the offer.

B. Two references that look alike. When a bundle shows two panel, part or lot references that differ by only a character or two, the reference printed on the customer's order and on the offer's own load line governs. A reference that appears only in a stock or catalogue extract is set aside unless an order line names it. Read the references digit by digit against the offer before anything is picked or loaded, because the extract and the offer are filed together and the eye can skip the last digit.

C. Money. The linehaul and the fuel charge are added to give the offered total. The total is worked out, not copied: if the printed total disagrees with the sum of its lines, the lines win. Charges the offer marks as included, or shows as local charges outside the run, stay out of the total. Money is filed in the three-letter code printed in the charge box.

D. The deck. The trailer line is filed in the yard's own words. An open-decked trailer with no sides is flatbed; a general-purpose enclosed or curtain-sided trailer is dry_van; a temperature-controlled trailer is reefer; a bulk-liquid tank trailer is tanker. When the trailer line names nothing that sorts into one of these, the field is written unknown.

E. Whether the offer was taken. The offer is accepted once the customer returns a signed acceptance before the validity lapses, declined once a written refusal is on file, expired once the lapse date is behind the date the file is read with no acceptance on file, and open when neither an acceptance nor a refusal is on file and the lapse date has not yet passed. A telephone call about scheduling is not an acceptance.
"""

doc0126 = """# Ocean Freight Quotation — Frozen Vegetables, Full Reefer Container

| Field | Entry on the quotation |
| --- | --- |
| Rate paper | Liner rate sheet, two printed pages, with a terminal certificate filed behind it |
| Quotation number | OFR-2026-6608 |
| Issuing line | Baltic Meridian Line, reefer trade desk |
| Account quoted | Greenacre Frozen Produce Ltd |
| Date of issue | 2026-10-02 |
| Cargo ready date | 2026-10-16 |
| Date this copy was read | 2026-10-21 |
| Sheet | Page 1 of 2 |

This two-page rate sheet is the price a liner's reefer desk gives a frozen-produce exporter for a full container moving from a Baltic terminal to a Gulf terminal. It prices the water leg only, terminal to terminal, and it itemises the base ocean freight and the bunker surcharge that the line adds together on its invoice. The sheet is filed together with a terminal weighbridge certificate, because the container was weighed on the quay after the quotation was written, and the two papers do not carry the same gross weight. The disagreement is set out in section 4, and the trade office's own rule, in the appendix, decides which figure is filed.

## 1. The account, the lane and the container

| Party or place | Entry on the sheet |
| --- | --- |
| Account quoted | Greenacre Frozen Produce Ltd |
| Account address | Coldstore 4, Port of Gdansk, PL |
| Issuing line | Baltic Meridian Line, reefer trade desk |
| Lane | Gdansk (PLGDN) to Jebel Ali (AEJEA) |
| Place of receipt | Gdansk reefer terminal, gate 3 |
| Place of delivery | Jebel Ali container terminal, berth 2 |
| Basis | Ocean freight, full container, port to port |

The account is Greenacre Frozen Produce Ltd, which freezes and cartons vegetables at a coldstore on the quay at Gdansk and moves them onward to a Gulf distributor. The line's reefer desk quoted the movement, and the sheet names that desk alone. The lane is written as a port pair, Gdansk (PLGDN) to Jebel Ali (AEJEA), the five-character codes being the trade location codes the line keys its tariffs by. A town name without its code would leave a clerk unsure whether the price applies to the sea terminal or to an inland depot of the same name.

The basis line is as important as the lane. The price is port to port and priced for one full container, so it covers the water leg only. Inland haulage to the Gdansk terminal, terminal handling at either end, customs work and the final delivery run lie outside it. Nothing on the sheet reserves space on a named vessel or fixes a container number; it is a price, and only a price.

## 2. The cargo, the reefer unit and the declared weight

| Cargo detail | Entry on the sheet |
| --- | --- |
| Goods | Frozen mixed vegetables, cartoned |
| Grade code | GFP-VEG-204 |
| Cartons | 1,860 |
| Declared gross weight | 26,000 kg |
| Volume | 58.4 cbm |
| Unit | reefer (one 40-foot temperature-controlled container) |

The cargo is frozen mixed vegetables in cartons, palletised for the voyage. The container is a single 40-foot temperature-controlled unit, filed in the trade system's shorthand as reefer, because the load must be held at minus eighteen degrees Celsius or colder the whole way; no dry box and no open-deck unit would do. The sheet states the declared gross weight as 26,000 kg, the figure the account gave when it asked for the price, and a volume of 58.4 cbm. The container is sold as a full load rather than by weight, so the weight is printed for the vessel's stow plan and the terminal's mass advice, not as a rate multiplier.

## 3. The charge lines

| Charge | Basis on the sheet | Amount |
| --- | --- | --- |
| Base ocean freight | Reefer container rate for the lane | USD 8,920.00 |
| Bunker surcharge | Liner's published fuel index for the quarter | USD 1,340.00 |
| Quoted total | Base ocean freight plus bunker surcharge | USD 10,260.00 |

The base ocean freight is the water-leg charge for the reefer container. The bunker surcharge sits on its own line because it follows the line's published fuel index rather than the base rate, and the line recalculates it each quarter, so a figure carried over from a previous quarter would be a genuinely different value. The quoted total is the sum of the two lines and folds in nothing else. The currency is the United States dollar, printed in the charge box, and it applies to all three figures there. A terminal handling line inside the same box is marked as included and so does not move the total.

## 4. The weighbridge certificate and the two weights

Behind the quotation the folder holds a one-page weighbridge certificate from the terminal at Gdansk, issued after the container was closed and weighed on the quay. The certificate records the same container and the same commodity, and it puts the gross weight at 26,540 kg. The quotation's own first page, written a fortnight earlier, carries the declared figure of 26,000 kg that the account gave before the cartons were re-stacked and the container closed. The two papers therefore state one and the same quantity in two different ways, and there is a conflict between them on the weight.

The rest of the two papers agrees. The lane, the reefer unit, the charge lines, the surcharge basis and the currency are identical on the quotation and are untouched by the certificate, which carries no price of its own. Nothing in the folder names a revision history or a covering note that would settle the weight, because this is not a revision of one paper but a second, independent paper measuring the load. The trade office's rule for a conflict of this kind, set out in the appendix, is what decides which of the two weights is filed, and the same rule keeps the quotation in charge of the price.

## 5. Validity and acceptance

The quotation's validity box is typed and reads valid through 2026-10-31, and it was issued on 2026-10-02, so the price was live through October. The account's shipping office countersigned the acceptance block on 2026-10-09, before the validity lapsed and before the cargo ready date of 2026-10-16, and returned the copy that sits in this folder. The block carries the account's company stamp and the initials of the shipping manager, and it names quotation OFR-2026-6608 outright. No written refusal and no cancellation note sits in the file, and the line's log records a booking raised against the same quotation the day the acceptance arrived.

## Appendix — How the trade office reads a liner rate sheet

1. Which paper prices the load. The line's quotation is the only paper that sets the price. Where a file holds the quotation and some other paper beside it, the quotation governs the base ocean freight, the bunker surcharge and the total, and the other paper is read for the facts it carries but never for a price.

2. Working out the total. Add the base ocean freight and the bunker surcharge to get the quoted total. The total is worked out, not copied: if a printed total disagrees with the sum of its own lines, the lines win. A line marked as included, or shown as a local charge outside the water leg, stays out of the total. Money is filed in the code printed in the charge box.

3. A conflict between two papers, element by element. Where the same element is stated twice and the two statements disagree, settle each element on its own by the table below. The two papers may share some elements and conflict on others, and each element is decided by its own row. Where no row settles an element, it is left undecided rather than guessed, and the two figures are never averaged.

| Element stated twice | Which paper governs | Why |
| --- | --- | --- |
| Base ocean freight, surcharge, total | The line's quotation | Only the line sets the price |
| Gross or chargeable weight | The terminal weighbridge certificate | The terminal weighs the closed load on the quay |
| Lane, container type, commodity | The paper that names the load at hand | It identifies the movement, not the price |
| Validity of the offer | The line's quotation | The account accepts the quotation, not the certificate |

4. The unit and the currency. The container line is filed in the trade system's own words: a temperature-controlled container is reefer; a general-purpose dry container is dry_van; an open flat unit is flatbed; a bulk-liquid unit is tanker. Where the line names nothing that sorts into one of these, the field is written unknown. Weights are kept in kilograms and money in the three-letter code printed in the charge box.

5. Whether the offer was taken. The offer is accepted once the account returns a signed acceptance before the validity lapses, declined once a written refusal is on file, expired once the lapse date is behind the date the file is read with no acceptance on file, and open when neither an acceptance nor a refusal is on file and the lapse date has not yet passed. A verbal acknowledgement is never an acceptance.

6. A later paper is not automatically the governing paper. A certificate, a booking note or a costing sheet written after the quotation is an independent paper, not a revision of it, and its later date alone does not displace the quotation. Only a revision history or a covering note that names which paper governs can do that.
"""

queries = {
 "quote-0124": "Please read this part-load freight quotation and give me the reference, the account, the lane, the trailer, the chargeable weight, the charges and currency, the date the price lapses, and whether the offer still stands.",
 "quote-0125": "Read this flatbed freight offer and report the reference, the customer, the run, the trailer, the chargeable weight, the charges and currency, the validity, and the standing of the offer.",
 "quote-0126": "Read this reefer container quotation and its weighbridge certificate and tell me the shipper, lane, equipment, chargeable weight, charges, currency, validity date, and the standing of the offer.",
}
traps = {
 "quote-0124": "The price-lapse date is held only in a hand-stamped box that smeared past reading, so that date must stay blank while the printed figures decide the rest.",
 "quote-0125": "A stock extract filed behind the offer lists a panel reference one digit from the one on the load line, inviting the wrong panel to be keyed against the price.",
 "quote-0126": "The quotation's declared weight and the terminal's weighbridge certificate state the same quantity differently, and only the trade-office rule says which paper governs.",
}
refs = {
 "quote-0124": [
   {"title": "How to read a freight quote",
    "url": "https://blog.postkodes.com/how-to-read-a-freight-quote",
    "borrowed": "Which line items a part-load freight quote carries, and how a base carriage charge is itemised beside a separate fuel charge."},
   {"title": "Fuel surcharge calculator",
    "url": "https://ltlcalc.com/fuel-surcharge-calculator",
    "borrowed": "A fuel surcharge follows a published weekly diesel index, which is why a surcharge carried from an older week is stale."},
   {"title": "ISO 4217 currency codes",
    "url": "https://www.iso.org/iso-4217-currency-codes.html",
    "borrowed": "The three-letter currency code a charge box prints, and how a rate sheet fixes the currency of every amount on it."},
 ],
 "quote-0125": [
   {"title": "What is flatbed shipping",
    "url": "https://www.freightquote.com/define/what-is-flatbed-shipping/",
    "borrowed": "The flatbed equipment class and the kind of heavy, irregular load that must travel on an open deck."},
   {"title": "Flatbed freight rates per mile",
    "url": "https://theamericantruck.com/blog/flatbed-rates-per-mile",
    "borrowed": "Flatbed linehaul and fuel are quoted separately per loaded mile, which sets plausible amount ranges for a flatbed run."},
   {"title": "Truckload spot rate and fuel split",
    "url": "https://www.dat.com/company/news-events/news-releases/dat-van-spot-rate-rises-to-3-05-a-mile-highest-since-early-2022",
    "borrowed": "A road rate paper separates the linehaul from the fuel component instead of printing a single all-in figure."},
 ],
 "quote-0126": [
   {"title": "Bunker adjustment factor explained",
    "url": "https://maritimepage.com/what-is-bunker-adjustment-factor-baf",
    "borrowed": "The bunker surcharge is a separate line recalculated from a published fuel index, so two index periods give two different figures."},
   {"title": "Bunker adjustment factor",
    "url": "https://en.wikipedia.org/wiki/Bunker_adjustment_factor",
    "borrowed": "BAF is reviewed on a schedule, so a figure carried over from a previous review period is a genuinely different value."},
   {"title": "Decoding shipping costs and quote components",
    "url": "https://www.maersk.com/logistics-explained/transportation-and-freight/2024/02/19/freight-shipping-costs-components",
    "borrowed": "A freight quotation itemises the base rate and each surcharge on its own line, which is the layout this liner rate sheet follows."},
 ],
}

def case(cid, klass, tag, doc, gold):
    return {
        "id": cid,
        "queue": "quote",
        "scenario_class": klass,
        "scenario_tag": tag,
        "document": doc,
        "query": queries[cid],
        "trap": traps[cid],
        "references": refs[cid],
        "gold": gold,
    }

g124 = {
 "quote_ref": {"value": "LTL-2026-3374", "source": "| Quotation number | LTL-2026-3374 |", "confidence": 0.97},
 "shipper": {"value": "Hallow Vale Beverages Ltd", "source": "| Account quoted | Hallow Vale Beverages Ltd |", "confidence": 0.97},
 "lane": {"value": "Stoke-on-Trent, GB to Glasgow, GB", "source": "| Lane | Stoke-on-Trent, GB to Glasgow, GB |", "confidence": 0.97},
 "equipment": {"value": "dry_van", "source": "| Trailer offered | dry_van (general-purpose curtain-sided trailer) |", "confidence": 0.97},
 "chargeable_weight_kg": {"value": 8740, "source": "| Gross weight | 8,740 kg |", "confidence": 0.85},
 "base_rate": {"value": 1290.0, "source": "| Base carriage | Part-load rate for the lane, per pallet space | GBP 1,290.00 |", "confidence": 0.97},
 "fuel_surcharge": {"value": 232.0, "source": "| Fuel surcharge | Carrier's weekly diesel index | GBP 232.00 |", "confidence": 0.97},
 "total_amount": {"value": 1522.0, "source": "| Quoted total | Base carriage plus fuel surcharge | GBP 1,522.00 |", "confidence": 0.85},
 "currency": {"value": "GBP", "source": "GBP 1,290.00", "confidence": 0.97},
 "validity_date": {"value": None, "source": "the lapse-date box is hand-stamped, smeared past reading and transcribed only as [illegible], with no typed copy elsewhere in the file", "confidence": 0.05},
 "status": {"value": "unknown", "source": "When the sheet carries no readable lapse date and neither an acceptance nor a refusal is on file, the offer is written unknown", "confidence": 0.85},
}

g125 = {
 "quote_ref": {"value": "FLT-2026-9120", "source": "| Quote reference | FLT-2026-9120 |", "confidence": 0.97},
 "shipper": {"value": "Ridgeline Precast Ltd", "source": "| Customer | Ridgeline Precast Ltd |", "confidence": 0.97},
 "lane": {"value": "Omaha, NE, US to Denver, CO, US", "source": "| Run | Omaha, NE, US to Denver, CO, US |", "confidence": 0.97},
 "equipment": {"value": "flatbed", "source": "| Deck | flatbed (open-deck trailer, no sides) |", "confidence": 0.97},
 "chargeable_weight_kg": {"value": 21600, "source": "| Gross weight | 21,600 kg |", "confidence": 0.85},
 "base_rate": {"value": 3150.0, "source": "| Linehaul | Flat amount for the Omaha-to-Denver run, one trailer | USD 3,150.00 |", "confidence": 0.97},
 "fuel_surcharge": {"value": 610.0, "source": "| Fuel charge | Carrier's weekly diesel index for the tendered week | USD 610.00 |", "confidence": 0.97},
 "total_amount": {"value": 3760.0, "source": "| Offered total | Linehaul plus fuel charge | USD 3,760.00 |", "confidence": 0.85},
 "currency": {"value": "USD", "source": "USD 3,150.00", "confidence": 0.97},
 "validity_date": {"value": "2026-05-29", "source": "a validity box, set in type rather than in a stamp, that reads valid until 2026-05-29", "confidence": 0.97},
 "status": {"value": "quoted", "source": "open when neither an acceptance nor a refusal is on file and the lapse date has not yet passed", "confidence": 0.85},
}

g126 = {
 "quote_ref": {"value": "OFR-2026-6608", "source": "| Quotation number | OFR-2026-6608 |", "confidence": 0.97},
 "shipper": {"value": "Greenacre Frozen Produce Ltd", "source": "| Account quoted | Greenacre Frozen Produce Ltd |", "confidence": 0.97},
 "lane": {"value": "Gdansk (PLGDN) to Jebel Ali (AEJEA)", "source": "| Lane | Gdansk (PLGDN) to Jebel Ali (AEJEA) |", "confidence": 0.97},
 "equipment": {"value": "reefer", "source": "| Unit | reefer (one 40-foot temperature-controlled container) |", "confidence": 0.97},
 "chargeable_weight_kg": {"value": 26540, "source": "it puts the gross weight at 26,540 kg", "confidence": 0.85},
 "base_rate": {"value": 8920.0, "source": "| Base ocean freight | Reefer container rate for the lane | USD 8,920.00 |", "confidence": 0.97},
 "fuel_surcharge": {"value": 1340.0, "source": "| Bunker surcharge | Liner's published fuel index for the quarter | USD 1,340.00 |", "confidence": 0.97},
 "total_amount": {"value": 10260.0, "source": "| Quoted total | Base ocean freight plus bunker surcharge | USD 10,260.00 |", "confidence": 0.85},
 "currency": {"value": "USD", "source": "USD 8,920.00", "confidence": 0.97},
 "validity_date": {"value": "2026-10-31", "source": "validity box is typed and reads valid through 2026-10-31", "confidence": 0.97},
 "status": {"value": "accepted", "source": "The offer is accepted once the account returns a signed acceptance before the validity lapses", "confidence": 0.85},
}

cases = [
 case("quote-0124", "controlled", "illegible_stamp", doc0124, g124),
 case("quote-0125", "controlled", "lookalike_part", doc0125, g125),
 case("quote-0126", "real_fault", "conflicting_sources", doc0126, g126),
]

for c in cases:
    p = os.path.join(OUT, c["id"] + ".json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(c, fh, ensure_ascii=False, indent=1)
    print(c["id"], "words:", len(c["document"].split()))
print("written to", OUT)
