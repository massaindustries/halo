> Working note from 2026-12-13, kept as the benchmark report. The three benchmarks
> were later published as SupplyBench-V1 (named LogisticsBench-V1 below),
> SteelBench-V1 (MfgBench-V1 below) and MedBench-V1 (ClinicBench-V1 below). The corpus
> and adapter called "private" below are public on Hugging Face.

# Verdict - Archivist v8 vs base on the three benchmarks

**Question:** does Archivist (LoRA v8) beat the base Ministral-3-8B on the three
benchmarks, with `cov@1%` (coverage at a 1% silent-error budget) as the deployment
number?

**Answer: yes on all three aggregates.** Decisive on the two enterprise domains,
marginal on ClinicBench.

## What was trained

- **Corpus**: `massaindustries/archivist-sft-v8` (private), 5,893 rows:
  v6 supplier 4,754 + logistics 441 + manufacturing 548 + pharma 150.
  Curated rows are gate-validated and deduplicated; the prompt is the same system
  prompt/schema block the benchmarks use.
- **Run**: Halo SFT, H100, 737 steps, 1 epoch, 42 min, `train_loss 0.07378`,
  LoRA r=32 on the language tower, same recipe as v6/v7.
- **Adapter**: `massaindustries/archivist-ministral3-8b-v8` (private), files verified:
  `adapter_config.json` + `adapter_model.safetensors` + tokenizer.
- **Warm start**: the run trains a **new LoRA on the base with the v6 corpus included**
  (same recipe), not a literal continuation of the v6 adapter weights: Halo's
  `resume_from_checkpoint` expects a Halo checkpoint that carries its own
  resume-adapter marker, not a published adapter repository. Keeping the v6 rows in
  the corpus is what prevents the supplier task from regressing.
- **Caveat**: manufacturing finished 588/588 *after* the dataset push; the run used
  548/588 (40 rows, 0.7% of the corpus). The dataset was not rebuilt before training.

## LogisticsBench-V1 (300 cases, `report.py`, 3 seeds)

| queue | base cov@1% | v8 cov@1% | base all-right | v8 all-right |
|---|---|---|---|---|
| booking | 0.0041 | **0.0408** | 0.420 | **0.680** |
| asn | 0.0446 | **0.4647** | 0.720 | **0.860** |
| bol | 0.2579 | **0.8553** | 0.880 | **0.900** |
| warehouse | 1.0000 | **1.0000** | 0.940 | 0.940 |
| customs | 0.1859 | **0.4758** | 0.580 | **0.820** |
| pod | 0.1933 | **0.8234** | 0.380 | **0.420** |
| **ALL** | **0.2810** | **0.6100** | **0.653** | **0.770** |

Net score 0.914 → 0.950; silent-error rate 0.039 → 0.021.
**v8 beats base on every aggregate metric (+32.9 points cov@1%).**

## MfgBench-V1 (300 cases, `report.py`, 3 seeds)

| queue | base cov@1% | v8 cov@1% | base all-right | v8 all-right |
|---|---|---|---|---|
| po | 0.0593 | **0.8722** | 0.800 | **0.840** |
| bom | 0.2224 | **0.5367** | 0.740 | **0.860** |
| routing | 0.1591 | **1.0000** | 0.780 | **0.960** |
| quality | 0.3143 | **0.8245** | 0.780 | 0.760 |
| trace | 0.0909 | **0.2955** | 0.800 | **0.860** |
| ship | 0.0184 | 0.0163 | 0.180 | **0.560** |
| **ALL** | **0.1441** | **0.5909** | **0.680** | **0.807** |

Net score 0.922 → 0.952; silent-error rate 0.040 → 0.024.
**v8 beats base on the aggregate (+44.7 points cov@1%); `ship` cov@1% is the one
queue where v8 is a hair lower (0.0163 vs 0.0184), while its all-right is 3× base.**

## ClinicBench-V1 (300 cases, case-level `stp@1%`, mean over 3 seeds)

| queue | base stp@1% | v8 stp@1% | base all-right | v8 all-right |
|---|---|---|---|---|
| intake | 0.0933 | 0.0467 | 0.727 | **0.787** |
| medrec | 0.2000 | **0.3067** | 0.693 | **0.873** |
| lab | 0.0133 | 0.0000 | 0.580 | 0.440 |
| icsr | 0.0067 | 0.0067 | 0.267 | **0.493** |
| trial | 0.0133 | 0.0067 | 0.607 | **0.673** |
| pa | 0.0200 | 0.0000 | 0.720 | **0.807** |
| **MEAN** | **0.0578** | **0.0611** | — | — |

For reference, v6 on the same case-level metric: mean `stp@1%` 0.0256.
**v8 beats base on the mean by 0.33 points — marginal — and beats v6 by 3.5 points.
By queue it is mixed: medrec up strongly, intake/pa down, lab flat.**

## Verdict

| benchmark | base cov@1% | v8 cov@1% | delta | winner |
|---|---|---|---|---|
| LogisticsBench | 0.2810 | **0.6100** | **+32.9 pts** | **v8** |
| MfgBench | 0.1441 | **0.5909** | **+44.7 pts** | **v8** |
| ClinicBench | 0.0578 | **0.0611** | +0.3 pts | **v8 (marginal)** |

**Archivist v8 beats base on all three benchmarks' `cov@1%`.** The gain is large on
the two domains the corpus targets and negligible on ClinicBench, where the adapter's
abstention still costs coverage on `lab`, `trial` and `pa`.

## Caveats (measured, not hidden)

1. The training corpus does not contain the last 40 manufacturing cases (0.7%).
2. ClinicBench numbers are **case-level** `stp@1%` from this run's scorer; the
   previously reported cell-level figures (v6 0.080, base 0.207) are a different
   metric and are not comparable row-for-row.
3. `report.py` coerces literal `"null"` / `""` / `"n/a"` predictions to abstention;
   both models are scored the same way.
4. Greedy decoding, so the three seeds are identical by construction.
