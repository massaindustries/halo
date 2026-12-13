#!/usr/bin/env python3
"""Print max 10-shingle containment of one case against every other case in its queue."""
import json, glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dedup
me = os.path.abspath(sys.argv[1])
a = dedup.grams(json.load(open(me, encoding="utf-8-sig"))["document"])
m = 0.0
for f in glob.glob(os.path.join(os.path.dirname(me), "*.json")):
    if os.path.abspath(f) == me or f.endswith("plan.json"):
        continue
    g = dedup.grams(json.load(open(f, encoding="utf-8-sig"))["document"])
    if g:
        m = max(m, len(a & g) / min(len(a), len(g)))
print(round(m, 3))
