# Prior-transition calibration of state mobility profiles

The [geographic comparison](RESIDENTIAL_MOBILITY_GEOGRAPHIC.md) found that local
age profiles usually beat national ones on 2024 state-age outcomes, but not in
every state. The opt-in `empirical.residential_mobility.shrinkage` workflow now
**fits one shared blending coefficient using an earlier observed transition**.
It estimates that coefficient from 2022 profiles and 2023 outcomes, then uses
2023 profiles to predict the already-inspected 2024 composition.

The fitted state weight is **0.8910513350292882**, leaving about **10.9%** weight
on national age profiles. No 2024 observation or evaluation weight enters the
coefficient or the prediction inputs. This is a concrete aggregate predictive
calibration, not calibration of a movement mechanism or the society simulator.

**This is retrospective development evidence, not held-out validation.** The
model family was chosen after 2024 had already been inspected. Separating the
coefficient's input years does not undo that design history. There is only one
calibration transition and one later evaluation transition; neither supplies an
independent replication or proof of future generalization.

## Additional observed source

The new [2022 source bundle](../empirical/residential_mobility/prior_2022_states/)
contains the byte-exact header, national row and all 51 state/DC rows from the
[official Census B07001 table](https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/data/1YRData/acsdt1y2022-b07001.dat),
plus the complete [official metadata](https://api.census.gov/data/2022/acs/acs1/groups/B07001.json).
Its manifest retains actual retrieval timestamps, URLs, lengths and SHA-256
hashes for both the complete external download and the retained excerpt.
Existing 2023/2024 snapshots and reports are unchanged.

All **4,992 estimate/MOE pairs per year**, **1,144 within-geography partitions**
and **96 state-to-national estimate identities** are verified. All 192
estimate/MOE labels and concepts match the retained 2023/2024 metadata. MOEs are
retained in the source tables, not added, converted to sample sizes or used as
if category/state/year covariance were known.

Official [2022 subject definitions](https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2022_ACSSubjectDefinitions.pdf)
were compared with the corresponding 2023/2024 definitions. Residence 1 Year
Ago begins on printed page 126 in the 2022 document. The universe and category
meanings are comparable, but prose is not identical. In particular, 2023
changes missing-response allocation wording to the householder or certain
family members; 2024 further revises geographic/response wording and qualifies
allocation as generally applied. This does not establish identical operations.

These are official US federal statistical estimates and numerical facts. The
current Census copyright-policy page could not be independently verified in
this retrieval; source attribution is retained and no endorsement is implied.
Hashes establish retained-byte consistency, not authentication against a
coordinated source/manifest rewrite.

## One coefficient, two distinct transitions

For each state s, age a and category c, let L be the input-year local share and
N the input-year national age share. Prediction is

`p(s,a,c) = alpha * L(s,a,c) + (1 - alpha) * N(a,c)`.

The same alpha applies to all **765 cells** and **five categories**. It is a
convex combination of descriptive probability profiles, not a hierarchical
sampling model, uncertainty estimate or empirical Bayes posterior.

1. Form L and N using only 2022 estimates.
2. Fit alpha in [0,1] to 2023 observations, weighting each cell by its 2023
   estimated population divided by the national age-1+ population.
3. Freeze alpha, replace L and N with their 2023 estimates, and evaluate 2024.

With d = L - N, q the calibration outcome, and cell weights w, the excess Brier
objective is `C - 2 B alpha + A alpha²`, where
`A = sum w sum d²`, `B = sum w sum d(q-N)`, and `C = sum w sum(q-N)²`.
The numerical constrained solution clips B/A to [0,1]. If A and B are both
zero, predictions do not depend on alpha and the declared tie convention
chooses alpha = 0. A zero A with nonzero B is rejected.

The fit minimizes population-weighted **excess Brier**, equivalently expected
categorical Brier since its outcome-only term does not depend on alpha. It
does not optimize total variation, equal-state weighting or pooled national
error. Calibration loss is in-sample for this coefficient. The same 2023 table
also supplies the next prediction's input profile, as explicitly intended by
the rolling-transition design.

Exact rational cell terms are rounded to binary64 and summed with `math.fsum`
for the three normal-equation coefficients. The clipped numerical alpha is
retained as an exact rational representation of its decimal result:
`4455256675146441 / 5000000000000000`. An independent 60-digit Decimal test
checks the coefficient against the raw source columns within 2e-16. This is a
numerical fit, not an exact symbolic minimizer or a new formal theorem.

All prediction probabilities and cell/state/pooled scoring then use exact
`Fraction` arithmetic. Displayed scores are binary64. Cross-state summaries
use `fsum` over rounded exact weighted state scores, as in the earlier report.
The source hashes, fitted rational coefficient and deterministic prediction
recipe make every predicted probability reconstructible without duplicating
all profiles in the JSON report.

## Matched observed results, including unfavorable comparisons

All five earlier baselines remain unchanged, and a **fixed half blend** tests
whether fitting one weight improves on an untuned mixture. Every method sees
the same 765 evaluation cells. No state, age or loss is dropped based on result.

2024 target-state-and-age-weighted within-cell scores:

| Method | TV | Expected Brier | Excess Brier |
| --- | ---: | ---: | ---: |
| Calibrated blend | 0.01047025 | 0.21002917 | 0.00023789 |
| State age | 0.01064815 | 0.21004792 | 0.00025664 |
| Fixed half blend | 0.01326460 | 0.21014607 | 0.00035479 |
| National age | 0.02117134 | 0.21071530 | 0.00092403 |
| State pooled | 0.05569547 | 0.21610844 | 0.00631716 |
| National pooled | 0.05756060 | 0.21654499 | 0.00675372 |
| Always same house | 0.11762824 | 0.23525647 | 0.02546519 |

Relative to state-age alone, the fitted blend reduces excess Brier **7.31%**
and TV **1.67%** in these observed aggregate estimates. These are relative
point-score reductions, not precision estimates or percentage-point changes.
The expected Brier improvement is much smaller proportionally because its
outcome-only component is shared by all methods.

Equal-state, target-age weighting gives blend TV **0.01588439** versus
**0.01659667** for state-age, and excess Brier **0.00057289** versus
**0.00065033**. These alternative evaluation weights do not refit alpha.

The blend has lower TV in **42/51 states** and **500/765 cells**, and lower
excess Brier in **39/51 states** and **498/765 cells**. State-age wins the
remaining **9 states / 265 cells** for TV and **12 states / 267 cells** for
excess Brier. There are no ties. The loss-specific sets differ; win counts are
not independent trials, sample sizes, significance or universal dominance.

National pooling still favors simpler methods: pooled TV is **0.00357932** for
the calibrated blend, **0.00356665** for the fixed half blend, **0.00355044** for
national age and **0.00334839** for national pooled. State-age is **0.00358285**.
Pooled excess Brier has the same ordering. Thus the fitted blend improves
within-cell scoring without becoming the best national pooled baseline.
All seven methods, all evaluation cell/state scores, both weightings, pooled
results, comparison counts and calibration summaries are in the
[retained report](../validation/residential_mobility_shrinkage/retrospective.json).

## Interpretation boundaries

- These are endpoint shares among current residents age one and older,
  including group quarters. Same-house includes people who moved and returned.
  From-abroad includes Puerto Rico and US Island Areas. Current age and state
  are not origin ages and states. These are not departure hazards or move counts.
- National training includes each state. This is neither geographic holdout
  nor independent state/national evidence. Local sampling variability is real,
  but the blending weight is not an estimate of its variance.
- National blending can assign mass to physically impossible geographic
  categories, notably different-county/same-state residence in DC. This
  limitation is retained, tested and disclosed, not silently repaired after
  looking at outcomes. The comparator is not a feasible movement simulator.
- Survey sampling, nonresponse, imputation, population-control vintages,
  overlapping interview/lookback windows and the 2024 international-migration
  methodology change remain relevant. The three tables are not linked
  individual histories or assumed statistically independent measurements.
- Target composition is used only for evaluation and pooled standardization.
  No method forecasts population totals. No confidence interval, p-value,
  fairness finding or political comparison is inferred from these scores.
- The integrated engine remains household-only and fails national ACS scope
  coverage. No simulator parameter, institutional utility, default model or
  historical result is changed. No new Lean theorem or simulation assay is
  claimed. Institutional rankings and whole-society calibration remain absent.

## Reproduce

```sh
python3 -m empirical.residential_mobility.shrinkage --output runs/mobility-shrinkage.json
python3 -m unittest empirical.tests.test_residential_mobility_shrinkage -v
# Optional original-download and byte-extraction verification:
python3 -m empirical.residential_mobility.shrinkage \
  --original-2022-table /path/to/acsdt1y2022-b07001.dat \
  --output runs/mobility-shrinkage-original.json
```

No new runtime dependency or network access is needed. Inputs and source labels
are checked before use. The CLI refuses existing reports, output symlinks and
paths inside empirical inputs or frozen history; it is not a defense against
hostile concurrent filesystem changes. Tests cover raw-source decimal fitting,
clipping and degeneracy, exact convexity/endpoints, malformed inputs, source
integrity, target-replacement invariance, unchanged earlier scores, unfavorable
outcomes, complete coverage, output guards and retained-report reproduction.
`make check` includes these tests.

## Later-year transfer protocol

The [2025 freeze](RESIDENTIAL_MOBILITY_2025_FREEZE.md) commits the exact
2024-origin prediction digest, the earlier state/national coefficient and
scoring rules before retrieving 2025 outcomes for this evaluation. It is a
new evaluation design, not a prospective forecast before public release.
