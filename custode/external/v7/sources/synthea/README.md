# Synthea sample — v7 source

Synthetic patients generated locally, not downloaded. Everything here is
reproducible from the jar in this folder.

## How it was made

| | |
|---|---|
| Engine | Synthea `v4.0.0` (tag, 2026-03-05), jar `synthea-with-dependencies.jar`, 201,164,144 bytes |
| Jar URL | https://github.com/synthetichealth/synthea/releases/download/v4.0.0/synthea-with-dependencies.jar |
| SHA-256 | `ED43C20AD40BA5C3BC724503A5AF032715FE3C491620B766148E7C2361E6ECC1` |
| Java | OpenJDK 21.0.12.1 LTS (Temurin). Synthea needs 11+. |
| Command | `java -jar synthea-with-dependencies.jar -p 5 --exporter.fhir.export=false --exporter.csv.export=true --exporter.baseDirectory=./out` |
| Seed | 1797031548672 (Synthea picks one at random; it is printed in `out/metadata/`) |
| Location | Massachusetts, ages 0–140, all 5 patients alive |

The exit code of that command is 0. An earlier run through a PowerShell
`| Select-Object` pipe reported exit code 1 — that was the broken pipe, not a
failure; the same command redirected to a file exits 0.

`out/` is git-ignored (`sources/synthea/out*/`, `sources/synthea/*.jar`).
`synthea_sample.jsonl` and `extract.py` are the deliverables.

## What each CSV gives

5 patients produced 252 encounters, 233 medications, 2065 observations,
140 conditions.

| file | gives | columns used |
|---|---|---|
| `patients.csv` | dob, sex | `Id`, `BIRTHDATE`, `GENDER`, `RACE`, `ETHNICITY`, `DEATHDATE`, `CITY`, `STATE` |
| `encounters.csv` | dates, type | `Id`, `PATIENT`, `START`, `STOP`, `ENCOUNTERCLASS`, `DESCRIPTION`, `REASONDESCRIPTION` |
| `medications.csv` | drug name, start/stop | `START`, `STOP`, `PATIENT`, `DESCRIPTION`; **no dose, no route column** |
| `observations.csv` | lab/vital name, value, unit | `DATE`, `PATIENT`, `ENCOUNTER`, `CATEGORY`, `CODE` (LOINC), `DESCRIPTION`, `VALUE`, `UNITS`, `TYPE`; **no reference-range column** |
| `conditions.csv` | diagnosis | `START`, `STOP`, `PATIENT`, `ENCOUNTER`, `SYSTEM`, `CODE` (SNOMED), `DESCRIPTION` — usable, but no `condition` kind is in the contract, so `extract.py` does not emit it |

Observation categories in this sample: survey 633, vital-signs 604,
laboratory 402, exam 154, (blank) 138, imaging 76, social-history 58.

## Gaps — read before using

1. **No reference ranges.** Synthea 4.0.0 emits none, in CSV or in FHIR: a
   generated FHIR bundle contained 0 `referenceRange` entries. `extract.py`
   writes `reference_range: null` rather than inventing a range. Ranges have to
   come from LOINC or a lab manual.
2. **No dose and no route fields.** `medications.csv` only carries the product
   description, e.g. `Fexofenadine hydrochloride 30 MG Oral Tablet`.
   `extract.py` derives `dose_text` by regex on the strength ("30 MG") and
   `route` from form keywords ("oral"). For multi-strength names it takes the
   last non-volume match, so `NDA020800 0.3 ML Epinephrine 1 MG/ML
   Auto-Injector` gives `1 MG/ML` / `parenteral`. Best effort, not a coded fact.
   In this sample all 233 medications got a dose and a route (oral 204,
   parenteral 27, intrauterine 1, nasal 1); on other seeds expect a few misses.
3. **Stop dates are mostly empty** for medications (ongoing), which is correct.
4. Observation codes are LOINC (attribution required if reused); SNOMED and
   RxNorm codes are deliberately not emitted, so no dictionary is redistributed.

## Licence

Synthea is Apache-2.0 (MITRE). Its output is synthetic — no real patient data.
Rows are tagged `public-open`; observation rows, which carry a LOINC code, are
tagged `attribution-required`.

## Regenerate

```bash
java -jar synthea-with-dependencies.jar -p 5 \
  --exporter.fhir.export=false --exporter.csv.export=true --exporter.baseDirectory=./out
python extract.py            # out/csv -> synthea_sample.jsonl
python extract.py --limit 200   # cap rows per kind
```

Volume: 5 patients → 2,555 rows, 1,183,918 bytes of JSONL (1.13 MiB), 518,643
bytes of source CSV (0.49 MiB).
For a larger corpus ask for more patients (`-p 200` ≈ 100k observation rows,
so cap with `--limit` or a smaller `-p`).
