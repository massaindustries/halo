#!/usr/bin/env python3
"""Turn Synthea CSV output into the v7 source envelope (one JSON object per line).

Reads out/csv/{patients,encounters,medications,observations}.csv and writes
synthea_sample.jsonl with kinds: patient, encounter, medication, observation.

What the Synthea 4.0.0 CSV exporter does NOT provide
----------------------------------------------------
* medications.csv has no dose and no route column. Both are parsed here, best
  effort, out of the free-text product description ("Fexofenadine hydrochloride
  30 MG Oral Tablet"). `dose_text` is the strength substring as written;
  `route` is a keyword mapping. Neither is a coded field in the source.
* observations.csv has no reference range, and Synthea does not emit one in
  FHIR either (0 `referenceRange` entries in a generated bundle). The field is
  emitted as null on purpose. Ranges must come from LOINC / a lab manual.
* Coded columns are deliberately dropped (SNOMED encounter codes, RxNorm drug
  codes). Only plain strings and the LOINC observation code are kept.

Licence: Synthea is Apache-2.0; its output is synthetic, no real patients.
Rows built from the Synthea tables are marked `public-open`. Observation rows
carry a LOINC code, which is attribution-required, so they are marked
`attribution-required`.
"""

import argparse
import csv
import json
import re
from pathlib import Path

SOURCE_URL = "https://github.com/synthetichealth/synthea"
RETRIEVED = "2026-12-12"

# Strength as written in the product description: "30 MG", "1 MG/ML", "0.3 ML".
STRENGTH = re.compile(
    r"(\d+(?:\.\d+)?)\s*(mg/ml|mg/m2|mg|mcg|g|ml|meq|unt|units?|%)\b", re.IGNORECASE
)

# Route keywords, checked in order; first hit wins.
ROUTES = [
    ("oral", ("oral", "tablet", "capsule", "solution", "suspension", "chewable")),
    ("inhalation", ("inhal", "aerosol", "nebule")),
    ("topical", ("topical", "cream", "ointment", "patch", "gel", "lotion")),
    ("ophthalmic", ("ophthalmic", "eye drop")),
    ("nasal", ("nasal", "spray")),
    ("rectal", ("rectal", "suppositor")),
    ("intrauterine", ("intrauterine", "iud")),
    ("parenteral", ("inject", "injection", "intravenous", "intramuscular",
                   "subcutaneous", "infusion", "vial", "syringe")),
]


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as fh:
        yield from csv.DictReader(fh)


def parse_dose(description):
    """Strength substring from a product name; volume-only matches are a fallback."""
    hits = [m.group(0).upper().replace(" ", " ") for m in STRENGTH.finditer(description)]
    if not hits:
        return None
    non_volume = [h for h in hits if not h.endswith(" ML")]
    return (non_volume or hits)[-1]


def parse_route(description):
    low = description.lower()
    for route, keys in ROUTES:
        if any(k in low for k in keys):
            return route
    return None


def envelope(kind, data, licence="public-open"):
    return {
        "kind": kind,
        "data": data,
        "source_url": SOURCE_URL,
        "licence": licence,
        "retrieved": RETRIEVED,
    }


def patients(csv_dir):
    for r in read_rows(csv_dir / "patients.csv"):
        yield envelope("patient", {
            "patient_id": r["Id"],
            "dob": r["BIRTHDATE"],
            "sex": r["GENDER"],
            "race": r["RACE"],
            "ethnicity": r["ETHNICITY"],
            "deceased": r["DEATHDATE"] or None,
            "city": r["CITY"],
            "state": r["STATE"],
        })


def encounters(csv_dir):
    for r in read_rows(csv_dir / "encounters.csv"):
        yield envelope("encounter", {
            "patient_id": r["PATIENT"],
            "encounter_id": r["Id"],
            "start": r["START"],
            "stop": r["STOP"],
            "encounter_class": r["ENCOUNTERCLASS"],
            "description": r["DESCRIPTION"],
            "reason": r["REASONDESCRIPTION"] or None,
        })


def medications(csv_dir):
    for r in read_rows(csv_dir / "medications.csv"):
        name = r["DESCRIPTION"]
        yield envelope("medication", {
            "patient_id": r["PATIENT"],
            "start": r["START"],
            "stop": r["STOP"] or None,
            "name": name,
            "dose_text": parse_dose(name),
            "route": parse_route(name),
        })


def observations(csv_dir):
    for r in read_rows(csv_dir / "observations.csv"):
        yield envelope("observation", {
            "patient_id": r["PATIENT"],
            "encounter_id": r["ENCOUNTER"] or None,
            "date": r["DATE"],
            "category": r["CATEGORY"],
            "loinc": r["CODE"],
            "name": r["DESCRIPTION"],
            "value": r["VALUE"],
            "unit": r["UNITS"] or None,
            "value_type": r["TYPE"],
            # Not emitted by Synthea in CSV or FHIR; left null rather than invented.
            "reference_range": None,
        }, licence="attribution-required")


def main():
    here = Path(__file__).parent
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv-dir", type=Path, default=here / "out" / "csv")
    ap.add_argument("--out", type=Path, default=here / "synthea_sample.jsonl")
    ap.add_argument("--limit", type=int, default=0,
                    help="cap rows per kind (0 = no cap)")
    args = ap.parse_args()

    if not (args.csv_dir / "patients.csv").exists():
        raise SystemExit(f"no Synthea CSV at {args.csv_dir}")

    counts = {}
    with args.out.open("w", encoding="utf-8", newline="\n") as fh:
        for kind, rows in (
            ("patient", patients(args.csv_dir)),
            ("encounter", encounters(args.csv_dir)),
            ("medication", medications(args.csv_dir)),
            ("observation", observations(args.csv_dir)),
        ):
            n = 0
            for row in rows:
                if args.limit and n >= args.limit:
                    break
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                n += 1
            counts[kind] = n

    for kind, n in counts.items():
        print(f"{kind:<12} {n:>6}")
    print(f"{'total':<12} {sum(counts.values()):>6}  -> {args.out}")


if __name__ == "__main__":
    main()
