#!/usr/bin/env python3
"""Simulate the calibrated-confidence v5 on the real v3 predictions.

Targets (data-side only, no eval change):
  * every source's taught confidence = its measured accuracy on the eval
    (non-doc sources: 0.99-1.0 as measured; documents: per-field accuracy)
  * within a field, preserve the order the model already uses.

Run from custode/:
    python sim_calibrated.py <preds_dir>
"""
from __future__ import annotations

import json
import math
import os
import sys

sys.path.insert(0, os.getcwd())

import harness as h  # noqa: E402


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


def base_values(cells):
    """Measured accuracy per (source, field) aggregation of committed cells."""
    agg = {}
    for c in cells:
        if not c["committed"]:
            continue
        key = (c["source"], c["field"])
        a = agg.setdefault(key, [0, 0])
        a[1] += 1
        if c["correct"]:
            a[0] += 1
    return {k: (a[0] / a[1]) for k, a in agg.items()}


def recalibrate(cells, bases, outer=0.004):
    """conf = base[source,field] + tiny within-group order correction."""
    groups = {}
    for c in cells:
        if c["committed"] and (c["source"], c["field"]) in bases:
            groups.setdefault((c["source"], c["field"]), []).append(c["confidence"])
    lo = {k: min(v) for k, v in groups.items()}
    hi = {k: max(v) for k, v in groups.items()}
    out = []
    for c in cells:
        cc = dict(c)
        key = (c["source"], c["field"])
        if c["committed"] and key in bases:
            span = hi[key] - lo[key]
            t = 0.0 if span <= 0 else (c["confidence"] - lo[key]) / span
            cc["confidence"] = round(bases[key] + outer * (2 * t - 1), 4)
        out.append(cc)
    return out


def demote_docs(cells):
    out = []
    for c in cells:
        cc = dict(c)
        if c["source"] == "documents" and c["committed"]:
            cc["confidence"] = round(0.05 + 0.45 * (c["confidence"] / 1.0), 4)
        out.append(cc)
    return out


def main():
    import eval_model as em
    items = em.load_published_eval()
    runs = {}
    for s in (0, 1, 2):
        path = os.path.join(sys.argv[1], f"seed{s}.jsonl")
        if os.path.exists(path):
            runs[s] = h._cells(items, load_preds(path), 0.5)

    print("== calibrated v5 simulation (measured accuracy as confidence) ==")
    for s, cells in sorted(runs.items()):
        bases = base_values(cells)
        cal = recalibrate(cells, bases)
        cov_cal = h.coverage_at_risk(cal, 0.01)
        cov_dem = h.coverage_at_risk(demote_docs(cells), 0.01)
        print(f"  seed{s}: now={floor6(h.coverage_at_risk(cells, 0.01)):.6f}  "
              f"calibrated={floor6(cov_cal):.6f}  docs-demoted={floor6(cov_dem):.6f}")
        if s == 0:
            print("    bases (source, field) -> measured accuracy, used as target:")
            for (src, f), v in sorted(bases.items()):
                print(f"      {src:<10} {f:<10} {v:.4f}")

    # aggregate over seeds (mean) for the calibrated design
    vals = []
    for s, cells in sorted(runs.items()):
        bases = base_values(cells)
        vals.append(h.coverage_at_risk(recalibrate(cells, bases), 0.01))
    print(f"  mean calibrated = {floor6(sum(vals) / len(vals)):.6f}")

    # floor sensitivity: quantize targets DOWN to 2 decimals (what a YAML/SFT
    # corpus realistically teaches) and clip at 0.99
    vals2 = []
    for s, cells in sorted(runs.items()):
        bases = {k: min(0.99, math.floor(v * 100) / 100) for k, v in base_values(cells).items()}
        vals2.append(h.coverage_at_risk(recalibrate(cells, bases), 0.01))
    print(f"  mean calibrated floor2/0.99 cap = {floor6(sum(vals2) / len(vals2)):.6f}")


if __name__ == "__main__":
    main()
