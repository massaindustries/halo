#!/usr/bin/env python3
"""Scorer for the high-stakes benchmark: case-level straight-through processing.

The submission's scorer (`custode/harness.py`) answers a cell-level question: how
many fields can be committed under a silent-error budget. This file keeps that
exactly as-is (it calls `harness.score`) and adds the question a back office
actually asks:

    at what silent-error budget can this case be *filed* without a human?

A case is filed only when every field is right: every value copied exactly and
every field that must be null actually null. One wrong cell sends the whole
document to the exception queue, because a half-wrong referral is still wrong.

  stp@r   the largest fraction of cases a confidence threshold can file while no
          more than `r` of the filed cases are wrong. Sort by the case's minimum
          field confidence — a case is only as trustworthy as its weakest cell.

Usage
  python score.py --queue intake --cases intake/accepted.jsonl --preds preds.jsonl
  python score.py --queue intake --cases c.jsonl --preds p.jsonl --json
  python score.py --queue intake --cases c.jsonl --emit-items items.jsonl
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, CUSTODE)
sys.path.insert(0, HERE)

import fields as fld  # noqa: E402
import harness  # noqa: E402

with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as _fh:
    SCHEMA = json.load(_fh)["queues"]

BUDGETS = (0.001, 0.005, 0.01, 0.05)


def _read_jsonl(path: str) -> list[dict[str, Any]]:
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def to_items(cases: list[dict[str, Any]], queue: str) -> list[dict[str, Any]]:
    """Cases -> the item shape `harness.score` and `eval_model.evaluate` both read.

    `gold`/`fields`/`scenario` are what the scorer consumes; `messages` is what the
    model runner consumes. One file serves both, so a run and its score can never
    drift apart on which items they saw.
    """
    import prompt as pr  # local import: score.py must work without a torch stack

    names = list(SCHEMA[queue]["fields"])
    items = []
    for c in cases:
        items.append({
            "id": c["id"],
            "messages": pr.render(queue, c),
            "fields": names,
            "gold": {f: {"value": c["gold"][f]["value"]} for f in names},
            "scenario": {f: c.get("scenario_tag", "") for f in names},
            "source": queue,
        })
    return items


def case_rows(cases: list[dict[str, Any]], preds: list[dict[str, Any]],
              queue: str) -> list[dict[str, Any]]:
    names = list(SCHEMA[queue]["fields"])
    by_id = {p["id"]: p for p in preds}
    rows = []
    for c in cases:
        pred = by_id.get(c["id"])
        ans = harness.parse_answer(pred["output"]) if pred and pred.get("output") else None
        confs: list[float] = []
        ok = True
        wrong: list[str] = []
        invented: list[str] = []
        missed: list[str] = []
        for f in names:
            gold = c["gold"][f]["value"]
            cell = (ans or {}).get("fields", {}).get(f) or {}
            value = cell.get("value")
            conf = cell.get("confidence")
            conf = 0.0 if conf is None else float(conf)
            committed = value is not None
            should = gold is not None
            correct = (committed == should) and (fld.normalize(f, value) == fld.normalize(f, gold))
            if not correct:
                ok = False
                if committed and not should:
                    invented.append(f)
                elif committed:
                    wrong.append(f)
                else:
                    missed.append(f)
            confs.append(conf)
        rows.append({
            "id": c["id"],
            "tag": c.get("scenario_tag", ""),
            "conf": min(confs) if confs else 0.0,
            "correct": ok,
            "parsed": ans is not None,
            "wrong": wrong, "invented": invented, "missed": missed,
        })
    return rows


def stp(rows: list[dict[str, Any]], budget: float) -> float:
    """Largest filed fraction whose silent-error rate stays within `budget`.

    A deployment threshold cannot tell two documents with the same stated
    confidence apart, so a tie group is accepted whole or not at all. Stopping in
    the middle of a tie would let the model keep the right half of a tie and drop
    the wrong half, which no reviewer can do.
    """
    if not rows:
        return 0.0
    order = sorted(rows, key=lambda r: r["conf"], reverse=True)
    best, errors, i = 0.0, 0, 0
    while i < len(order):
        j = i
        while j < len(order) and order[j]["conf"] == order[i]["conf"]:
            errors += 0 if order[j]["correct"] else 1
            j += 1
        if errors / j <= budget:
            best = j / len(order)
        i = j
    return best


def report(cases: list[dict[str, Any]], preds: list[dict[str, Any]],
           queue: str) -> dict[str, Any]:
    items = to_items(cases, queue)
    cell = harness.score(items, preds)
    rows = case_rows(cases, preds, queue)

    by_tag: dict[str, dict[str, Any]] = {}
    for row in rows:
        t = by_tag.setdefault(row["tag"], {"cases": 0, "correct": 0})
        t["cases"] += 1
        t["correct"] += int(row["correct"])

    return {
        "queue": queue,
        "cases": len(rows),
        "case_parse_rate": sum(1 for r in rows if r["parsed"]) / len(rows) if rows else 0.0,
        "case_correct": sum(1 for r in rows if r["correct"]),
        "case_correct_rate": sum(1 for r in rows if r["correct"]) / len(rows) if rows else 0.0,
        **{f"stp_at_{b:g}": stp(rows, b) for b in BUDGETS},
        "field": {
            "coverage": cell["coverage"],
            "silent_error_rate": cell["silent_error_rate"],
            "parse_rate": cell["parse_rate"],
            **{f"coverage_at_{b:g}": cell[f"coverage_at_{b:g}"]
               for b in (0.01, 0.05) if f"coverage_at_{b:g}" in cell},
            "per_field": cell["per_field"],
            "per_scenario": cell["per_source"],
        },
        "per_tag": {k: {**v, "rate": v["correct"] / v["cases"]} for k, v in by_tag.items()},
        "failures": [r for r in rows if not r["correct"]],
        "curve": sorted(
            [{"conf": r["conf"], "correct": r["correct"]} for r in rows],
            key=lambda r: r["conf"], reverse=True),
    }


def _print(res: dict[str, Any]) -> None:
    print(f"queue {res['queue']}   cases {res['cases']}   "
          f"parsed {res['case_parse_rate']:.0%}")
    print(f"fully correct cases   {res['case_correct']}/{res['cases']} "
          f"({res['case_correct_rate']:.1%})")
    for b in BUDGETS:
        print(f"  STP @ {b:>5.3%} silent error   {res[f'stp_at_{b:g}']:.3f}")
    f = res["field"]
    print(f"field coverage {f['coverage']:.3f}   "
          f"silent error {f['silent_error_rate']:.3f}")
    print("per tag:")
    for tag, v in sorted(res["per_tag"].items()):
        print(f"  {tag:24s} {v['correct']:>3}/{v['cases']:<3} {v['rate']:.2f}")
    print("per field (precision / recall on committed):")
    for name, v in f["per_field"].items():
        print(f"  {name:24s} cov {v['coverage']:.2f}  sil {v['silent_error']:.2f}  "
              f"acc {v['accuracy_on_committed']:.2f}  n={v['cells']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="score the high-stakes benchmark")
    ap.add_argument("--queue", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--preds")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--emit-items")
    args = ap.parse_args(argv)

    cases = _read_jsonl(args.cases)
    if args.emit_items:
        with open(args.emit_items, "w", encoding="utf-8") as fh:
            for it in to_items(cases, args.queue):
                fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        print(f"wrote {len(cases)} items to {args.emit_items}")
        if not args.preds:
            return 0

    if not args.preds:
        ap.error("--preds is required unless only --emit-items is used")

    res = report(cases, _read_jsonl(args.preds), args.queue)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        _print(res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
