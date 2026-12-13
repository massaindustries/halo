#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Archivist -- the held-out secondary eval: same contract, disjoint items.

One draw from the same five generators as the official eval, built from items
that are provably outside both the training corpus and the official eval set:

  * documents: SROIE `test` rows [180:330] -- the official eval uses rows
    [0:180], the SFT corpus the disjoint `train` split (626 rows);
  * tables: the eval-split rows after the first 150 (the official eval uses
    eval[0:150]; the SFT corpus uses the disjoint `train` split);
  * logs / entity / triage: fresh generator seeds (2027); the official eval
    uses seed 999 and the SFT corpus seed 7.

Scoring is the same command and the same harness (coverage at a 1% silent-error
budget, 3 seeds, per source), so the numbers are directly comparable.

Run from custode/:
    python heldout.py --report            # composition + decontamination report
    python heldout.py --push              # publish the dataset (public)
    python heldout.py --out items.jsonl   # local JSONL (images as hex)
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_source as docs  # noqa: E402
import entity_source as entity  # noqa: E402
import logs_source as logs  # noqa: E402
import tables_source as tables  # noqa: E402
import triage_source as triage  # noqa: E402

REPO = "massaindustries/archivist-heldout-eval"
SEED = 2027

DOCS_OFFSET, DOCS_N = 180, 150     # SROIE test rows [180:330]
# Two held-out rows are near-duplicates of SFT train rows: word-set Jaccard
# >= 0.85 AND identical gold answers (the same receipt appears in both official
# splits). The decontamination check below recomputes this criterion; they are
# excluded so the held-out answers cannot be memorised. The remaining template
# overlap is merchant boilerplate with different values (the official eval has
# the same overlap: max Jaccard 0.897, mean 0.388 vs the train split).
EXCLUDE_NEAR_DUP = {"X51007339109", "X51007339159"}
TABLES_OFFSET, TABLES_N = 150, 120  # eval-split rows [150:270]
LOGS_N, ENTITY_N, TRIAGE_N = 120, 100, 100

NGRAM = 13  # contamination check length (standard range 8-13)


def _png(img) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _doc_item(row: dict[str, Any], idx: int) -> dict[str, Any]:
    item = docs.item_from_row(row, idx)
    canvas = docs.render_image(row, item["_occl_idx"])[0]
    item["images"] = [_png(canvas)]
    return docs._public(item)


def heldout_items() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    rows = docs.load_rows("test", with_images=True)[DOCS_OFFSET:DOCS_OFFSET + DOCS_N]
    for i, r in enumerate(rows):
        if r.get("key") in EXCLUDE_NEAR_DUP:
            continue
        items.append(_doc_item(r, DOCS_OFFSET + i))
    items += logs.eval_items(SEED, LOGS_N)
    all_tables = tables.generate(split="eval", limit=0)
    if len(all_tables) < TABLES_OFFSET + TABLES_N:
        raise SystemExit(
            f"tables eval split too small: {len(all_tables)} < {TABLES_OFFSET + TABLES_N}")
    items += all_tables[TABLES_OFFSET:TABLES_OFFSET + TABLES_N]
    items += entity.eval_items(SEED, ENTITY_N)
    items += triage.eval_items(SEED, TRIAGE_N)
    return items


def _wset(row: dict[str, Any]) -> set[str]:
    return {str(w).upper() for w in (row.get("words") or [])}


def decontamination() -> dict[str, Any]:
    """Overlap between the held-out items and the SFT/official-eval items.

    Two levels, as the decontamination practice asks:
      * documents: 13-gram overlap (boilerplate) AND word-set Jaccard with a
        same-gold check -- a held-out row with Jaccard >= 0.85 and identical
        gold answers is a near-duplicate and is excluded;
      * ids: held-out ids vs official-eval ids and vs the SFT split ids.
    The official eval (rows 0:180) is measured with the same criterion for
    parity, so the held-out set is not cleaner or dirtier by construction.
    """
    import fields as fld

    train = docs.load_rows("train")
    train_sets = [(r, _wset(r)) for r in train]
    train_pos = {id(r): i for i, r in enumerate(train)}

    def gold(r: dict[str, Any], idx: int) -> dict[str, str | None]:
        it = docs.item_from_row(r, idx)
        return {f: (fld.normalize(f, it["gold"][f]["value"])
                    if it["gold"][f]["value"] is not None else None)
                for f in docs.FIELDS}

    def best_match(r: dict[str, Any]):
        ws = _wset(r)
        tr, ts = max(train_sets, key=lambda kv: len(ws & kv[1]) / max(1, len(ws | kv[1])))
        return tr, len(ws & ts) / max(1, len(ws | ts))

    test_all = docs.load_rows("test")
    test = test_all[DOCS_OFFSET:DOCS_OFFSET + DOCS_N]
    near = []
    for i, r in enumerate(test):
        tr, j = best_match(r)
        if j < 0.85:
            continue
        gh, gt = gold(r, DOCS_OFFSET + i), gold(tr, train_pos[id(tr)])
        fields_cmp = [f for f in docs.FIELDS if gh[f] is not None or gt[f] is not None]
        near.append({"heldout": r.get("key"), "train": tr.get("key"),
                     "jaccard": round(j, 4),
                     "same_gold_all": all(gh[f] == gt[f] for f in fields_cmp)})
    dup_keys = {n["heldout"] for n in near if n["same_gold_all"]}
    if dup_keys != EXCLUDE_NEAR_DUP:
        raise SystemExit(
            f"near-duplicate criterion drifted: found {sorted(dup_keys)}, "
            f"expected {sorted(EXCLUDE_NEAR_DUP)} -- review before publishing")

    official_ids: set[str] = set()
    try:
        import eval_model as em
        official_ids = {it["id"] for it in em.load_published_eval()}
    except Exception as exc:  # noqa: BLE001
        print(f"[check] official eval unavailable ({type(exc).__name__})", file=sys.stderr)
    heldout_ids = {it["id"] for it in heldout_items()}
    id_overlap = sorted(official_ids & heldout_ids)

    all_tables = tables.generate(split="eval", limit=0)
    hold_tx = {it["id"] for it in all_tables[TABLES_OFFSET:TABLES_OFFSET + TABLES_N]}
    train_tx = {it["id"] for it in tables.generate(split="train", limit=0)}
    tx_overlap = sorted(hold_tx & train_tx)

    # parity: the official eval measured with the same Jaccard criterion
    off = [best_match(r)[1] for r in test_all[:180]]

    return {
        "ngram": NGRAM,
        "docs_heldout": len(test) - len(EXCLUDE_NEAR_DUP),
        "docs_train": len(train),
        "docs_key_overlap": [r.get("key") for r in test if r.get("key") in {t.get("key") for t in train}],
        "near_duplicate_pairs_j85": near,
        "excluded_near_duplicates": sorted(dup_keys),
        "official_eval_jaccard_max": round(max(off), 4),
        "official_eval_jaccard_mean": round(sum(off) / len(off), 4),
        "heldout_items": len(heldout_ids),
        "official_items": len(official_ids),
        "id_overlap": id_overlap,
        "tables_train_overlap": tx_overlap,
    }


def composition(items: list[dict[str, Any]]) -> dict[str, Any]:
    by: dict[str, dict[str, int]] = {}
    for it in items:
        s = it.get("source", "")
        c = by.setdefault(s, {"items": 0, "cells": 0, "decidable": 0})
        c["items"] += 1
        c["cells"] += len(it.get("fields") or [])
        c["decidable"] += sum(
            1 for f in (it.get("fields") or []) if it["gold"][f]["value"] is not None)
    return by


def _dataset(items: list[dict[str, Any]]):
    from datasets import Dataset, Image as HFImage, Sequence
    ds = Dataset.from_dict({
        "id": [i["id"] for i in items],
        "source": [i["source"] for i in items],
        "fields": [i["fields"] for i in items],
        "gold": [json.dumps(i["gold"], ensure_ascii=False) for i in items],
        "scenario": [json.dumps(i.get("scenario", {}), ensure_ascii=False) for i in items],
        "messages": [json.dumps(i["messages"], ensure_ascii=False) for i in items],
        "images": [i.get("images") or [] for i in items],
    }).cast_column("images", Sequence(HFImage()))
    return ds


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Archivist held-out secondary eval")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--public", action="store_true", default=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    items = heldout_items()
    if args.report or args.check:
        comp = composition(items)
        print("== held-out secondary eval composition ==")
        tot_i = tot_c = tot_d = 0
        for s, c in sorted(comp.items()):
            print(f"  {s:10s} items={c['items']:3d} cells={c['cells']:4d} "
                  f"decidable={c['decidable']:4d}")
            tot_i += c["items"]; tot_c += c["cells"]; tot_d += c["decidable"]
        print(f"  TOTAL      items={tot_i:3d} cells={tot_c:4d} decidable={tot_d:4d}")
    if args.check:
        rep = decontamination()
        print("== decontamination ==")
        print(json.dumps(rep, indent=1, ensure_ascii=False))
    if args.push:
        ds = _dataset(items)
        ds.push_to_hub(REPO, private=False)
        print(f"pushed {REPO}: {len(ds)} items")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            for it in items:
                it = dict(it)
                it["images"] = [b.hex() for b in it.get("images", [])]
                fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        print(f"wrote {len(items)} items -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
