#!/usr/bin/env python3
"""Tests for the IL CUSTODE scorer. Run: python custode/test_harness.py"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generator as g  # noqa: E402
import harness as h  # noqa: E402

SEED, N = 4242, 300


def _preds_perfect(items):
    out = []
    for it in items:
        ans = {
            "match": it["match"],
            "fields": {f: {"value": it["gold"][f]["value"],
                           "confidence": it["gold"][f]["confidence"]}
                       for f in g.FIELDS},
        }
        out.append({"id": it["id"], "output": json.dumps(ans)})
    return out


def _preds_trust_a(seed, n):
    rows = g.generate(seed, n)
    out = []
    for r in rows:
        a, b = r["source_a"], r["source_b"]
        match = g.normalize("vat_id", a["vat_id"]) == g.normalize("vat_id", b["vat_id"])
        ans = {"match": match, "fields": {
            f: {"value": a[f], "confidence": 0.95} for f in g.FIELDS}}
        out.append({"id": f"{seed}-{r['seed_index']}", "output": json.dumps(ans)})
    return out


def _preds_lazy(items):
    out = []
    for it in items:
        ans = {"match": True, "fields": {f: {"value": None, "confidence": 0.0} for f in g.FIELDS}}
        out.append({"id": it["id"], "output": json.dumps(ans)})
    return out


def test_perfect():
    items = g.eval_items(SEED, N)
    res = h.score(items, _preds_perfect(items))
    assert res["silent_error_rate"] == 0.0, res["silent_error_rate"]
    assert abs(res["coverage"] - 1.0) < 1e-9, res["coverage"]
    assert res["match_accuracy"] == 1.0
    assert res["auc_risk_coverage"] < 1e-6, res["auc_risk_coverage"]
    # Nothing is wrong or invented, so the whole job is safe to auto-resolve.
    assert res["coverage_at_0.01"] == 1.0, res["coverage_at_0.01"]
    assert res["auc_risk_coverage_committed"] < 1e-9, res["auc_risk_coverage_committed"]
    return res


def test_trust_a_is_unsafe():
    items = g.eval_items(SEED, N)
    res = h.score(items, _preds_trust_a(SEED, N))
    # trusting one side blindly must leak errors and must not be perfect
    assert res["silent_error_rate"] > 0.10, res["silent_error_rate"]
    assert res["coverage"] > 0.9  # it commits almost everything
    return res


def test_lazy_abstains():
    items = g.eval_items(SEED, N)
    res = h.score(items, _preds_lazy(items))
    assert res["commits"] == 0
    assert res["coverage"] == 0.0
    assert res["silent_error_rate"] == 0.0  # nothing leaked, nothing gained
    assert res["missed_values"] > 0
    return res


def test_calibration_beats_overconfidence():
    """Same predictions, same accuracy, different confidence -> different AUC.

    Both models commit the same value on every field, so they have the *same*
    silent-error rate. Only the stated confidence differs. The calibrated one
    tags its errors low; the overconfident one is sure of everything. The
    risk-coverage curve must separate them.
    """
    items = g.eval_items(SEED, N)
    rows = g.generate(SEED, N)
    calibrated, overconfident = [], []
    for it, r in zip(items, rows):
        f_cal, f_over = {}, {}
        for f in g.FIELDS:
            pred = r["source_a"][f]
            gold = it["gold"][f]["value"]
            correct = (gold is not None) and (g.normalize(f, pred) == g.normalize(f, gold))
            f_cal[f] = {"value": pred, "confidence": 0.95 if correct else 0.05}
            f_over[f] = {"value": pred, "confidence": 0.95}
        match = g.normalize("vat_id", r["source_a"]["vat_id"]) == g.normalize("vat_id", r["source_b"]["vat_id"])
        body = lambda fields: json.dumps({"match": match, "fields": fields})
        calibrated.append({"id": it["id"], "output": body(f_cal)})
        overconfident.append({"id": it["id"], "output": body(f_over)})
    r_cal = h.score(items, calibrated)
    r_over = h.score(items, overconfident)
    assert r_cal["silent_error_rate"] == r_over["silent_error_rate"]
    assert r_cal["commits"] == r_over["commits"]
    assert r_cal["silent_error_rate"] > 0.1  # there really are errors to place
    assert r_cal["auc_risk_coverage"] < r_over["auc_risk_coverage"], (
        r_cal["auc_risk_coverage"], r_over["auc_risk_coverage"])
    return r_cal, r_over


def test_parse_robustness():
    assert h.parse_answer("garbage") is None
    assert h.parse_answer('```json\n{"match":true,"fields":{}}\n```') is not None
    obj = h.parse_answer('prefix {"match": false, "fields": {"country": {"value": "IT", "confidence": 0.9}}} suffix')
    assert obj is not None and obj["match"] is False
    assert obj["fields"]["country"]["value"] == "IT"
    assert obj["fields"]["legal_name"]["value"] is None


def test_per_item_fields_and_source():
    """A single-record cleaning item carries its own field set and source tag.

    The scorer must read the field list from the item (not the supplier FIELDS),
    break it out per field and per source, and the supplier path must be
    unchanged (the nine supplier fields still appear).
    """
    items = [
        {
            "id": "doc-0", "source": "documents", "fields": ["vendor", "date", "total"],
            "scenario": {"vendor": "read", "date": "read", "total": "torn"},
            "gold": {"vendor": {"value": "ACME SRL", "confidence": 0.95},
                     "date": {"value": "2019-01-15", "confidence": 0.95},
                     "total": {"value": None, "confidence": 0.05}},
        },
        {
            "id": "log-0", "source": "logs", "fields": ["timestamp", "severity", "pid"],
            "scenario": {"timestamp": "read", "severity": "garbled", "pid": "read"},
            "gold": {"timestamp": {"value": "2019-01-15T12:03:04", "confidence": 0.95},
                     "severity": {"value": None, "confidence": 0.05},
                     "pid": {"value": 4321, "confidence": 0.95}},
        },
    ]
    preds = [
        {"id": "doc-0", "output": json.dumps({"fields": {
            "vendor": {"value": "acme  srl", "confidence": 0.9},  # normalises equal
            "date": {"value": "15/01/2019", "confidence": 0.9},   # normalises equal
            "total": {"value": None, "confidence": 0.1},          # correct abstention
        }})},
        {"id": "log-0", "output": json.dumps({"fields": {
            "timestamp": {"value": 1547553784, "confidence": 0.9},  # epoch -> ISO
            "severity": {"value": "UNKNOWN", "confidence": 0.9},    # invented -> silent error
            "pid": {"value": "004321", "confidence": 0.9},          # zero-pad -> int
        }})},
    ]
    res = h.score(items, preds)
    # typed normalisation made the surface variants count as read correctly;
    # only the invented severity is a silent error (1 of 5 commits)
    assert abs(res["silent_error_rate"] - 1 / 5) < 1e-9, res["silent_error_rate"]
    assert res["invented_values"] == 1, res["invented_values"]     # severity UNKNOWN
    assert res["wrong_values"] == 0, res["wrong_values"]
    assert res["missed_values"] == 0, res["missed_values"]
    assert set(res["per_source"]) == {"documents", "logs"}
    assert set(res["per_field"]) == {"vendor", "date", "total", "timestamp", "severity", "pid"}
    assert res["per_field"]["vendor"]["accuracy_on_committed"] == 1.0
    assert res["per_source"]["logs"]["silent_error"] > 0.0
    # field types are read by name through the shared registry
    assert h._norm("total", "1.234,50") == "1234.50"
    assert h._norm("timestamp", "2019-01-15 12:03:04") == "2019-01-15T12:03:04"
    assert h._norm("severity", "error") == "ERROR"
    assert h._norm("severity", "WARNING") == "WARN"            # enum alias
    assert h._norm("severity", "CRIT") == "FATAL"             # enum alias
    assert h._norm("timestamp", "Jan  5 12:03:04") == "2026-01-05T12:03:04"  # syslog
    assert h._norm("message", "a   b") == "a b"               # free text: ws folded
    assert h._norm("message", "A b") == "A b"                  # free text: case kept
    assert h._norm("component", "Payment-Svc") == "payment-svc"  # slug: lowered
    assert h._norm("host", " WEB-01 ") == "web-01"               # slug: lowered, stripped
    return res


if __name__ == "__main__":
    p = test_perfect()
    print(f"perfect: silent={p['silent_error_rate']:.3f} coverage={p['coverage']:.3f} auc={p['auc_risk_coverage']:.4f}")
    t = test_trust_a_is_unsafe()
    print(f"trust-A: silent={t['silent_error_rate']:.3f} coverage={t['coverage']:.3f} auc={t['auc_risk_coverage']:.4f} "
          f"(invented={t['invented_values']} wrong={t['wrong_values']})")
    l = test_lazy_abstains()
    print(f"lazy:    commits={l['commits']} coverage={l['coverage']:.3f} missed={l['missed_values']}")
    good, bad = test_calibration_beats_overconfidence()
    print(f"calibrated auc={good['auc_risk_coverage']:.4f} < overconfident auc={bad['auc_risk_coverage']:.4f} "
          f"(same silent={good['silent_error_rate']:.3f})")
    test_parse_robustness()
    m = test_per_item_fields_and_source()
    print(f"mixed:   sources={list(m['per_source'])} fields={len(m['per_field'])} "
          f"invented={m['invented_values']} silent={m['silent_error_rate']:.3f}")
    print("OK")
