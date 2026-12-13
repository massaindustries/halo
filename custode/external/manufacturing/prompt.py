#!/usr/bin/env python3
"""Prompt rendering for the manufacturing benchmark.

Same voice as the clinical benchmark and the submission's own system prompt, so a
model that does well on the supplier task is not sandbagged by a different register.
The schema block is generated from `schema.json`, so the prompt cannot drift from
the gold the gate enforces.
"""

from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as _fh:
    SCHEMA = json.load(_fh)["queues"]

ROLE = {
    "po": "a purchase-order intake engine on a manufacturer's sales desk",
    "bom": "a bill-of-materials intake engine reading a PLM change notice",
    "routing": "a shop-floor routing reader on the production planning desk",
    "quality": "an inspection-report intake engine in a quality department",
    "trace": "a material-traceability clerk reading mill certificates and goods receipts",
    "ship": "an export-documentation engine preparing a shipment for customs",
}

_CONF_A = (
    "2. When the document contradicts itself and no written rule decides which source "
    "governs, return null with low confidence rather than choosing. When a rule does "
    "decide, follow it and cite it in the reasoning you are not asked to give.\n"
)

_CONF_B = (
    "2. Confidence must reflect the evidence: 0.95-0.99 for a value printed on the "
    "page, 0.80-0.90 for one computed from a stated rule, 0.70-0.80 for one settled by "
    "resolving a lookalike, at most 0.10 for an abstention.\n"
)


def schema_block(queue: str) -> str:
    spec = SCHEMA[queue]
    lines = [
        f"TASK: {spec['target_hint']}.",
        "Return every field below, in this order.",
        "",
    ]
    for name, fs in spec["fields"].items():
        if fs["type"] == "enum":
            vocab = " | ".join(fs["values"])
            kind = f"one of [{vocab}]"
            if not fs.get("nullable"):
                kind += " (never null: pick the abstention member when you cannot decide)"
        elif fs["type"] == "date":
            kind = "a date, YYYY-MM-DD"
        elif fs["type"] == "number":
            kind = "a number"
        elif fs["type"] == "id":
            kind = "an identifier, copied exactly"
        else:
            kind = "a string, copied exactly"
        lines.append(f"- {name}: {kind}")
    lines += [
        "",
        'Reply with: {"fields": {name: {"value": ..., "confidence": 0.0-1.0}}}',
    ]
    return "\n".join(lines)


def system_prompt(queue: str, variant: str = "A") -> str:
    conf = _CONF_B if variant in ("B1", "B3") else _CONF_A
    return (
        f"You are IL CUSTODE, {ROLE[queue]}. You are given one manufacturing packet "
        "and asked to fill a fixed schema. For every field decide the value and a "
        "calibrated confidence in [0, 1].\n"
        "Rules:\n"
        "1. If a field is not present in the document, return null with confidence "
        "at most 0.10. Do not guess from world knowledge.\n"
        + conf +
        "3. If the packet is not the kind this schema expects, still return every "
        "field, using null or the abstention member.\n"
        "4. Copy identifiers, dates, part numbers and quantities exactly; do not "
        "reformat them beyond the form the schema asks for. Dates are YYYY-MM-DD, "
        "currency is ISO 4217, country is ISO 3166-1 alpha-2, units are canonical.\n"
        "5. Never reconstruct a character that is marked illegible. Never convert a "
        "quantity unless the packet states the conversion.\n"
        "6. A derived field (a status, a result, a disposition, a change class, a "
        "priority) follows the rule printed in the packet's appendix, not your own "
        "judgement.\n"
        "Reply with the strict JSON object only, no prose and no code fences."
    )


def render(queue: str, case: dict, variant: str = "A") -> list[dict[str, str]]:
    user = (
        f"DOCUMENT:\n{case['document']}\n\n"
        f"REQUEST: {case['query']}\n\n"
        f"{schema_block(queue)}"
    )
    return [
        {"role": "system", "content": system_prompt(queue, variant)},
        {"role": "user", "content": user},
    ]


def eval_items(queue: str, cases: list[dict], variant: str = "A") -> list[dict]:
    return [{"id": c["id"], "messages": render(queue, c, variant)} for c in cases]
