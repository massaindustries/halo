#!/usr/bin/env python3
"""Load the harvested sources once, and expose them as typed lists.

A queue builder never touches a file: it asks `src.thresholds` and gets a list of
dicts. Missing sources come back empty so a builder can still be tested in isolation.
"""

from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(HERE, "..", "sources")


def _read(name: str) -> list[dict]:
    path = os.path.join(SOURCES, f"{name}.jsonl")
    if not os.path.exists(path):
        return []
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            data = row.get("data")
            if isinstance(data, dict):
                data = dict(data)
                data["_licence"] = row.get("licence", "")
                data["_source_url"] = row.get("source_url", "")
                out.append(data)
    return out


class Sources:
    """Everything the builders may use. Plain lists of dicts."""

    def __init__(self, root: str = SOURCES):
        global SOURCES
        SOURCES = root
        self.trial_criteria = _read("trial_criteria")
        self.lcd_criteria = _read("lcd_criteria")
        self.drugs = _read("rxnorm_drugs")
        self.lab_tests = _read("loinc_tests")
        self.thresholds = _read("lab_thresholds")
        self.icd10 = _read("icd10_codes")
        self.reactions = _read("reaction_terms")

        sample = os.path.join(root, "synthea", "synthea_sample.jsonl")
        self.patients, self.encounters, self.medications, self.observations = [], [], [], []
        if os.path.exists(sample):
            with open(sample, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    k, d = row.get("kind"), row.get("data")
                    if not isinstance(d, dict):
                        continue
                    if k == "patient":
                        self.patients.append(d)
                    elif k == "encounter":
                        self.encounters.append(d)
                    elif k == "medication":
                        self.medications.append(d)
                    elif k == "observation":
                        self.observations.append(d)

    def summary(self) -> dict:
        return {
            "trial_criteria": len(self.trial_criteria),
            "lcd_criteria": len(self.lcd_criteria),
            "drugs": len(self.drugs),
            "lab_tests": len(self.lab_tests),
            "thresholds": len(self.thresholds),
            "icd10": len(self.icd10),
            "reactions": len(self.reactions),
            "patients": len(self.patients),
            "encounters": len(self.encounters),
            "medications": len(self.medications),
            "observations": len(self.observations),
        }


if __name__ == "__main__":
    s = Sources()
    print(json.dumps(s.summary(), indent=1))
    for name in ("thresholds", "trial_criteria", "lcd_criteria", "icd10", "reactions"):
        rows = getattr(s, name)
        if rows:
            print(f"\n{name} example:")
            print(json.dumps(rows[0], ensure_ascii=False)[:400])
