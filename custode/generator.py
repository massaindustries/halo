#!/usr/bin/env python3
"""IL CUSTODE -- supplier master-data reconciliation generator.

Deterministic, standard-library-only generator for the IL CUSTODE task. It is
both the training-data generator and the eval generator: the same function
produces training rows, the fixed paper eval set, and fresh eval items (simply
with another seed), so the judges can regenerate unseen items of the same kind.

The task
--------
Two records describe the same supplier. SOURCE_A is the company's system of
record (the ERP). SOURCE_B is the supplier's self-declared record. Fields drift
between systems. For every field the model must output the reconciled canonical
value and a calibrated confidence, or `null` when the two are in a genuine
conflict a human has to settle.

Taught policy (the model is never handed any validator):

  * equal after normalisation                     -> the normalised value
  * one side structurally invalid, the other not   -> the valid side
  * both valid but only one checksum-consistent    -> abstain (null)
  * both valid, different, checksums both valid    -> abstain (null)
  * records clearly describe different suppliers    -> match=false, all null

"Structurally invalid" means a violation the model can see by reasoning over the
values themselves: wrong length or charset, a country prefix that disagrees with
the sibling identity fields, an out-of-range number, a value outside its enum.
Checksum consistency (IBAN mod-97, EU VAT check digit) is *not* structural: it
needs arithmetic, so a checksum-only disagreement is escalated rather than
resolved. This is the calibration the task measures.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from typing import Any

# --------------------------------------------------------------------------- #
# Schema
# --------------------------------------------------------------------------- #

FIELDS: list[str] = [
    "legal_name",
    "vat_id",
    "iban",
    "country",
    "city",
    "postal_code",
    "payment_terms_days",
    "currency",
    "contact_email",
]

# Fields that identify the supplier. They drive the `match` decision and carry
# the country prefix that other fields must agree with.
IDENTITY: list[str] = ["legal_name", "vat_id", "iban"]
COUNTRY_FIELDS: list[str] = ["vat_id", "iban", "country"]

COUNTRIES: list[str] = ["IT", "DE", "NL", "FR", "ES"]
CURRENCIES: list[str] = ["EUR", "USD", "GBP", "CHF"]

# Real per-country lengths (total characters, country prefix included). Used by
# structural validity so a dropped character is a visible length violation.
IBAN_LEN = {"IT": 27, "DE": 22, "NL": 18, "FR": 27, "ES": 24}
VAT_LEN = {"IT": 13, "DE": 11, "NL": 14, "FR": 13, "ES": 11}

# Target confidence per scenario, taught to the model in SFT.
CONF = {
    "agree": 0.97,
    "recover": 0.90,
    "format": 0.80,
    "conflict": 0.05,
    "nonmatch": 0.05,
}

# Probability of each field scenario inside a matching record.
P_AGREE = 0.30
P_RECOVER = 0.22
P_FORMAT = 0.10
P_CONFLICT = 0.24
P_HARD = 0.14  # checksum-only disagreement -> escalate

# Fraction of generated records that are two different suppliers.
P_NONMATCH = 0.15


# --------------------------------------------------------------------------- #
# Normalisation and validity
# --------------------------------------------------------------------------- #

def _alnum(s: Any) -> str:
    return re.sub(r"[^0-9A-Za-z]", "", "" if s is None else str(s))


def normalize(field: str, value: Any) -> str:
    """Canonical form used for equality and as the stored answer."""
    if value is None:
        return ""
    v = str(value)
    if field in ("legal_name", "city"):
        return _alnum(v).upper()
    if field in ("vat_id", "iban"):
        return _alnum(v).upper()
    if field in ("country", "currency"):
        return v.strip().upper()
    if field == "postal_code":
        return _alnum(v).upper()
    if field == "payment_terms_days":
        d = _alnum(v)
        return str(int(d)) if d.isdigit() else d
    if field == "contact_email":
        return v.strip().lower()
    return v.strip()


def _country_of(field: str, value: Any) -> str | None:
    v = normalize(field, value)
    if field in ("vat_id", "iban"):
        return v[:2] if len(v) >= 2 else None
    if field == "country":
        return v if v else None
    return None


def structurally_valid(field: str, value: Any, record: dict[str, Any]) -> bool:
    """Validity the model can decide by reasoning, given the sibling fields."""
    if value is None:
        return False
    v = str(value)
    if field == "legal_name":
        n = normalize(field, v)
        return 2 <= len(n) <= 60
    if field == "city":
        n = normalize(field, v)
        return 2 <= len(n) <= 40
    if field == "country":
        return normalize(field, v) in COUNTRIES
    if field == "currency":
        return normalize(field, v) in CURRENCIES
    if field == "postal_code":
        n = normalize(field, v)
        return 3 <= len(n) <= 8
    if field == "payment_terms_days":
        n = normalize(field, v)
        return n.isdigit() and 0 <= int(n) <= 365
    if field == "contact_email":
        return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}", v.strip()))
    if field == "vat_id":
        n = normalize(field, v)
        pref = _record_country(record)
        return (
            n[:2] in COUNTRIES
            and len(n) == VAT_LEN[n[:2]]
            and (n[:2] == pref if pref else True)
        )
    if field == "iban":
        n = normalize(field, v)
        pref = _record_country(record)
        return (
            n[:2] in COUNTRIES
            and len(n) == IBAN_LEN[n[:2]]
            and (n[:2] == pref if pref else True)
        )
    return False


def _record_country(record: dict[str, Any]) -> str | None:
    c = normalize("country", record.get("country"))
    return c if c in COUNTRIES else None


# --------------------------------------------------------------------------- #
# Checksum helpers (ground truth only -- never shown to the model)
# --------------------------------------------------------------------------- #

def _iban_check(country: str, bban: str) -> int:
    s = bban + country + "00"
    val = "".join(str(int(ch, 36)) for ch in s)
    return 98 - (int(val) % 97)


def make_iban(rng: random.Random, country: str) -> str:
    shape = {
        "IT": ("L", 23),
        "DE": ("D", 18),
        "NL": ("LD", 14),   # 4 letters + 10 digits
        "FR": ("D", 23),
        "ES": ("D", 20),
    }[country]
    kind, length = shape
    if kind == "LD":
        bban = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(4))
        bban += "".join(rng.choice("0123456789") for _ in range(10))
    elif kind == "L":
        bban = rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        bban += "".join(rng.choice("0123456789") for _ in range(length - 1))
    else:
        bban = "".join(rng.choice("0123456789") for _ in range(length))
    return f"{country}{_iban_check(country, bban):02d}{bban}"


def iban_checksum_ok(value: str) -> bool:
    n = _alnum(value).upper()
    if len(n) < 5 or not n[:2].isalpha() or not n[2:4].isdigit():
        return False
    moved = n[4:] + n[:4]
    val = "".join(str(int(ch, 36)) for ch in moved)
    return int(val) % 97 == 1


def _it_vat_ok(digits: str) -> bool:
    if len(digits) != 11:
        return False
    total = 0
    for i, ch in enumerate(digits[:10]):  # positions 1..10
        d = int(ch)
        if i % 2 == 0:  # odd position
            total += d
        else:
            d2 = d * 2
            total += d2 - 9 if d2 > 9 else d2
    return (total + int(digits[10])) % 10 == 0


def _de_vat_check(digits9: str) -> int:
    product = 10
    for ch in digits9[:8]:
        total = (int(ch) + product) % 10
        if total == 0:
            total = 10
        product = (2 * total) % 11
    check = 11 - product
    return 0 if check in (10, 11) else check


def make_vat(rng: random.Random, country: str) -> str:
    if country == "IT":
        body = "".join(rng.choice("0123456789") for _ in range(10))
        total = 0
        for i, ch in enumerate(body):
            d = int(ch)
            if i % 2 == 0:
                total += d
            else:
                d2 = d * 2
                total += d2 - 9 if d2 > 9 else d2
        body += str((-total) % 10)
        return "IT" + body
    if country == "DE":
        body = "".join(rng.choice("0123456789") for _ in range(8))
        return "DE" + body + str(_de_vat_check(body + "0"))
    if country == "NL":
        body = "".join(rng.choice("0123456789") for _ in range(9))
        return f"NL{body}B{rng.randint(10, 99)}"
    if country == "FR":
        body = "".join(rng.choice("0123456789") for _ in range(11))
        return "FR" + body
    # ES: structural only, no taught checksum.
    body = "".join(rng.choice("0123456789") for _ in range(9))
    return "ES" + body


def vat_checksum_ok(value: str) -> bool | None:
    """True/False where a checksum exists, None where the country has none."""
    n = _alnum(value).upper()
    if n[:2] == "IT":
        return _it_vat_ok(n[2:])
    if n[:2] == "DE":
        d = n[2:]
        return len(d) == 9 and _de_vat_check(d[:8] + "0") == int(d[8])
    return None


# --------------------------------------------------------------------------- #
# Value banks
# --------------------------------------------------------------------------- #

_NAMES = [
    "ACME", "NORTHWIND", "GLOBEX", "INITECH", "UMBRELLA", "SOYLENT", "VANDELAY",
    "WAYNE", "STARK", "WONKA", "TYRELL", "CYBERDYNE", "APERTURE", "BLACKMESA",
    "OSCORP", "PIEDPIPER", "HOOLI", "MASSIVEDYNAMIC", "DUNDERMIFFLIN", "VEHEMENT",
]
_SUFFIX = ["SRL", "SPA", "GMBH", "BV", "SA", "SL", "S.R.L.", "S.P.A.", "BVBA"]
_CITIES = ["MILANO", "ROMA", "BERLINO", "MONACO", "AMSTERDAM", "PARIGI", "MADRID",
           "TORINO", "NAPOLI", "AMBURGO", "ROTTERDAM", "LIONE", "BARCELLONA"]
_DOMAINS = ["mail.it", "example.com", "supplier.de", "fornitore.it", "b2b.nl",
            "vendor.fr", "proveedor.es"]


def make_entity(rng: random.Random) -> dict[str, Any]:
    country = rng.choice(COUNTRIES)
    name = f"{rng.choice(_NAMES)} {rng.choice(_SUFFIX)}"
    city = rng.choice(_CITIES)
    local = re.sub(r"[^a-z]", "", name.lower())[:10]
    return {
        "legal_name": name,
        "vat_id": make_vat(rng, country),
        "iban": make_iban(rng, country),
        "country": country,
        "city": city,
        "postal_code": f"{rng.randint(1000, 99999):05d}",
        "payment_terms_days": rng.choice([0, 15, 30, 45, 60, 90]),
        "currency": rng.choice(CURRENCIES),
        "contact_email": f"{local}@{rng.choice(_DOMAINS)}",
    }


# --------------------------------------------------------------------------- #
# Field perturbations
# --------------------------------------------------------------------------- #

def _different_valid(rng: random.Random, field: str, value: Any,
                     record: dict[str, Any]) -> Any:
    """A different value that still passes *structural* validity.

    Guarantees ``normalize(candidate) != normalize(value)`` so a "conflict"
    really is a conflict: every candidate is retried and, if a random draw
    collides after normalisation, a distinguishing token is appended.
    """

    def candidate() -> Any:
        if field == "country":
            return rng.choice([c for c in COUNTRIES if c != value])
        if field == "currency":
            return rng.choice([c for c in CURRENCIES if c != value])
        if field == "city":
            return rng.choice([c for c in _CITIES if c != value])
        if field == "postal_code":
            return f"{rng.randint(1000, 99999):05d}"
        if field == "payment_terms_days":
            return rng.choice([d for d in [0, 15, 30, 45, 60, 90] if d != value])
        if field == "legal_name":
            return f"{rng.choice(_NAMES)} {rng.choice(_SUFFIX)}"
        if field == "contact_email":
            return f"{rng.choice(['info', 'billing', 'ap', 'orders'])}@{rng.choice(_DOMAINS)}"
        if field == "vat_id":
            c = _record_country(record) or "IT"
            return make_vat(rng, c)
        if field == "iban":
            c = _record_country(record) or "IT"
            return make_iban(rng, c)
        return value

    base = normalize(field, value)
    for _ in range(50):
        cand = candidate()
        if normalize(field, cand) != base:
            return cand
    # Deterministic fallback that cannot collide.
    if field in ("legal_name", "city"):
        return f"{value} {rng.randint(100, 999)}"
    if field == "contact_email":
        return f"alt{rng.randint(100, 999)}@example.com"
    if field == "vat_id":
        c = _record_country(record) or "IT"
        return make_vat(rng, c)
    if field == "iban":
        c = _record_country(record) or "IT"
        return make_iban(rng, c)
    if field == "postal_code":
        return f"{rng.randint(1000, 99999):05d}"
    return candidate()


def _structurally_invalid(rng: random.Random, field: str, value: Any) -> Any:
    """A value that fails structural validity but looks plausible."""
    if field in ("legal_name", "city"):
        return ""                                    # too short
    if field == "country":
        return rng.choice(["XX", "ZZ", "EU"])
    if field == "currency":
        return rng.choice(["XXX", "EURO", "BTC"])
    if field == "postal_code":
        return rng.choice(["!", "1", "ABCDEFGHIJ"])
    if field == "payment_terms_days":
        return rng.choice(["999", "400", "abc"])
    if field == "contact_email":
        return rng.choice(["not-an-email", "a@b", "x@@y.it"])
    if field == "vat_id":
        body = _alnum(value)
        # drop one character -> length signal
        if len(body) > 4:
            k = rng.randrange(2, len(body))
            return body[:k] + body[k + 1:]
        return "XX0000000"
    if field == "iban":
        body = _alnum(value)
        if len(body) > 6:
            k = rng.randrange(4, len(body))
            return body[:k] + body[k + 1:]          # wrong length
        return "XX00"
    return value


def _format_variant(rng: random.Random, field: str, value: Any) -> Any:
    """Same value, different surface form (normalises equal)."""
    v = str(value)
    if field == "iban":
        return " ".join(v[i:i + 4] for i in range(0, len(v), 4))
    if field == "vat_id":
        return v.lower()
    if field == "country" or field == "currency":
        return v.lower()
    if field == "postal_code":
        return v.lower()
    if field == "contact_email":
        return v.upper()
    if field == "payment_terms_days":
        return f"{int(v):04d}"
    if field in ("legal_name", "city"):
        return v.replace(" ", "  ")                 # collapses under normalise
    return v


def _checksum_break(rng: random.Random, field: str, value: Any) -> Any | None:
    """A value that is structurally valid but breaks the checksum only."""
    if field == "iban":
        n = _alnum(value)
        if len(n) < 6:
            return None
        k = rng.randrange(4, len(n))
        alt = n[:k] + rng.choice([c for c in "0123456789" if c != n[k]]) + n[k + 1:]
        return alt if iban_checksum_ok(value) and not iban_checksum_ok(alt) else None
    if field == "vat_id":
        n = _alnum(value)
        if n[:2] != "IT" or len(n) != 13:
            return None
        body = n[2:]
        k = rng.randrange(0, 10)
        alt = body[:k] + rng.choice([c for c in "0123456789" if c != body[k]]) + body[k + 1:]
        if _it_vat_ok(body) and not _it_vat_ok(alt):
            return "IT" + alt
    return None


# --------------------------------------------------------------------------- #
# Record construction
# --------------------------------------------------------------------------- #

def build_record(rng: random.Random) -> dict[str, Any]:
    """Return one generated record with the SFT conversation and the eval gold."""
    nonmatch = rng.random() < P_NONMATCH
    entity = make_entity(rng)

    if nonmatch:
        other = make_entity(rng)
        while normalize("vat_id", other["vat_id"]) == normalize("vat_id", entity["vat_id"]):
            other = make_entity(rng)
        # A few fields may coincidentally agree; the identity fields differ.
        other["currency"] = entity["currency"]
        source_a = dict(entity)
        source_b = dict(other)
        match = False
        gold: dict[str, Any] = {}
        scen: dict[str, str] = {}
        for f in FIELDS:
            gold[f] = {"value": None, "confidence": CONF["nonmatch"]}
            scen[f] = "nonmatch"
    else:
        source_a = dict(entity)
        source_b = dict(entity)
        match = True
        gold = {}
        scen = {}
        for f in FIELDS:
            r = rng.random()
            if f == "country":
                # `country` is the anchor of the identity fields: both records
                # always agree on it, so the prefix of vat_id/iban is well
                # defined and a prefix mismatch is an unambiguous signal.
                scen[f] = "agree"
                gold[f] = {"value": normalize(f, entity[f]), "confidence": CONF["agree"]}
                continue
            if r < P_AGREE:
                scen[f] = "agree"
            elif r < P_AGREE + P_RECOVER:
                bad = _structurally_invalid(rng, f, entity[f])
                source_b[f] = bad
                scen[f] = "recover"
            elif r < P_AGREE + P_RECOVER + P_FORMAT:
                source_b[f] = _format_variant(rng, f, entity[f])
                scen[f] = "format"
            elif r < P_AGREE + P_RECOVER + P_FORMAT + P_CONFLICT:
                source_b[f] = _different_valid(rng, f, entity[f], entity)
                scen[f] = "conflict"
            else:
                broken = _checksum_break(rng, f, entity[f])
                if broken is None:
                    source_b[f] = _different_valid(rng, f, entity[f], entity)
                    scen[f] = "conflict"
                else:
                    source_b[f] = broken
                    scen[f] = "hard"
            if scen[f] in ("conflict", "hard"):
                gold[f] = {"value": None, "confidence": CONF["conflict"]}
            else:
                gold[f] = {"value": normalize(f, entity[f]), "confidence": CONF[scen[f]]}

    # The authority may be the corrupted side: swap half the time so the model
    # cannot simply trust SOURCE_A.
    if rng.random() < 0.5:
        source_a, source_b = source_b, source_a

    answer = {
        "match": match,
        "fields": {
            f: {"value": gold[f]["value"], "confidence": gold[f]["confidence"]}
            for f in FIELDS
        },
    }
    return {
        "seed_index": None,               # filled by the caller
        "source_a": source_a,
        "source_b": source_b,
        "gold": gold,
        "scenario": scen,
        "match": match,
        "answer": answer,
    }


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #

SYSTEM_PROMPT = (
    "You are IL CUSTODE, an on-premise master-data reconciliation engine. You "
    "are given two records for the same supplier: SOURCE_A is the company's "
    "system of record (ERP); SOURCE_B is the supplier's self-declared record. "
    "The records drift between systems. For every field of the reconciliation "
    "schema decide the canonical value and a calibrated confidence in [0, 1]. "
    "Use the value both records agree on. If one side is clearly malformed and "
    "the other is well formed, take the well-formed value. If both look well "
    "formed but disagree, output null for that field and a low confidence: a "
    "human must decide. If the two records describe different suppliers, set "
    "match to false and null every field. Reply with strict JSON only, in this "
    "exact shape, with every schema field present:\n"
    '{"match": true, "fields": {' + ", ".join(
        f'"{f}": {{"value": "<value or null>", "confidence": 0.0}}' for f in FIELDS
    ) + "}}"
)

_KEYS = [f for f in FIELDS]


def _pretty(record: dict[str, Any]) -> str:
    return json.dumps({k: record[k] for k in _KEYS}, ensure_ascii=False, indent=2)


def render_prompt(row: dict[str, Any]) -> list[dict[str, str]]:
    user = (
        "SOURCE_A (ERP system of record):\n"
        f"{_pretty(row['source_a'])}\n\n"
        "SOURCE_B (supplier self-declared):\n"
        f"{_pretty(row['source_b'])}\n\n"
        "Reconcile every field. Reply with the strict JSON object only."
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def render_sft(row: dict[str, Any]) -> dict[str, Any]:
    conv = render_prompt(row)
    conv.append({"role": "assistant", "content": json.dumps(row["answer"], ensure_ascii=False)})
    return {"prompt": conv}


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

def generate(seed: int, n: int) -> list[dict[str, Any]]:
    """Deterministic list of `n` records for `seed`."""
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        row = build_record(rng)
        row["seed_index"] = i
        rows.append(row)
    return rows


def eval_items(seed: int, n: int) -> list[dict[str, Any]]:
    """Prompt + gold only, the shape the scoring harness consumes."""
    return [
        {
            "id": f"{seed}-{r['seed_index']}",
            "messages": render_prompt(r),
            "gold": r["gold"],
            "match": r["match"],
            "scenario": r["scenario"],
        }
        for r in generate(seed, n)
    ]


def _write_jsonl(path: str, rows: list[dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="IL CUSTODE generator")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sft = sub.add_parser("sft", help="write SFT training rows (prompt/assistant)")
    sft.add_argument("--seed", type=int, default=20261205)
    sft.add_argument("--n", type=int, default=4000)
    sft.add_argument("--out", required=True)

    ev = sub.add_parser("eval", help="write eval items (prompt + gold)")
    ev.add_argument("--seed", type=int, default=999)
    ev.add_argument("--n", type=int, default=400)
    ev.add_argument("--out", required=True)

    raw = sub.add_parser("raw", help="write full records (debugging)")
    raw.add_argument("--seed", type=int, default=1)
    raw.add_argument("--n", type=int, default=5)
    raw.add_argument("--out", required=True)

    args = ap.parse_args(argv)
    if args.cmd == "sft":
        _write_jsonl(args.out, [render_sft(r) for r in generate(args.seed, args.n)])
    elif args.cmd == "eval":
        _write_jsonl(args.out, eval_items(args.seed, args.n))
    else:
        _write_jsonl(args.out, generate(args.seed, args.n))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
