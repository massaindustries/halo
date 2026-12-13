#!/usr/bin/env python3
"""Write cases_train/plan.json: N per training queue, cycling taxonomy tags."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "train_schema.json"), encoding="utf-8"))["queues"]
T = json.load(open(os.path.join(HERE, "taxonomy.json"), encoding="utf-8"))
N = int(os.environ.get("N_PER_QUEUE", "147"))
plan = []
for q in S:
    tags = []
    for klass, cd in T["classes"].items():
        for tag in cd.get("tags", {}):
            tags.append((klass, tag))
    tags.sort()
    for i in range(1, N + 1):
        klass, tag = tags[(i - 1) % len(tags)]
        plan.append({"id": "%s-%04d" % (q, i), "queue": q,
                     "scenario_class": klass, "scenario_tag": tag,
                     "path": "cases_train/%s/%s-%04d.json" % (q, q, i)})
os.makedirs(os.path.join(HERE, "cases_train"), exist_ok=True)
json.dump(plan, open(os.path.join(HERE, "cases_train", "plan.json"), "w", encoding="utf-8"), indent=1)
print("queues", len(S), "cases", len(plan))
