# Oregon mobility: paired uncertainty prototype

**2024 ACS PUMS, Oregon, current residents age one and over.** A blend
of 2023 state-by-age and national-by-age published B07001 predictions
reduced four-category excess Brier by **7.80%** at the point estimate
(from 0.000426095 to 0.000392843). The paired difference (state-only
minus blend) was **+0.0000332520**, with target-sampling SE **0.0000236106**
and a normal-approximation 90% interval **[−0.0000055875, +0.0000720915]**.
The interval includes zero. This is a separate retrospective prototype,
not an uncertainty interval for the [2025 five-category result][2025].
Oregon is a single implementation test, not a representative selection
or a claim that this result generalizes.

## Design and crosswalk

- Fix the two predictors before scoring: 2023 Oregon age-specific
  persistence, and the 2023 Oregon–national blend using the already
  fixed 0.8910513350292882 state coefficient (originally fitted on
  2022→2023). No 2024 target observations enter the predictors.
- Keep four endpoints: same residence; different residence in the same
  state; different state/DC; from abroad. Sum the two same-state B07001
  probabilities before scoring. Public PUMS generally cannot recover
  that table's separate county categories. Use `MIG=1` for same residence,
  `MIG=3` with Oregon as prior state for within-state, and other states/DC
  for interstate. `MIG=2` or a Puerto Rico origin (`MIG=3, MIGSP=072`)
  is from abroad, matching the U.S. definition in [Census subject
  definitions][defs], printed p. 132. The Oregon archive did not contain
  the latter case; a synthetic check covers it.
- 44,088 of 44,395 current Oregon person records qualify, including 2,613
  group-quarters records. The four unweighted counts are 38,781 /
  3,905 / 1,204 / 198; the full weighted age-one-plus population is
  4,237,948. Total population, group quarters, ages 0–4 and ages 20–24
  reproduce the official full estimates and rounded SE/MOE. No person
  identifiers are retained. The [input manifest][manifest] pins the
  archive and [retained aggregates][aggregates].
- For each full or replicate weight independently, score both fixed
  predictions on the same records and recompute the population
  denominator. The outcome-only component cancels between expected
  one-hot Brier and excess Brier. Compute SDR variance from the 80
  differences relative to the full-sample difference, with multiplier
  4/80 per [Census accuracy guidance][accuracy], pp. 12–13. Signed
  replicate weights are not clamped. The 7.80% is a descriptive point
  ratio; the interval is for the absolute paired difference, not that
  percentage. Replicate quantiles are not confidence limits.

## Evidence boundary

**Formal:** Lean checks denominator-cleared contrast cancellation,
signed aggregation and preservation of mass under category merging.
It does not prove that the survey, code crosswalk, or interval is valid.
The existing [binary Brier bridge][binary] handles two-category scores.

**Empirical:** This is a retrospective comparison conditional on fixed
predictions. It excludes source-year sampling and coefficient-estimation
uncertainty, nonsampling error, and across-year dependence. PUMS is an
ACS subsample, not independent validation of published ACS results.
The measurement is the status of current residents at two endpoints,
not move histories, intent, feasible exit, or departures from Oregon.

**Simulation:** No simulator parameters, exit rules, or institutional
outcomes changed. The prototype gives a way to quantify target sampling
variation for a mobility observable, not evidence for or against a regime.
A 2025 PUMS sensitivity would need a separate nationally scoped freeze
and a release-specific crosswalk audit before looking at those outcomes.

```sh
python -m validation.acs_pums_paired.assay
# Independently obtained official archive, verified against the manifest:
python -m validation.acs_pums_paired.assay --source-zip /path/to/csv_por.zip
python -m unittest discover -s empirical/tests -p test_acs_pums_paired.py
```

[2025]: RESIDENTIAL_MOBILITY_2025_RESULTS.md
[binary]: PUMS_BRIER_FORMAL_BRIDGE.md
[manifest]: ../validation/acs_pums_paired/manifest.json
[aggregates]: ../validation/acs_pums_paired/aggregates.json
[defs]: https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2024_ACSSubjectDefinitions.pdf
[accuracy]: https://www2.census.gov/programs-surveys/acs/tech_docs/pums/accuracy/2024AccuracyPUMS.pdf
