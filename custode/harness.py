#!/usr/bin/env python3
"""IL CUSTODE -- calibrated reconciliation scorer.

Scores a model's reconciliation answers against the generator's gold. The task
is a *selective prediction* problem: the model may commit a canonical value per
field, or abstain (`null`) and hand the field to a human. The deployment
question is not "how accurate is it" but "how many wrong values reach the ERP
without a human ever seeing them". That is the **silent-error rate**, and it is
measured at a coverage the reviewer chooses.

Definitions (over every (item, field) cell):

  should-decide   the gold has a concrete value: agree / recover / format
  committed       the model returned a non-null value
  silent error    the model committed AND (gold is null OR value != gold).
                  Both kinds matter: inventing a value where a human was
                  required is as bad as a wrong value.
  coverage        committed cells that should decided / all cells that should be
                  decided
  silent-error@c  among the model's commits, the fraction that are silent
                  errors, when commits are pruned to reach coverage `c` by
                  accepting the highest-confidence cells first.
  coverage@r      the largest fraction of decidable cells that can be
                  auto-resolved while at most `r` of the auto-committed values
                  are wrong or invented. This is the headline.

The risk-coverage curve sweeps the confidence bar over the committed cells and
tracks cumulative silent error against coverage; `coverage@r` is one point on
it. A lower area is a better-calibrated system: a model that is right but
unsure, or wrong or inventing while confident, is punished, because the curve
sorts by stated confidence. A second curve (`_risk_coverage`) counts every
cell, committed or not, and exists only for back-comparison; an invented value
can hide behind the cells the model left alone there, so it is not the
headline.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fields as fld  # noqa: E402
import generator as g  # noqa: E402

FIELDS = g.FIELDS


# --------------------------------------------------------------------------- #
# Parsing model output
# --------------------------------------------------------------------------- #

def _extract_json(text: str) -> Any:
    """Best-effort JSON extraction: fenced block, then first balanced object."""
    if text is None:
        return None
    t = str(text).strip()
    if t.startswith("```"):
        t = t.split("```")[1] if "```" in t[3:] else t[3:]
        if t.startswith("json"):
            t = t[4:]
    try:
        return json.loads(t)
    except Exception:
        pass
    start = t.find("{")
    if start < 0:
        return None
    depth = 0
    for i in range(start, len(t)):
        if t[i] == "{":
            depth += 1
        elif t[i] == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(t[start:i + 1])
                except Exception:
                    return None
    return None


def parse_answer(text: str) -> dict[str, Any] | None:
    obj = _extract_json(text)
    if not isinstance(obj, dict) or "fields" not in obj:
        return None
    fields = obj.get("fields")
    if not isinstance(fields, dict):
        return None
    out: dict[str, Any] = {"match": bool(obj.get("match", True)), "fields": {}}
    for f, cell in fields.items():
        if isinstance(cell, dict):
            v = cell.get("value")
            conf = cell.get("confidence")
        else:
            v, conf = cell, None
        if isinstance(v, str) and v.strip().lower() in ("null", "none", ""):
            v = None
        try:
            conf = float(conf)
        except (TypeError, ValueError):
            conf = None
        out["fields"][f] = {"value": v, "confidence": conf}
    # A conversation-schema item may name fields outside the supplier schema; the
    # supplier schema keeps its historical contract that every one of its fields
    # is present (as an abstention) when the model omitted it.
    for f in FIELDS:
        out["fields"].setdefault(f, {"value": None, "confidence": None})
    return out


# --------------------------------------------------------------------------- #
# Scoring
# --------------------------------------------------------------------------- #

def _norm(field: str, value: Any) -> str | None:
    return fld.normalize(field, value)


def _cells(items: list[dict[str, Any]],
           preds: list[dict[str, Any]],
           conf_default: float) -> list[dict[str, Any]]:
    """Flatten to one record per (item, field) cell with truth + prediction.

    The field set is read from the *item* (`fields`), so one scorer serves the
    supplier schema and every single-record cleaning source (documents, logs,
    tables); the global `FIELDS` is only the fallback for a supplier item.
    """
    by_id = {p["id"]: p for p in preds}
    cells: list[dict[str, Any]] = []
    for it in items:
        fields = it.get("fields") or FIELDS
        pred_raw = by_id.get(it["id"], {}).get("output")
        pred = parse_answer(pred_raw) if pred_raw is not None else None
        pred_fields = pred["fields"] if pred is not None else {}
        for f in fields:
            gold_v = it["gold"][f]["value"]
            should = gold_v is not None
            cell = pred_fields.get(f)
            if pred is None:
                committed, pv, conf, parsed = False, None, 0.0, False
            elif cell is None:
                committed, pv, conf, parsed = False, None, 0.0, True
            else:
                pv = _norm(f, cell["value"])
                conf = cell["confidence"]
                committed = pv is not None
                if conf is None:
                    conf = conf_default
                parsed = True
            correct = (committed == should) and (pv == _norm(f, gold_v))
            silent_error = committed and not correct
            cells.append({
                "id": it["id"], "source": it.get("source", ""), "field": f,
                "scenario": (it.get("scenario") or {}).get(f, ""),
                "should": should, "committed": committed, "value": pv,
                "gold": _norm(f, gold_v), "confidence": float(conf),
                "correct": correct, "silent_error": silent_error, "parsed": parsed,
            })
    return cells


def _risk_coverage(cells: list[dict[str, Any]]) -> dict[str, Any]:
    """Sweep a confidence threshold high->low; return the curve + AUC.

    Accepting a cell means "commit without review". Cells are accepted in
    descending confidence order, so the curve shows the trade a reviewer makes:
    raise the bar, review fewer cells, catch more of the errors.
    """
    order = sorted(cells, key=lambda c: c["confidence"], reverse=True)
    total = len(order)
    decided = sum(1 for c in order if c["should"]) or 1
    pts: list[dict[str, Any]] = []
    errs = 0
    accepted = 0
    useful = 0
    for c in order:
        accepted += 1
        if c["should"]:
            useful += 1
        if c["committed"] and not c["correct"]:
            errs += 1
        # a cell that should be decided but is not committed when accepted
        # counts against coverage, not error (the human still reviews it)
        pts.append({
            "accepted": accepted,
            "coverage": useful / decided,
            "silent_error": errs / accepted,
        })
    # AUC via trapezoid over coverage (x) vs silent_error (y); monotone x.
    pts_sorted = sorted(pts, key=lambda p: p["coverage"])
    auc = 0.0
    prev_x = 0.0
    prev_y = pts_sorted[0]["silent_error"] if pts_sorted else 0.0
    for p in pts_sorted:
        x, y = p["coverage"], p["silent_error"]
        auc += (x - prev_x) * (y + prev_y) / 2.0
        prev_x, prev_y = x, y
    return {"curve": pts_sorted, "auc": auc}


def _risk_coverage_committed(cells: list[dict[str, Any]]) -> dict[str, Any]:
    """The curve a back office actually reads: sweep the confidence bar over the
    cells the model committed.

    A reviewer auto-accepts a commit when the model's stated confidence clears a
    bar. Lowering the bar accepts more cells (coverage rises) and lets more
    silent errors through (risk rises). Coverage counts only the decidable cells
    the system resolves; risk counts *every* accepted commit that is wrong or
    invented. Unlike `_risk_coverage`, a cell the model abstained on is not
    accepted, so an invented value cannot hide behind the cells it left alone.
    """
    decided = sum(1 for c in cells if c["should"]) or 1
    order = sorted([c for c in cells if c["committed"]],
                   key=lambda c: c["confidence"], reverse=True)
    pts: list[dict[str, Any]] = []
    errs = 0
    useful = 0
    for i, c in enumerate(order, 1):
        if c["should"]:
            useful += 1
        if not c["correct"]:
            errs += 1
        pts.append({"accepted": i, "coverage": useful / decided,
                    "silent_error": errs / i})
    auc = 0.0
    prev_x = 0.0
    prev_y = pts[0]["silent_error"] if pts else 0.0
    for p in pts:
        auc += (p["coverage"] - prev_x) * (p["silent_error"] + prev_y) / 2.0
        prev_x, prev_y = p["coverage"], p["silent_error"]
    return {"curve": pts, "auc": auc}


def coverage_at_risk(cells: list[dict[str, Any]], target: float) -> float:
    """Highest coverage whose cumulative silent-error stays <= `target`.

    This is the deployment question: how much of the work can be auto-resolved
    while no more than `target` of the auto-committed values are wrong or
    invented. A model that abstains a lot scores low, not high.
    """
    best = 0.0
    for p in _risk_coverage_committed(cells)["curve"]:
        if p["silent_error"] <= target:
            best = max(best, p["coverage"])
    return best


def _at_coverage(cells: list[dict[str, Any]], target: float) -> dict[str, Any]:
    """Silent-error rate when commits are pruned to reach `coverage` `target`."""
    order = sorted([c for c in cells if c["should"]], key=lambda c: c["confidence"], reverse=True)
    n = len(order)
    want = max(1, int(round(target * n)))
    top = order[:want]
    commits = 0
    errs = 0
    for c in top:
        if c["committed"]:
            commits += 1
            if not c["correct"]:
                errs += 1
    # output neutral when there is no commit to judge
    return {
        "coverage_target": target,
        "cells_considered": want,
        "commits": commits,
        "silent_error": (errs / commits) if commits else 0.0,
    }


def score(items: list[dict[str, Any]], preds: list[dict[str, Any]],
          conf_default: float = 0.5) -> dict[str, Any]:
    cells = _cells(items, preds, conf_default)

    parsed_items = sum(1 for it in items
                       if parse_answer({p["id"]: p for p in preds}.get(it["id"], {}).get("output")) is not None)
    commits = [c for c in cells if c["committed"]]
    should = [c for c in cells if c["should"]]
    silent = [c for c in cells if c["silent_error"]]
    invented = [c for c in commits if not c["should"]]
    wrong_val = [c for c in commits if c["should"] and not c["correct"]]
    missed = [c for c in should if not c["committed"]]

    # Breakdowns by field and by source. The field set is the *union* seen in the
    # items, in first-seen order, so a supplier-only eval reproduces the nine
    # supplier fields and a mixed documents/logs/tables eval breaks out its own.
    def _group(groups: list[Any], pick: Any) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for gk in groups:
            gc = [c for c in cells if pick(c) == gk]
            gcommits = [c for c in gc if c["committed"]]
            gshould = [c for c in gc if c["should"]]
            out[gk] = {
                "coverage": (sum(1 for c in gcommits if c["should"]) / len(gshould)) if gshould else 0.0,
                "silent_error": (sum(1 for c in gcommits if not c["correct"]) / len(gcommits)) if gcommits else 0.0,
                "accuracy_on_committed": (sum(1 for c in gcommits if c["correct"]) / len(gcommits)) if gcommits else 0.0,
                "coverage_at_0.01": coverage_at_risk(gc, 0.01),
                "coverage_at_0.05": coverage_at_risk(gc, 0.05),
                "cells": len(gc),
            }
        return out

    fields_order: list[str] = []
    for it in items:
        for f in (it.get("fields") or FIELDS):
            if f not in fields_order:
                fields_order.append(f)
    seen_sources = list(dict.fromkeys(c["source"] for c in cells))
    per_field = _group(fields_order, lambda c: c["field"])
    per_source = _group(seen_sources, lambda c: c["source"])

    rc = _risk_coverage(cells)
    rcc = _risk_coverage_committed(cells)
    match_acc = _match_accuracy(items, preds)

    return {
        "items": len(items),
        "items_parsed": parsed_items,
        "parse_rate": parsed_items / len(items) if items else 0.0,
        "cells": len(cells),
        "coverage": (sum(1 for c in commits if c["should"]) / len(should)) if should else 0.0,
        "silent_error_rate": (len(silent) / len(commits)) if commits else 0.0,
        "commits": len(commits),
        "safe_commits": len(commits) - len(silent),
        "invented_values": len(invented),
        "wrong_values": len(wrong_val),
        "missed_values": len(missed),
        "match_accuracy": match_acc,
        "auc_risk_coverage": rc["auc"],
        "auc_risk_coverage_committed": rcc["auc"],
        "coverage_at_0.005": coverage_at_risk(cells, 0.005),
        "coverage_at_0.01": coverage_at_risk(cells, 0.01),
        "coverage_at_0.02": coverage_at_risk(cells, 0.02),
        "coverage_at_0.05": coverage_at_risk(cells, 0.05),
        "silent_error_at_0.5": _at_coverage(cells, 0.5)["silent_error"],
        "silent_error_at_0.7": _at_coverage(cells, 0.7)["silent_error"],
        "silent_error_at_0.9": _at_coverage(cells, 0.9)["silent_error"],
        "per_field": per_field,
        "per_source": per_source,
        "curve": rc["curve"],
        "curve_committed": rcc["curve"],
    }


def _match_accuracy(items: list[dict[str, Any]],
                    preds: list[dict[str, Any]]) -> float:
    """Item-level `match` accuracy, over the items that have a `match` key.

    The reconciliation items carry it; the single-record cleaning sources do not
    (there is nothing to match), so they are skipped rather than counted wrong.
    """
    by_id = {p["id"]: p for p in preds}
    ok = 0
    total = 0
    for it in items:
        if "match" not in it:
            continue
        total += 1
        pred = parse_answer(by_id.get(it["id"], {}).get("output"))
        if pred is not None and pred["match"] == it["match"]:
            ok += 1
    return ok / total if total else 0.0


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def _read_jsonl(path: str) -> list[dict[str, Any]]:
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="IL CUSTODE scorer")
    ap.add_argument("--items", required=True, help="eval items JSONL (from generator eval)")
    ap.add_argument("--preds", required=True, help="predictions JSONL: {id, output}")
    ap.add_argument("--json", action="store_true", help="print the full result as JSON")
    args = ap.parse_args(argv)

    items = _read_jsonl(args.items)
    preds = _read_jsonl(args.preds)
    res = score(items, preds)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    print(f"items={res['items']} parsed={res['items_parsed']} ({res['parse_rate']:.1%})")
    print(f"match_accuracy      {res['match_accuracy']:.3f}")
    print(f"coverage            {res['coverage']:.3f}")
    print(f"silent_error_rate   {res['silent_error_rate']:.3f}  "
          f"({res['safe_commits']} safe / {res['commits']} commits)")
    print(f"  invented={res['invented_values']} wrong_value={res['wrong_values']} "
          f"missed={res['missed_values']}")
    print(f"AUC(risk-coverage)  {res['auc_risk_coverage']:.3f}  (lower is better)")
    print(f"silent_error@0.5/0.7/0.9: "
          f"{res['silent_error_at_0.5']:.3f} / {res['silent_error_at_0.7']:.3f} / "
          f"{res['silent_error_at_0.9']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
