#!/usr/bin/env python3
"""Gate for the curated TRAINING cases: same checks as gate.py, train_schema.json."""
import argparse, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
import gate as _g  # noqa: E402
_s = json.load(open(os.path.join(HERE, "train_schema.json"), encoding="utf-8"))
_g.SCHEMA = _s
_g.QUEUES = list(_s["queues"])
_g.ID_RE = re.compile(r"^(" + "|".join(sorted(_g.QUEUES, key=len, reverse=True)) + r")-(\d{4})$")
_g.ENUM_FIELDS = {q: {f for f, sp in spec["fields"].items() if sp["type"] == "enum"} for q, spec in _s["queues"].items()}
_g.DERIVED_ENUMS = {q: [f for f, sp in spec["fields"].items() if sp["type"] == "enum" and sp.get("derived")] for q, spec in _s["queues"].items()}
_g.FIELD_TYPES = {q: {f: sp["type"] for f, sp in spec["fields"].items()} for q, spec in _s["queues"].items()}
_g.FIELD_ORDER = {q: list(spec["fields"]) for q, spec in _s["queues"].items()}
_g.FIELD_VALUES = {q: {f: sp.get("values") for f, sp in spec["fields"].items()} for q, spec in _s["queues"].items()}
def check(case):
    return _g.check(case)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--case", required=True); a = ap.parse_args()
    c = json.load(open(a.case, encoding="utf-8-sig")); f = _g.check(c)
    print(json.dumps({"id": c.get("id"), "fails": f}))
    raise SystemExit(0 if not f else 1)
