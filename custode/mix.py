#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IL CUSTODE -- ONE mixed corpus from five messy sources.

The submission trains a single adapter on a single dataset that mixes the sources
the product cleans:

  * ``documents`` -- a scanned / occluded business document (Pixtral tower),
  * ``logs``      -- one raw log line (text),
  * ``tables``    -- one dirty CSV row rendered as text,
  * ``entity``    -- Phase B: a messy vendor name + a candidate catalogue
                     -> the canonical master-data id, or abstain,
  * ``triage``    -- Phase B: a record printed in two regions
                     -> commit the fields that agree, abstain where they conflict.

Every row uses the same answer contract (``{"fields": {...}}``), so one harness
scores the pooled result and each source separately. Documents carry an image;
the text sources do not. Halo's SFT-VLM collator accepts one batch that mixes
image rows and text-only rows (``images`` is an empty list on a text row), so the
whole mix trains in one run and one adapter -- the cheapest path.

Memory note: images are encoded to PNG bytes one at a time and never all held as
decoded buffers, so the full corpus builds in a few hundred MB.

Public API
----------
    sft_rows(...)   -> list of {prompt, images, item_id, source}
    eval_items(...) -> list of eval items (documents carry `images` bytes)
    summary(...)    -> counts per source
    push(...)       -> publish the two datasets (only on the user's word)

CLI
---
    python custode/mix.py --report                 # tiny sample, shapes + oracle score
    python custode/mix.py --out-sft a.jsonl --out-eval b.jsonl
    python custode/mix.py --push                   # publish (gated externally)
    python custode/mix.py --push --sft-only        # training dataset only, eval frozen
"""

from __future__ import annotations

import argparse
import io
import json
import os
import random
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_source as docs  # noqa: E402
import entity_source as entity  # noqa: E402
import harness as h  # noqa: E402
import logs_source as logs  # noqa: E402
import tables_source as tables  # noqa: E402
import triage_source as triage  # noqa: E402

# --- Default sizes (balanced; "few resources", one adapter) ----------------- #
DOCS_TRAIN = 626          # the whole SROIE `train` split, one occlusion rotation each
LOGS_TRAIN = 1000
TABLES_TRAIN = 1000
ENTITY_TRAIN = 600        # Phase B: calibrated vendor matching
TRIAGE_TRAIN = 600        # Phase B: cross-field plausibility triage
DOCS_EVAL = 180           # the eval set the command scores == the published eval set
LOGS_EVAL = 150
TABLES_EVAL = 150
ENTITY_EVAL = 120
TRIAGE_EVAL = 120
LOGS_TRAIN_SEED = 7       # train and eval draw different seeds -> no exact overlap
LOGS_EVAL_SEED = 999
ENTITY_TRAIN_SEED = 7
ENTITY_EVAL_SEED = 999
TRIAGE_TRAIN_SEED = 7
TRIAGE_EVAL_SEED = 999


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def _png(img) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _doc_eval_item(raw_row: dict[str, Any], idx: int) -> dict[str, Any]:
    """A documents eval item with the occluded scan attached as bytes."""
    item = docs.item_from_row(raw_row, idx)
    canvas = docs.render_image(raw_row, item["_occl_idx"])[0]
    item["images"] = [_png(canvas)]
    return docs._public(item)


def _doc_sft_row(raw_row: dict[str, Any], idx: int) -> dict[str, Any]:
    """A documents SFT row in Halo shape: ``prompt`` conversation + one image."""
    item = docs.item_from_row(raw_row, idx)
    canvas = docs.render_image(raw_row, item["_occl_idx"])[0]
    conv = list(item["messages"]) + [
        {"role": "assistant", "content": docs._assistant_answer(item)}]
    return {"prompt": conv, "images": [_png(canvas)],
            "item_id": item["id"], "source": "documents"}


def _doc_sft_variant(row: dict[str, Any], idx: int, subset: list[str],
                     clean: bool = False) -> dict[str, Any]:
    """The same scan asked with a different field list, optionally unoccluded.

    Teaches the contract, not the schema: the answer holds exactly the fields the
    prompt names, so a field the prompt does not ask for is never invented.
    """
    item = docs.item_from_row(row, idx)
    canvas = docs.render_image(row, [] if clean else item["_occl_idx"])[0]
    full = json.loads(docs._assistant_answer(item))["fields"]
    fields = {f: full[f] for f in subset}
    prompt = [
        {"role": "system", "content": docs.SYSTEM_PROMPT},
        {"role": "user", "content": docs.USER_TEMPLATE.format(fields=", ".join(subset))},
        {"role": "assistant", "content": json.dumps({"fields": fields},
                                                    ensure_ascii=False, sort_keys=True)},
    ]
    return {"prompt": prompt, "images": [_png(canvas)],
            "item_id": item["id"] + ("-clean" if clean else "-sub"),
            "source": "documents"}


def _text_sft_row(row: dict[str, Any]) -> dict[str, Any]:
    return {"prompt": row["prompt"], "images": [], "item_id": row["item_id"],
            "source": row["source"]}


# --------------------------------------------------------------------------- #
# Builders
# --------------------------------------------------------------------------- #
def sft_rows(docs_n: int = DOCS_TRAIN, logs_n: int = LOGS_TRAIN,
             tables_n: int = TABLES_TRAIN, entity_n: int = ENTITY_TRAIN,
             triage_n: int = TRIAGE_TRAIN, variants: bool = False) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if docs_n:
        raw = docs.load_rows("train", with_images=True)[:docs_n]
        rng = random.Random(1234)
        for i, r in enumerate(raw):
            rows.append(_doc_sft_row(r, i))
            if variants:
                # schema generalisation: the same scan asked with a field subset,
                # and (half the time) with no occlusion at all
                sub = rng.sample(docs.FIELDS, rng.randint(2, 5))
                rows.append(_doc_sft_variant(r, i, sub, clean=False))
                if rng.random() < 0.5:
                    rows.append(_doc_sft_variant(r, i, list(docs.FIELDS), clean=True))
    if logs_n:
        rows += [_text_sft_row(r) for r in logs.sft_rows(LOGS_TRAIN_SEED, logs_n)]
    if tables_n:
        rows += [_text_sft_row(r) for r in tables.sft_rows("train", tables_n)]
    if entity_n:
        rows += [_text_sft_row(r) for r in entity.sft_rows(ENTITY_TRAIN_SEED, entity_n)]
    if triage_n:
        rows += [_text_sft_row(r) for r in triage.sft_rows(TRIAGE_TRAIN_SEED, triage_n)]
    return rows


def eval_items(docs_n: int = DOCS_EVAL, logs_n: int = LOGS_EVAL,
               tables_n: int = TABLES_EVAL, entity_n: int = ENTITY_EVAL,
               triage_n: int = TRIAGE_EVAL) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if docs_n:
        raw = docs.load_rows("test", with_images=True)[:docs_n]
        for i, r in enumerate(raw):
            items.append(_doc_eval_item(r, i))
    if logs_n:
        items += logs.eval_items(LOGS_EVAL_SEED, logs_n)
    if tables_n:
        items += tables.eval_items(tables_n)
    if entity_n:
        items += entity.eval_items(ENTITY_EVAL_SEED, entity_n)
    if triage_n:
        items += triage.eval_items(TRIAGE_EVAL_SEED, triage_n)
    return items


def summary(items: list[dict[str, Any]]) -> dict[str, Any]:
    by_source: dict[str, dict[str, int]] = {}
    for it in items:
        s = it.get("source", "")
        cell = by_source.setdefault(s, {"items": 0, "cells": 0, "decidable": 0,
                                        "with_image": 0})
        cell["items"] += 1
        fields = it.get("fields") or list(it["gold"])
        cell["cells"] += len(fields)
        cell["decidable"] += sum(
            1 for f in fields if it["gold"][f]["value"] is not None)
        if it.get("images"):
            cell["with_image"] += 1
    return by_source


def _oracle(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """A truthful model: commit gold values, abstain on gold nulls."""
    out = []
    for it in items:
        out.append({"id": it["id"], "output": json.dumps(
            {"fields": {f: it["gold"][f] for f in (it.get("fields") or it["gold"])}},
            ensure_ascii=False)})
    return out


# --------------------------------------------------------------------------- #
# Publishing (only on the user's word)
# --------------------------------------------------------------------------- #
def push(sft_repo: str = "massaindustries/archivist-sft",
         eval_repo: str = "massaindustries/archivist-eval",
         docs_n: int = DOCS_TRAIN, logs_n: int = LOGS_TRAIN,
         tables_n: int = TABLES_TRAIN, entity_n: int = ENTITY_TRAIN,
         triage_n: int = TRIAGE_TRAIN, private: bool = True,
         include_eval: bool = True, variants: bool = False) -> None:
    from datasets import Dataset, Image as HFImage, Sequence

    rows = sft_rows(docs_n, logs_n, tables_n, entity_n, triage_n, variants=variants)
    ds = Dataset.from_dict({
        "prompt": [r["prompt"] for r in rows],
        "images": [r["images"] for r in rows],
        "item_id": [r["item_id"] for r in rows],
        "source": [r["source"] for r in rows],
    }).cast_column("images", Sequence(HFImage()))
    ds.push_to_hub(sft_repo, private=private)
    print(f"pushed {sft_repo}: {len(ds)} rows")

    if not include_eval:
        print(f"eval dataset {eval_repo} left untouched (include_eval=False)")
        return

    ev = eval_items()
    ds2 = Dataset.from_dict({
        "id": [i["id"] for i in ev],
        "source": [i["source"] for i in ev],
        "fields": [i["fields"] for i in ev],
        "gold": [json.dumps(i["gold"], ensure_ascii=False) for i in ev],
        "scenario": [json.dumps(i.get("scenario", {}), ensure_ascii=False) for i in ev],
        "messages": [json.dumps(i["messages"], ensure_ascii=False) for i in ev],
        "images": [i.get("images") or [] for i in ev],
    }).cast_column("images", Sequence(HFImage()))
    ds2.push_to_hub(eval_repo, private=private)
    print(f"pushed {eval_repo}: {len(ds2)} items")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="IL CUSTODE mixed corpus")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--sample", type=int, default=0, help="cap each source (report)")
    ap.add_argument("--out-sft", default=None)
    ap.add_argument("--out-eval", default=None)
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--variants", action="store_true", help="schema-subset and clean-scan document rows")
    ap.add_argument("--public", action="store_true")
    ap.add_argument("--sft-only", action="store_true",
                    help="push only the training dataset; the eval set is frozen")
    args = ap.parse_args(argv)

    if args.push:
        push(private=not args.public, include_eval=not args.sft_only, variants=args.variants)
        return 0

    if args.report:
        n = args.sample or 4
        items = eval_items(n, n, n, n, n)
        sm = summary(items)
        print("== mixed eval sample ==")
        for s, c in sorted(sm.items()):
            print(f"  {s:10s} items={c['items']:3d} cells={c['cells']:4d} "
                  f"decidable={c['decidable']:4d} with_image={c['with_image']:3d}")
        score = h.score(items, _oracle(items))
        print(f"  oracle: cov@1%={score['coverage_at_0.01']:.3f} "
              f"silent={score['silent_error_rate']:.3f} "
              f"sources={sorted(score['per_source'])}")
        print("\nexample documents eval item keys:", sorted(items[0].keys()))
        return 0

    if args.out_eval:
        items = eval_items()
        with open(args.out_eval, "w", encoding="utf-8") as fh:
            for it in items:
                it = dict(it)
                it["images"] = [b.hex() for b in it.get("images", [])]  # JSON-safe
                fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        print(f"wrote {len(items)} eval items -> {args.out_eval}")

    if args.out_sft:
        rows = sft_rows(variants=args.variants)
        with open(args.out_sft, "w", encoding="utf-8") as fh:
            for r in rows:
                r = dict(r)
                r["images"] = [b.hex() for b in r["images"]]
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"wrote {len(rows)} sft rows -> {args.out_sft}")

    if not (args.out_sft or args.out_eval):
        ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
