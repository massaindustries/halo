#!/usr/bin/env python3
"""IL CUSTODE -- TABLES source: repair one dirty CSV row.

Dataset: `adityasuyal/cafe-sales-cleaned` (MIT). It ships a dirty table, a
"cleaned" table and the notebook that produced the latter. The notebook
*imputes* the mode/median of the whole column (`Item -> "Juice"`,
`Payment Method -> "Digital Wallet"`, `Quantity -> 3.0`) and drops the undated
rows, so the published "cleaned" table cannot be used as gold: it would teach the
model to guess a dataset statistic exactly where the calibrated-abstention story
says it must abstain. Gold here is therefore our own **row-local repair**, keyed
on `Transaction ID`:

  * a value that is only a surface variant of a real value -> decidable
  * a value derivable from the SAME row's fields           -> decidable
    (`total = quantity * unit_price`, and the two inverse forms)
  * a sentinel (`ERROR` / `UNKNOWN`) or empty string whose information is
    genuinely gone and not derivable from the row       -> abstain (`null`)

The task is "repair the repair targets of THIS row": the model is asked about the
dirty fields only, each with a calibrated confidence, so coverage measures
genuine repair, not echoing the clean fields back.

Standard-library only. The two CSV files are downloaded from the public Hub on
first use; nothing is uploaded.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import urllib.request
from typing import Any

REPO = "adityasuyal/cafe-sales-cleaned"
REVISION = "f4e6dfa1fe791ba84807921c949bd84f02b4bc69"
FILES = ("dirty_cafe_sales.csv", "cleaned_cafe_sales.csv")

# Deterministic train/eval split on the transaction id.
SPLIT_SEED = 1337
EVAL_PCT = 15

ITEMS = ["Coffee", "Tea", "Cake", "Cookie", "Sandwich", "Salad", "Juice", "Smoothie"]
PAYMENTS = ["Cash", "Credit Card", "Digital Wallet"]
LOCATIONS = ["In-store", "Takeaway", "Unknown"]
SENTINELS = {"ERROR", "UNKNOWN"}

# raw column -> canonical field name
COL2FIELD = {
    "Transaction ID": "transaction_id",
    "Item": "item",
    "Quantity": "quantity",
    "Price Per Unit": "unit_price",
    "Total Spent": "total",
    "Payment Method": "payment_method",
    "Location": "location",
    "Transaction Date": "date",
}
# The repair targets, in canonical order (the id is never dirty and is the key).
TARGETS = ["date", "item", "quantity", "unit_price", "total", "payment_method", "location"]

# Confidence policy, matching the logs source: a clean surface reads
# 0.99 (verbatim rows are exact), a value recovered from the row's arithmetic
# identity 0.97, an abstention 0.05.
DEC_CONF = 0.99
DERIVED_CONF = 0.97
ABS_CONF = 0.05

SYSTEM_PROMPT = (
    "You are IL CUSTODE, an on-premise table-cleaning engine. You are given one "
    "row of a sales table in which some fields are missing or corrupted "
    "(`ERROR`, `UNKNOWN`, or empty). For every field listed in `targets`, return "
    "the canonical value and a calibrated confidence in [0, 1]. Recopy a field "
    "that is intact (in canonical form). Recompute a numeric field when the "
    "row's own arithmetic determines it exactly (total = quantity x unit_price, "
    "and the inverse forms). If the information is gone and cannot be recovered "
    "from this row, output null with a low confidence: never invent a value, and "
    "never substitute a dataset-wide guess. Reply with strict JSON only, in this "
    "exact shape, with every target present: "
    '{"fields": {<target field>: {"value": <value or null>, "confidence": 0.0}}}.'
)


# --------------------------------------------------------------------------- #
# Values and repair rules
# --------------------------------------------------------------------------- #

def _is_bad(x: Any) -> bool:
    return x is None or (isinstance(x, str) and (x.strip() == "" or x.strip() in SENTINELS))


def _num(x: Any) -> float | None:
    try:
        return float(str(x).strip())
    except (TypeError, ValueError):
        return None


def _canon_category(value: Any, domain: list[str]) -> str | None:
    if _is_bad(value):
        return None
    t = str(value).strip().casefold()
    for d in domain:
        if d.casefold() == t:
            return d
    return None


def _derive_quantity(price: float | None, total: float | None) -> int | None:
    if price is None or total is None or price == 0:
        return None
    q = total / price
    if abs(q - round(q)) > 1e-9:
        return None
    q = int(round(q))
    return q if 1 <= q <= 5 else None


def _derive_price(quantity: float | None, total: float | None) -> float | None:
    if quantity is None or total is None or quantity == 0:
        return None
    p = total / quantity
    return round(p, 2) if 1.0 <= p <= 5.0 else None


def _derive_total(quantity: float | None, price: float | None) -> float | None:
    if quantity is None or price is None:
        return None
    return round(quantity * price, 2)


def repair_row(raw: dict[str, str]) -> dict[str, Any]:
    """Return ``{field: (gold_value_or_None, rule, confidence)}`` for a raw row.

    ``raw`` maps canonical field name -> the raw string cell (may be a sentinel).
    """
    qn = _num(raw.get("quantity"))
    pn = _num(raw.get("unit_price"))
    tn = _num(raw.get("total"))
    out: dict[str, tuple[Any, str, float]] = {}

    def keep(field: str, value: Any, conf: float, rule: str) -> None:
        out[field] = (value, rule, conf)

    def abstain(field: str) -> None:
        out[field] = (None, "gone", ABS_CONF)

    # date: only the canonical ISO surface is decidable; a sentinel is gone.
    dv = raw.get("date")
    if not _is_bad(dv) and re.match(r"^\d{4}-\d{2}-\d{2}$", str(dv).strip()):
        keep("date", str(dv).strip(), DEC_CONF, "verbatim")
    else:
        abstain("date")

    # categoricals: a real label in any case is decidable; a sentinel is gone.
    for field, domain in (("item", ITEMS), ("payment_method", PAYMENTS), ("location", LOCATIONS)):
        c = _canon_category(raw.get(field), domain)
        if c is not None:
            keep(field, c, DEC_CONF, "verbatim")
        else:
            abstain(field)

    # quantity
    if qn is not None and abs(qn - round(qn)) < 1e-9 and 1 <= round(qn) <= 5:
        keep("quantity", int(round(qn)), DEC_CONF, "verbatim")
    else:
        d = _derive_quantity(pn, tn)
        if d is not None:
            keep("quantity", d, DERIVED_CONF, "derived:total/unit_price")
        else:
            abstain("quantity")

    # unit_price
    if pn is not None and 1.0 <= pn <= 5.0:
        keep("unit_price", round(pn, 2), DEC_CONF, "verbatim")
    else:
        d = _derive_price(qn, tn)
        if d is not None:
            keep("unit_price", d, DERIVED_CONF, "derived:total/quantity")
        else:
            abstain("unit_price")

    # total (may be derived from the two fields repaired just above)
    if tn is not None and 1.0 <= tn <= 25.0:
        keep("total", round(tn, 2), DEC_CONF, "verbatim")
    else:
        d = _derive_total(out["quantity"][0], out["unit_price"][0])
        if d is not None:
            keep("total", d, DERIVED_CONF, "derived:quantity*unit_price")
        else:
            abstain("total")

    return out


def _dirty_fields(raw: dict[str, str]) -> list[str]:
    dirty = []
    for f in TARGETS:
        v = raw.get(f)
        if _is_bad(v):
            dirty.append(f)
        elif f in ("quantity", "unit_price", "total") and _num(v) is None:
            dirty.append(f)
    return dirty


def split_of(tid: str) -> str:
    import hashlib
    h = int(hashlib.sha256(f"{SPLIT_SEED}:{tid}".encode()).hexdigest()[:8], 16)
    return "eval" if (h % 100) < EVAL_PCT else "train"


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #

def _read_csv(name: str) -> list[dict[str, str]]:
    url = f"https://huggingface.co/datasets/{REPO}/resolve/{REVISION}/{name}"
    with urllib.request.urlopen(url, timeout=60) as resp:  # noqa: S310 (fixed https URL)
        text = resp.read().decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(text)))
    # normalise the header whitespace
    return [{k.strip(): (v if v is not None else "") for k, v in r.items()} for r in rows]


def load_dirty() -> list[dict[str, str]]:
    return _read_csv(FILES[0])


def _to_raw(row: dict[str, str]) -> dict[str, str]:
    return {COL2FIELD[c]: str(row.get(c, "")) for c in COL2FIELD}


# --------------------------------------------------------------------------- #
# Items
# --------------------------------------------------------------------------- #

def _render_prompt(raw: dict[str, str], fields: list[str]) -> list[dict[str, str]]:
    dirty = {f: raw[f] for f in fields}
    user = (
        "Repair the following row. `targets` lists the fields to answer; the "
        "other columns are shown for context only. Values may be `ERROR`, "
        "`UNKNOWN` or empty when the information is missing.\n"
        f"targets: {fields}\n"
        f"row: {json.dumps(raw, ensure_ascii=False, sort_keys=True)}"
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def item_from_raw(raw: dict[str, str], *, split: str | None = None) -> dict[str, Any] | None:
    """Build one eval/SFT item from an already-parsed raw row (no download).

    Returns None when the row has no dirty target (nothing to repair).
    """
    fields = _dirty_fields(raw)
    if not fields:
        return None
    tid = raw.get("transaction_id", "")
    s = split or split_of(tid)
    gold = repair_row(raw)
    return {
        "id": f"tables-{tid}",
        "source": "tables",
        "messages": _render_prompt(raw, fields),
        "fields": fields,
        "gold": {f: {"value": gold[f][0], "confidence": gold[f][2]} for f in fields},
        "scenario": {f: gold[f][1] for f in fields},
        "rule": {f: gold[f][1] for f in fields},
        "split": s,
        "dirty": {f: raw[f] for f in fields},
    }


def _build_items(rows: list[dict[str, str]], split: str | None, limit: int) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for row in rows:
        raw = _to_raw(row)
        if split is not None and split_of(raw["transaction_id"]) != split:
            continue
        item = item_from_raw(raw)
        if item is None:
            continue
        items.append(item)
        if limit and len(items) >= limit:
            break
    return items


def generate(split: str | None = None, limit: int = 0) -> list[dict[str, Any]]:
    """Build items for the given split (``None`` = all rows with a dirty target)."""
    return _build_items(load_dirty(), split, limit)


def eval_items(limit: int = 0) -> list[dict[str, Any]]:
    return generate(split="eval", limit=limit)


def train_items(limit: int = 0) -> list[dict[str, Any]]:
    return generate(split="train", limit=limit)


def _assistant_answer(item: dict[str, Any]) -> str:
    return json.dumps(
        {"fields": {f: {"value": item["gold"][f]["value"], "confidence": item["gold"][f]["confidence"]}
                    for f in item["fields"]}},
        ensure_ascii=False, sort_keys=True,
    )


def sft_rows(split: str = "train", limit: int = 0) -> list[dict[str, Any]]:
    rows = []
    for it in generate(split=split, limit=limit):
        conv = list(it["messages"]) + [
            {"role": "assistant", "content": _assistant_answer(it)}
        ]
        rows.append({"prompt": conv, "item_id": it["id"], "source": "tables"})
    return rows


# --------------------------------------------------------------------------- #
# CLI / report
# --------------------------------------------------------------------------- #

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="IL CUSTODE tables source")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    if args.report:
        rows = load_dirty()
        n_dirty = 0
        counts = {f: [0, 0] for f in TARGETS}  # dirty, decidable
        for row in rows:
            raw = _to_raw(row)
            fields = _dirty_fields(raw)
            if not fields:
                continue
            n_dirty += 1
            gold = repair_row(raw)
            for f in fields:
                counts[f][0] += 1
                if gold[f][0] is not None:
                    counts[f][1] += 1
        print(f"rows={len(rows)}  rows with >=1 dirty target={n_dirty}")
        print(f"{'field':16s} {'dirty':>6s} {'decidable':>10s} {'abstain':>8s}")
        for f in TARGETS:
            d, dc = counts[f]
            print(f"{f:16s} {d:6d} {dc:10d} {d - dc:8d}")
        ev = eval_items()
        tr = train_items()
        print(f"\nitems: train={len(tr)}  eval={len(ev)}")
        cells = sum(len(it["fields"]) for it in ev)
        dec = sum(1 for it in ev for f in it["fields"] if it["gold"][f]["value"] is not None)
        print(f"eval cells={cells}  decidable={dec}  abstain={cells - dec}")
        print("\nexample eval item:")
        print(json.dumps(ev[0], ensure_ascii=False, indent=2) if ev else "(none)")
        return 0

    items = eval_items(limit=args.limit)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            for it in items:
                fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        print(f"wrote {len(items)} eval items -> {args.out}")
    else:
        print(json.dumps(items[0], ensure_ascii=False, indent=2) if items else "(none)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
