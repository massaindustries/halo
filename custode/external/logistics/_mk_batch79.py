import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases_train", "returns")

doc89 = '''# Returns Authorisation — Four-Page Packet Missing Its Authorisation Schedule

| Header item | Entry on the authorisation page |
| --- | --- |
| Return authorisation number | RMA-2026-064872 |
| Issuing desk | Customer returns desk, Calderbank Hydraulics Ltd, Unit 12, Tyne Industrial Estate, Newcastle upon Tyne NE12 9BZ, United Kingdom |
| Account named (customer) | Fenwick Plant Services Ltd |
| Date issued | 2026-11-10 |
| Valid for return until | 2026-12-10 |
| Raised by | Returns desk, north-east group |
| Original sales order | SO-2026-31907 |
| Packet printed | four pages, stapled, paginated Page 1 of 4 to Page 4 of 4 |
| Currency of account | GBP |

This is the four-page return authorisation that Calderbank Hydraulics Ltd issues when an account asks to send hydraulic goods back for the plant to put right. The desk printed the packet in four pages and stapled them, but the set that reached the clerk is incomplete: the scanner fed the bundle through in order and captured page 1 of 4, then page 2 of 4, then page 4 of 4, and page 3 of 4 never came through at all. The clerk can read the account, the original order, the item and the fault from the pages that survive, and can date the return from the dock stamp, but the page that carried the authorised count and the money has to be accounted for rather than guessed at.

## The pages of the packet and what the scan captured

| Page | What the page carries | Captured by the scan? |
| --- | --- | --- |
| Page 1 of 4 | Authorisation header, the account's details and the original order reference | Yes |
| Page 2 of 4 | The item table, the fault recorded at the desk and the account contact | Yes |
| Page 3 of 4 | Authorisation schedule: the count authorised, the unit price and the credit total | No — the page never came through |
| Page 4 of 4 | Return instructions and the dock receipt stamp | Yes |

The pagination at the foot of every sheet the scan produced runs Page 1 of 4, Page 2 of 4 and Page 4 of 4, and the gap between the second and the fourth is the whole of the missing page. The desk's covering slip clipped behind the packet names the missing page as the authorisation schedule, which is the page the desk fills in once the account's own figures have been checked against the original order. Because that page is the only place the authorised count and the credit were ever printed, the clerk cannot read either from the pages that survive. The missing sheet is not a second authorisation and not a copy of any page that did survive; it is a distinct part of one document, and the packet is one return under one authorisation number from the first sheet to the last.

## The account, the item and the fault for the return

The issuer of the authorisation is Calderbank Hydraulics Ltd, a maker of hydraulic power units and valve assemblies that sells through plant hire and maintenance firms. The account named is Fenwick Plant Services Ltd, a maintenance contractor that buys the power-unit range in cartons of four and fits it to its own service fleet. The authorisation is addressed to the account and not to any end plant, subcontractor or carrier.

| Field printed on page 2 of 4 | Entry on the authorisation |
| --- | --- |
| Item being returned | HPU-3381-C |
| Fault recorded at the desk | Seal leakage found on test |
| Account contact | P. Ashworth, stores |
| Carton contents | four units to the carton |
| Currency of account | GBP |
| Authorisation schedule | page 3 of 4, not captured |

The goods under the authorisation are hydraulic power units carried under the item code HPU-3381-C, four units to the carton. The account reported that the seals on the units wept under pressure during its own commissioning test, and the desk recorded that report as the fault on the return and left the detail of the count to the schedule. The item code printed on page 2 of 4 is the code the account ordered and the code on the original invoice; no substitute or later code is printed anywhere on the surviving pages, and the desk has not authorised any unit outside this item. The return window printed at the foot of page 1 of 4 is thirty days from the date of issue, so the authorisation stays open until 2026-12-10.

The fault is recorded once, on page 2 of 4, and nothing on the surviving pages contradicts it or gives a second ground. The desk's covering slip repeats the fault in its own words but adds no figure and no reference the surviving pages do not already carry. Everything the clerk needs to identify the goods, the account and the fault is on the pages that came through; everything the clerk needs to count the return and settle the money is on the page that did not.

## The authorisation schedule and the money

| Line that lived on the missing schedule | Where else it is printed |
| --- | --- |
| Count authorised to return | nowhere on the surviving pages |
| Unit price applied to the return | nowhere on the surviving pages |
| Restocking charge, if any | nowhere on the surviving pages |
| Total credit raised | nowhere on the surviving pages |

The schedule was the only sheet that carried a unit count and a money figure. The clerk therefore cannot state how many units the desk authorised back, and cannot state the credit that follows from it: neither number is printed on page 1 of 4, page 2 of 4 or page 4 of 4, and the packet prints no unit price from which either could be rebuilt. The clerk does not take the carton size, four units, as the authorised count, because the packet nowhere says that the whole carton was authorised; and the clerk does not multiply any count by a price the packet never prints. The currency the account is billed in is printed on page 1 of 4 as pounds sterling, and that is the only money detail the surviving pages settle.

## The dock receipt and the return

| Dock block printed on page 4 of 4 | Entry on the authorisation |
| --- | --- |
| Goods received at the dock | 2026-11-18 |
| Received by | (signed) M. Deakin, goods-in |
| Inspection outcome | Seals weeping, seals renewable in the plant workshop |
| Requested resolution | Put the units right and send them back |
| Credit to raise | printed on the authorisation schedule |

Page 4 of 4 carries the return instructions and the dock receipt stamp, and the stamp records that the carton came back on 2026-11-18 and was signed in by the goods-in clerk. The same page carries the dock's inspection note and the account's requested resolution. The dock found the seals weeping under pressure, exactly as the account reported, and recorded that the leaking seals can be renewed in the plant's own workshop and the units then returned to service. The account asked, on the same page, that the units be put right rather than replaced or written off.

Because the dock records a fault the plant's own workshop can renew and the account asked for the same thing, the file is settled as one to be repaired, and the clerk reads that from the page that came through. The count and the credit are settled from the schedule alone, and because the schedule is missing both are left undecided with the missing page named as the reason. The clerk does not hold the whole return open on account of them, because the fault, the item, the account and the received date are all settled from the surviving pages.

## Appendix — plant procedure for a packet with a page missing, and for the handling of a return

How a packet with a gap is read. Where the pagination of a stapled packet runs page 1 of 4, page 2 of 4 and page 4 of 4 with no page 3 of 4 in the folder, the clerk records the packet as incomplete and reads every field from the pages that survive. A field whose only printing was on the missing page is not guessed from a neighbouring field and is not carried across from another document: it is recorded as undecided, with the missing page named as the reason. A carton size printed elsewhere is not the authorised count, and a price printed on no surviving sheet is not applied. Only where a surviving page prints the same field as a fallback is the field read from that page.

How the item and the fault are read. The item filed is the code printed on the surviving pages as the item authorised for return, and the fault filed is the ground the desk recorded for the return, written as the desk wrote it and not rewritten to match the remedy. Where the packet prints the fault on a surviving page, that fault is filed; where the fault was printed only on a missing page, the fault is recorded as undecided.

How the money is read. The credit filed is the total credit the authorisation schedule prints, net of any restocking charge. Where the schedule is the missing page, no credit figure is filed and the amount is left as undecided; the clerk does not substitute the invoiced price of the item, does not multiply any count by a price the packet does not print, and does not copy a figure from any earlier authorisation for the same account. The currency filed is the currency the surviving pages state for the account. The original order filed is the sales-order reference printed on the surviving header page; where that reference, too, was printed only on a missing page, it is left as undecided for the same reason.

How the handling of a return is decided. The fault recorded at the desk, the account's requested resolution and the dock note, read together, decide the handling. Where the dock records a fault that the plant's own workshop can renew and the account asked for the units to be put right, the file is settled by a repair. Where an account was sent an item it did not order and the packet shows the goods returned or to be returned, the file is settled by a replacement of the correct item. Where the account asked for its money back and the dock records the returned units as saleable, the file is settled by refund. Where the dock records the returned units as fit only to be written off, the file is settled by scrap. A packet whose surviving pages carry neither a fault nor a dock condition is recorded as undecided and the handling is left as unknown.

How the return date is read. The received date filed is the date the dock stamped on the packet as the day the goods came back, which is the date the plant took the goods into its own hands and not the date the account posted them.
'''

case89 = {
  "id": "returns-0089",
  "queue": "returns",
  "scenario_class": "real_fault",
  "scenario_tag": "missing_page",
  "document": doc89,
  "query": "Please file this return authorisation and tell me the account, the original order, the item, the count authorised, the fault, the date the goods came back and the handling, honouring the four-page packet that came in.",
  "trap": "The authorisation schedule, page 3 of 4, never scanned, so the authorised count and the credit cannot be read from the pages that survive.",
  "references": [
    {
      "title": "Return Authorization (RMA) Forms",
      "url": "https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N1304530.html",
      "borrowed": "That a return authorisation records the item and the quantity expected back and tracks the amount to be credited to the customer once the goods are received."
    },
    {
      "title": "EDI 180 Return Merchandise Authorization Guide",
      "url": "https://www.ordersync.io/guides/edi/180-return-merchandise-authorization",
      "borrowed": "That one return carries a reason code for the return and a separate disposition code for what happens to the goods, kept apart on the record."
    },
    {
      "title": "Goods return note format and template",
      "url": "https://invenva.com/en-gb/guides/goods-return-note-format/",
      "borrowed": "That a return note lists what goes back, how many and why, and that nothing counts as returned until the receiving side has signed for it."
    }
  ],
  "gold": {
    "rma_ref": {"value": "RMA-2026-064872", "source": "Return authorisation number | RMA-2026-064872", "confidence": 0.97},
    "customer": {"value": "Fenwick Plant Services Ltd", "source": "Account named (customer) | Fenwick Plant Services Ltd", "confidence": 0.97},
    "original_order": {"value": "SO-2026-31907", "source": "Original sales order | SO-2026-31907", "confidence": 0.97},
    "item_sku": {"value": "HPU-3381-C", "source": "Item being returned | HPU-3381-C", "confidence": 0.97},
    "quantity": {"value": None, "source": "the authorised count was printed only on the authorisation schedule at page 3 of 4, which the scan never captured", "confidence": 0.05},
    "reason": {"value": "quality_defect", "source": "Fault recorded at the desk | Seal leakage found on test", "confidence": 0.97},
    "disposition": {"value": "repair", "source": "the dock records a fault that the plant's own workshop can renew and the account asked for the units to be put right, the file is settled by a repair", "confidence": 0.85},
    "received_date": {"value": "2026-11-18", "source": "Goods received at the dock | 2026-11-18", "confidence": 0.97},
    "credit_amount": {"value": None, "source": "the credit total was printed only on the authorisation schedule at page 3 of 4, which the scan never captured", "confidence": 0.05},
    "currency": {"value": "GBP", "source": "Currency of account | GBP", "confidence": 0.97}
  }
}

doc90 = '''# Return Authorisation File — One RMA Held in Two States

| Header item | Entry on the file |
| --- | --- |
| Authorisation reference | RMA-2026-071533 |
| Issuing desk | Quality returns desk, Ashcombe Medical Devices Ltd, 9 Ashcombe Rise, Manchester M15 4RG, United Kingdom |
| Account named | Redmoor Surgical Supplies Ltd |
| Original sales order | SO-2026-29841 |
| Item on the authorisation | CST-7320-A |
| First state raised | 2026-10-22 |
| Second state raised | 2026-10-29 |
| File read on | 2026-11-03 |
| Return window closes | 2026-11-21 |

A customer account asked Ashcombe Medical Devices Ltd to take back a quantity of sterilised instrument cassettes because the seals on them had failed. The desk answered with one authorisation, RMA-2026-071533, and later reissued that same authorisation: the folder now holds the first state and the second state, seven days apart, both bearing the one reference. The covering note clipped to the second state says in a single line that it was drawn to replace the first after the account had finished testing the lot, and that the ground and the money on the first state no longer stand. The reader is not looking at two returns and not looking at a photocopy; the reader is looking at one authorisation whose operative content is the later of the two states.

## The revision history carried on the file

| State | Raised on | Marking on the sheet | Ground the desk recorded | Units authorised | Credit shown |
| --- | --- | --- | --- | --- | --- |
| First state | 2026-10-22 | Superseded by the state of 2026-10-29 | Damaged in transit | 24 | GBP 720.00 |
| Second state | 2026-10-29 | In force | Quality defect found on test | 24 | GBP 1,008.00 |

The first state was drawn from the account's opening report, that the cartons had been crushed on the road. At the time the desk had no more than that report, so it recorded a transit mark as the ground and struck the credit at the price then standing. The second state was drawn after the account had opened the cartons and put the cassettes on test, which showed the seals weeping; the desk therefore restated the ground as a quality defect found on test and restated the credit at the invoiced price for the whole faulted lot. Both states authorise the same twenty-four units, the same item and the same original order, and both print the same currency. The desk keeps the first state on the file so that a later reader can see what the account first reported and how the figures were revised.

## What the two states agree on

| Common line | Value shown on both states |
| --- | --- |
| Account named | Redmoor Surgical Supplies Ltd |
| Original sales order | SO-2026-29841 |
| Item being returned | CST-7320-A |
| Units authorised | 24 |
| Currency of account | GBP |

These lines are identical on both states and are not disturbed by the reissue, so the reader does not have to choose between them. The count is the same on each state, which means the reissue was not a change of how much may come back; it was a change of why the goods come back and of what the account is owed for them. Where the two states agree, the agreed line is filed without further comment, and only the two lines that differ need the desk's rule.

## Where the two states disagree

| Line in dispute | First state | Second state (operative) |
| --- | --- | --- |
| Ground recorded for the return | Damaged in transit | Quality defect found on test |
| Credit for the returned units | GBP 720.00 | GBP 1,008.00 |
| Restocking charge | waived on a fault return | waived on a fault return |

The two states disagree on the ground and on the money, and the desk neither averages the two credits nor adds them together. To add them would credit one consignment twice; to prefer the first state would leave a genuine seal defect recorded as nothing worse than a scuffed carton, which would understate the account's loss and misstate the reason the goods are back. The desk settles a file held in two states by the raise date, taking the operative state to be the one raised later and reading every disputed line from it alone. The first state is retained as history and is not read beside the operative state on any line that differs.

## The dock finding on the operative state

| Dock block | Entry on the operative state |
| --- | --- |
| Goods received at the dock | 2026-11-03 |
| Received by | (signed) H. Bramley, goods-in |
| Inspection finding | Cassette seals weeping, units not fit to re-enter stock as new |
| Account's requested resolution | Credit the account against the original invoice |

Only the operative state carries a dock stamp, because the goods had not come back when the first state was drawn. The stamp on the operative state records 2026-11-03 as the day the cassettes returned and names the goods-in clerk who signed them in. The inspection finding written on the same state records that the seals were weeping, that the units are not fit to go back into stock as new, and that the lot is to be written off. The account's requested resolution, recorded beside the finding, is that the money be credited against the original invoice rather than the units replaced. The return window on the operative state closes on 2026-11-21 and the file was read on 2026-11-03, comfortably inside it.

Reading the finding and the requested resolution together, the desk settles the file by writing the returned units off, and raises the credit against the original invoice as part of that same settlement. The reader takes the condition from the operative state, not from the first state, which carries no dock stamp and no finding at all.

## Appendix — desk procedure for one authorisation held in two states, and for the remedy on a return

How a file held in two states is read. Where a folder carries two states of the one authorisation, the state raised later is the operative one and the state it replaced is history. The operative state supplies every field; the replaced state supplies none. A figure shown on the replaced state is set aside on any line that differs, whether it is larger or smaller, and the desk neither adds the two figures nor strikes a middle figure between them. The two states are one authorisation, so the reference, the account and the item are never counted twice and the file is never settled as two returns. Where a state is marked superseded, obsolete, void or replaced by a later state, it is read as history and nothing else.

How the item and the units are taken. The item filed is the code shown on the operative state, and the units filed are those the operative state authorises for return. Where the two states authorise the same units, the agreed count stands; where they differ, the count on the operative state is the one filed and the count on the replaced state is discarded rather than averaged with it.

How the ground for the return is taken. The ground filed is the reason the desk recorded on the operative state, written in the desk's own words and not rewritten to suit the remedy. Where the replaced state recorded a different ground, that ground is history and does not appear on the settlement beside the ground in force.

How the money is taken. The credit filed is the total credit shown on the operative state, already net of any restocking charge the state prints, and the desk does not rebuild a total the state already prints. The currency filed is the one the credit box shows; a state that names the currency in words is filed under its three-letter ISO 4217 code. The original order filed is the sales-order reference on the operative state, which here is common to both states.

How the remedy on a return is chosen. The dock finding and the account's requested resolution, read together on the operative state, settle the remedy. Units the dock records as fit only to be written off are settled by a scrap, and the credit is raised against the original invoice as part of the same settlement, whether or not the account also asked for money back. Where the account asked for money back and the dock records the units as saleable, the remedy is a refund. Where the account asked for a like-for-like unit and the dock records the units as saleable, the remedy is a replacement. Where the dock records a fault the plant's own workshop can restore, the remedy is a repair. A file whose operative state carries neither a dock finding nor a requested resolution is left undecided, and the remedy is recorded as unknown.

How the receipt date is taken. The received date filed is the date the dock stamped on the operative state as the day the goods came back, being the day the plant took them into its hands and not the day the account posted them.
'''

case90 = {
  "id": "returns-0090",
  "queue": "returns",
  "scenario_class": "real_fault",
  "scenario_tag": "superseded_revision",
  "document": doc90,
  "query": "Please file this return authorisation and tell me the account, the original order, the item, the count authorised, the ground for the return, the money to be credited and the handling, reading the two states in the folder.",
  "trap": "One authorisation sits in the folder in two states and the earlier state, marked superseded, carries a stale ground for the return and a stale credit.",
  "references": [
    {
      "title": "Return reason codes and disposition codes",
      "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/disposition-and-return-reason-codes",
      "borrowed": "That a return is described by a reason code and settled by a separate disposition code, and that the codes for scrapping, repairing and crediting are alternatives."
    },
    {
      "title": "Specify how to dispose of returned items",
      "url": "https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/specify-how-to-dispose-of-returned-items",
      "borrowed": "That crediting, repairing, replacing and scrapping are distinct outcomes chosen after the returned goods have been received and inspected."
    },
    {
      "title": "Return Authorization (RMA) Forms",
      "url": "https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N1304530.html",
      "borrowed": "That a return authorisation records the items expected back and tracks the amount to be credited or refunded to the customer once the goods arrive."
    }
  ],
  "gold": {
    "rma_ref": {"value": "RMA-2026-071533", "source": "Authorisation reference | RMA-2026-071533", "confidence": 0.97},
    "customer": {"value": "Redmoor Surgical Supplies Ltd", "source": "Account named | Redmoor Surgical Supplies Ltd", "confidence": 0.97},
    "original_order": {"value": "SO-2026-29841", "source": "Original sales order | SO-2026-29841", "confidence": 0.97},
    "item_sku": {"value": "CST-7320-A", "source": "Item being returned | CST-7320-A", "confidence": 0.97},
    "quantity": {"value": 24, "source": "Units authorised | 24", "confidence": 0.97},
    "reason": {"value": "quality_defect", "source": "Quality defect found on test", "confidence": 0.97},
    "disposition": {"value": "scrap", "source": "Units the dock records as fit only to be written off are settled by a scrap", "confidence": 0.85},
    "received_date": {"value": "2026-11-03", "source": "Goods received at the dock | 2026-11-03", "confidence": 0.97},
    "credit_amount": {"value": 1008.0, "source": "GBP 1,008.00", "confidence": 0.85},
    "currency": {"value": "GBP", "source": "Currency of account | GBP", "confidence": 0.97}
  }
}

for case in (case89, case90):
    p = os.path.join(OUT, case["id"] + ".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(case, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print("wrote", p, "words", len(case["document"].split()))
