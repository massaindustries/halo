"""Audit the emitted SFT rows against the build records.

`to_sft.py` keeps only `value` and `confidence` in the assistant turn. That is the
right contract, but it means a confidence that disagrees with its provenance would
be trained into the model and never seen again. So: every row, every field,
`confidence == confidence_for(provenance)`; the assistant JSON parses; the prompt
carries the document; the gold value is one the validator accepted.

  python audit_sft.py
"""

from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V7 = os.path.dirname(HERE)
sys.path.insert(0, V7)

from generator.provenance import confidence_for  # noqa: E402

CORPUS = os.path.join(V7, "data", "v7.jsonl")
SFT = os.path.join(V7, "data", "v7_sft.jsonl")


def main() -> int:
    corpus = {r["id"]: r for r in (json.loads(l) for l in open(CORPUS, encoding="utf-8"))}
    rows = [json.loads(l) for l in open(SFT, encoding="utf-8")]
    bad = {"missing_row": 0, "conf_mismatch": 0, "bad_json": 0, "no_doc": 0,
           "field_set": 0, "value_mismatch": 0}
    examples = []

    for r in rows:
        src = corpus.get(r["id"])
        if src is None:
            bad["missing_row"] += 1
            continue
        try:
            ans = json.loads(r["prompt"][-1]["content"])
        except (json.JSONDecodeError, IndexError, KeyError):
            bad["bad_json"] += 1
            continue
        user = r["prompt"][1]["content"]
        if not isinstance(user, str) or src["document"][:200] not in user:
            bad["no_doc"] += 1
        got_fields = ans.get("fields", {})
        if set(got_fields) != set(src["fields"]):
            bad["field_set"] += 1
        for name, cell in src["fields"].items():
            emitted = got_fields.get(name, {})
            want = round(float(confidence_for(cell.get("provenance"))), 4)
            if abs(float(emitted.get("confidence", -1)) - want) > 1e-9:
                bad["conf_mismatch"] += 1
                if len(examples) < 3:
                    examples.append((r["id"], name, cell.get("provenance"),
                                     emitted.get("confidence"), want))
            if emitted.get("value") != cell.get("value"):
                bad["value_mismatch"] += 1

    print(f"rows {len(rows)}  corpus {len(corpus)}")
    for k, v in bad.items():
        print(f"  {k:<15} {v}")
    for e in examples:
        print("  mismatch", e)
    return 0 if sum(bad.values()) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
