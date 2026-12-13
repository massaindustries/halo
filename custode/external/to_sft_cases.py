#!/usr/bin/env python3
"""Convert curated training cases (cases_train/<queue>/*.json) into SFT rows.

Each domain's train_schema.json is injected into its prompt.py so the rendered
prompt is the same system prompt/schema block the eval uses. The assistant turn is
{"fields": {name: {value, confidence}}} from the case's gold.

  python to_sft_cases.py --domains logistics,manufacturing,pharma --out new_sft.jsonl
"""
import argparse, glob, importlib.util, json, os

ROOT = r"C:\Users\franc\WHCIRCLE\halo-private\custode\external"
DOMAINS = ["logistics", "manufacturing", "pharma"]

TRAIN_ROLES = {
    "quote": "a freight rate-desk engine reading a quotation",
    "returns": "a returns-desk engine reading a return authorisation",
    "coldchain": "a cold-chain compliance engine reading an excursion log",
    "calibration": "a calibration engineer reading an instrument record",
    "envmonitoring": "an environmental-monitoring analyst reading a sample result",
    "complaint": "a product-quality engine reading a customer complaint",
    "supplieraudit": "an audit engine reading a supplier audit finding",
    "maintenance": "a maintenance planner reading a work order",
    "downtime": "a production analyst reading a downtime event",
    "supplierclaim": "a supplier-quality engine reading a claim",
}


def load_prompt(domain):
    p = os.path.join(ROOT, domain, "prompt.py")
    spec = importlib.util.spec_from_file_location(f"prompt_{domain}", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def answer(gold):
    return json.dumps(
        {"fields": {n: {"value": c.get("value"),
                        "confidence": round(float(c.get("confidence", 0.05)), 4)}
                    for n, c in gold.items()}},
        ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domains", default=",".join(DOMAINS))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = []
    for d in [x.strip() for x in a.domains.split(",") if x.strip()]:
        schema = json.load(open(os.path.join(ROOT, d, "train_schema.json"), encoding="utf-8"))["queues"]
        pr = load_prompt(d)
        pr.SCHEMA = schema
        for q in schema:
            for p in sorted(glob.glob(os.path.join(ROOT, d, "cases_train", q, "*.json"))):
                if os.path.basename(p) == "plan.json":
                    continue
                try:
                    c = json.load(open(p, encoding="utf-8-sig"))
                except Exception:
                    continue
                if not c.get("gold"):
                    continue
                pr.ROLE[q] = TRAIN_ROLES.get(q, "a domain document intake engine")
                conv = pr.render(q, {"document": c["document"], "query": c["query"]})
                conv.append({"role": "assistant", "content": answer(c["gold"])})
                rows.append({"id": f"{d}:{c['id']}", "queue": q, "variant": c.get("scenario_tag"),
                             "domain": d, "prompt": conv, "images": []})
        print(d, sum(1 for r in rows if r["domain"] == d))
    with open(a.out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("wrote", len(rows), "rows to", a.out)


if __name__ == "__main__":
    main()
