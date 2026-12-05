#!/usr/bin/env python3
"""IL CUSTODE -- THE one command that scores a model.

The competition runs one command on the base model and on the trained one, at
the same sampling settings and with 3 seeds. This is that command: it loads a
model, reconciles a fixed, deterministically regenerated eval set, and prints
the headline metric (silent-error rate at a chosen coverage, plus the
risk-coverage area) averaged over seeds.

    # base model, 3 seeds (the judges' protocol)
    python custode/eval_command.py mistralai/Ministral-3-8B-Instruct-2512-BF16

    # a trained checkpoint, LoRA adapter directory or a merged model
    python custode/eval_command.py massaindustries/custode-ministral3-8b-lora

    # one seed, few items, machine-readable
    python custode/eval_command.py <model> --seeds 0 --limit 20 --json

The model is the first positional argument (or `--model`, or the env var
``CUSTODE_MODEL``). Nothing is uploaded; predictions go to a scratch directory
outside the repository.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_model as em  # noqa: E402
import generator as g  # noqa: E402
import harness as h  # noqa: E402

BASE_MODEL = "mistralai/Ministral-3-8B-Instruct-2512-BF16"
EVAL_SEED = 999
EVAL_N = 400


def _resolve_model(args: argparse.Namespace) -> str:
    # The model can be named four ways, so any harness convention works:
    #   python custode/eval_command.py <model>      (positional)
    #   python custode/eval_command.py --model <m>  (flag)
    #   MODEL=<m> python custode/eval_command.py    (env)
    #   CUSTODE_MODEL=<m> python custode/eval_command.py
    # With none of them, it scores the base model, so the command is a valid
    # full line for both the base and the trained checkpoint.
    model = (args.model or args.model_opt
             or os.environ.get("CUSTODE_MODEL")
             or os.environ.get("MODEL"))
    if not model:
        model = BASE_MODEL
    return model


def _load_items(args: argparse.Namespace) -> list[dict[str, Any]]:
    """Fixed eval set: the committed JSONL if present, else the generator."""
    if args.items:
        return em._load_items(args.items, 0, 0)
    committed = em.DEFAULT_ITEMS
    if os.path.exists(committed):
        return em._load_items(committed, 0, 0)
    return g.eval_items(args.gen_seed, args.gen_n)


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else float("nan")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="IL CUSTODE -- score one model")
    ap.add_argument("model", nargs="?", default=None,
                    help="model id, checkpoint dir, or LoRA adapter dir")
    ap.add_argument("--model", dest="model_opt", default=None, help="same as the positional")
    ap.add_argument("--adapter", default=None,
                    help="LoRA adapter dir to stack on the base model (auto-detected if the "
                         "model path holds an adapter_config.json)")
    ap.add_argument("--items", default=None, help="eval items JSONL (default: generator seed 999)")
    ap.add_argument("--gen-seed", type=int, default=EVAL_SEED)
    ap.add_argument("--gen-n", type=int, default=EVAL_N)
    ap.add_argument("--seeds", default="0,1,2", help="sampling seeds; 'none' = greedy")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--max-new-tokens", type=int, default=768)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--dtype", default="bfloat16")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out-dir", default=os.environ.get("CUSTODE_OUT"),
                    help="scratch dir for prediction JSONL (default: a temp dir)")
    ap.add_argument("--json", action="store_true", help="print only the machine-readable summary")
    args = ap.parse_args(argv)
    if args.model_opt:
        args.model = args.model_opt

    model = _resolve_model(args)
    items = _load_items(args)
    if args.limit:
        items = items[: args.limit]

    out_dir = args.out_dir or tempfile.mkdtemp(prefix="custode-eval-")
    os.makedirs(out_dir, exist_ok=True)

    seeds = [int(s) for s in args.seeds.split(",") if s.strip().lower() not in ("", "none")]
    seeds = seeds or [None]

    runs: list[dict[str, Any]] = []
    for s in seeds:
        preds = em.evaluate(model, items, dtype=args.dtype,
                            max_new_tokens=args.max_new_tokens, batch_size=args.batch_size,
                            do_sample=s is not None, temperature=args.temperature,
                            seed=s, limit=None, adapter=args.adapter)
        res = h.score(items, preds)
        runs.append({"seed": s, "metrics": res})
        safe = "greedy" if s is None else f"seed{s}"
        out = os.path.join(out_dir, f"{os.path.basename(out_dir)}_{safe}.jsonl")
        with open(out, "w", encoding="utf-8") as fh:
            for p in preds:
                fh.write(json.dumps(p, ensure_ascii=False) + "\n")

    summary = {
        "model": model,
        "items": len(items),
        "seeds": seeds,
        "metric": "coverage_at_1pct_silent_error",
        "silent_error_rate": _mean([r["metrics"]["silent_error_rate"] for r in runs]),
        "silent_error_at_0.5": _mean([r["metrics"]["silent_error_at_0.5"] for r in runs]),
        "silent_error_at_0.7": _mean([r["metrics"]["silent_error_at_0.7"] for r in runs]),
        "silent_error_at_0.9": _mean([r["metrics"]["silent_error_at_0.9"] for r in runs]),
        "auc_risk_coverage": _mean([r["metrics"]["auc_risk_coverage"] for r in runs]),
        "auc_risk_coverage_committed": _mean([r["metrics"]["auc_risk_coverage_committed"] for r in runs]),
        "coverage_at_0.005": _mean([r["metrics"]["coverage_at_0.005"] for r in runs]),
        "coverage_at_0.01": _mean([r["metrics"]["coverage_at_0.01"] for r in runs]),
        "coverage_at_0.02": _mean([r["metrics"]["coverage_at_0.02"] for r in runs]),
        "coverage_at_0.05": _mean([r["metrics"]["coverage_at_0.05"] for r in runs]),
        "coverage": _mean([r["metrics"]["coverage"] for r in runs]),
        "match_accuracy": _mean([r["metrics"]["match_accuracy"] for r in runs]),
        "parse_rate": _mean([r["metrics"]["parse_rate"] for r in runs]),
        "per_seed_silent_error_at_0.7": {str(r["seed"]): r["metrics"]["silent_error_at_0.7"] for r in runs},
        "per_seed_silent_error": {str(r["seed"]): r["metrics"]["silent_error_rate"] for r in runs},
        "per_seed_auc": {str(r["seed"]): r["metrics"]["auc_risk_coverage"] for r in runs},
        "per_seed_coverage_at_0.01": {str(r["seed"]): r["metrics"]["coverage_at_0.01"] for r in runs},
        "out_dir": out_dir,
    }

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        m = runs[0]["metrics"]
        print(f"IL CUSTODE -- model={model}")
        print(f"  items={len(items)}  parse={summary['parse_rate']:.1%}  "
              f"match_acc={summary['match_accuracy']:.3f}")
        print(f"  coverage={summary['coverage']:.3f}  "
              f"silent_error={summary['silent_error_rate']:.3f}  "
              f"AUC(risk-coverage)={summary['auc_risk_coverage']:.3f}")
        print(f"  silent_error @coverage 0.5/0.7/0.9: "
              f"{summary['silent_error_at_0.5']:.3f} / {summary['silent_error_at_0.7']:.3f} / "
              f"{summary['silent_error_at_0.9']:.3f}")
        print(f"  safe coverage @ silent-error 0.5%/1%/2%/5%: "
              f"{summary['coverage_at_0.005']:.3f} / {summary['coverage_at_0.01']:.3f} / "
              f"{summary['coverage_at_0.02']:.3f} / {summary['coverage_at_0.05']:.3f}   "
              f"<- HEADLINE = @1%")
        print(f"  coverage@1% per seed: {summary['per_seed_coverage_at_0.01']}")
        print(f"  silent_error@0.7 per seed: {summary['per_seed_silent_error_at_0.7']}")
        print(f"  per-field silent_error:")
        for f, d in m["per_field"].items():
            print(f"    {f:<14} cov={d['coverage']:.2f}  silent={d['silent_error']:.3f}")
        print(f"  predictions: {out_dir}")
    # one machine-readable line for the judges' harness
    print("CUSTODE_RESULT " + json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
