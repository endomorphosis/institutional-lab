# Retrospective DC PUMS age-profile transfer

This compares two simple predictions formed from the **2023 DC one-year PUMS**
with the separately retained 2024 DC PUMS outcome estimates:

1. Persist the changed-residence share separately in each of 15 age bins.
2. Use the 2023 pooled age-one-plus share for every age.

Neither rule is fit using 2024 outcomes. Nevertheless the model family and
evaluation were chosen after 2024 inspection: this is **retrospective transfer,
not an untouched holdout or prospectively issued forecast**.

## Reproduce and results

From repository root:

```sh
python3 -m empirical.pums_mobility.transfer
python3 -m empirical.pums_mobility.transfer --source-zip /path/to/csv_pdc_2023.zip
python3 -m unittest empirical.tests.test_pums_transfer -v
```

The retained report is `validation/pums_mobility_transfer/report.json`.

| Weighting | Prior age-profile Brier | Prior pooled Brier | Age minus pooled | Target-only SDR SE |
|---|---:|---:|---:|---:|
| Target population | 0.2900583 | 0.3198864 | -0.0298281 | 0.0054213 |
| Equal age bins | 0.2773877 | 0.3174021 | -0.0400144 | 0.0084145 |

The age-profile rule has lower aggregate point loss under both weightings.
It loses to the pooled rule in ages 35–39 and 50–54; those cells remain in the
report. These subgroup losses and the fixed-rule SEs are descriptive diagnostics,
not independent trials or tests of generalization. No statistical significance
or full comparison-confidence claim is made.

## Sources and verification

The new prior-year manifest retains original source URLs and hashes. Only
aggregates and the exact DC excerpt of official verification rows enter Git;
the original public person archive remains an external reproducibility input.

- [2023 DC person archive](https://www2.census.gov/programs-surveys/acs/data/pums/2023/1-Year/csv_pdc.zip)
- [2023 PUMS dictionary](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2023.txt)
- [2023 official verification estimates](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/estimates/pums_estimates_23.csv)

The 2023 and 2024 dictionaries use the same required age, mobility-status and
person-weight variables for this pilot. The universe remains current DC PUMS
residents aged one or older, with MIG=2/3 combined as changed residence.
It is not B07001's five-category estimator.

The 2023 full estimates and rounded replicate SE/MOE are checked against the
published total-population, age 0–4 and age 20–24 verification statistics.
All age-bin full and replicate sums reconcile with the corresponding pooled
source. No person identifiers or rows are retained in the repository.

## Score and target-only replicate diagnostic

Use the categorical Brier score with **two categories**, changed residence
and same house. For moved probability p and outcome share r, expected score is

`2*(p*p - 2*p*r + r)`.

The factor two matters: this is not the single-outcome binary squared-error
convention. Both baselines retain all 15 cell scores. Aggregate scores use
either target population weighting or equal age-bin weighting; these answer
different descriptive questions.

For every target replicate, recompute target age shares and, for the population
objective, target age composition weights. Keep both 2023 prediction rules fixed.
The paired age-minus-pooled difference is recomputed in every replicate before
applying the SDR factor 4/80. This preserves target-sample joint variation;
adding the two models' variances as though they were independent would not.

**This is target-only SDR variance treating the prior predictions as fixed.**
It omits uncertainty in the fitted 2023 probabilities and does not establish
coverage conditional on a random prior fit. Cross-year dependence is unresolved;
replicate number r in 2023 is not paired with replicate r in 2024. No independence
assumption is used to invent total variance. The conventional 1.645 multiplier
is reported as a target-only diagnostic, not a full forecast-comparison
confidence statement or a significance test.

## Boundaries

This one-state, one-transition comparison tests coarse endpoint composition.
It does not identify departure hazards, policy responses or institutional
quality. PUMS sampling/disclosure processing and ACS methodological changes
remain; sampling uncertainty does not include all nonsampling error. The
age-blind pooled comparator is deliberately simple.

A favorable point ordering or target-only interval cannot establish
generalization, causal benefit, effective institutional design or a calibrated
society model. No simulator default, earlier result or Lean theorem is changed.

A separate [prior-only refit variability audit](PUMS_MOBILITY_TRAINING_VARIABILITY.md)
now varies the 2023 fits with the 2024 estimates fixed. It does not supply
cross-year covariance or justify adding marginal variances into total uncertainty.

The [formal Brier algebra bridge](PUMS_BRIER_FORMAL_BRIDGE.md) proves the
integer score identities underlying this comparison, without claiming a
formal refinement of its Python implementation or empirical inputs.

A separate [age-composition/rate decomposition](PUMS_MOBILITY_DECOMPOSITION.md)
explains the arithmetic of the pooled 2023-to-2024 share change, without
causal attribution or cross-year uncertainty claims.

## Read-once input consistency

The pooled and age-profile loaders now read each target file once per evaluation.
Hash verification, structural checks, official verification, age-to-pooled
reconciliation, report provenance and downstream scoring use the same loaded
objects. Transfer, prior-only variability and decomposition do not reopen the
target manifests or aggregates after validation. All retained report values and
schemas remain unchanged.

This is per-file read-once consistency, **not an atomic multi-file filesystem
transaction**. Manifest hashes authenticate matching bytes relative to the loaded
manifest, not an independently trusted signature. The in-memory loader results
are intended for immediate read-only use; they are not immutable security
objects. No new claim about survey accuracy or empirical calibration follows.

A separate [logarithmic-score sensitivity audit](PUMS_MOBILITY_LOG_SCORE.md)
checks the same fixed predictions under expected log loss, with target-only
replication. It preserves the retrospective and uncertainty limitations above.
