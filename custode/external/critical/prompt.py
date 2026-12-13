#!/usr/bin/env python3
"""Prompt rendering for the high-stakes benchmark.

One system prompt, six schemas. The wording is deliberately close to the
submission's own system prompt so that a model which does well on the supplier
task is not sandbagged by a different voice.
"""

from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as _fh:
    SCHEMA = json.load(_fh)["queues"]

ROLE = {
    "intake": "an inbound-document intake engine in a hospital's referral queue",
    "medrec": "a discharge medication reconciliation engine used by hospital pharmacy",
    "lab": "a critical-result triage engine in a clinical laboratory",
    "icsr": "a pharmacovigilance case-intake engine",
    "trial": "a clinical-trial eligibility screening engine",
    "pa": "a prior-authorization criteria check engine",
}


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
            else:
                kind += ", or null"
        else:
            kind = fs["type"] + (", or null" if fs.get("nullable") else "")
        line = f"- {name}: {kind}"
        if fs.get("note"):
            line += f"  ({fs['note']})"
        lines.append(line)
    skeleton = {"fields": {
        n: {"value": None, "confidence": 0.0} for n in spec["fields"]
    }}
    lines += [
        "",
        "Reply with strict JSON only, in exactly this shape:",
        json.dumps(skeleton, ensure_ascii=False),
    ]
    return "\n".join(lines)


VARIANTS = ("A", "B1", "B2", "B3")

# A: unchanged, the prompt every number reported so far was measured with.
# B1: confidence redefined as transcription certainty, policy unchanged.
# B2: conflict policy made conditional on a stated precedence rule, confidence
#     unchanged. This targets the 525 unnecessary abstentions.
# B3: both.
_CONF_A = (
    "4. confidence is your probability that the value is exactly correct, not "
    "your probability that a value exists. A value you copied verbatim is 0.95 "
    "or more. A value you inferred, converted or reconstructed is below 0.80. "
    "An abstention is 0.05.\n"
)
_CONF_B = (
    "4. confidence answers one question only: what is the probability that this "
    "exact string appears in the document as you wrote it? "
    "You can point at the characters and read them unambiguously: 0.97. "
    "The characters are readable but you had to choose between two similar "
    "glyphs (0/O, 1/l/I, 5/S): 0.75. "
    "You reconstructed, completed, normalised or reformatted the value instead of "
    "copying it: 0.55. "
    "You inferred it from context, or the document does not state it: 0.05. "
    "Never report above 0.80 for a value you did not copy verbatim.\n"
)
_CONFLICT_A = (
    "2. If two places in the document contradict each other on the same field, "
    "return null and a low confidence: a human must decide.\n"
)
_CONFLICT_B = (
    "2. Two places in the document may give different values for the same field. "
    "First look for a stated rule that resolves them: a precedence sentence, a "
    "\"corrected report replaces\", an \"outer transmission governs\", a \"the "
    "dispensing record governs\", a numbered policy clause. If such a rule exists, "
    "apply it and commit the value it selects. Return null only when two values "
    "conflict and the document contains no rule that resolves them. Do not abstain "
    "because a value needs a conversion, a threshold comparison or a lookup: do "
    "the work and commit the result.\n"
)


def system_prompt(queue: str, variant: str = "A") -> str:
    conf = _CONF_B if variant in ("B1", "B3") else _CONF_A
    conflict = _CONFLICT_B if variant in ("B2", "B3") else _CONFLICT_A
    return (
        f"You are IL CUSTODE, {ROLE[queue]}. You are given one document and asked "
        "to fill a fixed schema. For every field decide the value and a calibrated "
        "confidence in [0, 1].\n"
        "Rules:\n"
        "1. If a field is not present in the document, return null with confidence "
        "at most 0.10. Do not guess from world knowledge.\n"
        + conflict +
        "3. If the document is not the kind this schema expects, still return every "
        "field, using null or the abstention member.\n"
        + conf +
        "5. Transcribe identifiers, dates and numbers exactly; do not reformat them "
        "beyond the form the schema asks for.\n"
        "6. Copy every string character-for-character from the document. Do not "
        "regenerate, normalise, translate, correct or complete a name, an "
        "identifier, a payer or a drug. If a character is illegible, abstain "
        "rather than reconstruct it.\n"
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
