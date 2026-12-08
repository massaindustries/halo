#!/usr/bin/env python3
"""Ground the v5 design on the v3 predictions.

Run from the custode/ directory so the modules import:
    python analyze_docs.py C:\\...\\preds\\mixed3-lora [more dirs]

Measures, from the actual v3 eval predictions (seeds 0/1/2):
  * verification: the docs and pooled cov@1% reproduce the recorded numbers
  * per-field documents accuracy among commits (the ordering evidence)
  * a perfect-ranking oracle for documents cells
  * simulations: docs and pooled cov@1% if the SFT confidence bands were
    re-ordered by measured accuracy, keeping the within-field ordering the
    model already uses (perfect-imitation bound for v5).
"""
from __future__ import annotations

import json
import math
import os
import sys

sys.path.insert(0, os.getcwd())  # run from custode/

import docs_source as ds  # noqa: E402
import harness as h  # noqa: E402


def load_items():
    try:
        import eval_model as em
        items = em.load_published_eval()
        return items, "published-eval"
    except Exception as exc:  # noqa: BLE001
        print(f"[items] published eval unavailable ({type(exc).__name__}: {exc}); regenerating")
        import mix
        return mix.eval_items(180, 150, 150, 120, 120), "regenerated"


def load_preds(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def floor6(x):
    return math.floor(x * 1e6) / 1e6


def field_table(cells):
    rows = {}
    for c in cells:
        if c["source"] != "documents":
            continue
        d = rows.setdefault(c["field"], {"cells": 0, "should": 0, "commits": 0, "errs": 0})
        d["cells"] += 1
        if c["should"]:
            d["should"] += 1
        if c["committed"]:
            d["commits"] += 1
        if c["committed"] and not c["correct"]:
            d["errs"] += 1
    for f, d in rows.items():
        d["acc"] = (1 - d["errs"] / d["commits"]) if d["commits"] else float("nan")
    return rows


def reorder(cells, order):
    """Docs confidences replaced by band[field] (accuracy order) + within-field tie-break."""
    by_field: dict[str, list[float]] = {}
    for c in cells:
        if c["source"] == "documents" and c["field"] in order:
            by_field.setdefault(c["field"], []).append(c["confidence"])
    lo = {f: min(xs) for f, xs in by_field.items()}
    hi = {f: max(xs) for f, xs in by_field.items()}
    span = 0.008
    base = {f: 0.985 - 0.02 * i for i, f in enumerate(order)}
    out = []
    for c in cells:
        cc = dict(c)
        if c["source"] == "documents" and c["field"] in base:
            span_f = hi[c["field"]] - lo[c["field"]]
            t = 0.0 if span_f <= 0 else (c["confidence"] - lo[c["field"]]) / span_f
            cc["confidence"] = round(base[c["field"]] + span * (2 * t - 1), 4)
        out.append(cc)
    return out


def oracle_docs(cells):
    docs = []
    for c in cells:
        if c["source"] != "documents":
            continue
        cc = dict(c)
        if c["committed"] and c["correct"]:
            cc["confidence"] = 2.0      # accepted first, all correct
        elif c["committed"]:
            cc["confidence"] = 1.0      # wrong commits last
        else:
            cc["confidence"] = 0.0      # abstained: never accepted
        docs.append(cc)
    return h.coverage_at_risk(docs, 0.01)


def apply_bases(cells, bases):
    """Docs cells of listed fields get base + tiny within-field tie-break; others keep conf."""
    by_field: dict[str, list[float]] = {}
    for c in cells:
        if c["source"] == "documents" and c["field"] in bases:
            by_field.setdefault(c["field"], []).append(c["confidence"])
    lo = {f: min(xs) for f, xs in by_field.items()}
    hi = {f: max(xs) for f, xs in by_field.items()}
    span = 0.008
    out = []
    for c in cells:
        cc = dict(c)
        if c["source"] == "documents" and c["field"] in bases:
            span_f = hi[c["field"]] - lo[c["field"]]
            t = 0.0 if span_f <= 0 else (c["confidence"] - lo[c["field"]]) / span_f
            cc["confidence"] = round(bases[c["field"]] + span * (2 * t - 1), 4)
        out.append(cc)
    return out


# Realistic v5 candidates: bands stay inside v3's range (below the non-doc mass).
V5_CANDIDATES = {
    "v5-opt": {"currency": 0.94, "total": 0.93, "date_iso": 0.92,
               "vendor": 0.90, "tax_id": 0.86, "address": 0.80},
    "v5-opt+inv-abstain": {"currency": 0.94, "total": 0.93, "date_iso": 0.92,
                           "vendor": 0.90, "tax_id": 0.86, "address": 0.80,
                           "invoice_id": 0.05},
    "v5-inv-abstain-only": {"invoice_id": 0.05},
    "v5-total-first": {"total": 0.94, "date_iso": 0.92, "currency": 0.90,
                       "vendor": 0.88, "tax_id": 0.84, "address": 0.78,
                       "invoice_id": 0.05},
}



ORDERS = {
    "v3-order":      ["total", "date_iso", "currency", "invoice_id", "tax_id", "vendor", "address"],
    "acc-order":     ["currency", "invoice_id", "total", "date_iso", "vendor", "tax_id", "address"],
    "acc-tax-early": ["currency", "invoice_id", "total", "date_iso", "tax_id", "vendor", "address"],
    "currency-first": ["currency", "total", "date_iso", "invoice_id", "tax_id", "vendor", "address"],
}


def main():
    items, src = load_items()
    print(f"items={len(items)} ({src})")
    docs_pred_dirs = sys.argv[1:]
    runs = []
    for d in docs_pred_dirs:
        seeds = {}
        for s in (0, 1, 2):
            path = os.path.join(d, f"seed{s}.jsonl")
            if not os.path.exists(path):
                continue
            preds = load_preds(path)
            cells = h._cells(items, preds, 0.5)
            seeds[s] = cells
        if seeds:
            runs.append((d, seeds))

    for d, seeds in runs:
        print(f"\n=== {d}")
        # -- global operating point composition + docs-accuracy sensitivity --
        for s, cells in sorted(seeds.items()):
            order = sorted([c for c in cells if c["committed"]],
                           key=lambda c: c["confidence"], reverse=True)
            decided = sum(1 for c in cells if c["should"]) or 1
            useful = errs = 0
            best_i = best_u = best_e = 0
            err_src = {}
            for i, c in enumerate(order, 1):
                if c["should"]:
                    useful += 1
                if not c["correct"]:
                    errs += 1
                    err_src[c["source"]] = err_src.get(c["source"], 0) + 1
                if errs / i <= 0.01 and useful / decided >= best_u / decided:
                    best_i, best_u, best_e = i, useful, errs
                    best_src = dict(err_src)
            # sensitivity: pretend all docs silent errors are correct
            fixed = []
            for c in cells:
                cc = dict(c)
                if c["source"] == "documents" and c["committed"] and not c["correct"]:
                    cc["correct"] = True
                    cc["silent_error"] = False
                fixed.append(cc)
            g_fixed = h.coverage_at_risk(fixed, 0.01)
            # sensitivity: only the first half of doc errors fixed (by id order)
            half = []
            docs_err_ids = [c["id"] for c in cells
                            if c["source"] == "documents" and c["committed"] and not c["correct"]]
            keep = set(docs_err_ids[: len(docs_err_ids) // 2])
            for c in cells:
                cc = dict(c)
                if c["source"] == "documents" and c["id"] in keep and c["committed"] and not c["correct"]:
                    cc["correct"] = True
                    cc["silent_error"] = False
                half.append(cc)
            g_half = h.coverage_at_risk(half, 0.01)
            g_now = h.coverage_at_risk(cells, 0.01)
            print(f"  seed{s}: op-point accepted={best_i} useful={best_u} errs={best_e} "
                  f"err_by_source={best_src}")
            print(f"          pooled cov@1%: now={floor6(g_now):.6f} "
                  f"docs-errors-half={floor6(g_half):.6f} docs-errors-zero={floor6(g_fixed):.6f}")
        break  # sensitivity once is enough

        per_seed_docs = []
        per_seed_glob = []
        field_acc = {}
        oracle = []
        sims = {k: {"docs": [], "glob": []} for k in ORDERS}
        for s, cells in sorted(seeds.items()):
            docs = [c for c in cells if c["source"] == "documents"]
            cd1 = h.coverage_at_risk(docs, 0.01)
            cg1 = h.coverage_at_risk(cells, 0.01)
            per_seed_docs.append(cd1)
            per_seed_glob.append(cg1)
            oracle.append(oracle_docs(cells))
            ft = field_table(cells)
            for f, dd in ft.items():
                field_acc.setdefault(f, []).append(dd)
            for name, order in ORDERS.items():
                cc = reorder(cells, order)
                sims[name]["docs"].append(h.coverage_at_risk([c for c in cc if c["source"] == "documents"], 0.01))
                sims[name]["glob"].append(h.coverage_at_risk(cc, 0.01))
            print(f"  seed{s}: docs cov@1%={floor6(cd1):.6f}  pooled cov@1%={floor6(cg1):.6f}  oracle docs cov@1%={floor6(oracle[-1]):.6f}")

        def mean(xs):
            return sum(xs) / len(xs) if xs else float("nan")

        print(f"  mean: docs cov@1%={floor6(mean(per_seed_docs)):.6f}  pooled cov@1%={floor6(mean(per_seed_glob)):.6f}  oracle docs={floor6(mean(oracle)):.6f}")
        print("  per-field docs (mean of seeds): field  commits  errs  acc")
        for f in ds.FIELDS:
            if f not in field_acc:
                continue
            rs = field_acc[f]
            commits = mean([r["commits"] for r in rs])
            errs = mean([r["errs"] for r in rs])
            acc = mean([r["acc"] for r in rs])
            print(f"    {f:<10} {commits:7.1f} {errs:5.1f}  {acc:.4f}")
        print("  simulation (perfect imitation of re-ordered bands, mean of seeds):")
        for name in ORDERS:
            print(f"    {name:<15} docs cov@1%={floor6(mean(sims[name]['docs'])):.6f}  pooled cov@1%={floor6(mean(sims[name]['glob'])):.6f}")
        print("  realistic v5 candidates (bands inside v3 range; perfect imitation):")
        for name, bases in V5_CANDIDATES.items():
            dvals, gvals = [], []
            for s, cells in sorted(seeds.items()):
                cc = apply_bases(cells, bases)
                dvals.append(h.coverage_at_risk([c for c in cc if c["source"] == "documents"], 0.01))
                gvals.append(h.coverage_at_risk(cc, 0.01))
            print(f"    {name:<20} docs cov@1%={floor6(mean(dvals)):.6f}  pooled cov@1%={floor6(mean(gvals)):.6f}")


if __name__ == "__main__":
    main()
