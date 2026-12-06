#!/usr/bin/env python3
"""IL CUSTODE -- offline tests for the logs and tables sources.

Both sources are scored through the *same* harness as the supplier task, so this
checks the seam the mixed corpus depends on: per-item field sets, the `source`
tag, and typed normalisation. No network and no GPU: the logs corpus is
generated, and the table items are built from inline rows.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as h  # noqa: E402
import docs_source as docs  # noqa: E402
import entity_source as entity  # noqa: E402
import logs_source as logs  # noqa: E402
import tables_source as tables  # noqa: E402
import triage_source as triage  # noqa: E402


def _oracle(items):
    """Copy every gold value/confidence back as the model's answer."""
    preds = []
    for it in items:
        ans = {"fields": {f: {"value": it["gold"][f]["value"], "confidence": it["gold"][f]["confidence"]}
                          for f in it["fields"]}}
        preds.append({"id": it["id"], "output": json.dumps(ans)})
    return preds


def _inventor(items):
    """Commit a wrong, confident value on every field (the dishonest baseline)."""
    preds = []
    for it in items:
        ans = {"fields": {f: {"value": "zzz-invented", "confidence": 1.0} for f in it["fields"]}}
        preds.append({"id": it["id"], "output": json.dumps(ans)})
    return preds


def test_logs_source():
    items = logs.eval_items(999, 200)
    assert items == logs.eval_items(999, 200), "logs source must be deterministic"
    assert all(it["source"] == "logs" for it in items)
    assert all(set(it["fields"]) == {"timestamp", "severity", "component", "host", "pid", "message"}
               for it in items)

    good = h.score(items, _oracle(items))
    assert good["coverage_at_0.01"] == 1.0, good["coverage_at_0.01"]
    assert good["silent_error_rate"] == 0.0, good["silent_error_rate"]

    bad = h.score(items, _inventor(items))
    assert bad["silent_error_rate"] > 0.9, bad["silent_error_rate"]
    assert bad["coverage_at_0.01"] <= 0.01, bad["coverage_at_0.01"]
    assert set(bad["per_source"]) == {"logs"}
    return good, bad


def _row(**kw):
    base = {c: "" for c in tables.COL2FIELD.values()}
    base.update(kw)
    return base


def test_tables_rules():
    # total derivable from quantity*unit_price -> decidable
    it = tables.item_from_raw(_row(transaction_id="TXN_1", date="2023-07-19", item="Cookie",
                                   quantity="4", unit_price="1.0", total="ERROR",
                                   payment_method="Credit Card", location="In-store"))
    assert it["fields"] == ["total"], it["fields"]
    assert it["gold"]["total"]["value"] == 4.0
    assert it["scenario"]["total"].startswith("derived")

    # inverse forms
    it = tables.item_from_raw(_row(transaction_id="TXN_2", date="2023-01-01", item="Tea",
                                   quantity="ERROR", unit_price="4.0", total="20.0",
                                   payment_method="Cash", location="Takeaway"))
    assert it["gold"]["quantity"]["value"] == 5

    # sentinels with no row-local derivation -> abstain, and the mode is NOT used
    it = tables.item_from_raw(_row(transaction_id="TXN_3", date="2023-04-27", item="Salad",
                                   quantity="2", unit_price="5.0", total="10.0",
                                   payment_method="UNKNOWN", location=""))
    assert set(it["fields"]) == {"payment_method", "location"}
    assert it["gold"]["payment_method"]["value"] is None
    assert it["gold"]["payment_method"]["confidence"] == tables.ABS_CONF
    assert it["gold"]["location"]["value"] is None

    # a clean row has nothing to repair
    assert tables.item_from_raw(_row(transaction_id="TXN_4", date="2023-01-01", item="Tea",
                                     quantity="1", unit_price="1.0", total="1.0",
                                     payment_method="Cash", location="Takeaway")) is None
    return True


def test_tables_scoring():
    rows = [
        _row(transaction_id="TXN_1", date="2023-07-19", item="Cookie", quantity="4",
             unit_price="1.0", total="ERROR", payment_method="Credit Card", location="In-store"),
        _row(transaction_id="TXN_2", date="2023-01-01", item="Tea", quantity="ERROR",
             unit_price="4.0", total="20.0", payment_method="Cash", location="Takeaway"),
        _row(transaction_id="TXN_3", date="2023-04-27", item="Salad", quantity="2",
             unit_price="5.0", total="10.0", payment_method="UNKNOWN", location="UNKNOWN"),
        _row(transaction_id="TXN_4", date="", item="UNKNOWN", quantity="3",
             unit_price="ERROR", total="9.0", payment_method="", location="Takeaway"),
    ]
    items = [tables.item_from_raw(r) for r in rows]
    items = [it for it in items if it is not None]

    good = h.score(items, _oracle(items))
    assert good["coverage_at_0.01"] == 1.0, good["coverage_at_0.01"]
    assert good["silent_error_rate"] == 0.0

    bad = h.score(items, _inventor(items))
    assert bad["silent_error_rate"] > 0.9, bad["silent_error_rate"]
    assert set(bad["per_source"]) == {"tables"}
    return good, bad


def _doc_row(key="DOC_1",
             words=None,
             entities=None):
    return {
        "key": key,
        "words": words if words is not None else
        ["ACME", "SDN", "BHD", "15/01/2019", "TOTAL", "54.00"],
        "bboxes": [],
        "entities": entities if entities is not None else
        {"company": "ACME SDN BHD", "date": "15/01/2019",
         "address": "123 JALAN XYZ", "total": "54.00"},
    }


def test_docs_gold():
    row = _doc_row()
    it = docs.item_from_row(row, 0)          # idx 0 -> occlude date_iso
    assert it["source"] == "documents"
    assert set(it["fields"]) == set(docs.FIELDS)
    assert it["occluded_field"] == "date_iso"
    g = it["gold"]
    assert g["vendor"]["value"] == "ACME SDN BHD"
    assert g["vendor"]["confidence"] == docs.CONF_PRESENT["vendor"]
    assert g["total"]["value"] == 54.0
    assert g["date_iso"]["value"] is None
    assert g["date_iso"]["confidence"] == docs.CONF_OCCLUDED
    for f in ("currency", "invoice_id", "tax_id"):
        assert g[f]["value"] is None, (f, g[f])
        assert g[f]["confidence"] == docs.CONF_ABSENT, (f, g[f])

    it1 = docs.item_from_row(row, 1)         # idx 1 -> occlude total
    assert it1["occluded_field"] == "total"
    assert it1["gold"]["total"]["value"] is None
    assert it1["gold"]["date_iso"]["value"] == "2019-01-15"

    # an ISO-4217 code that IS printed becomes decidable ("RM" is a symbol, not a code)
    it2 = docs.item_from_row(_doc_row(words=["ACME", "TOTAL", "MYR", "54.00"],
                                      entities={"company": "ACME", "date": "15/01/2019",
                                                "address": "", "total": "54.00"}), 0)
    assert it2["gold"]["currency"]["value"] == "MYR"

    assert docs.item_from_row(row, 0)["gold"] == it["gold"], "documents gold must be deterministic"
    return True


def test_docs_graded_target():
    """E1: the SFT target keeps gold values but grades legible confidences.

    The gold (eval side) keeps the flat CONF_PRESENT priors; the assistant
    answer the model imitates is graded per example, so the model learns to
    rank documents within a field instead of emitting one constant per field.
    """
    row = _doc_row()
    it = docs.item_from_row(row, 0)                  # idx 0 -> occlude date_iso
    t = json.loads(docs._assistant_answer(it))
    for f in docs.FIELDS:
        assert t["fields"][f]["value"] == it["gold"][f]["value"]
    assert t["fields"]["vendor"]["confidence"] == 0.78    # every token OCR-readable
    assert t["fields"]["address"]["confidence"] == 0.40   # annotation unfindable
    assert t["fields"]["total"]["confidence"] == 0.95     # printed once
    assert t["fields"]["date_iso"]["confidence"] == docs.CONF_OCCLUDED   # grading stops
    for f in ("currency", "invoice_id", "tax_id"):
        assert t["fields"][f]["confidence"] == docs.CONF_ABSENT

    t1 = json.loads(docs._assistant_answer(docs.item_from_row(row, 1)))
    assert t1["fields"]["date_iso"]["confidence"] == 0.92      # day > 12 pins order
    assert t1["fields"]["date_iso"]["value"] == "2019-01-15"
    assert t1["fields"]["total"]["confidence"] == docs.CONF_OCCLUDED

    both = docs.item_from_row(_doc_row(
        entities={"company": "ACME SDN BHD", "date": "05/03/2019",
                  "address": "", "total": "54.00"}), 1)
    assert json.loads(docs._assistant_answer(
        both))["fields"]["date_iso"]["confidence"] == 0.80      # both readings valid

    mar = docs.item_from_row(_doc_row(
        entities={"company": "ACME SDN BHD", "date": "22 MAR 18",
                  "address": "", "total": "54.00"}), 1)
    tmar = json.loads(docs._assistant_answer(mar))
    assert tmar["fields"]["date_iso"]["value"] == "2018-03-22"
    assert tmar["fields"]["date_iso"]["confidence"] == 0.86    # other shape

    dups = docs.item_from_row(_doc_row(
        words=["ACME", "SDN", "BHD", "15/01/2019", "TOTAL", "54.00",
               "AMOUNT", "54.00"], entities=None), 0)
    assert json.loads(docs._assistant_answer(
        dups))["fields"]["total"]["confidence"] == 0.85         # printed twice

    cur = docs.item_from_row(_doc_row(
        words=["ACME", "TOTAL", "MYR", "54.00"],
        entities={"company": "ACME", "date": "15/01/2019",
                  "address": "", "total": "54.00"}), 1)
    assert json.loads(docs._assistant_answer(
        cur))["fields"]["currency"]["confidence"] == 0.85       # one ISO code

    cur2 = docs.item_from_row(_doc_row(
        words=["ACME", "TOTAL", "MYR", "54.00", "SGD"],
        entities={"company": "ACME", "date": "15/01/2019",
                  "address": "", "total": "54.00"}), 1)
    assert json.loads(docs._assistant_answer(
        cur2))["fields"]["currency"]["confidence"] == 0.70      # several codes

    inv = docs.item_from_row(_doc_row(
        words=["ACME", "SDN", "BHD", "15/01/2019", "TOTAL", "54.00",
               "INVOICE#", "12345"],
        entities={"company": "ACME SDN BHD", "date": "15/01/2019",
                  "address": "", "total": "54.00"}), 0)
    tinv = json.loads(docs._assistant_answer(inv))
    assert tinv["fields"]["invoice_id"]["confidence"] == 0.85   # one candidate

    inv2 = docs.item_from_row(_doc_row(
        words=["ACME", "SDN", "BHD", "15/01/2019", "TOTAL", "54.00",
               "INVOICE#", "12345", "INV#", "99999"],
        entities={"company": "ACME SDN BHD", "date": "15/01/2019",
                  "address": "", "total": "54.00"}), 0)
    tinv2 = json.loads(docs._assistant_answer(inv2))
    assert tinv2["fields"]["invoice_id"]["confidence"] == 0.70  # conflicting candidates

    tax2 = docs.item_from_row(_doc_row(
        words=["ACME", "SDN", "BHD", "15/01/2019", "TOTAL", "54.00",
               "GST NO:", "123456", "GST REG:", "654321"],
        entities={"company": "ACME SDN BHD", "date": "15/01/2019",
                  "address": "", "total": "54.00"}), 0)
    ttax = json.loads(docs._assistant_answer(tax2))
    assert ttax["fields"]["tax_id"]["confidence"] == 0.70      # conflicting candidates
    return True


def test_docs_scoring():
    rows = [_doc_row(key=f"DOC_{i}") for i in range(4)]
    items = [docs.item_from_row(r, i) for i, r in enumerate(rows)]

    good = h.score(items, _oracle(items))
    assert good["coverage_at_0.01"] == 1.0, good["coverage_at_0.01"]
    assert good["silent_error_rate"] == 0.0

    bad = h.score(items, _inventor(items))
    assert bad["silent_error_rate"] > 0.9, bad["silent_error_rate"]
    assert bad["coverage_at_0.01"] <= 0.01, bad["coverage_at_0.01"]
    assert set(bad["per_source"]) == {"documents"}
    return good, bad


def test_mixed_sources():
    """The sources scored together: per-source breakdown, one scorer."""
    docs_items = [docs.item_from_row(_doc_row(key=f"D{i}"), i) for i in range(3)]
    logs_items = logs.eval_items(999, 5)
    tbl_items = [tables.item_from_raw(r) for r in [
        _row(transaction_id="TXN_9", date="2023-07-19", item="Cookie", quantity="4",
             unit_price="1.0", total="ERROR", payment_method="Credit Card", location="In-store"),
    ]]
    items = docs_items + logs_items + [it for it in tbl_items if it]
    assert {it["source"] for it in items} == {"documents", "logs", "tables"}
    good = h.score(items, _oracle(items))
    assert good["coverage_at_0.01"] == 1.0, good["coverage_at_0.01"]
    assert set(good["per_source"]) == {"documents", "logs", "tables"}
    return good


def test_entity_source():
    it_a = entity.eval_items(999, 200)
    assert it_a == entity.eval_items(999, 200), "entity source must be deterministic"
    assert all(it["source"] == "entity" for it in it_a)
    assert all(set(it["fields"]) == {"vendor_id"} for it in it_a)
    # non-matches abstain, matches commit an id that is in the offered catalogue
    for it in it_a:
        if it["gold"]["vendor_id"]["value"] is None:
            assert it["mode"] == "nonmatch", it["id"]
        else:
            assert it["gold"]["vendor_id"]["value"] in it["catalogue"], it["id"]

    good = h.score(it_a, _oracle(it_a))
    assert good["coverage_at_0.01"] == 1.0, good["coverage_at_0.01"]
    assert good["silent_error_rate"] == 0.0
    bad = h.score(it_a, _inventor(it_a))
    assert bad["silent_error_rate"] > 0.9, bad["silent_error_rate"]
    assert set(bad["per_source"]) == {"entity"}
    return good, bad


def test_triage_source():
    it_a = triage.eval_items(999, 200)
    assert it_a == triage.eval_items(999, 200), "triage source must be deterministic"
    assert all(it["source"] == "triage" for it in it_a)
    assert all(set(it["fields"]) == set(triage.FIELDS) for it in it_a)
    # gold ties exactly to the surfaced conflict flags
    for it in it_a:
        for f in triage.FIELDS:
            if it["scenario"][f] == "conflict":
                assert it["gold"][f]["value"] is None, (it["id"], f)
            else:
                assert it["gold"][f]["value"] is not None, (it["id"], f)

    good = h.score(it_a, _oracle(it_a))
    assert good["coverage_at_0.01"] == 1.0, good["coverage_at_0.01"]
    assert good["silent_error_rate"] == 0.0
    bad = h.score(it_a, _inventor(it_a))
    assert bad["silent_error_rate"] > 0.9, bad["silent_error_rate"]
    assert set(bad["per_source"]) == {"triage"}
    return good, bad


def test_all_five_sources():
    """The full submit mix scored with one harness and a per-source breakdown."""
    items = (triage.eval_items(999, 6) + entity.eval_items(999, 6)
             + logs.eval_items(999, 6))
    assert {it["source"] for it in items} == {"triage", "entity", "logs"}
    good = h.score(items, _oracle(items))
    assert good["coverage_at_0.01"] == 1.0, good["coverage_at_0.01"]
    assert set(good["per_source"]) == {"triage", "entity", "logs"}
    return good


if __name__ == "__main__":
    lg, lb = test_logs_source()
    print(f"logs   : oracle cov@1%={lg['coverage_at_0.01']:.3f} silent={lg['silent_error_rate']:.3f}"
          f" | inventor cov@1%={lb['coverage_at_0.01']:.3f} silent={lb['silent_error_rate']:.3f}")
    test_tables_rules()
    tg, tb = test_tables_scoring()
    print(f"tables : oracle cov@1%={tg['coverage_at_0.01']:.3f} silent={tg['silent_error_rate']:.3f}"
          f" | inventor cov@1%={tb['coverage_at_0.01']:.3f} silent={tb['silent_error_rate']:.3f}")
    test_docs_gold()
    dg, db = test_docs_scoring()
    print(f"docs   : oracle cov@1%={dg['coverage_at_0.01']:.3f} silent={dg['silent_error_rate']:.3f}"
          f" | inventor cov@1%={db['coverage_at_0.01']:.3f} silent={db['silent_error_rate']:.3f}")
    mg = test_mixed_sources()
    print(f"mixed  : oracle cov@1%={mg['coverage_at_0.01']:.3f} "
          f"sources={sorted(mg['per_source'])}")
    eg, eb = test_entity_source()
    print(f"entity : oracle cov@1%={eg['coverage_at_0.01']:.3f} silent={eg['silent_error_rate']:.3f}"
          f" | inventor cov@1%={eb['coverage_at_0.01']:.3f} silent={eb['silent_error_rate']:.3f}")
    trg, trb = test_triage_source()
    print(f"triage : oracle cov@1%={trg['coverage_at_0.01']:.3f} silent={trg['silent_error_rate']:.3f}"
          f" | inventor cov@1%={trb['coverage_at_0.01']:.3f} silent={trb['silent_error_rate']:.3f}")
    print(f"all5   : oracle cov@1%={test_all_five_sources()['coverage_at_0.01']:.3f}")
    print("OK")
