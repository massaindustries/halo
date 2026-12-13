"""One markdown table per view, for the writeup: models x queues, models x tags.

Reads the prediction directories and the accepted cases, scores every seed, and
prints exactly the tables the report needs, so no number is typed by hand.

  python mfg_table.py --run <dir with one subdir per model>
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, CUSTODE)

import harness  # noqa: E402
import prompt as pr  # noqa: E402

QUEUES = list(pr.SCHEMA)


def load_cases(q):
    return [json.load(open(p, encoding="utf-8"))
            for p in sorted(glob.glob(os.path.join(HERE, "cases", q, "*.json")))
            if os.path.basename(p) != "plan.json"]


def items_for(q, cases):
    names = list(pr.SCHEMA[q]["fields"])
    return [{"id": c["id"], "fields": names,
             "gold": {f: {"value": c["gold"][f]["value"]} for f in names},
             "scenario": {f: c["scenario_tag"] for f in names}, "source": q}
            for c in cases]


def all_right(items, preds):
    cells = harness._cells(items, preds, 0.5)
    by = {}
    for c in cells:
        by.setdefault(c["id"], []).append(c)
    return sum(1 for cs in by.values()
               if all((x["committed"] and x["correct"]) or (not x["should"] and not x["committed"])
                      for x in cs)) / max(1, len(by))


def metrics(slug_dir, q, cases_by_q):
    cov, net, silent, right, n = [], [], [], [], 0
    for f in sorted(glob.glob(os.path.join(slug_dir, q, "seed-*.jsonl"))):
        preds = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
        seen = {p["id"] for p in preds}
        items = items_for(q, [c for c in cases_by_q[q] if c["id"] in seen])
        res = harness.score(items, preds)
        cells = harness._cells(items, preds, 0.5)
        dec = sum(1 for c in cells if c["should"])
        correct = sum(1 for c in cells if c["committed"] and c["correct"])
        wrong = sum(1 for c in cells if c["committed"] and not c["correct"])
        cov.append(res["coverage_at_0.01"])
        silent.append(res["silent_error_rate"])
        net.append((correct - wrong) / max(1, dec))
        right.append(all_right(items, preds))
        n = len(items)
    m = lambda xs: sum(xs) / len(xs) if xs else 0.0
    return {"cases": n, "right": m(right), "cov": m(cov), "net": m(net), "silent": m(silent)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--models", default="")
    args = ap.parse_args(argv)
    cases = {q: load_cases(q) for q in QUEUES}

    if args.models:
        models = [(s.split(":")[0], s.split(":")[1]) for s in args.models.split(",")]
    else:
        models = [(os.path.basename(d), os.path.basename(d))
                  for d in sorted(glob.glob(os.path.join(args.run, "*"))) if os.path.isdir(d)]

    rows = {}
    for slug, label in models:
        d = os.path.join(args.run, slug)
        rows[label] = {q: metrics(d, q, cases) for q in QUEUES}
        rows[label]["ALL"] = metrics(d, "ALL", cases) if False else {
            k: (sum(rows[label][q][k] for q in QUEUES if rows[label][q]["cases"]) /
                max(1, sum(1 for q in QUEUES if rows[label][q]["cases"])))
            for k in ("right", "cov", "net", "silent")}
        rows[label]["ALL"]["cases"] = sum(rows[label][q]["cases"] for q in QUEUES)

    print("| queue | " + " | ".join(f"{lab} (all-right / cov@1%)" for _, lab in models) + " |")
    print("| --- |" + " --- |" * len(models))
    for q in QUEUES + ["ALL"]:
        cells = []
        for _, lab in models:
            r = rows[lab][q]
            cells.append(f"{r['right']:.3f} / {r['cov']:.4f}")
        print(f"| {q} | " + " | ".join(cells) + " |")

    print("\n| model | cases | all-right | cov@1% | net | silent |")
    print("| --- | --- | --- | --- | --- | --- |")
    for _, lab in models:
        r = rows[lab]["ALL"]
        print(f"| {lab} | {r['cases']} | {r['right']:.3f} | {r['cov']:.4f} | "
              f"{r['net']:.3f} | {r['silent']:.4f} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
