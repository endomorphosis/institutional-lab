# Prior-only categorical trend forecasts

## Question and design

Does carrying the recent change in state-by-age residential-mobility endpoint
shares forward outperform simply repeating the latest profile?

This retrospective extension uses the retained, integrity-verified ACS B07001
2022 and 2023 estimates to construct 2024 forecasts for all 51 state/DC
jurisdictions, 15 age bins and five endpoint categories. No geography or age bin
is selected using outcomes. For each state-age cell, let p22 and p23 be the
category proportions in those two input years. Three fixed scenarios predict:

- `state_age`: p23 (persistence, strength 0);
- `half_trend`: project p23 + 1/2 (p23 − p22);
- `full_trend`: project p23 + (p23 − p22).

The strengths are declared sensitivity scenarios, not fitted parameters or an
optimization over 2024. All predictions and their hashes are constructed before
the target loader is called. Nevertheless 2024 has already informed repository
development: this is **not an untouched holdout or preregistered test**. Selection
of this forecast family is retrospective. No winner is installed as a simulator
default, and no claim of general superiority beyond this transition follows.

## Constrained extrapolation

Naive extrapolation can produce negative shares. The implementation uses the
unique Euclidean projection onto the probability simplex, not arbitrary clipping
and renormalization. Sort the raw coordinates descending; find the largest active
prefix whose last value exceeds (prefix sum − 1)/prefix length. Subtract that
threshold from all raw coordinates and truncate at zero. This conserves unit
mass exactly and minimizes squared distance to the extrapolated vector.

All profile ratios, projections and cell scores use exact rational arithmetic.
The report retains every projected cell and its exact L1 adjustment, as well as
canonical forecast hashes. Projection was needed for 59 of 765 half-trend cells
and 113 full-trend cells, versus none for persistence. This is a mathematical
probability constraint, **not** an enforcement of state-specific geographic
structural zeros or a fitted migration mechanism.

## Retained 2024 results

Lower is better. Excess categorical Brier is sum_c (prediction_c − target_c)^2;
it subtracts the target-dependent irreducible term from expected Brier loss.
Total variation is half the sum of absolute category differences. Neither is a
sampling test statistic here.

| Weighting / metric | Persistence | Half trend | Full trend |
|---|---:|---:|---:|
| Target-population excess Brier | 0.000256640 | 0.000394811 | 0.000656102 |
| Target-population TV | 0.01064815 | 0.01327408 | 0.01740717 |
| Equal-state, target-age excess Brier | 0.000650329 | 0.001046269 | 0.001725442 |
| Equal-state, target-age TV | 0.01659667 | 0.02123885 | 0.02737761 |
| Equal-state-age-cell excess Brier | 0.000799724 | 0.001254889 | 0.002033726 |
| Equal-state-age-cell TV | 0.01796109 | 0.02283449 | 0.02925793 |

Both trend scenarios worsen both metrics in **all 51 jurisdictions** when each
state is scored with its own target age-population weights. Local improvements
still occur: half trend improves Brier in 167 of 765 cells and TV in 157; full
trend improves Brier in 117 and TV in 101. There are no ties. The retained report
includes the ten largest adverse cell differences for each method/metric, not
just favorable cases.

The three overall weighting rules deliberately answer different questions:
individual-weighted loss across the covered target population; average state loss
with each state's target age mix; and equal weight for every state-age cell.
Target weights are evaluation quantities, not fitting inputs. Exact cell scores
are converted to binary64 and summed with `math.fsum` for these summaries.

The result is a useful negative benchmark: extending the single observed prior
change is worse than persistence in this 2024 retrospective comparison. It does
not show whether the reversal arises from survey noise, genuine changes, age
composition within bins, or other causes. No standard errors, covariance model,
significance claims or independent-state trial interpretation are supplied.

The [inherited comparability limitations](RESIDENTIAL_MOBILITY_TEMPORAL.md#retained-observations-and-provenance)
also apply: population-control vintages differ across years, and the 2024
international-migration methodology change can affect year-to-year comparisons.
Sampling/nonresponse, imputation and overlapping interview/lookback windows remain
relevant. The negative trend result must not be interpreted as a purely behavioral
reversal.

## Reproduction and limits

Run `python3 -m empirical.residential_mobility.trend`. The checked-in result is
`validation/residential_mobility_trend/report.json`. Source hashes cover the same
bytes used for each year's input. No source downloads or old report rewrites are
needed. Tests check active-set/KKT projection conditions independently, exact
mass preservation, zero-trend/unchanged-profile identities, malformed data,
original persistence scores, full reproduction, input preservation and target
replacement without any forecast changes.

These are cross-sectional shares among current residents, not origin-population
exit probabilities or longitudinal hazards. Matching age bins across years does
not track birth cohorts. The fixed trend has no household, labor, policy or
institutional mechanism. This adds an empirically scored forecast competitor,
not a calibrated society model, causal policy conclusion or institutional ranking.
