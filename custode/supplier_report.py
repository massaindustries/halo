"""One coherent metric set per run, from the stored predictions.

The writeup used to mix numbers from three different evaluation runs (an early
adapter, the adopted adapter, and two different base runs). This prints every
figure the Performance section quotes, per run, all computed the same way and
averaged over the same three seeds, and writes it to supplier_report.json so the
text can be checked against a file instead of a memory.
"""

from __future__ import annotations

import glob
import json
import os
import sys

CUSTODE = r"C:\Users\franc\WHCIRCLE\halo-private\custode"
sys.path.insert(0, CUSTODE)

import harness  # noqa: E402

OUT = os.path.join(CUSTODE, "artifacts", "supplier_report.json")
KEYS = ["coverage", "silent_error_rate", "auc_risk_coverage",
        "auc_risk_coverage_committed", "coverage_at_0.005", "coverage_at_0.01",
        "coverage_at_0.02", "coverage_at_0.05", "parse_rate"]


def load_items() -> list[dict]:
    p = os.path.join(CUSTODE, "data", "eval_mixed.jsonl")
    if os.path.exists(p):
        return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
    import eval_model as em
    return em.load_published_eval(em.PUBLISHED_EVAL_REPO)


def main() -> int:
    items = load_items()
    report = {}
    for label, d in [(a.split("=", 1)[0], a.split("=", 1)[1]) for a in sys.argv[1:]]:
        per_seed = []
        src_cov, src_err = {}, {}
        for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
            preds = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
            r = harness.score(items, preds)
            per_seed.append({k: r[k] for k in KEYS})
            for s, v in r["per_source"].items():
                src_cov.setdefault(s, []).append(v["coverage_at_0.01"])
                src_err.setdefault(s, []).append(v["silent_error"])
        mean = {k: round(sum(p[k] for p in per_seed) / len(per_seed), 6) for k in KEYS}
        report[label] = {
            "items": len(items),
            "seeds": len(per_seed),
            "mean": mean,
            "per_seed_coverage_at_0.01": [round(p["coverage_at_0.01"], 6) for p in per_seed],
            "per_seed_silent_error": [round(p["silent_error_rate"], 6) for p in per_seed],
            "per_source_coverage_at_0.01": {s: round(sum(v) / len(v), 6) for s, v in src_cov.items()},
            "per_source_silent_error": {s: round(sum(v) / len(v), 6) for s, v in src_err.items()},
        }
        print(f"\n{label}")
        for k in KEYS:
            print(f"  {k:<28} {mean[k]:.6f}")
        print("  per-seed cov@1%:", report[label]["per_seed_coverage_at_0.01"])
        print("  per-seed silent:", report[label]["per_seed_silent_error"])
        print("  per-source cov@1%:", report[label]["per_source_coverage_at_0.01"])
        print("  per-source silent:", report[label]["per_source_silent_error"])

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
