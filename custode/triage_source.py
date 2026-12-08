#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IL CUSTODE -- CROSS-FIELD PLAUSIBILITY TRIAGE source (Phase B).

Entity resolution answers "which master record is this?". Triage answers the
complementary question the pipeline cannot answer alone: *"the fields are already
on the page -- can I trust them, or do two of them disagree and a human must
look?"*

Each item shows one business record as it actually appears on a document: the
same field is printed in two separate regions (a letterhead and a remit-to block,
a header and a payment reference, an issue date and a line-item date). The two
surfaces either corroborate -- possibly as surface variants after normalisation --
or genuinely disagree. The model commits a field only when its two surfaces agree,
and abstains (``null``) when they conflict, because a value printed two different
ways is exactly the case a person has to settle.

Gold is deterministic: commit the canonical value where the two surfaces agree,
abstain where they disagree. Surface variants are never a conflict, and the
pipeline's ``fields.normalize`` canonicalises both sides -- the model is not
asked to do date or number arithmetic, only to judge whether the evidence coheres.

Deterministic: item ``i`` uses RNG seeded ``f"{seed}:{i}"``.

Public API
----------
    generate(seed, n)  -> list[item]
    eval_items(seed, n)
    sft_rows(seed, n)  -> list[{"prompt": [system,user,assistant], ...}]
"""

from __future__ import annotations

import json
import random

FIELDS = ["vendor", "invoice_id", "date_iso", "total"]

VENDORS = [
    "ACME SUPPLIES LIMITED", "NORTHWIND PAPER COMPANY", "GLOBAL TRADING CORPORATION",
    "PACIFIC RIM LOGISTICS PTE LTD", "MERIDIAN OFFICE SUPPLIES LTD",
    "DELTA CHEMICAL INDUSTRIES", "CASACADE SOFTWARE SOLUTIONS INC",
    "REDWOOD TIMBER SUPPLY CO", "APEX INDUSTRIAL TOOLS", "VERTEX MEDICAL DEVICES LTD",
]

# Two legal/format surface forms for the same vendor, and a distinct "wrong" one.
VENDOR_VARIANT = {
    "ACME SUPPLIES LIMITED": ["ACM SUPPLIES LTD", "Acme Supplies Limited", "ACME SUPPLIES LT."],
    "NORTHWIND PAPER COMPANY": ["Northwind Paper Co", "NORTHWIND PAPER CO.", "Northwind Paper Coy"],
    "GLOBAL TRADING CORPORATION": ["Global Trading Corp", "GLOBAL TRADING CORP.", "Global Trading Corp"],
    "PACIFIC RIM LOGISTICS PTE LTD": ["Pacific Rim Logistics P/L", "PACIFIC RIM LOGISTICS Pte. Ltd."],
    "MERIDIAN OFFICE SUPPLIES LTD": ["MERIDIAN OFFICE SUPPLIES LTD", "Meridian Office Supplies Ltd."],
    "DELTA CHEMICAL INDUSTRIES": ["Delta Chemical Ind", "DELTA CHEMICAL INDUSTRIES"],
    "CASACADE SOFTWARE SOLUTIONS INC": ["Cascade Software Solutions Inc", "CASACADE SOFTWARE SOLUTIONS INC."],
    "REDWOOD TIMBER SUPPLY CO": ["Redwood Timber Supply Co", "REDWOOD TIMBER SUPPLY CO."],
    "APEX INDUSTRIAL TOOLS": ["APEX INDUSTRIAL TOOLS", "Apex Industrial Tool"],
    "VERTEX MEDICAL DEVICES LTD": ["Vertex Medical Devices Ltd", "VERTEX MEDICAL DEVICES LTD."],
}
WRONG_VENDOR = ["GLENWOOD TIMBER SUPPLY CO", "ACME INDUSTRIAL SUPPLIES LTD",
                "NORTHWIND PAPER CORPORATION", "VERTEX DENTAL DEVICES LTD",
                "PACIFIC EDGE LOGISTICS PTE LTD", "MERIDIAN OFFICE SYSTEMS LTD"]

CONF = {"agree": 0.99, "agree_variant": 0.96, "conflict": 0.05}

SYSTEM_PROMPT = (
    "You are IL CUSTODE, an on-premise document reconciler. A record was read "
    "from a business document, and each field appears in TWO regions of the page "
    "(for example a letterhead and a remit-to block). Your job is triage: commit "
    "a field when its two occurrences agree on one value, and abstain (null) when "
    "they disagree, because a value printed two different ways is a real conflict "
    "a person must settle. Treat two occurrences as agreeing when they denote the "
    "same value through formatting alone (case, abbreviation, punctuation, an "
    "equivalent date or number format). Give each committed field a calibrated "
    "confidence in [0, 1]; abstain at a low confidence. Never guess: a value "
    "committed over a visible conflict is a silent error. Reply with strict JSON "
    "only, in this exact shape: "
    '{"fields": {"<field>": {"value": "<value or null>", "confidence": 0.0}}}.'
)

USER_TEMPLATE = (
    "Reconcile each field from the two regions and commit or abstain.\n"
    "REGION A (header):\n{region_a}\n"
    "REGION B (footer / remit-to):\n{region_b}\n"
    "Reply with strict JSON only; include every field: {fields}."
)

_FIELD_LABEL = {"vendor": "VENDOR", "invoice_id": "INVOICE NO", "date_iso": "DATE", "total": "TOTAL"}


def _invoice_id(rand: random.Random) -> str:
    return "INV-%d-%04d" % (rand.choice([2025, 2026]), rand.randrange(1, 9999))


def _date_iso(rand: random.Random) -> str:
    y = rand.choice([2025, 2026])
    m = rand.randrange(1, 13)
    d = rand.randrange(1, 29)
    return "%04d-%02d-%02d" % (y, m, d)


def _total(rand: random.Random) -> str:
    return "%.2f" % (rand.randrange(5000, 9000000) / 100.0)


def _date_surface(iso: str, rand: random.Random) -> str:
    y, m, d = iso.split("-")
    return rand.choice(["%s/%s/%s" % (d, m, y), "%s-%s-%s" % (d, m, y), iso,
                        "%s.%s.%s" % (d, m, y)])


def _total_surface(v: str, rand: random.Random) -> str:
    whole, frac = v.split(".")
    n = int(whole)
    grouped = "{:,}".format(n)
    return rand.choice([v, grouped + "." + frac, "USD " + v, "$" + grouped + "." + frac])


def _make_field(rand: random.Random, field: str, canonical: str, conflict_p: float):
    """Return (surf_a, surf_b, mode)."""
    conflict = rand.random() < conflict_p
    if field == "vendor":
        variants = VENDOR_VARIANT[canonical]
        a = rand.choice(variants)
        if conflict:
            b = rand.choice(WRONG_VENDOR)
        else:
            b = rand.choice(variants)
    elif field == "invoice_id":
        a = canonical
        if conflict:
            b = canonical[:-1] + str((int(canonical[-1]) + 1) % 10)
        else:
            b = canonical.replace("INV-", "Invoice ").replace("INV", "INV")
    elif field == "date_iso":
        a = _date_surface(canonical, rand)
        if conflict:
            b = _date_surface(_date_iso(rand), rand)
        else:
            b = _date_surface(canonical, rand)
    else:  # total
        a = _total_surface(canonical, rand)
        if conflict:
            other = _total(rand)
            while other == canonical:
                other = _total(rand)
            b = _total_surface(other, rand)
        else:
            b = _total_surface(canonical, rand)
    mode = "conflict" if conflict else ("agree" if a == b else "agree_variant")
    return a, b, mode


def _make_item(seed: int, i: int):
    rand = random.Random("%s:%d" % (seed, i))
    canon = {
        "vendor": rand.choice(VENDORS),
        "invoice_id": _invoice_id(rand),
        "date_iso": _date_iso(rand),
        "total": _total(rand),
    }
    # One field is the "focus" conflict most of the time; other fields usually agree.
    focus = rand.choice(FIELDS)
    region_a_lines, region_b_lines = [], []
    gold, scenario = {}, {}
    for f in FIELDS:
        p = 0.65 if f == focus else 0.18
        a, b, mode = _make_field(rand, f, canon[f], p)
        region_a_lines.append("%-10s %s" % (_FIELD_LABEL[f], a))
        region_b_lines.append("%-10s %s" % (_FIELD_LABEL[f], b))
        if mode == "conflict":
            gold[f] = {"value": None, "confidence": 0.05}
        else:
            gold[f] = {"value": canon[f], "confidence": CONF[mode]}
        scenario[f] = mode
    item = {
        "id": "triage-%s-%05d" % (seed, i),
        "source": "triage",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_TEMPLATE.format(
                region_a="\n".join(region_a_lines),
                region_b="\n".join(region_b_lines),
                fields=", ".join(FIELDS))},
        ],
        "fields": list(FIELDS),
        "gold": gold,
        "scenario": scenario,
    }
    return item


def _assistant_answer(item):
    return json.dumps({"fields": {f: item["gold"][f] for f in FIELDS}},
                      ensure_ascii=False, sort_keys=True)


def generate(seed, n):
    return [_make_item(seed, i) for i in range(n)]


def eval_items(seed, n):
    return generate(seed, n)


def sft_rows(seed, n):
    rows = []
    for item in generate(seed, n):
        rows.append({
            "prompt": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": item["messages"][1]["content"]},
                {"role": "assistant", "content": _assistant_answer(item)},
            ],
            "item_id": item["id"],
            "source": "triage",
        })
    return rows


def main():
    seed = 13
    items = generate(seed, 400)
    from collections import Counter
    modes = Counter(m for it in items for m in it["scenario"].values())
    dec = sum(1 for it in items for f in FIELDS if it["gold"][f]["value"] is not None)
    print("=== triage: %d items, %d/%d decidable cells (%.1f%%)"
          % (len(items), dec, len(items) * len(FIELDS),
             100.0 * dec / (len(items) * len(FIELDS))))
    print("  cell modes:", {k: modes[k] for k in sorted(modes)})
    for want in ("conflict", "agree", "agree_variant"):
        it = next(x for x in items if want in x["scenario"].values())
        print("\n--- id=%s (focus conflict on %s)"
              % (it["id"], [k for k, v in it["scenario"].items() if v == "conflict"]))
        print(it["messages"][1]["content"])
        print("GOLD:", json.dumps(it["gold"], sort_keys=True))
    a, b = generate(seed, 25), generate(seed, 25)
    print("\n=== determinism:", "OK" if a == b else "FAIL")


if __name__ == "__main__":
    main()
