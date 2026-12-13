"""Net extraction score: correct commit +1, wrong commit -1, abstention 0.

Over-abstention (abstaining where a value existed) is neutral by design: the
question is what the model can be trusted to *say*, not how often it speaks.

  correct  = committed and equal to the gold
  wrong    = committed and (different value, or a value where the gold is null)
  abstain  = not committed, whatever the gold
  score    = correct - wrong
  ceiling  = number of decidable cells (every decidable cell committed correctly,
             every null correctly left alone)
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
            for f, cell in c["gold"].items():
                gold = cell["value"]
                got = (ans or {}).get("fields", {}).get(f) or {}
                v = got.get("value")
                t["cells"] += 1
                if gold is not None:
                    t["decidable"] += 1
                if v is None:
                    t["abstain"] += 1
                    if gold is not None:
                        t["abstain_on_value"] += 1
                    continue
                if gold is not None and fld.normalize(f, v) == fld.normalize(f, gold):
                    t["correct"] += 1
                else:
                    t["wrong"] += 1
    return t


print("%-10s %8s %8s %8s %9s %9s %9s" %
      ("model", "correct", "wrong", "abstain", "score", "ceiling", "score%"))
grand = {}
for slug, name in MODELS:
    agg = collections.Counter()
    per_q = {}
    for q in QUEUES:
        t = tally(slug, q)
        per_q[q] = t
        agg.update(t)
    grand[name] = (agg, per_q)
    sc = agg["correct"] - agg["wrong"]
    print("%-10s %8d %8d %8d %9d %9d %8.1f%%" %
          (name, agg["correct"], agg["wrong"], agg["abstain"], sc,
           agg["decidable"], 100 * sc / agg["decidable"]))

print()
print("=== per coda: score / ceiling (score%) ===")
for name, (_, per_q) in grand.items():
    row = []
    for q in QUEUES:
        t = per_q[q]
        sc = t["correct"] - t["wrong"]
        row.append("%s %+5d/%4d (%3.0f%%)" % (q[:4], sc, t["decidable"],
                                              100 * sc / t["decidable"]))
    print("%-10s %s" % (name, "  ".join(row)))
