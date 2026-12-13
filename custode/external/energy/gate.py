#!/usr/bin/env python3
"""Gate for the manufacturing benchmark (MfgBench).

One case is one JSON object with this shape:

  {
    "id": "quality-0007",
    "queue": "quality",
    "scenario_class": "real_fault",
    "scenario_tag": "superseded_revision",
    "document": "...markdown, 1200-2500 words...",
    "query": "one sentence, the way a planner would ask",
    "trap": "one sentence: what makes this case hard",
    "references": [{"title": "...", "url": "https://...", "borrowed": "..."}],
    "gold": {"field": {"value": ..., "source": "...", "confidence": 0.97}}
  }

`source` is required on every field: for a value it is the exact substring of the
document that carries it; for a null it is the written reason no value can be
chosen. Confidence is not judged here beyond being in [0, 1].

The gate is deliberately mechanical. Everything it cannot check (is the citation
real, is the tolerance physically plausible) is reported as a proxy and checked
by hand on a sample, not silently accepted.

  python gate.py --case case.json
  python gate.py --dir cases/ --stats
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = json.load(open(os.path.join(HERE, "schema.json"), encoding="utf-8"))
TAXONOMY = json.load(open(os.path.join(HERE, "taxonomy.json"), encoding="utf-8"))

QUEUES = list(SCHEMA["queues"])
ID_RE = re.compile(r"^(" + "|".join(sorted(QUEUES, key=len, reverse=True)) + r")-(\d{4})$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
COUNTRY_RE = re.compile(r"^[A-Z]{2}$")
HS_RE = re.compile(r"^\d{6}$")
URL_RE = re.compile(r"^https?://[^\s]+$")

# Units an ERP accepts. The document may print others ("pcs", "lb"); the gold must
# carry the canonical one, because that is what the loader writes back.
UOM = {"ea", "pc", "kg", "g", "m", "mm", "l", "ml", "box", "reel", "set", "pair"}
PLACEHOLDER = ("todo", "tbd", "lorem ipsum", "xxx", "{{", "}}", "replace me",
               "your text here", "insert ", "placeholder")

ENUM_FIELDS = {q: {f for f, s in spec["fields"].items() if s["type"] == "enum"}
               for q, spec in SCHEMA["queues"].items()}

# Only the enums that must be *derived* are protected from being printed. A purchase
# order prints its incoterm and a mill certificate prints its certificate grade:
# transcribing those is the task, not cheating. A routing sheet must not print the
# status it wants the model to conclude.
# A field is marked "derived": true in schema.json when the model must conclude it
# from evidence and a stated rule, rather than transcribe it. Only those enums are
# protected from being printed next to their own field name.
DERIVED_ENUMS = {q: [f for f, s in spec["fields"].items()
                     if s["type"] == "enum" and s.get("derived")]
                 for q, spec in SCHEMA["queues"].items()}
FIELD_TYPES = {q: {f: s["type"] for f, s in spec["fields"].items()}
               for q, spec in SCHEMA["queues"].items()}
FIELD_ORDER = {q: list(spec["fields"]) for q, spec in SCHEMA["queues"].items()}
FIELD_VALUES = {q: {f: s.get("values") for f, s in spec["fields"].items()}
                for q, spec in SCHEMA["queues"].items()}


def _squash(s: str) -> str:
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def _appears(doc: str, value) -> bool:
    """A value is grounded when it is printed, in a form a reader would see."""
    if value is None:
        return True
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        forms = {str(value), f"{value:g}", f"{float(value):.2f}", f"{value:,}"}
        return any(f in doc for f in forms)
    return _squash(value) in _squash(doc)


def _words(doc: str) -> int:
    return len(re.findall(r"\S+", doc))


def _tables(doc: str) -> int:
    rows = [l for l in doc.splitlines() if l.strip().startswith("|")]
    blocks, prev = 0, False
    for l in doc.splitlines():
        cur = l.strip().startswith("|")
        if cur and not prev:
            blocks += 1
        prev = cur
    return blocks if blocks else (1 if len(rows) > 2 else 0)


def _gs1_ok(s: str) -> bool:
    """GS1 mod-10 check digit (GTIN-8/12/13/14, SSCC-18)."""
    t = str(s).strip()
    if not t.isdigit() or len(t) not in (8, 12, 13, 14, 18):
        return False
    total, mult = 0, 3
    for ch in reversed(t[:-1]):
        total += int(ch) * mult
        mult = 1 if mult == 3 else 3
    return (10 - total % 10) % 10 == int(t[-1])


def _iso6346_ok(s: str) -> bool:
    """ISO 6346 container number check digit."""
    t = str(s).strip().upper()
    if not re.fullmatch(r"[A-Z]{3}U[0-9]{6}[0-9]", t):
        return False
    letter_values = [10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26,
                     27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38]
    total = 0
    for i, ch in enumerate(t[:10]):
        v = letter_values[ord(ch) - 65] if ch.isalpha() else int(ch)
        total += v * (2 ** i)
    rem = total % 11
    return (0 if rem == 10 else rem) == int(t[10])


def check(case: dict) -> list[str]:
    fails: list[str] = []
    q = case.get("queue")
    if q not in QUEUES:
        return [f"unknown_queue:{q}"]
    spec = SCHEMA["queues"][q]

    m = ID_RE.match(str(case.get("id", "")))
    if not m or m.group(1) != q:
        fails.append(f"bad_id:{case.get('id')}")

    tag = case.get("scenario_tag")
    klass = case.get("scenario_class")
    tags = TAXONOMY["classes"].get(klass, {}).get("tags", {})
    if tag not in tags:
        fails.append(f"bad_tag:{klass}/{tag}")
        requires = []
    else:
        requires = tags[tag].get("requires", [])

    doc = str(case.get("document", ""))
    wc = _words(doc)
    if not (1200 <= wc <= 2500):
        fails.append(f"words:{wc}")
    if _tables(doc) < 2:
        fails.append("tables_lt_2")
    if "appendix" not in doc.lower():
        fails.append("no_appendix")
    low = _squash(doc)
    for p in PLACEHOLDER:
        if p in low:
            fails.append(f"placeholder:{p.strip()}")
            break

    gold = case.get("gold") or {}
    fields = spec["fields"]
    if list(gold) != list(fields):
        missing = [f for f in fields if f not in gold]
        extra = [f for f in gold if f not in fields]
        fails.append(f"gold_fields:{missing}/{extra}")

    nulls = []
    for name, fspec in fields.items():
        cell = gold.get(name)
        if not isinstance(cell, dict) or "value" not in cell:
            fails.append(f"gold_cell:{name}")
            continue
        v = cell["value"]
        src = str(cell.get("source", "")).strip()
        if v is None:
            nulls.append(name)
            if not fspec.get("nullable", True):
                fails.append(f"nonnull_field_null:{name}")
            if len(src) < 15:
                fails.append(f"null_without_reason:{name}")
            continue
        if len(src) < 8:
            fails.append(f"value_without_quote:{name}")
        t = fspec["type"]
        if t == "enum":
            # An enum is decided, not always printed: "pass" is a verdict the
            # inspector's numbers imply. Ground it by the quote when the literal is
            # absent, exactly as the v7 validator does.
            if not _appears(doc, v) and len(src) < 12:
                fails.append(f"not_grounded:{name}")
        elif not _appears(doc, v) and not (fspec.get("derived") and len(src) >= 12):
            fails.append(f"not_grounded:{name}")
        if t in ("number",) and not isinstance(v, (int, float)):
            fails.append(f"not_number:{name}")
        if t == "date" and not (isinstance(v, str) and DATE_RE.match(v)):
            fails.append(f"not_iso_date:{name}")
        if t == "enum" and v not in (fspec.get("values") or []):
            fails.append(f"not_enum_member:{name}")
        if t == "id" and not isinstance(v, str):
            fails.append(f"not_id:{name}")
        conf = cell.get("confidence", None)
        if not isinstance(conf, (int, float)) or not (0.0 <= float(conf) <= 1.0):
            fails.append(f"bad_confidence:{name}")

    # Conventions an ERP would reject.
    if gold.get("currency", {}).get("value"):
        if not CURRENCY_RE.match(str(gold["currency"]["value"])):
            fails.append("currency_not_iso4217")
    if any(k in gold for k in ("hs_code", "country_of_origin")):
        hs = gold.get("hs_code", {}).get("value")
        if hs and not HS_RE.match(str(hs)):
            fails.append("hs_not_6_digits")
        c = gold.get("country_of_origin", {}).get("value")
        if c and not COUNTRY_RE.match(str(c)):
            fails.append("country_not_iso3166_alpha2")
    for f, v in ((name, gold.get(name, {}).get("value")) for name in ("uom",)):
        if v and str(v) not in UOM:
            fails.append(f"uom_not_canonical:{v}")
    for _idname in ("sscc", "sscc_id", "gtin", "gtin14"):
        _v = (gold.get(_idname) or {}).get("value")
        if _v and not _gs1_ok(str(_v)):
            fails.append(f"bad_check_digit:{_idname}")
    _cont = (gold.get("container_id") or {}).get("value")
    if _cont and re.fullmatch(r"[A-Za-z]{3}[Uu][0-9]{6}[0-9A-Za-z]?", str(_cont)) \
            and not _iso6346_ok(str(_cont)):
        fails.append("bad_check_digit:container_id")

    # Tag requirements (proxies, documented as such).
    if "nulls_none" in requires and nulls:
        fails.append(f"tag_wants_no_nulls:{nulls}")
    if "nulls_any" in requires and not nulls:
        fails.append("tag_wants_a_null")
    markers = TAXONOMY["markers"]
    for req in requires:
        if req in markers:
            if not any(_squash(m) in low for m in markers[req]):
                fails.append(f"missing_marker:{req}")
        elif req == "two_values":
            if not any(k in low for k in ("superseded", "obsolete", "replaced by",
                                          "void", "conflict", "revision history",
                                          "previous", "earlier")):
                fails.append("missing_marker:two_values")
        elif req == "adjacent_digit":
            ids = set(re.findall(r"\b[A-Z0-9][A-Z0-9\-/]{5,}\b", doc))
            found = False
            for a in ids:
                for b in ids:
                    if a < b and len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1:
                        found = True
            if not found:
                fails.append("missing_marker:adjacent_digit")
        elif req == "lookalike_part":
            ids = set(re.findall(r"\b[A-Z0-9][A-Z0-9\-]{5,}\b", doc))
            found = False
            for a in ids:
                for b in ids:
                    if a < b and abs(len(a) - len(b)) <= 1 and _close(a, b):
                        found = True
            if not found:
                fails.append("missing_marker:lookalike_part")

    # A derived label must not be printed next to its field name. "accept" in prose
    # is ordinary English; "disposition: accept" is the answer.
    for name in DERIVED_ENUMS[q]:
        v = gold.get(name, {}).get("value")
        if not v:
            continue
        tok = str(v).lower()
        if tok in ("unknown", "none"):
            continue
        labels = {name, name.replace("_", " ")}
        for lab in labels:
            pat = re.compile(re.escape(lab) + r"\s*[:=|]\s*[a-z0-9_\-]{1,24}")
            for hit in pat.finditer(low):
                if tok in hit.group(0):
                    fails.append(f"answer_in_document:{name}={tok}")
                    break

    refs = case.get("references") or []
    if len(refs) < 2:
        fails.append(f"references_lt_2:{len(refs)}")
    for r in refs:
        if not isinstance(r, dict):
            fails.append("bad_reference")
            continue
        if not URL_RE.match(str(r.get("url", ""))):
            fails.append(f"bad_reference_url:{str(r.get('url'))[:40]}")
        if len(str(r.get("borrowed", "")).strip()) < 15:
            fails.append("reference_without_borrowed")
        if len(str(r.get("title", "")).strip()) < 6:
            fails.append("reference_without_title")

    if len(str(case.get("query", "")).split()) < 6:
        fails.append("query_too_short")
    if len(str(case.get("trap", "")).split()) < 8:
        fails.append("trap_too_short")

    return fails


def _close(a: str, b: str) -> bool:
    """Two part numbers a human would confuse: same length after padding, <=2 edits."""
    if a == b:
        return False
    n = max(len(a), len(b))
    a2, b2 = a.ljust(n, " "), b.ljust(n, " ")
    return sum(x != y for x, y in zip(a2, b2)) <= 2


def overlap_with_published(doc: str, n: int = 8, limit: int = 25) -> int:
    """Shared n-grams with ClinicBench and the v7 corpus, for the build gate."""
    paths = []
    crit = os.path.abspath(os.path.join(HERE, "..", "critical"))
    for q in QUEUES:
        p = os.path.join(crit, q, "accepted.jsonl")
        if os.path.exists(p):
            paths.append(p)
    v7 = os.path.abspath(os.path.join(HERE, "..", "v7", "data", "v7.jsonl"))
    if os.path.exists(v7):
        paths.append(v7)
    if not hasattr(overlap_with_published, "_grams"):
        grams = set()
        for p in paths:
            for line in open(p, encoding="utf-8"):
                row = json.loads(line)
                grams |= _ngrams(row.get("document", ""), n)
        overlap_with_published._grams = grams
    return len(_ngrams(doc, n) & overlap_with_published._grams)


def _ngrams(text: str, n: int) -> set[str]:
    w = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case")
    ap.add_argument("--dir")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--overlap", action="store_true",
                    help="also check shared 8-grams against the published corpora")
    args = ap.parse_args(argv)

    if args.case:
        case = json.load(open(args.case, encoding="utf-8"))
        fails = check(case)
        if args.overlap:
            ov = overlap_with_published(case.get("document", ""))
            if ov >= 25:
                fails.append(f"overlap:{ov}")
        print(json.dumps({"id": case.get("id"), "fails": fails}, indent=1))
        return 0 if not fails else 1

    files = sorted(glob.glob(os.path.join(args.dir or HERE, "**", "*.json"), recursive=True))
    files = [f for f in files if os.path.basename(f) not in ("schema.json", "taxonomy.json", "plan.json")]
    rows, bad = [], []
    for f in files:
        try:
            obj = json.load(open(f, encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            bad.append((f, [f"unreadable:{type(exc).__name__}"]))
            continue
        if not isinstance(obj, dict):
            continue
        rows.append(obj)
    fails = Counter()
    per_queue = Counter()
    per_tag = Counter()
    for r in rows:
        f = check(r)
        if f:
            bad.append((r.get("id", "?"), f))
        per_queue[r.get("queue")] += 1
        per_tag[f"{r.get('queue')}/{r.get('scenario_tag')}"] += 1
        for x in f:
            fails[x.split(":")[0]] += 1
    print(f"cases {len(rows)}  rejected {len(bad)}  ({100 * len(bad) / max(1, len(rows)):.1f}%)")
    for k, v in fails.most_common():
        print(f"  {k:<28} {v}")
    if args.stats:
        print("per queue:", dict(per_queue))
        for k in sorted(per_tag):
            print(f"  {k:<34} {per_tag[k]}")
    for cid, f in bad[:40]:
        print(f"  REJECT {cid}: {', '.join(f)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
