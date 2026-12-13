"""Net extraction score, two readings.

  A (as asked)  correct +1, wrong commit -1, abstention 0
                -> a document that produced no JSON is scored 0, like a
                   deliberate declination.

  B (crash-aware) same, but a cell inside an unparseable document scores -1,
                because "the model returned nothing usable" is not a decision.
"""
import collections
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
    ("massaindustries_archivist-ministral3-8b-v7", "Archivist v7"),
    ("massaindustries_archivist-ministral3-8b-v7b", "Archivist v7b"),
    ("mistralai_Ministral-3-8B-Instruct-2512-BF16", "base 8B"),
    ("regolo__deepseek-v4.1-flash", "DeepSeek"),
]
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]

cases = {}
for q in QUEUES:
    cases[q] = {c["id"]: c for c in
                (json.loads(l) for l in open(os.path.join(CRIT, q, "accepted.jsonl"), encoding="utf-8"))}


def tally(slug, queue):
    t = collections.Counter()
    for p in glob.glob(os.path.join(ROOT, slug, queue, "seed-*.jsonl")):
        preds = {r["id"]: r for r in (json.loads(l) for l in open(p, encoding="utf-8"))}
        for cid, c in cases[queue].items():
            ans = harness.parse_answer(preds.get(cid, {}).get("output"))
            parsed = ans is not None
            for f, cell in c["gold"].items():
                gold = cell["value"]
                t["cells"] += 1
                if gold is not None:
                    t["decidable"] += 1
                if not parsed:
                    t["crash"] += 1
                    continue
                got = ans["fields"].get(f) or {}
                v = got.get("value")
                if v is None:
                    t["abstain"] += 1
                    continue
                if gold is not None and fld.normalize(f, v) == fld.normalize(f, gold):
                    t["correct"] += 1
                else:
                    t["wrong"] += 1
    return t


print("%-10s %7s %7s %7s %7s %9s %8s %9s %8s" %
      ("model", "corr", "wrong", "abst", "crash", "A score", "A %", "B score", "B %"))
store = {}
for slug, name in MODELS:
    agg = collections.Counter()
    per_q = {}
    for q in QUEUES:
        t = tally(slug, q)
        per_q[q] = t
        agg.update(t)
    store[name] = per_q
    a = agg["correct"] - agg["wrong"]
    b = a - agg["crash"]
    print("%-10s %7d %7d %7d %7d %9d %7.1f%% %9d %7.1f%%" %
          (name, agg["correct"], agg["wrong"], agg["abstain"], agg["crash"],
           a, 100 * a / agg["decidable"], b, 100 * b / agg["decidable"]))

print()
print("=== A / B per coda, come percentuale del tetto ===")
for name, per_q in store.items():
    row = []
    for q in QUEUES:
        t = per_q[q]
        a = t["correct"] - t["wrong"]
        b = a - t["crash"]
        row.append("%s %3.0f/%3.0f" % (q[:4], 100 * a / t["decidable"], 100 * b / t["decidable"]))
    print("%-10s %s" % (name, "  ".join(row)))
