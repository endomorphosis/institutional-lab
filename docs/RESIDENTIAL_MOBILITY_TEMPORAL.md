# Prior-year residential mobility composition

The opt-in `empirical.residential_mobility.temporal` workflow fits two descriptive
baselines from **actual official 2023 ACS B07001 estimates** and compares their
endpoint-category probabilities against the retained 2024 table. This adds a
data-derived reference model to the existing observation benchmark. It does not
turn the integrated society engine into a calibrated migration simulator.

The two tables describe current US residents age one and older, including
household and group-quarters residents. They compare current residence with
residence one year earlier. They are not counts of every move, origin-population
exit risks, political responses or linked individual histories. Annual interview
and lookback windows can overlap across years. A same-house endpoint includes
moving away and returning; `from_abroad` includes Puerto Rico and US Island Areas.

## Retained observations and provenance

The new [2023 manifest](../empirical/residential_mobility/prior_2023/manifest.json)
records the actual retrieval time, exact official URLs, byte lengths and SHA256
hashes. The repository retains the **unmodified header and national row** from
the full 2023 table and the complete official metadata JSON. The original full
multi-geography download was checked during preparation but is not bundled.
Both the complete table and its retained excerpt produced the same 96 estimates
and 90% count MOEs, matching all official cell labels and 22 exact partitions.

2023 totals are 331,383,809 residents: 291,381,909 same-house, 19,949,058 within
county, 10,077,853 different-county/same-state, 7,550,415 different-state and
2,424,574 from-abroad. No estimate or MOE is imputed or normalized to another
source. Every 2023 and 2024 count/MOE is retained in the generated report.

Offline loading verifies retained hashes and labels, then extracts counts again.
It does not trust editable derived probabilities. Supplying the complete original
2023 download additionally checks its recorded hash and byte-for-byte extraction.
Hashes establish local consistency, not government authentication or resistance
to coordinated changes in data and manifest. Existing 2024 source files are
unchanged. These federal statistical tables are public-domain US government
works; no agency endorsement or blanket license to logos is implied.

Official sources:

- [2023 national-table source](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/1YRData/acsdt1y2023-b07001.dat)
- [2023 B07001 metadata](https://api.census.gov/data/2023/acs/acs1/groups/B07001.json)
- [2023 subject definitions, Residence 1 Year Ago, printed pp. 129–131](https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2023_ACSSubjectDefinitions.pdf)
- [2024 subject definitions, Residence 1 Year Ago, printed pp. 131–134](https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2024_ACSSubjectDefinitions.pdf)
- [2024 ACS population-estimate comparison note](https://www.census.gov/content/dam/Census/programs-surveys/acs/tech-doc/user-notes/2024-acs-1-year-research-note.pdf)

The two subject-definition sections were inspected during preparation and retain
the substantive endpoint scope. Their concept histories list the 2008 question
change, not a new 2023/2024 break. This bounded check is not a complete comparability
audit. The definition PDFs are referenced, not bundled with this increment.
2023/2024 ACS population controls use different vintages; the 2024 international
migration methodology change can affect year-to-year comparisons. Survey sampling,
nonresponse, imputation and coding uncertainty remain.

## Models and strict temporal input separation

`fit_baselines(prior_rows)` accepts only one complete extracted prior table. It
returns exact rational distributions for all 15 source age bins:

1. `prior_age_profile`: each age's five 2023 category shares, 60 free proportions
   across 15 categorical rows. No age smoothing or behavior parameter is fitted.
2. `prior_pooled`: the five national 2023 shares repeated for every age, four free
   proportions. This is the age-blind baseline, not an equal-age average.
3. `always_same_house`: probability one on same-house for every age. This is a
   transparent deterministic no-change baseline, not a fitted mechanism.

The public source workflow fits these models before loading the target table.
2024 counts cannot enter their estimates. Tests replace target observations with
a different coherent table and verify that every fitted probability is unchanged.
The probability rows can serve as an explicitly descriptive endpoint-composition
reference. They must not be used as transition hazards without a new justified
exposure, time and geographic model. The existing simulator and observer coverage
gate remain unchanged; the household-only integrated engine still cannot pass
the national ACS benchmark contract.

## Scores, weights and results

For prediction p and observed category-share vector q within an age bin:

- Total variation (TV) = half the sum of absolute share differences.
- Expected categorical Brier = 1 + sum(p²) − 2 sum(pq).
- Observed-distribution term = 1 − sum(q²).
- Excess Brier = sum((p−q)²).

Expected Brier equals the observed-distribution term plus excess Brier exactly.
It is an algebraic survey-mass-weighted score, not a log likelihood or independent
person-level validation. A perfect match to q has zero excess Brier, not usually
zero expected Brier. No independent sample size or survey precision follows from
the population total. All arithmetic uses `Fraction`; JSON ratios are exact
strings, while the following display values are rounded.

Each score is summarized under equal-age, 2023-age and 2024-age weights. These
answer different questions; no favorable weighting is selected after inspection.
Only the last uses target composition. Under **2024 age weights**:

| Method | Mean within-age TV | Expected Brier | Excess Brier |
| --- | ---: | ---: | ---: |
| Prior age profile | 0.00389505 | 0.21071530 | 0.00003575 |
| Prior pooled | 0.05499877 | 0.21654499 | 0.00586544 |
| Always same house | 0.11762824 | 0.23525647 | 0.02457692 |

The age profile has lower TV and excess Brier than the age-blind baseline in **all
15 age bins** of this comparison. The largest age-profile TV is 0.02179648 among
18–19-year-olds. This supports retaining age structure in a descriptive baseline;
it does not identify why people move or establish demographic fairness.

The separate **pooled national comparison reverses the ordering**: TV is
0.00355044 for the age profile versus 0.00334839 for the age-blind baseline.
Pooled excess Brier is likewise slightly worse for the age profile. These values
condition predicted pooled composition on the observed 2024 age weights. They
are not population-count forecasts. Pooling permits opposite age-specific
errors to cancel, whereas the mean within-age discrepancy retains them. Both
views and all methods are preserved in the [full report](../validation/residential_mobility_temporal/retrospective.json).

## What this establishes, and what it does not

This is **retrospective development evidence**. The 2024 table had already been
inspected before this comparison was designed. Temporal separation of fitting
inputs does not make it an untouched holdout, a prospectively issued forecast,
an independent experiment or proof of statistical significance. No new forecast
date is inferred from hashes. Further model selection on these results is tuning.

Source count MOEs remain visible, but no covariance, share MOE, confidence
interval, p-value or independent-year assumption is fabricated. Results compare
point estimates. A measured descriptive age pattern is not an estimated migration
preference, admission effect, household transition, fiscal incentive, utility
scale or political treatment. No strategic-game parameters are fitted. No new
Lean theorem, simulation trial, institutional ranking, fairness finding or
whole-society validation is claimed. Historical failed benchmarks remain intact.

## Reproduce

From the full source checkout, with Python 3.10+ and no new dependencies:

```sh
python3 -m empirical.residential_mobility.temporal --output runs/mobility-temporal.json
python3 -m unittest empirical.tests.test_residential_mobility_temporal -v
# Optional, using your retained original official 2023 download:
python3 -m empirical.residential_mobility.temporal \
  --original-2023-table /path/to/acsdt1y2023-b07001.dat \
  --output runs/mobility-original-verified.json
```

The report command refuses existing files, output symlinks and paths resolving
inside empirical inputs or historical trees. It performs no network request,
source refresh or source rewrite. These path guards are not protection against
hostile concurrent filesystem changes. Tests cover byte preservation, source
corruption, complete-table identities, fitting isolation, exact one-hot Brier
enumeration, all three weightings, the unfavorable pooled comparison, retained
report reproduction and guarded writes. `make check` includes these tests.
