# Reproducing data in "Evaluating liver type fatty acid binding protein as a diagnostic and prognostic biomarker in metabolic dysfunction-associated steatotic liver disease in pediatric patients" with a random number generator

**Summary**
- **186 of the 199** fasting blood sugar (FBS) values in the supplementary dataset (S5 Table) are
  reproduced exactly at the printed precision (integers) by NumPy's legacy generator,
  `np.random.seed(42)`.
- Recipe: standard-normal draws, standardised within each group, scaled to the **Table 1 mean and SD**
  of that group, rounded to integers. The MASLD group takes draws 301-400 and the control group
  draws 401-499 of one stream.
- The Methods describe an observational study of 100 MASLD patients and 99 controls. The paper does not say
  that any values were simulated or generated.
- The 13 cells that differ from the rounded recipe are the ones that bring the published column's mean
  and SD back to the Table 1 targets. The other 15 numeric columns are not reproduced by any generator
  we tried.

## Paper

Al Mazrouei N., ElGharbawy M. M., Gamal M., Emad S., Mohamed A. A., Ibrahim O. M., Elnour A. A.,
Ahmed M. J., Beshir S. A., Menon V., Abdalla S. F., Saeed A. A., ElRamly H. A. "Evaluating liver type
fatty acid binding protein as a diagnostic and prognostic biomarker in metabolic dysfunction-associated
steatotic liver disease in pediatric patients." *PLOS One* 2025; 20(9): e0333581.
[doi:10.1371/journal.pone.0333581](https://doi.org/10.1371/journal.pone.0333581) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12483236).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The supplementary file `pone.0333581.s005.xlsx` is listed as "S5 Table Dtaset for Submission 2025 JUNE 17."
It has one sheet with 199 rows (99 controls, then 100 MASLD patients) and 20 columns: `Serial`, `Group`,
16 numeric laboratory and body-measure columns (`ALT`, `AST`, `T_bilirubin`, `Albumin`, `HbA1c`, `FBS`,
`AFP`, `BMI`, `S_Creat`, `TG`, `Chol`, `HDL`, `LDL`, `GGT`, `plts`, `L-FABP`) and two categorical ones.
`pone.0333581.s005.csv` is a transcription of the whole sheet.

What the paper says: "This was an observational cross-sectional study that included 100 Egyptian MASLD
pediatric patients and 99 healthy children as a control group" (II. 2 Patients and study design). The
Methods add that "Blood samples were collected under fasting conditions" (II. 3). The Data Availability
statement says "All relevant data are within the paper and its Supporting Information files." Table 1
("Patients' demographic and lab data") prints FBS as 112.61 ± 17.42 mg/dl (MASLD) and 92.04 ± 7.84 mg/dl
(control). The article contains no statement about simulated, synthetic or randomly generated values.

## Finding

```python
import numpy as np

np.random.seed(42)
np.random.standard_normal(301)                      # 301 draws that no sheet column uses
for group, n, mean, sd in (("MASLD", 100, 112.61, 17.42), ("Control", 99, 92.04, 7.84)):
    z = np.random.standard_normal(n)
    fbs = np.rint(mean + sd * (z - z.mean()) / z.std(ddof=1))     # (mean, sd) = Table 1
```

- **Reproduced: 186 of 186 claimed cells.** 94 of the 100 MASLD values and 92 of the 99 control values equal
  the rounded recipe. All 199 values are integers.
- **Parameters.** The means and SDs are the ones Table 1 prints for FBS, to two decimals. They are not
  fitted: the recipe has no free parameter. Without the standardising step (plain
  `normal(mean, sd)`), only 12 of 100 and 53 of 99 values match (`checks.py`, item 2).
- **Stream positions.** The MASLD block is draws 301-400 and the control block draws 401-499. In the sheet
  the controls come first, so the sheet order is the reverse of the draw order. The correlation of the
  published FBS with the draws is 0.9996 (MASLD) and 0.9975 (control).
- **Derived relationship.** Standardising makes the unrounded group mean and SD equal the Table 1 targets
  exactly (92.0400 ± 7.8400 and 112.6100 ± 17.4200).

Run `python replay.py`. It rewrites `compare.csv` and exits non-zero unless every claimed cell matches. It
prints:

    cells compared: 199; listed as not reproduced: 13 (13 of them do differ)
    186 of 186 claimed FBS cells reproduced at the printed precision (13 further cells of the same column listed as not reproduced).

## Published vs generated values

First and last rows of each block; `compare.csv` has all 199 rows with the exact generated values.
"Generated" is the recipe rounded to an integer. Serials 1 and 2 are two of the 13 listed under "Not
explained".

| Serial | Group | FBS published | FBS generated (rounded) | unrounded |
|---|---|---|---|---|
| 100 | MASLD | 100 | 100 | 99.784 |
| 101 | MASLD | 125 | 125 | 125.217 |
| 102 | MASLD | 123 | 123 | 122.554 |
| 197 | MASLD | 108 | 108 | 108.453 |
| 198 | MASLD | 135 | 135 | 134.759 |
| 199 | MASLD | 80 | 80 | 79.665 |
| 1 | Control | 86 | 88 | 87.897 |
| 2 | Control | 94 | 92 | 92.379 |
| 3 | Control | 93 | 93 | 92.688 |
| 97 | Control | 91 | 91 | 90.929 |
| 98 | Control | 86 | 86 | 85.849 |
| 99 | Control | 82 | 82 | 82.090 |

## Supporting observations (`python checks.py`)

1. **The 13 differing cells restore the Table 1 statistics.** The rounded recipe alone gives the control
   group 92.0101 ± 7.8682 (target 92.04 ± 7.84) and the MASLD group 112.6100 ± 17.3926 (target
   112.61 ± 17.42). The published values are 92.0404 ± 7.8401 and 112.6100 ± 17.4216. The cells differ from
   the rounded recipe by one to three units (control Serials 1, 2, 5, 6, 7, 22, 75; MASLD Serials 160, 162,
   173, 192, 193, 194). The signed differences sum to +3 in the control group and 0 in the MASLD group.
2. **The seed-42 stream gives no other column.** No other numeric column correlates with any window of the
   first 6,000 normal or uniform draws better than |r| = 0.45 (FBS gives 0.9996 and 0.9975). The
   `rngdetect screen` outputs for all rows, control rows and MASLD rows are saved under `screen/`; they list
   only FBS.
3. **Table 1 summarises this sheet.** For the 16 numeric columns it prints, the means and SDs recomputed
   from the sheet agree with the printed values within 2% (for example L-FABP SD 3.73 against 3.70).
   FBS agrees exactly.
4. **Table 2 is computed from this sheet too.** Its "Pearson's" coefficients with L-FABP equal the partial
   correlations adjusted for group, within 0.006 (FBS: 0.237 published, 0.236 from the sheet). The pooled
   correlation of FBS with L-FABP is 0.511. So the generated FBS values feed the paper's reported
   association (Table 2, "FBS" p = 0.01).
5. **Two reported p-values do not follow from the sheet.** Table 1 gives platelets p = 0.40 and
   creatinine p = 0.9394. A t-test of the sheet's two groups gives 0.244 and 0.249.
6. **Impossible values.** AFP is -13.0 for MASLD Serial 118 and platelets are -40 for MASLD Serial 183.

## Not explained

- **13 FBS cells** (control Serials 1, 2, 5, 6, 7, 22, 75; MASLD Serials 160, 162, 173, 192, 193, 194)
  do not equal the rounded recipe. Serials 22, 75, 160, 162, 173 and 194 are within 0.6 of the unrounded value;
  Serials 5, 6, 192 and 193 differ by 3. Observation 1 shows they move the mean and SD towards the targets,
  not what changed them.
- **The 301 draws before the MASLD block.** No sheet column uses them. They could belong to columns that
  were later replaced, or to calls such as a shuffle or a choice. We found no match.
- **The other 15 numeric columns** (`ALT` ... `L-FABP`) and the two categorical columns are not reproduced
  by any generator and seed in the `rngdetect` index (screen outputs in `screen/`).
- **Order of events.** Table 1 matches the sheet, and the sheet matches a recipe built from Table 1's
  FBS statistics. The files do not show whether the statistics or the values came first.
- **Age and haemoglobin** appear in Table 1 but not in the sheet.

## Open checks

- We found no thesis, preprint or conference version of this work by the first or senior author (a web
  search on the title, the biomarker and the first two authors returned only the PLOS One article).
- The raw laboratory records, which could settle the 13 cells, are not available to us.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values
  entered the paper.

## Related reproductions

- Related flagged paper (reproduction repo built locally, not yet on GitHub): Al Mazrouei N., Al-Kubaisi K. A.,
  Abdel-Qader D. H., et al. "Digital health literacy as a predictor of patient safety culture: evidence from a
  multi-centre study of Jordanian nurses." *J Pharm Policy Pract* 2026, doi:10.1080/20523211.2026.2650578
  (PMC13072690); shared author Nadia Al Mazrouei (both papers list the University of Sharjah, Pharmacy
  Practice and Pharmacotherapeutics; the nurse paper gives ORCID 0000-0002-1339-9730). Its supplementary
  survey workbook is reproduced by `np.random.seed(123)` with normal draws scaled to Table 3 means and SDs. The
  two papers differ in seed, field and tables.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- The generator is the legacy Mersenne Twister (`np.random.seed(42)`, `numpy_legacy:normal`). Its normal
  draws come in pairs from the polar method, with the second value cached. 301 draws is an odd number, so
  the cache carries over into the MASLD call; `replay.py` uses successive `standard_normal` calls and
  `checks.py` (item 2) confirms they equal one continuous 500-draw call.
- The recipe is equivalent to an affine map of the raw draws, `a + b z`: control `a = 92.340`, `b = 7.412`;
  MASLD `a = 110.681`, `b = 19.452`. The screen finds the stream through a fitted map of this kind, with free `a` and `b`
  fitted to one block; the "Generator details" kit replays that fit (92.454 + 7.414 z for the controls),
  which is why it counts 79 of 93 cells, fewer than the recipe above.
- The screen's first run matched 93 control values (draws 407-499, the sheet rows after the first six
  controls) and no MASLD block; screening the MASLD rows alone matched draws 301-392.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0333581.s005.xlsx [Sheet1], column 'FBS' | `np.random.seed(42)`, then `np.random.normal(92.45429453215772, 7.413982116309588, 500)` | — | 407–499 | 79 of 93 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `pone.0333581.s005.csv` | transcription of the supplementary sheet, with its own column names |
| `replay.py` | regenerates `FBS` with NumPy only, writes `compare.csv`, exits non-zero on a mismatch |
| `compare.csv` | `Serial`, `Group`, `FBS_published`, `FBS_generated`, `FBS_diff` for all 199 rows |
| `checks.py` | the supporting observations above |
| `screen/` | saved `rngdetect screen` outputs for the whole sheet and for each group |
| `requirements.txt`, `.gitignore` | `numpy`, `pandas`, `scipy`; `sources/` is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) received no specific funding for this work."
