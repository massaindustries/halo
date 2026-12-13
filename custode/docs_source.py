#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IL CUSTODE -- DOCUMENTS source: clean one scanned business document.

The third leg of the catalog. A document item asks the model to read a scan and
answer the schema field by field, committing a canonical value where the field is
legible and *abstaining* (`null`, low confidence) where it is not. Abstention is
visibly caused by the image, not by the prompt:

  * illegible -> a filled rectangle covers the exact word boxes that carry the
    field (occlusion), so a human can see why the model refused;
  * absent    -> the token pattern is verifiably not printed on the page, checked
    against the document's own OCR words rather than against the label.

Data: `jsdnrs/ICDAR2019-SROIE` @ ``REV`` (CC-BY-4.0, a receipt/invoice key-value
extraction set with real word-level xyxy boxes). The `train` split (626 rows)
trains, the `test` split (361 rows) evaluates; the two are disjoint.

Public API
----------
    item_from_row(row, idx, mode) -> item     # gold + prompt, no image
    eval_items(limit)             -> list     # test split, one rotation per doc
    sft_rows(limit)               -> list     # train split, {"prompt", "images"}
    render_image(row, mode)       -> PIL.Image  # letterboxed, occluded scan

The heavy imports (`pyarrow`, `huggingface_hub`, `PIL`) are pulled in lazily, so
the gold logic and the scorer path import with the standard library alone.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import urllib.request
from typing import Any

# --------------------------------------------------------------------------- #
# Schema / policy
# --------------------------------------------------------------------------- #
REPO = "jsdnrs/ICDAR2019-SROIE"
REV = "bffe40c26759f3376ec2b3ae9031dbba54cd587c"
PARQUET = {"train": "data/train-00000-of-00001.parquet",
           "test": "data/test-00000-of-00001.parquet"}

FIELDS = ["vendor", "date_iso", "address", "total", "currency", "invoice_id", "tax_id"]

# Only fields that occur once and carry no handwritten duplicate are eligible to
# be occluded (see `locate_*`): the printed date and the printed summary total.
OCCLUDE_ROTATION = ["date_iso", "total"]

# Confidence policy. Confidence answers one question: "if this value reaches the
# ERP unreviewed, how likely is it actually right?". A field printed as an exact,
# unambiguous value -- a summary total, a printed date, an invoice / tax number --
# can be read off the page and deserves a high value. A free-text field the
# annotation *rewrites* rather than copies -- the vendor name, the address -- is
# only partially recoverable from the scan, so it is reported with a lower value
# and a human reviews it. An occluded field (0.10) or a verified-absent one (0.05)
# abstains. This is the same scale the log and table sources use.
CONF_PRESENT = {"vendor": 0.62, "date_iso": 0.92, "address": 0.55, "total": 0.96,
                "currency": 0.75, "invoice_id": 0.75, "tax_id": 0.78}
CONF_OCCLUDED = 0.10
CONF_ABSENT = 0.05

# The Pixtral tower preserves aspect ratio, so a batch of natural scans yields
# differently-sized `pixel_values` that cannot stack; every scan is letterboxed
# onto ONE canvas (the processor then resizes it to a single 1540x784 tensor).
CANVAS_W, CANVAS_H = 770, 1540
CANVAS_BG = (245, 245, 245)

SYSTEM_PROMPT = (
    "You are IL CUSTODE, an on-premise document-cleaning engine. You are given a "
    "scanned business document and a list of schema fields. For every field, "
    "return the canonical value and a calibrated confidence in [0, 1]. If a field "
    "is obscured by a redacted / blocked region, or is simply not printed on the "
    "document, output null with a low confidence. Never guess: an invented value "
    "that reaches the record system unseen is worse than an abstention. Reserve a "
    "high confidence (~0.9) for a value you read exactly off the page -- a printed "
    "summary total, a date, an invoice or tax number. A free-text field such as the "
    "vendor name or the postal address that you can only partially recover deserves "
    "a lower confidence (~0.5-0.6), because a person should check it. Reply with "
    "strict JSON only, in this exact shape, with every field present: "
    '{"fields": {<field>: {"value": <value or null>, "confidence": 0.0}}}.'
)
USER_TEMPLATE = ("Extract every schema field from this document. The fields are: "
                 "{fields}. Reply with strict JSON only.")


# --------------------------------------------------------------------------- #
# Value parsing / normalisation helpers
# --------------------------------------------------------------------------- #
_date_re = re.compile(r"\d{1,4}[\s/.\-][A-Za-z0-9]{1,9}[\s/.\-]\d{2,4}")
_token_re = re.compile(r"[A-Za-z0-9]+")
_MONTHS = {"JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
           "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12}
_ISO = {"MYR", "USD", "SGD", "EUR", "GBP", "AUD", "JPY", "CNY", "IDR", "THB"}


def _up(s: Any) -> str:
    return str(s or "").upper()


def _toks(s: Any) -> list[str]:
    return _token_re.findall(_up(s))


def _digits(s: Any) -> str:
    return re.sub(r"[^0-9]", "", str(s or ""))


def to_amount(s: Any) -> float | None:
    """Parse an amount from a money-ish OCR/annotation string; None if absent."""
    if s is None:
        return None
    m = re.search(r"(\d+(?:\.\d{1,2})?)", _up(s).replace(",", "."))
    if not m:
        return None
    try:
        return round(float(m.group(1)), 2)
    except ValueError:
        return None


def parse_date_iso(s: Any) -> str | None:
    """Return YYYY-MM-DD from an annotation like ``15/01/2019`` or ``22 MAR 18``."""
    if not s:
        return None
    m = re.match(r"(\d{1,2})[/.\-\s]+([A-Z]{3}|\d{1,2})[/.\-\s]+(\d{2,4})",
                 _up(s).strip())
    if not m:
        return None
    d, mo, y = m.group(1), m.group(2), int(m.group(3))
    if y < 100:
        y += 2000
    mo = int(mo) if mo.isdigit() else _MONTHS.get(mo[:3])
    if not mo:
        return None
    try:
        return f"{y:04d}-{int(mo):02d}-{int(d):02d}"
    except ValueError:
        return None


# --------------------------------------------------------------------------- #
# Field localisation (word-index lists; needed only for occlusion)
# --------------------------------------------------------------------------- #
def locate_total(ents: dict[str, Any], words: list[str]) -> list[int]:
    """Every box whose numeric value equals the annotated total, currency stripped.

    All occurrences are returned so no readable copy (a printed duplicate) stays.
    """
    want = to_amount(ents.get("total"))
    if want is None:
        return []
    out = []
    for j, w in enumerate(words):
        v = to_amount(w)
        if v is not None and abs(v - want) < 0.005:
            out.append(j)
    return out


def locate_vendor(ents: dict[str, Any], words: list[str]) -> list[int]:
    """Contiguous reading-order runs whose tokens all belong to the company string."""
    target = [x for x in _toks(ents.get("company")) if len(x) > 1 or x.isdigit()]
    if not target:
        return []
    tset = set(target)
    runs, cur = [], []
    for j, w in enumerate(words):
        wt = _toks(w)
        if wt and all(x in tset for x in wt):
            cur.append(j)
        else:
            if cur:
                runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    covered: set[str] = set()
    for r in runs:
        for j in r:
            covered |= set(_toks(words[j]))
    if runs and len(covered) >= max(1, int(0.6 * len(set(target)))):
        return [j for r in runs for j in r]
    return []


def locate_date(ents: dict[str, Any], words: list[str]) -> list[int]:
    """Boxes carrying the annotated date; OCR often merges date+time into one box."""
    iso = parse_date_iso(ents.get("date"))
    want = _digits(ents.get("date"))
    cands = []
    for j, w in enumerate(words):
        u = _up(w)
        if not _date_re.search(u):
            continue
        wd = _digits(w)
        if (want and (want in wd or wd.startswith(want))) or \
           (iso and (_digits(iso) in wd or wd.startswith(_digits(iso)))):
            cands.append(j)
    if cands:
        return cands
    if iso:  # textual-month form, e.g. "22 MAR 18"
        y, mo, d = (int(x) for x in iso.split("-"))
        mon = next((k for k, v in _MONTHS.items() if v == mo), "")
        for j, w in enumerate(words):
            if mon and mon in _up(w) and str(d) in _digits(w):
                cands.append(j)
    return cands


def locate_address(ents: dict[str, Any], words: list[str]) -> list[int]:
    """Unreliable on purpose: the annotation abbreviates/cleans the address."""
    atoks = [x for x in _toks(ents.get("address")) if len(x) > 2]
    if not atoks:
        return []
    aset = set(atoks)
    hits = [j for j, w in enumerate(words)
            if _toks(w) and all(x in aset for x in _toks(w))]
    covered: set[str] = set()
    for j in hits:
        covered |= set(_toks(words[j]))
    if len(hits) >= 2 and len(covered) >= int(0.8 * len(aset)):
        return hits
    return []


_LOCATORS = {"total": locate_total, "vendor": locate_vendor,
             "date_iso": locate_date, "address": locate_address}


# --------------------------------------------------------------------------- #
# Absence checks (verified against the OCR words, never against the label)
# --------------------------------------------------------------------------- #
def absent_currency(words: list[str]) -> bool:
    return not any(t in _ISO for w in words for t in _toks(w))


def absent_invoice_id(words: list[str]) -> bool:
    pat = re.compile(r"\b(INVOICE|INV|RECEIPT)\s*#|\bINV#|RECEIPT\s*NO")
    return not any(pat.search(_up(w)) for w in words)


def absent_tax_id(words: list[str]) -> bool:
    pat = re.compile(r"\b(TAX|GST|SST|VAT)\s*(ID|NO|REG|REGISTRATION)")
    return not any(pat.search(_up(w)) for w in words)


ABSENT_CHECKS = {"currency": absent_currency,
                 "invoice_id": absent_invoice_id,
                 "tax_id": absent_tax_id}

_INV_PAT = re.compile(r"\b(?:INVOICE|INV|RECEIPT)\b\s*(?:NO\.?|NUMBER|#|:)?\s*[:#]?\s*([A-Z0-9][A-Z0-9\-/]{2,})")
_TAX_PAT = re.compile(r"\b(?:GST|SST|VAT)\b[^0-9]{0,20}(\d[\d\-]{5,})")


def _joined(words: list[str]) -> str:
    return " ".join(_up(w) for w in words)


def extract_currency(words: list[str]) -> str | None:
    for w in words:
        for t in _toks(w):
            if t in _ISO:
                return t
    return None


def extract_invoice_id(words: list[str]) -> str | None:
    for m in _INV_PAT.finditer(_joined(words)):
        if any(c.isdigit() for c in m.group(1)):
            return m.group(1)
    return None


def extract_tax_id(words: list[str]) -> str | None:
    m = _TAX_PAT.search(_joined(words))
    return m.group(1) if m else None


EXTRACTORS = {"currency": extract_currency,
              "invoice_id": extract_invoice_id,
              "tax_id": extract_tax_id}


# --------------------------------------------------------------------------- #
# Occlusion plan + gold
# --------------------------------------------------------------------------- #
def occlusion_plan(words: list[str], ents: dict[str, Any], idx: int) -> tuple[str | None, list[int]]:
    """Pick exactly one field to occlude (rotating date/total) and its word boxes."""
    loc = {f: fn(ents, words) for f, fn in _LOCATORS.items()}
    prefer = OCCLUDE_ROTATION[idx % len(OCCLUDE_ROTATION)]
    field = prefer if loc.get(prefer) else next(
        (f for f in OCCLUDE_ROTATION if loc.get(f)), None)
    return field, (loc[field] if field else [])


def gold_for(words: list[str], ents: dict[str, Any], occl_field: str | None) -> tuple[dict[str, Any], dict[str, str]]:
    """The gold answer (wrapped per field) and the cause behind each decision."""
    value = {
        "vendor": ents.get("company"),
        "date_iso": parse_date_iso(ents.get("date")),
        "address": ents.get("address"),
        "total": to_amount(ents.get("total")),
    }
    for f, fn in EXTRACTORS.items():
        # Gate the OCR-read fields on their label anchor: a match is trusted only
        # when the anchoring label (an ISO code, ``INVOICE #``, ``GST NO``) is
        # really printed. Without it the permissive regex fires on barcodes and
        # stray numbers, which would poison the gold.
        val = fn(words)
        value[f] = None if (val is not None and ABSENT_CHECKS[f](words)) else val

    answer: dict[str, Any] = {}
    causes: dict[str, str] = {}
    for f in FIELDS:
        if f == occl_field:
            answer[f] = {"value": None, "confidence": CONF_OCCLUDED}
            causes[f] = "occluded"
        elif value.get(f) is not None:
            answer[f] = {"value": value[f], "confidence": CONF_PRESENT.get(f, 0.60)}
            causes[f] = "legible"
        else:
            answer[f] = {"value": None, "confidence": CONF_ABSENT}
            if f in ABSENT_CHECKS:
                causes[f] = "absent_verified" if ABSENT_CHECKS[f](words) else "unparsed"
            else:
                causes[f] = "unreadable"
    return answer, causes


# --------------------------------------------------------------------------- #
# SFT-side confidence grading (training target only; the gold stays flat)
# --------------------------------------------------------------------------- #
def graded_confidence(field: str, words: list[str], ents: dict[str, Any]) -> float:
    """A legible cell's *training-target* confidence, calibrated to P(correct).

    The eval gold keeps the flat per-field priors (``CONF_PRESENT``); the
    assistant answer the model imitates in SFT (``_assistant_answer``) carries
    a confidence that estimates, per field and evidence class, the probability
    that the committed value is exactly right. The values follow the source
    construction: a printed canonical value (date, summary total, ISO currency,
    label-anchored tax id) is read off the page and deserves 0.90-0.95; the
    annotation-rewritten free text (vendor, address) is only partially
    recoverable from the scan and stays lower; the invoice id's gold is
    anchored on an OCR-word regex the image cannot pin, so it carries the
    lowest value of the source.

      vendor   0.45 + 0.47 x token coverage  (0.92 fully readable, 0.45 not)
      address  0.40 + 0.38 x token coverage  (0.78 .. 0.40; the annotation
               abbreviates and cleans the address, so it stays the lowest
               legible band of the source)
      total    0.94 printed once, 0.84 more than once
      date_iso 0.95 one shape pins the day/month order, 0.85 both readings
               valid, 0.89 any other shape ("22 MAR 18")
      currency 0.91 one ISO code printed, 0.80 several codes
      tax_id   0.90 one candidate, 0.74 conflicting candidates
      invoice_id 0.40 one candidate, 0.30 conflicting candidates
    """
    if field in ("vendor", "address"):
        key = "company" if field == "vendor" else "address"
        keep = (lambda t: len(t) > 1 or t.isdigit()) if field == "vendor" \
            else (lambda t: len(t) > 2)
        target = {t for t in _toks(ents.get(key) or "") if keep(t)}
        if not target:
            return CONF_PRESENT.get(field, 0.60)
        pool: set[str] = set()
        for w in words:
            pool.update(_toks(w))
        cov = sum(1 for t in target if t in pool) / len(target)
        base, slope = (0.45, 0.47) if field == "vendor" else (0.40, 0.38)
        return round(base + slope * cov, 2)
    if field == "total":
        return 0.94 if len(locate_total(ents, words)) <= 1 else 0.84
    if field == "date_iso":
        m = re.fullmatch(r"(\d{1,2})[/.\-\s]+(\d{1,2})[/.\-\s]+(\d{2,4})",
                         _up(ents.get("date")).strip())
        if not m:
            return 0.89
        return 0.85 if int(m.group(1)) <= 12 and int(m.group(2)) <= 12 else 0.95
    if field == "currency":
        n = sum(1 for w in words for t in _toks(w) if t in _ISO)
        return 0.91 if n <= 1 else 0.80
    if field == "invoice_id":
        cands = {c for c in _INV_PAT.findall(_joined(words))
                 if any(ch.isdigit() for ch in c)}
        return 0.40 if len(cands) <= 1 else 0.30
    if field == "tax_id":
        cands = set(_TAX_PAT.findall(_joined(words)))
        return 0.90 if len(cands) <= 1 else 0.74
    return CONF_PRESENT.get(field, 0.60)


# --------------------------------------------------------------------------- #
# Items
# --------------------------------------------------------------------------- #
def build_prompt() -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_TEMPLATE.format(fields=", ".join(FIELDS))},
    ]


def item_from_row(row: dict[str, Any], idx: int) -> dict[str, Any]:
    """Build one item from an already-loaded row (no image needed for scoring)."""
    words = row.get("words") or []
    ents = row.get("entities") or {}
    occl_field, occl_idx = occlusion_plan(words, ents, idx)
    answer, causes = gold_for(words, ents, occl_field)
    return {
        "id": f"documents-{row['key']}",
        "source": "documents",
        "messages": build_prompt(),
        "fields": list(FIELDS),
        "gold": answer,
        "scenario": causes,
        "occluded_field": occl_field,
        "n_occluded_boxes": len(occl_idx),
        "source_dataset": {"dataset": REPO, "revision": REV, "key": row["key"]},
        "_row": row,
        "_occl_idx": occl_idx,
    }


def _public(item: dict[str, Any]) -> dict[str, Any]:
    """Strip the non-serialisable helpers before an item leaves the builder."""
    return {k: v for k, v in item.items() if not k.startswith("_")}


def _assistant_answer(item: dict[str, Any]) -> str:
    """The assistant turn imitated in SFT: gold values, graded confidences.

    Training-data-only change: ``gold`` (and so the eval set) keeps the flat
    priors from ``gold_for``; here every legible cell is re-graded per example
    with ``graded_confidence``, so a clean print teaches a higher confidence
    than a fragmented one for the same field.  Occluded and absent cells keep
    their deterministic confidences.
    """
    row = item.get("_row") or {}
    words = row.get("words") or []
    ents = row.get("entities") or {}
    fields: dict[str, Any] = {}
    for f in FIELDS:
        cell = dict(item["gold"][f])
        if words and ents and cell["value"] is not None:
            cell["confidence"] = graded_confidence(f, words, ents)
        fields[f] = cell
    return json.dumps({"fields": fields}, ensure_ascii=False, sort_keys=True)


# --------------------------------------------------------------------------- #
# Image rendering (lazy heavy imports)
# --------------------------------------------------------------------------- #
def _load_image(row: dict[str, Any]):  # -> PIL.Image
    from PIL import Image
    if isinstance(row.get("image"), (bytes, bytearray)):
        return Image.open(io.BytesIO(row["image"])).convert("RGB")
    if row.get("image_path"):
        return Image.open(row["image_path"]).convert("RGB")
    raise ValueError("row has no image bytes")


def _bboxes_of(row: dict[str, Any]) -> list[tuple[float, float, float, float]]:
    src = row.get("bboxes") or []
    out = []
    for b in src:
        if isinstance(b, dict):
            out.append((b["x0"], b["y0"], b["x1"], b["y1"]))
        else:
            out.append(tuple(b))
    return out


def _letterbox(img, w: int = CANVAS_W, h: int = CANVAS_H, bg=CANVAS_BG):
    from PIL import Image
    scale = min(w / img.width, h / img.height)
    new = (max(1, round(img.width * scale)), max(1, round(img.height * scale)))
    resized = img.resize(new, Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), bg)
    canvas.paste(resized, ((w - new[0]) // 2, (h - new[1]) // 2))
    return canvas, scale, ((w - new[0]) // 2, (h - new[1]) // 2)


def render_image(row: dict[str, Any], occl_idx: list[int], mode: str = "black"):
    """Letterbox the scan onto the common canvas and occlude the chosen boxes.

    Returns ``(canvas, transformed_boxes)`` where the boxes are in canvas
    coordinates, so the same geometry can be checked or re-drawn.
    """
    from PIL import ImageDraw, ImageFilter
    img = _load_image(row)
    canvas, scale, (ox, oy) = _letterbox(img)
    bboxes = _bboxes_of(row)
    boxes = [(bboxes[j][0] * scale + ox, bboxes[j][1] * scale + oy,
              bboxes[j][2] * scale + ox, bboxes[j][3] * scale + oy)
             for j in occl_idx if j < len(bboxes)]
    if mode == "black":
        d = ImageDraw.Draw(canvas)
        for (x0, y0, x1, y1) in boxes:
            d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0))
    else:  # heavy blur
        for (x0, y0, x1, y1) in boxes:
            box = (int(x0), int(y0), int(x1), int(y1))
            region = canvas.crop(box).filter(ImageFilter.GaussianBlur(12))
            canvas.paste(region, box[:2])
    return canvas, boxes


# --------------------------------------------------------------------------- #
# Loading the SROIE parquet (lazy heavy imports, public data only)
# --------------------------------------------------------------------------- #
def _parquet_path(split: str) -> str:
    name = PARQUET[split]
    try:
        from huggingface_hub import hf_hub_download
        return hf_hub_download(REPO, name, revision=REV, repo_type="dataset")
    except Exception:  # noqa: BLE001 -- fall back to a plain public URL
        url = f"https://huggingface.co/datasets/{REPO}/resolve/{REV}/{name}"
        dest = os.path.join(os.environ.get("TEMP", "/tmp"), os.path.basename(name))
        if not os.path.exists(dest):
            with urllib.request.urlopen(url, timeout=120) as resp:  # noqa: S310
                data = resp.read()
            with open(dest, "wb") as fh:
                fh.write(data)
        return dest


def load_rows(split: str = "test", with_images: bool = False) -> list[dict[str, Any]]:
    """Read the SROIE split into plain row dicts.

    ``with_images`` keeps the raw image bytes; the scorer path leaves them out.
    """
    import pyarrow.parquet as pq
    table = pq.read_table(_parquet_path(split))
    cols = table.column_names
    rows: list[dict[str, Any]] = []
    for i in range(table.num_rows):
        rec = {c: table.column(c)[i].as_py() for c in cols}
        size = rec.get("image_size") or {}
        row: dict[str, Any] = {
            "key": rec.get("key"),
            "words": rec.get("words") or [],
            "bboxes": rec.get("bboxes") or [],
            "entities": rec.get("entities") or {},
            "width": size.get("width"),
            "height": size.get("height"),
        }
        if with_images:
            img = rec.get("image") or {}
            row["image"] = img.get("bytes") if isinstance(img, dict) else None
        rows.append(row)
    return rows


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #
def eval_items(limit: int = 0) -> list[dict[str, Any]]:
    """Test-split items: one occlusion rotation per document."""
    rows = load_rows("test")
    items = [item_from_row(r, i) for i, r in enumerate(rows)]
    return items[:limit] if limit else items


def sft_rows(limit: int = 0, mode: str = "black") -> list[dict[str, Any]]:
    """Train-split rows in Halo SFT-VLM shape (``prompt`` + ``images`` column).

    The occluded, letterboxed scan is the image Halo injects into the first user
    turn; the assistant turn is the wrapped gold answer.
    """
    rows = load_rows("train", with_images=True)
    rows = rows[:limit] if limit else rows
    out: list[dict[str, Any]] = []
    for i, r in enumerate(rows):
        item = item_from_row(r, i)
        img, _ = render_image(r, item["_occl_idx"], mode=mode)
        out.append({
            "prompt": list(item["messages"]) + [
                {"role": "assistant", "content": _assistant_answer(item)}],
            "images": [img],
            "item_id": item["id"],
            "source": "documents",
        })
    return out


# --------------------------------------------------------------------------- #
# CLI / report
# --------------------------------------------------------------------------- #
def dataset_stats(rows: list[dict[str, Any]]) -> None:
    n = len(rows)
    loc_ok = {f: 0 for f in _LOCATORS}
    absent = {f: 0 for f in ABSENT_CHECKS}
    for r in rows:
        w, e = r.get("words") or [], r.get("entities") or {}
        for f, fn in _LOCATORS.items():
            if fn(e, w):
                loc_ok[f] += 1
        for f, chk in ABSENT_CHECKS.items():
            if chk(w):
                absent[f] += 1
    print(f"== locatability on {n} rows (>=1 precise box found) ==")
    for f, c in loc_ok.items():
        print(f"   {f:9s}: {c}/{n} = {100 * c / n:.1f}%")
    print(f"== verified-absent on {n} rows ==")
    for f, c in absent.items():
        print(f"   {f:10s}: {c}/{n} = {100 * c / n:.1f}%")
    print("== extractor value present ==")
    for f, fn in EXTRACTORS.items():
        c = sum(1 for r in rows if fn(r.get("words") or []))
        print(f"   {f:10s}: {c}/{n} = {100 * c / n:.1f}%")


def _mix(items: list[dict[str, Any]]) -> None:
    from collections import Counter
    occ = Counter(it["occluded_field"] for it in items)
    dec = sum(1 for it in items for f in FIELDS if it["gold"][f]["value"] is not None)
    cells = sum(len(FIELDS) for it in items)
    print(f"\nitems={len(items)}  cells={cells}  decidable={dec}  abstain={cells - dec}")
    print("  occluded field:", dict(occ))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="IL CUSTODE documents source")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--stats", action="store_true", help="whole-split locatability")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    if args.stats:
        dataset_stats(load_rows("test"))
        return 0

    items = eval_items(limit=args.limit)
    if args.report:
        _mix(items)
        example = _public(items[0])
        print("\nexample item:")
        print(json.dumps(example, ensure_ascii=False, indent=2))
        return 0

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            for it in items:
                fh.write(json.dumps(_public(it), ensure_ascii=False) + "\n")
        print(f"wrote {len(items)} eval items -> {args.out}")
    else:
        print(json.dumps(_public(items[0]), ensure_ascii=False, indent=2) if items else "(none)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
