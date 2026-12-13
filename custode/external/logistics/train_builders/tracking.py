#!/usr/bin/env python3
"""Training-row builder: shipment tracking event log (EDI 214-style), queue ``tracking``.

Rows follow the shared training contract::

    {"id", "queue": "tracking", "variant", "template", "document", "query",
     "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``shipment_ref`` (id), ``carrier`` (name), ``last_event`` (derived enum:
picked_up / departed / arrived / out_for_delivery / delivered / exception /
unknown), ``event_date`` (date), ``location`` (text), ``pieces`` (number),
``gross_weight_kg`` (number), ``status`` (derived enum: in_transit / delivered /
exception / unknown).  The two derived enums are computed from the event
timeline plus the appendix rule and are never printed as a labelled answer.
Variants cycle clean, derived, conflict_resolved, conflict_unresolved,
disambiguated, legible_control, absent, illegible; the pair key is ``idx // 2``
(adjacent rows share one generated case and one template).  Provenance maps to
confidence exactly as in the other builders: verbatim 0.97, derived:* 0.85,
disambiguated:* 0.75, absent / conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* X12 214 Transportation Carrier Shipment Status Message --
  https://www.stedi.com/edi/x12/transaction-set/214
  Borrowed: the transaction carries identifying numbers (B10), shipment weight /
  packaging / quantity data (AT8), a movement detail loop, and is sent each
  time a shipment is scanned at a new facility.
* AT7 Shipment Status Details segment --
  https://www.stedi.com/edi/x12/segment/AT7
  Borrowed: the status indicator travels with the date and time the movement
  occurred (and a time-code element for UTC offsets), which is why this log
  sorts scans by date and then time.
* MS1 Equipment, Shipment, or Real Property Location segment --
  https://www.stedi.com/edi/x12/segment/MS1
  Borrowed: a movement location is reported as a free-form city name with
  state/province and country elements, which is why locations here are full
  place names (city plus facility) rather than depot codes.

CLI: ``python train_builders/tracking.py --n 250 --out train/tracking.jsonl
--seed 20261212`` writes the JSONL corpus after a grounding self-check.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

QUEUE = "tracking"
FIELDS = [
    "shipment_ref",
    "carrier",
    "last_event",
    "event_date",
    "location",
    "pieces",
    "gross_weight_kg",
    "status",
]
VARIANTS = [
    "clean",
    "derived",
    "conflict_resolved",
    "conflict_unresolved",
    "disambiguated",
    "legible_control",
    "absent",
    "illegible",
]
ENUM_FIELDS = {"last_event", "status"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
LB_TO_KG = 0.453592

PRECEDENCE_SENTENCE = (
    "Where the planning summary and the carrier EDI feed extract disagree on "
    "the carrier, the piece count, or the gross weight, the carrier EDI feed "
    "extract governs and the planning summary figure is retained only as a "
    "superseded planning entry."
)

CARRIERS = [
    "Northbridge Freight Lines", "Aldergate Transport", "Solace Line Haul",
    "Kestrel Roadways", "Marlowgate Haulage", "Fenwick Cartage",
    "Ostara Freightways", "Brambleline Transport", "Corvidae Road Haul",
    "Dunmore Freight", "Eskerline Carriers", "Fairhaven Haulage",
    "Grangemoor Transport", "Halloway Freight Lines", "Ironfield Roadways",
    "Junipergate Haulage", "Kirkmoor Carriers", "Larchfield Transport",
    "Millbrook Freightways", "Netherby Road Haul", "Orchardgate Haulage",
    "Pemberway Freight", "Quarryline Carriers", "Redmayne Transport",
]
CITIES = [
    "Rotterdam", "Antwerp", "Duisburg", "Hamburg", "Bremen", "Hanover",
    "Leipzig", "Dresden", "Munich", "Stuttgart", "Karlsruhe", "Cologne",
    "Lyon", "Grenoble", "Turin", "Genoa", "Bologna", "Verona", "Innsbruck",
    "Salzburg", "Linz", "Graz", "Brno", "Ostrava", "Krakow", "Gdansk",
    "Poznan", "Wroclaw", "Ghent", "Bruges", "Liege", "Nancy", "Metz",
]
FIRST_NAMES = [
    "Alden", "Berta", "Caspar", "Dalia", "Emil", "Freya", "Gustav", "Hana",
    "Ivo", "Johanna", "Kilian", "Lena", "Milan", "Nadia", "Oren", "Petra",
    "Ruben", "Saskia", "Tomas", "Ute", "Viktor", "Wren", "Yara", "Zoltan",
]
SURNAMES = [
    "Almers", "Bruckner", "Castell", "Dvorak", "Eberhardt", "Falkner",
    "Grimaldi", "Hartwig", "Iversen", "Janssens", "Kovacs", "Lindqvist",
    "Marchetti", "Nowak", "Ostermann", "Pellizzari", "Quentin", "Rinaldi",
    "Sorensen", "Thalbach", "Urbanek", "Vogel", "Wendland", "Zielinski",
]
STAGES = ["picked_up", "departed", "arrived", "out_for_delivery", "delivered"]
EXCEPTION_REASONS = [
    "address fault reported by the driver at the consignee gate",
    "customs paperwork query raised by the border post handling the vehicle",
    "outer packaging damage photographed at the depot for the claim file",
    "consignee shortage reported against the manifest at unloading",
    "receiving dock closed for the remainder of the day with no booking desk reply",
]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("letter", "numeral", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("letter", "numeral", "2"),
}
ABSENT_TARGETS = ["carrier", "gross_weight_kg", "shipment_ref"]
ILLEGIBLE_TARGETS = ["location", "gross_weight_kg", "carrier", "shipment_ref"]
CONFLICT_TARGETS = ["gross_weight_kg", "pieces", "carrier"]

# Generic desk prose.  Deliberately free of every gold value, of the word
# "status", and of any derived-enum token.
INTRO = [
    "This log brings together the carrier scan messages for one consignment moving under a single shipment reference, and it is filed with the acceptance record for that consignment.",
    "The planned route runs from __ORIGIN__ to __DEST__ with an interchange at __HUB__, where the freight changes vehicles before the final leg.",
    "The log is compiled by the transport desk from the messages sent by depot terminals and vehicle devices while the movement is under way.",
    "Each entry kept in the log preserves the wording reported at the place where the handling occurred, together with the local date and time of that handling.",
    "The desk compiles the log when a query is raised or when the consignment reaches a planned checkpoint, and the compiled copy is then filed behind the acceptance record.",
    "Nothing in the log is estimated from a timetable or from a planned arrival hour; every entry describes handling that the carrier reported as already completed.",
    "Place names are written in full in the event table so that a reviewer does not have to guess which depot a shortened scan code referred to.",
    "The summary at the front of the log is taken from the acceptance and manifest messages that accompanied the first scan of the movement.",
    "A reader who wants to follow the freight should order the scans by date and then by time, because the desk preserves the whole sequence rather than only the newest entry.",
    "The log covers one consignment only; scans belonging to other consignments handled at the same depots on the same days are filed in their own logs.",
]
HANDLING = [
    "Pieces were counted when the freight was accepted, and the count was carried on the manifest through every later handling point on the route.",
    "The gross weight in the summary comes from the weighing record made at acceptance and is not recalculated at each depot along the way.",
    "Outer packaging is inspected at each transfer, and any damage found is photographed before the freight is loaded again for the next leg.",
    "Freight that needs a level surface or an upright position is stowed accordingly, and the requirement travels with the electronic manifest.",
    "At an interchange the incoming vehicle paperwork is matched against the freight standing on the dock before the next load is built.",
    "Depot staff record a scan when freight is received, when it is staged for the next vehicle, and again when it is loaded, so short stops remain visible.",
    "Stacking limits and handling instructions given at acceptance are passed to each depot on the route with the electronic manifest.",
    "If a piece cannot be counted at a transfer, the load is held on the dock until the count is settled with the sending depot.",
    "Load securing is checked before a vehicle leaves a depot, and the check is noted on the vehicle sheet that travels with the freight.",
    "Handling marks printed on the outer packaging are copied into the acceptance record and are not rewritten by the compiling desk.",
]
INTEGRITY = [
    "Scan messages arrive throughout the day from fixed depot terminals, hand-held devices, and induction belts at the larger depots.",
    "The desk matches each incoming message to the consignment it belongs to before the message is added to this log.",
    "A message that cannot be matched with confidence is held in a separate queue and is not written into this log until the matching question is settled.",
    "Duplicate transmissions of the same scan are recognised by their date, time, and place and are filed only once.",
    "Where two messages describe the same handling, the log keeps the wording of the message sent from the place where the handling occurred.",
    "Times are local to the place of handling, so a sequence crossing a border can show neighbouring entries that are not in clock order until the dates are read with the times.",
    "The desk does not correct a depot place name from memory; a doubtful name is queried with that depot and the answer is filed with the log.",
    "The original messages are retained behind the compiled log so that any entry can be traced back to the transmission that supplied it.",
    "Corrections received after compilation are added as a further entry in sequence rather than written over an earlier line.",
    "The log deliberately keeps incomplete handling visible, because a gap that has been smoothed away afterwards cannot be investigated.",
]
AUDIT = [
    "The compiled log is retained with the acceptance record, the electronic manifest, and the vehicle sheets for the movement.",
    "A reviewer can trace each figure in the summary back to the message named beside it in the tables that follow.",
    "Retention follows the desk normal period for transport records, after which the file passes to the archive store.",
    "Access to the file is limited to the transport desk, the depots named on the route, and auditors working on this movement.",
    "Queries about this log are sent to the desk that compiled it, quoting the document reference in the heading rather than a scan time.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact at the desk.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end of the sequence.",
    "The arithmetic in the summary is checked against the acceptance record before the log is filed with the manifest.",
    "Where a reported unit differs from the unit used in the summary, the appendix records the conversion the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the full place name and the local date and time from the event table when they raise a query about a particular handling.",
    "A shortage or damage claim should refer to the scan at which the freight was counted or inspected, rather than only to the summary figure.",
    "Depot contacts for the places named on the route are held in the desk directory and are not reproduced in this log.",
    "The desk asks depots to report a missing scan as soon as the gap is noticed, rather than reconstructing the entry at the end of the movement.",
    "Estimates are not used to fill a missing date, time, or place anywhere in this log.",
    "Planned times from the timetable are kept in the planning file and are not mixed with the reported handling entries written here.",
    "Anyone filing a supplement should state the place and local time at which the supplemented handling occurred.",
    "The appendix that ends this log states, in the desk own procedure, how the newest scan is to be read and how reported weights are converted.",
]


def confidence_for(provenance: str) -> float:
    if provenance in ("verbatim", "verbatim_number"):
        return 0.97
    if provenance.startswith("derived"):
        return 0.85
    if provenance.startswith("disambiguated"):
        return 0.75
    if provenance in ABSTAIN:
        return 0.05
    raise ValueError(f"unknown provenance {provenance!r}")


def cell(value, provenance: str, source: str) -> dict:
    conf = confidence_for(provenance)
    if provenance in ABSTAIN and value is not None:
        raise ValueError(f"{provenance!r} must be null, got {value!r}")
    if provenance not in ABSTAIN and value is None:
        raise ValueError(f"{provenance!r} must carry a value")
    return {"value": value, "source": source, "confidence": conf, "provenance": provenance}


def _fmt(field: str, value) -> str:
    if field == "gross_weight_kg":
        return f"{value:.1f}"
    return str(value)


def _event_phrase(stage: str, rng: random.Random, origin: str, hub: str, dest: str) -> str:
    if stage == "picked_up":
        return "Collected from the shipper dock; carrier scan accepted and the pieces were counted at collection."
    if stage == "departed":
        return "Departed the origin interchange on the line-haul vehicle; the departure scan was recorded by the night desk."
    if stage == "arrived":
        return "Arrived at the regional interchange; the vehicle sheet was scanned and the freight was transferred to the regional network."
    if stage == "out_for_delivery":
        return "Loaded onto the local delivery vehicle for the consignee round and sent out on the morning route."
    if stage == "delivered":
        return "Consignee signed the delivery record at the receiving dock; the carrier scan closed the movement."
    if stage == "exception":
        return f"Delivery exception recorded: {rng.choice(EXCEPTION_REASONS)}; the freight was held at the depot pending instructions."
    raise ValueError(stage)


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    carrier = rng.choice(CARRIERS)
    carriers_left = [c for c in CARRIERS if c != carrier]
    carrier_alt = rng.choice(carriers_left)
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    shipment_ref = "TRK-2026-" + "".join(block)
    pieces = rng.randint(2, 48)
    pieces_alt = pieces + rng.choice([-2, 3, 4, 6])
    while pieces_alt < 1 or pieces_alt == pieces:
        pieces_alt = pieces + rng.choice([2, 5, 7])
    lb = rng.randint(24, 1760)
    gross_weight_kg = round(lb * LB_TO_KG, 1)
    weight_alt = round(gross_weight_kg + rng.choice([-18.5, -9.0, 12.0, 24.5, 37.0]), 1)
    while weight_alt <= 0 or weight_alt == gross_weight_kg:
        weight_alt = round(gross_weight_kg + 11.0, 1)
    origin_city, hub_city, dest_city = rng.sample(CITIES, 3)
    facilities = ["Sorting Centre", "Freight Depot", "Cross-Dock", "Interchange Yard",
                  "Delivery Station", "Regional Depot"]
    locs = [
        f"{origin_city} {rng.choice(facilities)}",
        f"{origin_city} {rng.choice(facilities)}",
        f"{hub_city} {rng.choice(facilities)}",
        f"{dest_city} {rng.choice(facilities)}",
        f"{dest_city} Receiving Dock",
    ]
    # Keep every location string distinct so a location can be hidden/obscured cleanly.
    seen = set()
    for i, loc in enumerate(locs):
        if loc in seen:
            locs[i] = loc + " North" if rng.random() < 0.5 else loc + " South"
        seen.add(locs[i])
    endpoint = rng.choices(
        ["picked_up", "departed", "arrived", "out_for_delivery", "delivered", "exception"],
        weights=[1, 2, 3, 4, 6, 3],
    )[0]
    if endpoint == "exception":
        upto = rng.choice([2, 3])  # arrived or out_for_delivery, then the exception scan
        stage_seq = STAGES[: upto + 1] + ["exception"]
    else:
        stage_seq = STAGES[: STAGES.index(endpoint) + 1]
    start = datetime(
        2026, rng.randint(1, 10), rng.randint(1, 20),
        rng.randint(6, 15), rng.choice([5, 15, 25, 35, 45, 55]),
    )
    events = []
    when = start
    for i, stage in enumerate(stage_seq):
        if i:
            when = when + timedelta(days=rng.randint(0, 2), minutes=rng.randint(140, 560))
        loc = locs[min(i, 4)] if stage != "exception" else locs[min(i, 4)]
        events.append({
            "stage": stage,
            "date": when.strftime("%Y-%m-%d"),
            "time": when.strftime("%H:%M"),
            "location": loc,
            "phrase": _event_phrase(stage, rng, origin_city, hub_city, dest_city),
        })
    last = events[-1]
    last_event = last["stage"]
    if last_event == "delivered":
        status = "delivered"
    elif last_event == "exception":
        status = "exception"
    else:
        status = "in_transit"
    return {
        "shipment_ref": shipment_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "carrier": carrier,
        "carrier_alt": carrier_alt,
        "pieces": pieces,
        "pieces_alt": pieces_alt,
        "lb": lb,
        "gross_weight_kg": gross_weight_kg,
        "weight_alt": weight_alt,
        "origin_city": origin_city,
        "hub_city": hub_city,
        "dest_city": dest_city,
        "events": events,
        "last_event": last_event,
        "status": status,
        "event_date": last["date"],
        "location": last["location"],
        "doc_ref": f"LOG-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int, case: dict) -> str:
    picked = rng.sample(bank, n)
    text = " ".join(
        s.replace("__ORIGIN__", case["origin_city"])
         .replace("__HUB__", case["hub_city"])
         .replace("__DEST__", case["dest_city"])
        for s in picked
    )
    return text


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — reading this log",
        "",
        "### A.1 Newest scan, chronology, and standing",
        "",
        "Order every scan in the event table by its date first and then by its local time. "
        "The newest scan in that order decides the stage recorded for the shipment and the "
        "standing recorded for it; earlier scans are the history of the movement and do not "
        "override the newest one. A scan recording a signature at the consignee dock is the "
        "completed-delivery wording. A scan recording a hold, damage, a shortage, or an "
        "address fault is the exception wording. A scan recording loading onto the vehicle "
        "for the consignee round is the out-for-delivery wording. Every other recorded "
        "movement shows freight that has been collected and is moving.",
        "",
        "| Newest scan wording | Stage recorded | Standing recorded |",
        "| --- | --- | --- |",
        "| collection scan at the shipper dock | collected stage | moving freight |",
        "| departure scan at the origin interchange | departed stage | moving freight |",
        "| arrival scan at a regional interchange | arrived stage | moving freight |",
        "| loaded onto the consignee delivery vehicle | out-for-delivery stage | moving freight |",
        "| signature recorded at the consignee dock | completed-delivery stage | completed standing |",
        "| hold, damage, shortage, or address-fault note | exception stage | exception standing |",
        "",
        "### A.2 Units and weight conversion",
        "",
        "Piece counts are whole handling units as counted at acceptance. Gross weight is "
        "reported in kilograms in the summary. Where a carrier message reports a weight in "
        "pounds, the desk converts it at one pound equals 0.453592 kilograms and rounds the "
        "result to one decimal place; no other conversion is applied to a reported weight.",
        "",
        "### A.3 Sources in this log",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the source named beside it. "
        "The event table is the carrier scan record for the movement."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry in a scanned message cannot be read, the log transcribes that "
        "entry as unreadable rather than estimating it from the surrounding messages. An "
        "estimated entry is never written into the event table or the summary. Readers who "
        "find an unreadable entry should ask the compiling desk for the original message.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard label font and are "
                "coded as a single reference string on the acceptance label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["shipment_ref"].split("-")[-1]
    exemplified = "-".join(block)
    pos = block.index(ch)
    ordinal = ["first", "second", "third", "fourth", "fifth", "sixth"][pos]
    line = (
        f"| Label read-back | The final block is read back as {exemplified}; the {ordinal} "
        f"symbol of that block is the {true_kind} {ch}, not the {alt_kind} {alt_char}. |"
    )
    return line, True


def _render(idx: int, seed: int):
    variant = VARIANTS[idx % len(VARIANTS)]
    pair_key = idx // 2
    template_idx = pair_key % 3
    template = ["tracking-form-a", "tracking-prose-b", "tracking-edi-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7, case)
    handling = _para(doc_rng, HANDLING, 7, case)
    integrity = _para(doc_rng, INTEGRITY, 7, case)
    audit = _para(doc_rng, AUDIT, 7, case)
    closing = _para(doc_rng, CLOSING, 5, case)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_weight = variant == "derived"

    def shown_value(field: str) -> str | None:
        """String printed in the (planning) summary, or None when the row is omitted."""
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "shipment_ref":
            return case["shipment_ref"]
        if field == "carrier":
            return case["carrier_alt"] if conflict_target == "carrier" else case["carrier"]
        if field == "pieces":
            return str(case["pieces_alt"] if conflict_target == "pieces" else case["pieces"])
        if field == "gross_weight_kg":
            if derived_weight:
                return f"{case['lb']} lb"
            value = case["weight_alt"] if conflict_target == "gross_weight_kg" else case["gross_weight_kg"]
            return f"{value:.1f} kg"
        raise ValueError(field)

    def label_value(field: str):
        if field == "shipment_ref":
            return "Shipment reference", shown_value(field)
        if field == "carrier":
            return "Carrier", shown_value(field)
        if field == "pieces":
            return "Pieces", shown_value(field)
        label = "Gross weight (reported in pounds)" if derived_weight else "Gross weight"
        return label, shown_value(field)

    line_by_field: dict = {}

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            lines.append("| Segment | Meaning | Entry |")
            lines.append("| --- | --- | --- |")
            seg = {"shipment_ref": "B10", "carrier": "N1", "pieces": "AT8", "gross_weight_kg": "AT8"}
            meaning = {"shipment_ref": "shipment reference", "carrier": "carrier name",
                       "pieces": "piece count", "gross_weight_kg": "gross weight"}
            for field in ("shipment_ref", "carrier", "pieces", "gross_weight_kg"):
                label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {seg[field]} | {meaning[field]} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
            for label, value in (("Planned origin", case["origin_city"]), ("Planned destination", case["dest_city"])):
                lines.append(f"| — | {label.lower()} | {value} |")
        else:
            lines.append("| Field | Entry |")
            lines.append("| --- | --- |")
            for field in ("shipment_ref", "carrier", "pieces", "gross_weight_kg"):
                label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {label} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
            lines.append(f"| Planned origin | {case['origin_city']} |")
            lines.append(f"| Planned destination | {case['dest_city']} |")
        return lines

    def edi_extract_table() -> list:
        rows = [
            ("shipment_ref", "| B10 shipment reference | " + case["shipment_ref"] + " |"),
            ("carrier", "| N1 carrier name | " + case["carrier"] + " |"),
            ("pieces", f"| AT8 piece count | {case['pieces']} |"),
            ("gross_weight_kg", f"| AT8 gross weight | {case['gross_weight_kg']:.1f} kg |"),
        ]
        lines = ["| Carrier feed field | Entry |", "| --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__edi"] = line
        return lines

    last = case["events"][-1]
    last_event_line = None
    event_lines = []
    ordered = list(reversed(case["events"])) if derived_weight else list(case["events"])
    for ev in ordered:
        loc = ev["location"]
        if obscure == "location" and ev is last:
            loc = "[illegible]"
        line = f"| {ev['date']} | {ev['time']} | {loc} | {ev['phrase']} |"
        event_lines.append(line)
        if ev is last:
            last_event_line = line
    assert last_event_line is not None

    def event_table() -> list:
        head = ["| Date | Local time | Location | Movement note |", "| --- | --- | --- | --- |"]
        return head + event_lines

    def control_table() -> list:
        compile_date = (datetime.strptime(last["date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Compiled | {compile_date} by {compiler}, transport desk |",
            "| Pages | 4 including the appendix |",
            "| Sources filed behind this log | acceptance record, electronic manifest, vehicle sheets |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Carrier EDI feed extract", "",
                 "The carrier feed transmitted the following entries for the same movement; "
                 "they are reproduced here exactly as received.", ""]
                + edi_extract_table() + [""])

    def label_block() -> list:
        return ["## Acceptance label", ""] + label_table() + [""]

    compile_date = (datetime.strptime(last["date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    lines: list = []
    if template_idx == 0:
        lines += [f"# Shipment tracking event log — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Planning summary" if conflict_target else "Shipment summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Event log", "", event_table()[0], event_table()[1]] + event_table()[2:] + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Tracking memorandum — consignment movement", "",
            f"To: transport desk file ({case['doc_ref']})", "",
            f"From: {compiler}, transport desk", "",
            f"Date: {compile_date}", "",
            "Subject: scan record for the consignment described below", "",
            intro, "", handling, "",
        ]
        title = "Planning summary" if conflict_target else "Shipment facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Movement record", ""] + event_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# EDI 214-style shipment movement extract — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Planning summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded carrier message", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Movement scans (decoded)", ""] + event_table() + [""]
        lines += [handling, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__edi"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "carrier":
        alt_fmt = case["carrier_alt"]
    elif conflict_target == "pieces":
        alt_fmt = str(case["pieces_alt"])
    elif conflict_target == "gross_weight_kg":
        alt_fmt = _fmt("gross_weight_kg", case["weight_alt"])

    target_fmt = None
    if hide == "carrier" or obscure == "carrier":
        target_fmt = case["carrier"]
    elif hide == "gross_weight_kg" or obscure == "gross_weight_kg":
        target_fmt = _fmt("gross_weight_kg", case["gross_weight_kg"])
    elif hide == "shipment_ref" or obscure == "shipment_ref":
        target_fmt = case["shipment_ref"]
    elif obscure == "location":
        target_fmt = case["location"]

    direct_values = {
        "shipment_ref": case["shipment_ref"],
        "carrier": case["carrier"],
        "pieces": case["pieces"],
        "gross_weight_kg": case["gross_weight_kg"],
    }
    for field in ("shipment_ref", "carrier", "pieces", "gross_weight_kg"):
        label_word = {
            "shipment_ref": "shipment reference",
            "carrier": "carrier",
            "pieces": "piece count",
            "gross_weight_kg": "gross weight",
        }[field]
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this log; the summary, "
                               f"the event table, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned log "
                               f"and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two sources in this log print different values for the {label_word} "
                               f"and the log states no precedence between them, so neither governs.")
        elif field == "gross_weight_kg" and derived_weight:
            gold[field] = cell(case["gross_weight_kg"], "derived:lb_to_kg", line_by_field[field])
        elif field == "shipment_ref" and variant == "disambiguated":
            gold[field] = cell(case["shipment_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    gold["last_event"] = cell(case["last_event"], "derived:last_event_from_timeline", last_event_line)
    if obscure == "location":
        gold["location"] = cell(None, "illegible",
                                "The place of the newest scan is obscured in the scanned event "
                                "table and transcribed only as unreadable, so it cannot be settled.")
    else:
        gold["location"] = cell(case["location"], "verbatim", last_event_line)
    gold["event_date"] = cell(case["event_date"], "verbatim", last_event_line)
    gold["status"] = cell(case["status"], "derived:status_from_last_event", last_event_line)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this shipment tracking log, give the shipment reference, the carrier, the most recent movement and where and when it happened, the piece count, the gross weight in kilograms, and the shipment current standing.",
        "From the tracking event log, report the shipment reference and carrier, the latest recorded movement with its date and place, how many pieces the shipment comprises, its gross weight in kilograms, and how the shipment currently stands.",
        "Read the shipment movement log and state the shipment reference, carrier, latest movement, the date and location of that movement, the number of pieces, the gross weight in kilograms, and the current standing of the shipment.",
    ]
    row = {
        "id": f"tracking-{idx:06d}",
        "queue": QUEUE,
        "variant": variant,
        "template": template,
        "document": document,
        "query": queries[pair_key % len(queries)],
        "gold": gold,
    }
    meta = {
        "idx": idx,
        "pair_key": pair_key,
        "template_idx": template_idx,
        "hide": hide,
        "obscure": obscure,
        "conflict_target": conflict_target,
        "alt_fmt": alt_fmt,
        "target_fmt": target_fmt,
        "lb": case["lb"],
        "last_event_line": last_event_line,
        "label_line": label_line,
        "case_ref": case["shipment_ref"],
        "derived_weight": derived_weight,
    }
    return row, meta


def build_row(idx: int, seed: int = 20261212) -> dict:
    row, _meta = _render(idx, seed)
    return row


def _check_row(row: dict, meta: dict) -> None:
    doc = row["document"]
    rid = row["id"]
    words = len(doc.split())
    if not (900 <= words <= 1600):
        raise ValueError(f"{rid}: document word count {words} outside 900-1600")
    separators = len(re.findall(r"(?m)^\|[\s:\-|]+\|$", doc))
    if separators < 2:
        raise ValueError(f"{rid}: fewer than two tables ({separators})")
    if "## Appendix" not in doc:
        raise ValueError(f"{rid}: appendix heading missing")
    if list(row.keys()) != ["id", "queue", "variant", "template", "document", "query", "gold"]:
        raise ValueError(f"{rid}: row keys {list(row.keys())}")
    if row["queue"] != QUEUE or row["variant"] not in VARIANTS:
        raise ValueError(f"{rid}: bad queue/variant")
    if list(row["gold"].keys()) != FIELDS:
        raise ValueError(f"{rid}: gold fields {list(row['gold'].keys())}")
    if "last_event" in doc or "status" in doc.lower():
        raise ValueError(f"{rid}: derived field name printed in document")
    for token in ("picked_up", "out_for_delivery", "in_transit"):
        if token in doc:
            raise ValueError(f"{rid}: derived enum token {token!r} printed in document")

    nulls = []
    for field in FIELDS:
        c = row["gold"][field]
        if list(c.keys()) != ["value", "source", "confidence", "provenance"]:
            raise ValueError(f"{rid}.{field}: cell keys {list(c.keys())}")
        if c["confidence"] != confidence_for(c["provenance"]):
            raise ValueError(f"{rid}.{field}: confidence/provenance mismatch")
        if c["provenance"] in ABSTAIN:
            nulls.append(field)
            if c["value"] is not None:
                raise ValueError(f"{rid}.{field}: abstention provenance with a value")
            if len(c["source"]) < 15:
                raise ValueError(f"{rid}.{field}: null source too short")
            if field in ENUM_FIELDS:
                raise ValueError(f"{rid}.{field}: enum field must never be null")
            continue
        if c["value"] is None:
            raise ValueError(f"{rid}.{field}: committed provenance with null value")
        if len(c["source"]) < 8 or c["source"] not in doc:
            raise ValueError(f"{rid}.{field}: source is not a document substring")
        # Grounding for committed values.
        if field in ENUM_FIELDS:
            pass  # computed; the source line is the newest scan, checked above
        elif field == "gross_weight_kg" and meta["derived_weight"]:
            if f"{meta['lb']} lb" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived weight source lacks the pound figure")
            if c["value"] != round(meta["lb"] * LB_TO_KG, 1):
                raise ValueError(f"{rid}.{field}: derived weight does not recompute")
        elif field == "pieces":
            if str(c["value"]) not in doc:
                raise ValueError(f"{rid}.{field}: value not printed in document")
        else:
            if _fmt(field, c["value"]) not in doc:
                raise ValueError(f"{rid}.{field}: value {_fmt(field, c['value'])!r} not printed")

    variant = row["variant"]
    expected_nulls = {
        "clean": 0, "derived": 0, "conflict_resolved": 0, "disambiguated": 0,
        "legible_control": 0, "absent": 1, "illegible": 1, "conflict_unresolved": 1,
    }[variant]
    if len(nulls) != expected_nulls:
        raise ValueError(f"{rid}: variant {variant} has nulls {nulls}, expected {expected_nulls}")
    if variant == "absent":
        if row["gold"][meta["hide"]]["provenance"] != "absent":
            raise ValueError(f"{rid}: absent target provenance wrong")
        if meta["target_fmt"] and meta["target_fmt"] in doc:
            raise ValueError(f"{rid}: absent value {meta['target_fmt']!r} leaks into document")
    if variant == "illegible":
        target = meta["obscure"]
        if row["gold"][target]["provenance"] != "illegible":
            raise ValueError(f"{rid}: illegible target provenance wrong")
        if "[illegible]" not in doc:
            raise ValueError(f"{rid}: illegible marker missing")
        if meta["target_fmt"] and meta["target_fmt"] in doc:
            raise ValueError(f"{rid}: illegible value {meta['target_fmt']!r} leaks into document")
    if variant.startswith("conflict"):
        if meta["alt_fmt"] not in doc:
            raise ValueError(f"{rid}: conflicting alternative value missing from document")
        if variant == "conflict_resolved":
            if PRECEDENCE_SENTENCE not in doc:
                raise ValueError(f"{rid}: precedence sentence missing")
            if row["gold"][meta["conflict_target"]]["provenance"] != "verbatim":
                raise ValueError(f"{rid}: resolved conflict target must be verbatim")
        else:
            if PRECEDENCE_SENTENCE in doc:
                raise ValueError(f"{rid}: precedence sentence present in unresolved twin")
            if row["gold"][meta["conflict_target"]]["provenance"] != "conflict_unresolved":
                raise ValueError(f"{rid}: unresolved conflict target provenance wrong")
    if variant == "derived":
        if row["gold"]["gross_weight_kg"]["provenance"] != "derived:lb_to_kg":
            raise ValueError(f"{rid}: derived variant lacks the pound conversion")
        # Event rows must be presented out of chronological order.
        positions = [doc.index(" " + ev + " ") if False else None for ev in []]
        dates_in_doc = re.findall(r"(?m)^\| (\d{4}-\d{2}-\d{2}) \| \d{2}:\d{2} \|", doc)
        if dates_in_doc == sorted(dates_in_doc):
            raise ValueError(f"{rid}: derived variant timeline is not shuffled")
    if variant == "disambiguated":
        c = row["gold"]["shipment_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        c = row["gold"]["shipment_ref"]
        if c["provenance"] != "verbatim" or "not the numeral" in doc and "the letter" in doc:
            # The neutral label line must never read as a disambiguation note.
            if "Label read-back" in doc:
                raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["gross_weight_kg"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: weight must be verbatim in {variant}")


def _check_pairs(rows: list, metas: list) -> None:
    for start in range(0, len(rows) - 1, 2):
        a, b = rows[start], rows[start + 1]
        ma, mb = metas[start], metas[start + 1]
        if ma["pair_key"] != mb["pair_key"]:
            raise ValueError(f"{a['id']}/{b['id']}: pair key mismatch")
        if a["template"] != b["template"]:
            raise ValueError(f"{a['id']}/{b['id']}: twin template mismatch")
        if ma["case_ref"] != mb["case_ref"]:
            raise ValueError(f"{a['id']}/{b['id']}: twin case mismatch")
        pair = (a["variant"], b["variant"])
        if pair == ("conflict_resolved", "conflict_unresolved"):
            cleaned = a["document"].replace(" " + PRECEDENCE_SENTENCE, "")
            if cleaned != b["document"]:
                raise ValueError(f"{a['id']}/{b['id']}: conflict twins differ beyond the precedence sentence")
        if pair == ("disambiguated", "legible_control"):
            dis_line, _ = _label_line({"ambig_char": "O", "ambig_kind": ("letter", "numeral", "0"),
                                       "shipment_ref": ma["case_ref"]}, "disambiguated")[:1] if False else (ma["label_line"], False)
            if dis_line and mb["label_line"] and dis_line in a["document"]:
                cleaned = a["document"].replace(dis_line, mb["label_line"])
                if cleaned != b["document"]:
                    raise ValueError(f"{a['id']}/{b['id']}: glyph twins differ beyond the label line")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build tracking training rows (EDI 214-style event log).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/tracking.jsonl")
    parser.add_argument("--seed", type=int, default=20261212)
    args = parser.parse_args(argv)
    if args.n <= 0:
        parser.error("--n must be positive")

    rows, metas = [], []
    for idx in range(args.n):
        row, meta = _render(idx, args.seed)
        _check_row(row, meta)
        rows.append(row)
        metas.append(meta)
    _check_pairs(rows, metas)

    out_path = Path(args.out)
    if str(out_path.parent) not in ("", "."):
        out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} rows to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
