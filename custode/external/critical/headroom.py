"""Headroom: what the clean-document rate would be if one mechanism were removed.

This is a projection, not a measurement: it assumes the removed errors would have
been right, so it is an upper bound on what fixing that mechanism can buy.
"""
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanisms import classify, _ABSENT  # noqa: E402

CUSTODE = r"C:\Users\franc\WHCIRCLE\halo-private\custode"
CRIT = os.path.join(CUSTODE, "external", "critical")
sys.path.insert(0, CUSTODE)
import fields as fld
import harness

ROOT = os.path.join(CUSTODE, "artifacts", "critical")
MODELS = [
    ("massaindustries_archivist-ministral3-8b", "Archivist"),
    ("mistralai_Ministral-3-8B-Instruct-2512-BF16", "base 8B"),
]
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]

cases = {}
for q in QUEUES:
    cases[q] = {c["id"]: c for c in
                (json.loads(l) for l in open(os.path.join(CRIT, q, "accepted.jsonl"), encoding="utf-8"))}

REMOVE = ["over_abstention", "truncated_string", "wrong_enum", "near_miss_string", "invented"]

for slug, name in MODELS:
    base_clean = 0
    n = 0
    fixed = collections.Counter()
    for q in QUEUES:
        for p in glob.glob(os.path.join(ROOT, slug, q, "seed-*.jsonl")):
            preds = {r["id"]: r for r in (json.loads(l) for l in open(p, encoding="utf-8"))}
            for cid, c in cases[q].items():
                ans = harness.parse_answer(preds.get(cid, {}).get("output"))
                parsed = ans is not None
                cats = []
                for f, cell in c["gold"].items():
                    gold = cell["value"]
                    if parsed:
                        cellp = ans["fields"].get(f)
                        pred = _ABSENT if cellp is None else cellp.get("value")
                    else:
                        pred = None
                    right = (pred is not _ABSENT) and \
                            ((pred is not None) == (gold is not None)) and \
                            fld.normalize(f, None if pred is _ABSENT else pred) == fld.normalize(f, gold)
                    if not right:
                        others = [v["value"] for k, v in c["gold"].items() if k != f]
                        cats.append(classify(q, f, gold, pred, others, parsed))
                n += 1
                if not cats:
                    base_clean += 1
                else:
                    for r in REMOVE:
                        if all(x == r for x in cats):
                            fixed[r] += 1
    print(f"\n{name}: clean now {base_clean/n:.3f} ({base_clean}/{n})")
    for r in REMOVE:
        print(f"   if every '{r}' error were right: {(base_clean + fixed[r])/n:.3f}"
              f"  (+{fixed[r]} documents)")
