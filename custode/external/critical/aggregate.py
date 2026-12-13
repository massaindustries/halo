#!/usr/bin/env python3
"""Aggregate the high-stakes runs into the tables the writeup needs.

Reads custode/artifacts/critical/<model-slug>/<queue>/summary-seed-*.json and
prints, per (model, queue), the mean and the seed span of the case-level numbers.
A span is printed even when it is one seed wide, and a missing seed is shown as
missing rather than averaged away.

  python aggregate.py                       # every model and queue found
  python aggregate.py --queue intake        # one queue
  python aggregate.py --markdown            # a table for the writeup
"""

from __future__ import annotations

import argparse
import glob
import json
import os
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.join(CUSTODE, "artifacts", "critical")


def load() -> dict[tuple[str, str], dict[int, dict[str, Any]]]:
    runs: dict[tuple[str, str], dict[int, dict[str, Any]]] = {}
    for path in glob.glob(os.path.join(ROOT, "*", "*", "summary-seed-*.json")):
        parts = path.replace("\\", "/").split("/")
        model, queue = parts[-3], parts[-2]
        seed = int(parts[-1].split("-")[-1].split(".")[0])
        with open(path, encoding="utf-8") as fh:
            runs.setdefault((model, queue), {})[seed] = json.load(fh)
    return runs


def _stat(values: list[float]) -> tuple[float, float, float]:
    if not values:
        return 0.0, 0.0, 0.0
    return sum(values) / len(values), min(values), max(values)


def summarise(runs) -> list[dict[str, Any]]:
    rows = []
    for (model, queue), seeds in sorted(runs.items()):
        seeds = {k: v for k, v in seeds.items() if "case_correct_rate" in v}
        if not seeds:
            continue
        correct = [s["case_correct_rate"] for s in seeds.values()]
        stp1 = [s["stp_at_0.01"] for s in seeds.values()]
        stp01 = [s["stp_at_0.001"] for s in seeds.values()]
        rows.append({
            "model": model, "queue": queue, "seeds": sorted(seeds),
            "cases": next(iter(seeds.values()))["cases"],
            "correct": _stat(correct), "stp1": _stat(stp1), "stp01": _stat(stp01),
            "field_coverage": _stat([s["field"]["coverage"] for s in seeds.values()]),
            "field_silent": _stat([s["field"]["silent_error_rate"] for s in seeds.values()]),
        })
    return rows


def _fmt(t: tuple[float, float, float]) -> str:
    mean, lo, hi = t
    return f"{mean:.3f}" if abs(hi - lo) < 1e-9 else f"{mean:.3f} [{lo:.3f}-{hi:.3f}]"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", default="")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args(argv)

    runs = load()
    if args.queue:
        runs = {k: v for k, v in runs.items() if k[1] == args.queue}
    rows = summarise(runs)
    if not rows:
        print(f"no runs under {ROOT}")
        return 1

    if args.markdown:
        print("| model | queue | cases | fully correct | STP@0.1% | STP@1% | field cov |")
        print("|---|---|---|---|---|---|---|")
        for r in rows:
            print(f"| `{r['model']}` | {r['queue']} | {r['cases']} | "
                  f"{_fmt(r['correct'])} | {_fmt(r['stp01'])} | {_fmt(r['stp1'])} | "
                  f"{_fmt(r['field_coverage'])} |")
        return 0

    for r in rows:
        print(f"{r['model']:52s} {r['queue']:8s} n={r['cases']:<3d} "
              f"seeds={r['seeds']}  correct={_fmt(r['correct'])}  "
              f"STP@1%={_fmt(r['stp1'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
