"""Abstention anatomy, recomputed from the saved predictions.

For every (model, queue, seed) and every (case, field) cell:
  should   = gold has a value
  commit   = the model returned a value
  invented = commit and not should          (it should have abstained)
  wrong    = commit, should, value differs
  missed   = not commit and should          (over-cautious)
  right_null = not commit and not should    (correct abstention)
"""
import glob
import json
import os
import sys

CUSTODE = r"C:\Users\franc\WHCIRCLE\halo-private\custode"
CRIT = os.path.join(CUSTODE, "external", "critical")
sys.path.insert(0, CUSTODE)
import fields as fld
import harness

ROOT = os.path.join(CUSTODE, "artifacts", "critical")
MODELS = [
    ("massaindustries_archivist-ministral3-8b", "Archivist"),
    ("mistralai_Ministral-3-8B-Instruct-2512-BF16", "base 8B"),
    ("regolo__deepseek-v4.1-flash", "DeepSeek"),
]
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]

cases = {}
for q in QUEUES:
    cases[q] = {c["id"]: c for c in
                (json.loads(l) for l in open(os.path.join(CRIT, q, "accepted.jsonl"), encoding="utf-8"))}

def tally(model_slug, queue):
    t = dict(cells=0, should=0, nulls=0, commit=0, commit_should=0,
             invented=0, wrong=0, missed=0, right_null=0)
    files = glob.glob(os.path.join(ROOT, model_slug, queue, "seed-*.jsonl"))
    for p in files:
        preds = {r["id"]: r for r in (json.loads(l) for l in open(p, encoding="utf-8"))}
        for cid, c in cases[queue].items():
            pred = preds.get(cid)
            ans = harness.parse_answer(pred["output"]) if pred else None
            for f, cell in c["gold"].items():
                gold = cell["value"]
                got = (ans or {}).get("fields", {}).get(f) or {}
                v = got.get("value")
                committed = v is not None
                should = gold is not None
                t["cells"] += 1
                if should:
                    t["should"] += 1
                else:
                    t["nulls"] += 1
                if committed:
                    t["commit"] += 1
                    if should:
                        t["commit_should"] += 1
                        if fld.normalize(f, v) != fld.normalize(f, gold):
                            t["wrong"] += 1
                    else:
                        t["invented"] += 1
                elif should:
                    t["missed"] += 1
                else:
                    t["right_null"] += 1
    return t

print("=== TOTALE: 300 casi x 3 seed ===")
print("%-10s %9s %10s %11s %10s %11s" %
      ("model", "commit%", "right/commit", "invented%", "missing%", "null recall"))
store = {}
for slug, name in MODELS:
    agg = dict(cells=0, should=0, nulls=0, commit=0, commit_should=0,
               invented=0, wrong=0, missed=0, right_null=0)
    per_q = {}
    for q in QUEUES:
        t = tally(slug, q)
        per_q[q] = t
        for k in agg:
            agg[k] += t[k]
    store[name] = (agg, per_q)
    print("%-10s %8.1f%% %10.3f %10.1f%% %9.1f%% %11.3f" % (
        name,
        100 * agg["commit"] / agg["cells"],
        (agg["commit_should"] - agg["wrong"]) / agg["commit"] if agg["commit"] else 0,
        100 * agg["invented"] / agg["cells"],
        100 * agg["missed"] / agg["cells"],
        agg["right_null"] / agg["nulls"] if agg["nulls"] else 0))

print()
print("=== per coda: right/commit  (invented% / missing%) ===")
for name, (_, per_q) in store.items():
    row = []
    for q in QUEUES:
        t = per_q[q]
        ok = (t["commit_should"] - t["wrong"]) / t["commit"] if t["commit"] else 0
        row.append("%s %.3f (%2.0f/%2.0f)" % (q[:4], ok,
                   100 * t["invented"] / t["cells"], 100 * t["missed"] / t["cells"]))
    print("%-10s %s" % (name, "  ".join(row)))

json.dump({k: v[0] for k, v in store.items()}, open("abstain_out.json", "w"), indent=1)
