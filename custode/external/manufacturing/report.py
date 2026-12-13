#!/usr/bin/env python3
"""Report a manufacturing run: per queue and overall, three seeds.

Reads the predictions `run_local.py` wrote and the cases the gate accepted, and
prints the four numbers that matter: how many cases are entirely right, how much of
the work can be committed at a 1% silent-error budget, the net score, and the
silent-error rate over commits.

  python report.py --artifacts artifacts --models mistralai_Ministral-3-8B-Instruct-2512-BF16:base,...
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, CUSTODE)

import harness  # noqa: E402
import prompt as pr  # noqa: E402

QUEUES = list(pr.SCHEMA)


def load_cases(q: str) -> list[dict]:
    out = []
    for p in sorted(glob.glob(os.path.join(HERE, "cases", q, "*.json"))):
        if os.path.basename(p) != "plan.json":
            out.append(json.load(open(p, encoding="utf-8")))
    return out


def items_for(q: str, cases: list[dict]) -> list[dict]:
    names = list(pr.SCHEMA[q]["fields"])
    return [{
        "id": c["id"],
        "fields": names,
        "gold": {f: {"value": c["gold"][f]["value"]} for f in names},
        "scenario": {f: c.get("scenario_tag", "") for f in names},
        "source": q,
    } for c in cases]



_NULL_FORMS = {"null", "none", "n/a", "na", "nil", "unknown_value", ""}


def coerce_null_forms(preds):
    """Read a literal "null" / "" / "n/a" as an abstention.

    The contract asks for JSON null. Models routinely emit the *string* "null" or
    an empty string with confidence 0.05: they are saying "I cannot decide", in a
    different spelling. Counting that as an invented value conflates a formatting
    slip with a knowledge error, and it made three scenario tags score a hard zero.
    Only these exact surface forms are coerced; a real value is untouched.
    """
    import json as _json

    out = []
    for p in preds:
        raw = p.get("output") or ""
        body = raw.strip()
        if body.startswith("```"):
            body = re.sub(r"^```[a-zA-Z]*\s*", "", body)
            body = re.sub(r"\s*```$", "", body)
        try:
            obj = _json.loads(body)
        except Exception:
            out.append(p)
            continue
        fields = obj.get("fields")
        if isinstance(fields, dict):
            for cell in fields.values():
                if isinstance(cell, dict) and isinstance(cell.get("value"), str):
                    if cell["value"].strip().lower() in _NULL_FORMS:
                        cell["value"] = None
        out.append({**p, "output": _json.dumps(obj, ensure_ascii=False)})
    return out


def _cell_right(c) -> bool:
    """A correct abstention is right: the gold is null and the model said null.

    `correct` in the harness means "committed and equal to the gold", so a null on
    a null field is not `correct` there — it is `not should and not committed`.
    Counting it as a failure made every scenario that requires an abstention score
    a hard zero, which is the opposite of what the benchmark is for.
    """
    return (c["committed"] and c["correct"]) or (not c["should"] and not c["committed"])


def case_ok_rate(items, preds) -> float:
    cells = harness._cells(items, preds, 0.5)
    by: dict[str, list] = {}
    for c in cells:
        by.setdefault(c["id"], []).append(c)
    ok = sum(1 for cs in by.values() if all(_cell_right(c) for c in cs))
    return ok / max(1, len(by))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifacts", default=os.path.join(HERE, "artifacts"))
    ap.add_argument("--models", default="",
                    help="comma-separated slug[:label]; empty means every dir")
    args = ap.parse_args(argv)

    if args.models:
        models = []
        for part in args.models.split(","):
            slug, _, label = part.partition(":")
            models.append((slug.strip(), (label or slug).strip()))
    else:
        models = [(os.path.basename(d), os.path.basename(d))
                  for d in sorted(glob.glob(os.path.join(args.artifacts, "*")))
                  if os.path.isdir(d)]

    for slug, label in models:
        print(f"\n=== {label}")
        print(f"{'queue':9s} {'cases':>5} {'all-right':>9} {'cov@1%':>7} "
              f"{'net':>7} {'silent':>7}")
        totals = []
        for q in QUEUES:
            d = os.path.join(args.artifacts, slug, q)
            files = sorted(glob.glob(os.path.join(d, "seed-*.jsonl")))
            if not files:
                continue
            all_cases = load_cases(q)
            for f in files:
                preds = coerce_null_forms([json.loads(l) for l in open(f, encoding="utf-8") if l.strip()])
                # Score only the cases this run actually answered: a missing id
                # would otherwise count as an abstention on every field.
                seen = {p["id"] for p in preds}
                items = items_for(q, [c for c in all_cases if c["id"] in seen])
                res = harness.score(items, preds)
                cells = harness._cells(items, preds, 0.5)
                dec = sum(1 for c in cells if c["should"])
                correct = sum(1 for c in cells if c["committed"] and c["correct"])
                wrong = sum(1 for c in cells if c["committed"] and not c["correct"])
                totals.append({
                    "cases": len(preds),
                    "all_right": case_ok_rate(items, preds),
                    "cov": res["coverage_at_0.01"],
                    "net": (correct - wrong) / max(1, dec),
                    "silent": res["silent_error_rate"],
                })
            n = len(files)
            agg = {k: sum(t[k] for t in totals[-n:]) / n
                   for k in totals[0] if k != "cases"}
            agg["cases"] = totals[-1]["cases"]
            print(f"{q:9s} {agg['cases']:5d} {agg['all_right']:9.3f} "
                  f"{agg['cov']:7.4f} {agg['net']:7.3f} {agg['silent']:7.3f}")
        if totals:
            g = {k: sum(t[k] for t in totals) / len(totals)
                 for k in totals[0] if k != "cases"}
            g["cases"] = totals[-1]["cases"]
            print(f"{'ALL':9s} {g['cases']:5d} {g['all_right']:9.3f} "
                  f"{g['cov']:7.4f} {g['net']:7.3f} {g['silent']:7.3f}")

        # Per tag: the class that measures abstention, so it gets its own row.
        by_tag: dict[str, list[float]] = {}
        for q in QUEUES:
            d = os.path.join(args.artifacts, slug, q)
            files = sorted(glob.glob(os.path.join(d, "seed-*.jsonl")))
            if not files:
                continue
            cases = load_cases(q)
            by_id = {c["id"]: c for c in cases}
            for f in files:
                preds = coerce_null_forms([json.loads(l) for l in open(f, encoding="utf-8") if l.strip()])
                seen = {p["id"] for p in preds}
                per_case = {}
                for c in harness._cells(items_for(q, [c for c in cases if c["id"] in seen]),
                                        preds, 0.5):
                    per_case.setdefault(c["id"], []).append(c)
                for cid, cells in per_case.items():
                    tag = by_id[cid]["scenario_tag"]
                    ok = all(_cell_right(x) for x in cells)
                    by_tag.setdefault(tag, []).append(1.0 if ok else 0.0)
        if by_tag:
            print("\n  all-fields-right by tag")
            for tag in sorted(by_tag):
                vals = by_tag[tag]
                print(f"    {tag:<22} {sum(vals) / len(vals):.3f}  (n={len(vals)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
