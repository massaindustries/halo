#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IL CUSTODE -- ENTITY RESOLUTION source (Phase B): calibrated vendor matching.

The worst field in a scanned document is the free-text vendor name: the reads are
noisy and the annotation rewrites them. The product answer is not "type the name"
but "resolve it to a master-data id, or abstain". This source turns that into a
bounded semantic task:

    raw vendor surface  +  a small candidate catalogue
        ->  the catalogue id, or `null` (hand the pair to a human)

Gold is the canonical id (exact match) where the surface really denotes a
catalogue entry, and `null` where it does not -- the pair is a genuine non-match
and a wrong id is the silent error we refuse to make.

Corruption is the instructor: each match item is one vendor rendered through a
visible modification (case, legal-suffix abbreviation, punctuation, an OCR-ish
typo, a truncated tail, injected address noise), each with a confidence that
falls as the surface degrades. The distractors are chosen to share tokens with
the target, so the model must weigh evidence instead of eyeballing the first
token. Deterministic: per-item RNG seeded `f"{seed}:{i}"`.

Public API
----------
    generate(seed, n)  -> list[item]     # internal records w/ scenario
    eval_items(seed, n)
    sft_rows(seed, n)  -> list[row]      # {"prompt":[system,user,assistant]}
"""

from __future__ import annotations

import json
import random

# --------------------------------------------------------------------------- #
# Invented catalogue (no real company; ids are synthetic master-data keys)
# --------------------------------------------------------------------------- #
VENDORS = [
    ("V0001", "PT MAJU JAYA ABADI", "ID"),
    ("V0002", "SYARIKAT NIAGA MAJU SDN BHD", "MY"),
    ("V0003", "GLOBAL TRADING CORPORATION", "SG"),
    ("V0004", "ACME SUPPLIES LIMITED", "GB"),
    ("V0005", "Pacific Rim Logistics Pte Ltd", "SG"),
    ("V0006", "NORTHWIND PAPER COMPANY", "US"),
    ("V0007", "Sinar Elektrik Engineering Sdn Bhd", "MY"),
    ("V0008", "BAHTERA MAS SHIPPING", "ID"),
    ("V0009", "TAIWAN SEMICONDUCTOR PARTS CO", "TW"),
    ("V0010", "BRIGHT STAR HOLDINGS PTE LTD", "SG"),
    ("V0011", "Karya Utama Konstruksi", "ID"),
    ("V0012", "MERIDIAN OFFICE SUPPLIES LTD", "GB"),
    ("V0013", "Sunrise Foods Manufacturing Sdn Bhd", "MY"),
    ("V0014", "DELTA CHEMICAL INDUSTRIES", "IN"),
    ("V0015", "Harbour View Marine Services", "AU"),
    ("V0016", "PRIMA TEKNIK SEJAHTERA", "ID"),
    ("V0017", "Cascade Software Solutions Inc", "US"),
    ("V0018", "ORIENTAL FURNITURE EXPORTS", "VN"),
    ("V0019", "Metro Cash And Carry", "IN"),
    ("V0020", "REDWOOD TIMBER SUPPLY CO", "US"),
    ("V0021", "Nusantara Auto Parts", "ID"),
    ("V0022", "SILVERLINE METALS PTE LTD", "SG"),
    ("V0023", "Greenfield Agro Trading Sdn Bhd", "MY"),
    ("V0024", "UNITED PACKAGING SOLUTIONS", "TH"),
    ("V0025", "Blue River Textiles Limited", "CN"),
    ("V0026", "APEX INDUSTRIAL TOOLS", "DE"),
    ("V0027", "Cendana Multi Sarana", "ID"),
    ("V0028", "SUMMIT BUILDING MATERIALS PTE LTD", "SG"),
    ("V0029", "TOTAL OFFICE EQUIPMENT SDN BHD", "MY"),
    ("V0030", "Vertex Medical Devices Ltd", "GB"),
]

# Vendors that are deliberately NOT in the catalogue, used as true non-matches.
UNSEEN = [
    "LION CITY HARDWARE AND TRADING",
    "Puncak Alam Resources Bhd",
    "EASTERN SEABOARD FISHERIES CO",
    "Mutiara Raya Enterprises",
    "STARLIGHT ELECTRONICS MANUFACTURING",
    "Hillside Dairy Cooperative Ltd",
]

FIELDS = ["vendor_id"]

# Confidence policy (mirrors the other sources): a clean canonical surface
# 0.99; a decidable but degraded surface lower, by how far the surface moved
# from canonical; a true non-match / destroyed surface abstains at 0.05.
CONF = {
    "clean": 0.99, "case": 0.985, "punct": 0.98, "abbrev": 0.96,
    "typo": 0.93, "truncate": 0.92, "noise": 0.93, "nonmatch": 0.05,
}

SUFFIX = {
    "SDN BHD": ["S/B", "SDN.BHD", "sdn bhd"],
    "PTE LTD": ["P/L", "Pte. Ltd.", "PLC"],
    "LIMITED": ["LTD", "Ltd", "LT."],
    "CORPORATION": ["CORP", "Corp."],
    "COMPANY": ["CO", "Co.", "Coy"],
    "INDUSTRIES": ["IND", "Industries"],
    "AND": ["&", "+"],
    "MANUFACTURING": ["MFG", "Mfg"],
    "HOLDINGS": ["HLDG", "Holdings"],
}

SYSTEM_PROMPT = (
    "You are IL CUSTODE, an on-premise master-data matching engine. You are given "
    "ONE messy vendor name as it appears on a document, and a small catalogue of "
    "known suppliers. Decide which single catalogue entry the name denotes, or "
    "abstain if it denotes none of them. Return the entry's id and a calibrated "
    "confidence in [0, 1]; if the name cannot be resolved to any entry with "
    "confidence, return null with a low confidence. Never guess: a wrong id "
    "silently corrupts the supplier ledger, which is worse than an abstention. "
    "Reply with strict JSON only, in this exact shape: "
    '{"fields": {"vendor_id": {"value": "<id or null>", "confidence": 0.0}}}.'
)

USER_TEMPLATE = (
    "Resolve this vendor name to one catalogue id, or abstain.\n"
    "RAW VENDOR: {raw}\n"
    "CATALOGUE:\n{catalogue}\n"
    "Reply with strict JSON only."
)

_TOKEN = ("ACME", "GLOBAL", "MAJU", "JAYA", "STAR", "MASTER", "OFFICE", "SUPPLIES",
          "TRADING", "INDUSTRIAL", "SOLUTIONS", "SERVICES", "PTE", "LTD", "SDN",
          "BHD", "PRIMA", "SINAR", "TOTAL", "METRO", "UNITED", "SUMMIT", "RIVER",
          "ORIENTAL", "PACIFIC", "HARBOUR", "PRIMA", "NIAGA", "KARYA", "SARANA")
NOISE = ["SUITE {n}", "LEVEL {n}", "TEL {n}", "REF {n}", "GST {n}", "{n} JALAN",
         "NO. {n}", "BLOCK {n}", "P.O. BOX {n}"]


def _norm(s: str) -> str:
    return "".join(c for c in s.upper() if c.isalnum() or c == " ").strip()


def _tokens(s: str) -> list[str]:
    return _norm(s).split()


def _corrupt(raw_name: str, mode: str, rand: random.Random) -> str:
    s = raw_name
    if mode == "clean":
        return s
    if mode == "case":
        return s.upper() if rand.random() < 0.5 else s.lower()
    if mode == "punct":
        return s.replace(",", "").replace(".", " ").replace("  ", " ").strip()
    if mode == "abbrev":
        for full, short in SUFFIX.items():
            if full in s.upper():
                s = s.upper().replace(full, rand.choice(short))
                break
        return s
    if mode == "typo":
        chars = list(s)
        j = rand.randrange(len(chars))
        if chars[j].isalpha():
            chars[j] = rand.choice("abcdefghijklmnopqrstuvwxyz").upper() \
                if chars[j].isupper() else rand.choice("abcdefghijklmnopqrstuvwxyz")
        return "".join(chars)
    if mode == "truncate":
        toks = _tokens(s)
        if len(toks) > 2:
            toks = toks[:rand.randrange(2, len(toks))]
        return " ".join(toks)
    if mode == "noise":
        frag = rand.choice(NOISE).replace("{n}", str(rand.randrange(1, 999)))
        return (s + " " + frag) if rand.random() < 0.5 else (frag + " " + s)
    return s


def _catalogue(target_id, rand):
    """A small candidate list: the target (if a match), token-overlap distractors,
    and a couple of random entries, in a shuffled order."""
    tgt = next((v for v in VENDORS if v[0] == target_id), None)
    pool = [v for v in VENDORS if v[0] != target_id]
    if tgt is not None:
        tset = set(_tokens(tgt[1]))
        pool.sort(key=lambda v: -len(tset & set(_tokens(v[1]))))
        near = pool[:6]
        far = pool[6:]
        rand.shuffle(far)
        picks = near + far[:2]
    else:
        rand.shuffle(pool)
        picks = pool[:8]
    entries = list(picks)
    if tgt is not None:
        entries.append(tgt)
    rand.shuffle(entries)
    return entries


def _render_catalogue(entries) -> str:
    return "\n".join(f"  {vid}: {name}" for vid, name, _cc in entries)


def _make_item(seed: int, i: int):
    rand = random.Random("%s:%d" % (seed, i))
    r = rand.random()
    if r < 0.18:
        # true non-match: the vendor is genuinely not in the catalogue
        name = rand.choice(UNSEEN)
        mode = "nonmatch"
        target_id = None
    else:
        target_id, name, _cc = rand.choice(VENDORS)
        mode = rand.choice(["clean", "case", "punct", "abbrev", "typo",
                            "truncate", "noise"])
    raw = _corrupt(name, mode, rand)
    entries = _catalogue(target_id, rand)
    gold_value = target_id if mode != "nonmatch" else None
    conf = CONF[mode]
    item = {
        "id": "entity-%s-%05d" % (seed, i),
        "source": "entity",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_TEMPLATE.format(
                raw=raw, catalogue=_render_catalogue(entries))},
        ],
        "fields": list(FIELDS),
        "gold": {"vendor_id": {"value": gold_value,
                               "confidence": conf if gold_value else 0.05}},
        "scenario": {"vendor_id": mode},
        "raw": raw,
        "mode": mode,
        "catalogue": [e[0] for e in entries],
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
            "source": "entity",
        })
    return rows


def main():
    seed = 11
    items = generate(seed, 400)
    from collections import Counter
    modes = Counter(it["mode"] for it in items)
    print("=== entity resolution: %d catalogue vendors, %d unseen, %d items"
          % (len(VENDORS), len(UNSEEN), len(items)))
    print("  modes:", {k: modes[k] for k in sorted(modes)})
    print("  non-match share: %.1f%%" % (100.0 * modes["nonmatch"] / len(items)))
    for mode in ("clean", "abbrev", "typo", "noise", "nonmatch"):
        it = next(x for x in items if x["mode"] == mode)
        print("\n--- id=%s mode=%s" % (it["id"], it["mode"]))
        print("RAW :", it["raw"])
        print("GOLD:", json.dumps(it["gold"], sort_keys=True))
    a = generate(seed, 25)
    b = generate(seed, 25)
    print("\n=== determinism:", "OK" if a == b else "FAIL")


if __name__ == "__main__":
    main()
