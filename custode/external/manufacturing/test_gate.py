"""Self-test for the gate.

Builds one synthetic fixture per queue that must pass, then breaks it in the ways
that matter (ungrounded value, null without reason, printed answer, missing
references, wrong unit, tag marker absent) and asserts each is caught. The fixtures
are test data, not benchmark cases: they exist to prove the gate accepts a
well-formed case and rejects the failures we care about.
"""

from __future__ import annotations

import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gate  # noqa: E402

SCHEMA = gate.SCHEMA

FILLER = (
    "The receiving clerk checks the packet against the supplier portal before the "
    "material is booked in. Where a page is missing the packet is held at the dock "
    "and the buyer is notified the same shift. Every figure below was transcribed "
    "from the printed page and countersigned by the shift supervisor. "
)

POLICY = (
    "A.1 Where two revisions of the same document are in the packet, the revision "
    "with the later effectivity date governs and the earlier one is retained only as "
    "history. A.2 Where the packet prints a quantity in more than one unit, the unit "
    "in the material master governs and the other is a courtesy conversion. A.3 A "
    "value that cannot be read is transcribed as [illegible] and is not reconstructed "
    "from the surviving characters. A.4 A certificate is accepted only at the grade "
    "the purchase order names; a lower grade is a non-conformance."
)


def doc_for(q: str, gold: dict, tag: str) -> str:
    head = next((gold[n]["value"] for n in
                 ("po_number", "assembly_pn", "work_order", "report_id", "lot", "shipment_id")
                 if n in gold), "")
    parts = [
        f"# {q.upper()} packet",
        "",
        "Document number: " + str(head),
        "Revision: " + str(gold.get("revision", {}).get("value", "B")),
        "Page 1 of 3",
        "",
        "## Summary",
        "",
        FILLER * 9,
        "",
        "| item | value |",
        "| --- | --- |",
    ]
    for name, cell in gold.items():
        v = cell["value"]
        if v is not None and name not in gate.DERIVED_ENUMS[q]:
            parts.append(f"| {name.replace('_', ' ')} | {v} |")
    parts += ["", "## Notes", "", FILLER * 8, "", "| step | owner |", "| --- | --- |",
              "| check | clerk |", "| release | supervisor |", "",
              "## Appendix", "", POLICY, "", FILLER * 4]
    return "\n".join(parts)


def source_for(q: str, name: str) -> str:
    if name in gate.DERIVED_ENUMS.get(q, []):
        return "the printed figures and the rule in Appendix A decide it"
    return "printed in the summary table"


GOLD = {
    "po": {"po_number": "PO-448120", "revision": "C", "part_number": "BRK-2210-A",
           "quantity": 250, "uom": "ea", "unit_price": 12.4, "currency": "EUR",
           "incoterm": "DAP", "requested_date": "2027-02-15", "customer": "Kessler Antriebe GmbH",
           "priority": "standard"},
    "bom": {"assembly_pn": "GBX-9001", "revision": "D", "component_pn": "SHF-3312",
            "qty_per_assembly": 2, "uom": "ea", "material_grade": "42CrMo4",
            "finish": "black oxide", "effectivity_date": "2027-01-04",
            "change_class": "class_2", "approved_by": "R. Valli"},
    "routing": {"work_order": "WO-77120", "operation_no": 30, "work_center": "CNC-04",
                "setup_min": 25, "cycle_min": 4.5, "tool_id": "TL-8812",
                "tolerance_mm": 0.05, "inspector": "M. Conti", "status": "released"},
    "quality": {"report_id": "FAI-2091", "characteristic": "bore diameter",
                "nominal": 25.0, "tol_plus": 0.02, "tol_minus": 0.01,
                "measured": 25.02, "unit": "mm", "result": "pass",
                "disposition": "accept", "lot": "L-55120"},
    "trace": {"lot": "L-55120", "heat_number": "H-88421", "material_grade": "1.4301",
              "certificate_type": "en10204_3_1", "supplier": "Böhler Edelstahl",
              "received_date": "2026-11-30", "qty_received": 1840, "uom": "kg",
              "parent_lot": "L-55119"},
    "ship": {"shipment_id": "SHP-30917", "packages": 4, "gross_weight_kg": 186.5,
             "dimensions_cm": "120 x 80 x 95", "hs_code": "848180",
             "country_of_origin": "IT", "invoice_value": 9420.0, "currency": "EUR",
             "incoterm": "FCA", "consignee": "Nordwind Logistik AG"},
}


def make(q: str, tag: str = "clean_structured") -> dict:
    gold = {k: {"value": v, "source": source_for(q, k), "confidence": 0.97}
            for k, v in GOLD[q].items()}
    doc = doc_for(q, gold, tag)
    return {
        "id": f"{q}-0001", "queue": q, "scenario_class": "clean",
        "scenario_tag": tag, "document": doc,
        "query": "What did the supplier commit to on this packet?",
        "trap": "the revision and the effectivity date must both be read",
        "references": [
            {"title": "FAA Form 8130-3", "url": "https://www.faa.gov/example",
             "borrowed": "the header block and the page x of y convention"},
            {"title": "Incoterms 2020 rules", "url": "https://iccwbo.org/example",
             "borrowed": "the three-letter trade term printed in the footer"},
        ],
        "gold": gold,
    }


def main() -> int:
    failures = 0
    for q in gate.QUEUES:
        case = make(q)
        fails = gate.check(case)
        print(f"{q:8s} valid case -> {fails or 'ok'}")
        failures += 1 if fails else 0

    base = make("po")
    mutants = {
        "ungrounded value": lambda c: c["gold"]["part_number"].update(value="BRK-2210-B"),
        "null without reason": lambda c: c["gold"]["quantity"].update(value=None, source=""),
        "answer printed": lambda c: c.update(document=c["document"] + "\n| priority | standard |\n"),
        "no references": lambda c: c.update(references=[]),
        "bad unit": lambda c: c["gold"]["uom"].update(value="pieces"),
        "wrong marker": lambda c: c.update(scenario_class="controlled",
                                           scenario_tag="illegible_stamp"),
        "too short": lambda c: c.update(document="# x\n\nshort."),
        "bad id": lambda c: c.update(id="po-1"),
        "currency lowercase": lambda c: c["gold"]["currency"].update(value="eur"),
        "no source quote": lambda c: c["gold"]["po_number"].update(source=""),
    }
    for name, mutate in mutants.items():
        c = copy.deepcopy(base)
        mutate(c)
        fails = gate.check(c)
        caught = bool(fails)
        print(f"mutant {name:20s} -> {'caught: ' + fails[0] if caught else 'NOT CAUGHT'}")
        failures += 0 if caught else 1

    print("PASS" if not failures else f"FAIL ({failures})")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
