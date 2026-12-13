"""Do the failing documents announce themselves?

For each failing document, take the minimum field confidence the model stated.
If that minimum sits at the same level as the clean documents, the failure is
invisible to a confidence gate — which is what STP measures.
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

for slug, name in MODELS:
    clean_confs, one_err_confs, many_err_confs = [], [], []
    for q in QUEUES:
        for p in glob.glob(os.path.join(ROOT, slug, q, "seed-*.jsonl")):
            preds = {r["id"]: r for r in (json.loads(l) for l in open(p, encoding="utf-8"))}
            for cid, c in cases[q].items():
                ans = harness.parse_answer(preds.get(cid, {}).get("output"))
                confs, nbad = [], 0
                for f, cell in c["gold"].items():
                    got = (ans or {}).get("fields", {}).get(f) or {}
                    v, cf = got.get("value"), got.get("confidence")
                    confs.append(float(cf) if cf is not None else 0.0)
                    gold = cell["value"]
                    if (v is not None) != (gold is not None) or \
                       fld.normalize(f, v) != fld.normalize(f, gold):
                        nbad += 1
                m = min(confs) if confs else 0.0
                (clean_confs if nbad == 0 else
                 one_err_confs if nbad == 1 else many_err_confs).append(m)

    def med(xs):
        xs = sorted(xs)
        return xs[len(xs) // 2] if xs else 0.0

    print(f"{name}")
    print(f"   clean documents     n={len(clean_confs):4d}  median min-confidence {med(clean_confs):.2f}  "
          f"share >=0.90 {sum(1 for x in clean_confs if x >= 0.9)/max(1,len(clean_confs)):.2f}")
    print(f"   exactly one error   n={len(one_err_confs):4d}  median min-confidence {med(one_err_confs):.2f}  "
          f"share >=0.90 {sum(1 for x in one_err_confs if x >= 0.9)/max(1,len(one_err_confs)):.2f}")
    print(f"   two or more errors  n={len(many_err_confs):4d}  median min-confidence {med(many_err_confs):.2f}  "
          f"share >=0.90 {sum(1 for x in many_err_confs if x >= 0.9)/max(1,len(many_err_confs)):.2f}")
    print()
