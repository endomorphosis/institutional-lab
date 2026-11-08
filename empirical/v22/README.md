# v22: calibrated monthly labor transitions, with a failed predictive check

A new, **independent CPS component**, not an upgrade of the ACS cross-section
into a linked individual/household model. Existing v21 inputs/runtime are unchanged.

## Result

A constant monthly E/U/N transition matrix fitted to **2022–2023** loses all
reported aggregate **2024** comparisons. Retain it as a transparent calibrated
benchmark, not a recommended forecasting model or a validated society model.

| Evaluation MAE | Constant fitted matrix | Baseline |
|---|---:|---:|
| Conditional core flows, thousand persons/cell-month | 216.919 | 168.760 (last-month matrix) |
| Transition probability/cell-month | 0.009949 | 0.006089 (last-month matrix) |
| One-step closed-system stocks, thousand persons/state-month | 283.509 | 190.000 (unchanged stock) |
| Scope-conditioned reconstruction stocks, same units | 312.492 | 217.139 (identity + same scope) |
| Recursive closed-system stocks, same units | 554.370 | 376.361 (fixed Dec2023 stock) |

Recursive results are an additional retrospective diagnostic added during
implementation, not an initial protocol comparison. All nine flow-cell errors,
three state errors, signed biases and monthly discrepancies are retained in
`validation/empirical_labor/retrospective.json`. In particular, one-step U MAE
is 390.177 thousand versus 150.417 for persistence; near-total-mass agreement
cannot conceal the unemployment miss.

## Sources and scope

- [BLS CPS flow-series definition](https://www.bls.gov/cps/cps_flows.htm).
- [Official series catalog](https://www.bls.gov/webapps/legacy/cpsflowstab.htm).
- [BLS gross-flow estimation methods](https://www.bls.gov/opub/mlr/2005/09/art1full.pdf).
- Official API POST request and full response retained under `sources/`.

666 retained observations cover 37 months (December 2021–December 2024), with
18 series: E/U/N stocks, nine core transitions, three other inflows and three
other outflows. Units are **thousands of persons**, seasonally adjusted,
United States civilian noninstitutional population age 16+, both sexes. A flow
month denotes its destination month; first letter denotes the previous status.
`O` denotes the external survey-scope/control account, not a fourth social state.
Retrieval date, exact series IDs, raw hashes, source labels and frozen windows
are in `manifest.json`. These are revised current-vintage observations, not
historical real-time vintages. Seasonal factors can incorporate later information.

The CPS rotation design allows adjacent-month matching for overlapping
households, not a full longitudinal census. BLS methodology addresses unmatched
respondents, rotation-group effects and population changes through adjustment
and raking to stock margins. Classification errors can inflate gross transitions;
reconciliation is not proof of true individual histories. These are estimated
survey masses, not independent person-trials. No uncertainty intervals are
manufactured from their sizes. The retained methodology PDF provides details.

## Calibration and accounting

For origin i and destination j, `P[i,j] = sum_training F[i,j] /
sum_training,sum_j F[i,j]`. This pools 24 months by estimated core exposure,
not equal-weighted monthly probabilities. Rows/columns are ordered E,U,N.
`calibration.json` is a separately retained training-only result; the runner
reproduces the fit from the same verified raw data.

For supplied origin stocks x, external outflows o and inflows b, the monthly
operator is `(x - o) P + b`. It checks finite/nonnegative core stocks, feasible
outflows, probability rows and conservation; it does not clip invalid inputs.
Signed external control adjustments are accepted only if resulting core and
final masses remain nonnegative. Default zero scope makes a closed-cohort
stationarity scenario. This is not a calibrated external-population model.

Other flows contain age 16 entry, estimated deaths and population-control terms.
They are **not identified demographic or labor hazards**. Source row reconciliation
`sum_j F[i,j]+out[i]-prior_stock[i]` and column reconciliation
`sum_i F[i,j]+in[j]-current_stock[j]` remain explicit: absolute residuals are
at most 1 thousand across the 36 assessed month pairs. They are not fitted away.

Conditional flow assessment supplies observed outcome-month origin core mass.
Scope-conditioned reconstruction supplies observed outcome-month scope terms.
Both contain outcome information and are explicitly **not forecasts**. Closed
one-step forecasts use only prior stocks and the fixed training matrix, with
scope set to zero. The recursive diagnostic starts once in December 2023 and
feeds its own stocks forward 12 times; its persistence baseline stays fixed.
Equal cell/state weighting defines each aggregate MAE, not survey precision.

## Reproduce offline

From the recovered source checkout:

```sh
python empirical/v22/fetch_sources.py --verify
python -m empirical.v22.evaluate --output runs/labor-retrospective.json
PYTHONPATH=. python -m unittest discover -s tests -p 'test_empirical_labor*.py' -v
PYTHONPATH=. python validation/empirical_society/check_components.py
```

The runner verifies source hashes and regenerated CSV before assessment. It
requires complete consecutive months and writes only outside the empirical input
tree. `--refresh` in the fetcher explicitly refreshes this v22 evidence; do not
use it to reproduce the retained revision vintage. Offline tests need no network
or third-party dependencies. The legacy package CLI is unavailable in this
component-only checkout; no wheel/full-engine release is claimed.

## What this does not identify

No age/sex/household joint, wage or income mobility, employment duration,
labor demand, job-to-job transition, migration, household formation, genetic,
institutional or regime causal mechanism is calibrated here. E-to-E may include
employer changes. CPS status and ACS household income cannot be silently joined.
The short training/evaluation span does not test recessions or pandemic dynamics.
The negative forecast result motivates additional evidence/model comparison,
not retuning on this test year and calling the result an independent validation.

## Opt-in recency-weighted development model

`institutional_lab.empirical_labor_adaptive.fit_adaptive` now provides a separate,
opt-in time-varying model. It does not alter the constant model, source vintage,
existing calibration or retained retrospective result. For forecast month t,
training runs contiguously from January 2022 through t-1. Each core flow cell is
pooled with calendar weight `2 ** (-month_age / half_life_months)` and then each
origin row is divided by its weighted exposure. Age is relative to t-1 so the
latest month has weight one. Measuring age from t instead would multiply all
weights by a common factor and give the same probabilities; the t-1 anchor
avoids unnecessary numerical underflow. Older weights may underflow to zero
for very short half lives. Every pooled origin must retain positive finite
exposure, and all existing matrix/accounting checks still apply.

Inputs must be strictly chronological, unique `YYYY-MM` rows, with no missing
months and the final row exactly one month before the explicit forecast month.
Current/future rows are rejected. Half life must be positive, finite and numeric,
not boolean. All nine flow cells are nonnegative finite masses in **thousands
of persons**. Weighted exposures are diagnostic weighted survey masses, **not
effective sample sizes or independent trial counts**. E/U/N ordering and the
external signed scope ledger remain unchanged. The source is already seasonally
adjusted; this model applies **no additional seasonal adjustment**.

The default half life is 12 months, chosen for this implementation without
optimizing over alternatives. This design followed inspection of the original
2024 losses, so the new report explicitly calls 2024 **previously inspected
development evaluation, not a holdout**. Alternative half lives are sensitivity
analyses, not an optimizer or new validation sample. Revised-vintage seasonal
factors may themselves use later information, so even chronological code does
not establish historical real-time forecasting.

```sh
python -m empirical.v22.adaptive_evaluate --output runs/labor-adaptive-development.json
python -m empirical.v22.adaptive_evaluate --half-life-months 6 --output runs/labor-adaptive-sensitivity-6.json
python -m unittest tests.test_empirical_labor_adaptive tests.test_empirical_labor_adaptive_evaluate -v
```

The runner verifies the unchanged official source bundle, retains its manifest
and CSV hash, and refuses to overwrite existing reports or write inside the
empirical input tree. Each monthly result records its entire training calendar,
weights and fitted matrix. Only preceding-month observations enter that month's
fit. Each strategy's full monthly signed errors and cell-level aggregate MAEs
are retained, including unfavorable comparisons.

| Development MAE | Adaptive (12 months) | Fixed 2022–23 | Last-month matrix | Persistence |
|---|---:|---:|---:|---:|
| Conditional core flow, thousand persons/cell-month | 164.419 | 216.919 | 168.760 | 3453.611 |
| Transition probability/cell-month | 0.006987 | 0.009949 | 0.006089 | 0.131675 |
| Closed one-step stocks, thousand persons/state-month | 237.663 | 283.509 | 292.021 | 190.000 |
| Sequentially updated closed-stock path, same units | 475.936 | 554.370 | 379.809 | 376.361 |

Persistence uses the identity transition matrix. Conditional flow errors supply
outcome-month core exposure and are **not unconditional forecasts**. One-step
stocks use each actual preceding stock. The recursive/closed-stock path starts
from December 2023 stocks and does not reset to observed stocks, but adaptive
and lagged matrices are updated using newly observed prior-month flows. It is
therefore a **sequentially updated path, not a fixed-origin twelve-month-ahead
forecast**. The fixed matrix and persistence receive no such flow updates;
lagged-matrix recursion is the corresponding updated reference. Closed paths
omit external population/scope changes.

The adaptive model improves some descriptive scores, but loses probability
error to the last-month matrix, one-step stock error to persistence, and recursive
stock error to both updated lagged and persistence references. No blanket
superiority is claimed. Recency weighting does not identify labor mechanisms,
duration dependence, wages, institutional causes, demographic coupling or a
validated whole-society model. No uncertainty interval is inferred from CPS
aggregate masses, and no held-out or causal validity is established.

## Fixed-origin multi-month forecasts

`forecast_closed(stocks, matrix, horizon_months)` in
`institutional_lab.empirical_labor` propagates one initial E/U/N stock vector
through a **single frozen matrix**, without future observations or stock resets.
It validates finite nonnegative stocks and a stochastic matrix, requires a
nonboolean integer horizon from 0 through 1200, and returns each horizon's stocks,
core flows, per-step and initial-to-current conservation residuals. Zero horizon
returns the validated initial state and an empty history. Inputs are detached
and not mutated. All masses use consistent caller units; CPS evaluation uses
thousands of people. No external scope flows are included.

`empirical.v22.fixed_origin_evaluate` freezes four matrices at December 2023:
12-month-half-life adaptive and pooled fixed matrices both use January 2022
through December 2023; lagged uses December 2023 alone; persistence uses identity.
Starting from December 2023 stocks, each predicts all 12 months of 2024 without
refitting, resetting to observed stocks or using outcome-month core exposures.
The report retains all stocks, flows, horizon-specific signed errors and aggregate
state/horizon MAE. Unlike the separate adaptive walk-forward path, even its later
forecasts do not consume newly observed prior-month flows.

```sh
python -m empirical.v22.fixed_origin_evaluate --output runs/labor-fixed-origin-development.json
python -m unittest tests.test_empirical_labor_fixed_origin -v
```

Source hashes and regenerated CSV are verified before evaluation. The CLI refuses
existing outputs and writes outside the empirical input tree. The retained result
is `validation/empirical_labor_fixed_origin/development.json`; existing reports
and model defaults are unchanged.

| Frozen strategy | Stock MAE, thousand persons/state-month |
|---|---:|
| Adaptive, 12-month half life | 487.264 |
| Pooled 2022–23 | 554.370 |
| December 2023 matrix | 2713.246 |
| Persistence | 376.361 |

Adaptive improves on the other fitted matrices but **still loses to persistence**.
The poor frozen last-month path is retained, not replaced by its more favorable
walk-forward result. This is already-inspected 2024 **development evaluation**,
not an optimizer, independent holdout or causal assessment. Source revisions and
seasonal factors may incorporate later information, so chronological matrix
freezing does not reproduce an authentic historical real-time forecast. Closed
stock errors include omitted external scope changes. No uncertainty interval,
behavioral identification or whole-society validity is established.

## Exploratory rolling-origin endpoint evaluation

`empirical.v22.rolling_origin_evaluate` extends the single December-2023 origin
without adding a new model, tuning parameters or changing defaults. Training
always starts January 2022 and requires at least 12 complete months. At each
eligible origin from December 2022 onward, it refits the 12-month-half-life
adaptive and **expanding pooled** estimators, uses that origin's monthly matrix
for the lagged reference, and identity for persistence. It then freezes every
matrix and the observed origin stocks for that entire path. No later observation
resets stocks or refits a matrix *within* a path.

Endpoints are scored separately at horizons 1, 3, 6 and 12 months when an observed
target exists. Eligible origin counts are respectively 24, 22, 19 and 13; the last
origin is November 2024 for h1, September 2024 for h3, June 2024 for h6,
and December 2023 for h12. Each first origin is December 2022 and each final target is December 2024.
Every origin, target, training window, fit, prediction and signed error is retained.

Per-horizon MAE averages the absolute E/U/N endpoint errors equally across states
and origins, with state-specific MAE and signed bias also reported. **There is no
pooled heterogeneous-horizon headline score.** A second set of scores uses only
the 13 common origins December 2022–December 2023 at every horizon, separating
horizon differences from changing origin composition.

All eligible origins, thousand persons/state-endpoint:

| Horizon | Origins | Adaptive | Expanding pooled | Lagged | Persistence |
|---|---:|---:|---:|---:|---:|
| 1 month | 24 | 244.183 | 255.532 | 299.222 | 221.972 |
| 3 months | 22 | 404.495 | 420.060 | 619.291 | 313.106 |
| 6 months | 19 | 602.357 | 617.672 | 966.189 | 392.860 |
| 12 months | 13 | 934.163 | 916.706 | 1742.429 | 621.026 |

Common 13-origin subset, same units:

| Horizon | Adaptive | Expanding pooled | Lagged | Persistence |
|---|---:|---:|---:|---:|
| 1 month | 242.956 | 242.648 | 338.179 | 249.795 |
| 3 months | 352.618 | 349.901 | 620.593 | 328.795 |
| 6 months | 563.314 | 559.173 | 1055.014 | 391.487 |
| 12 months | 934.163 | 916.706 | 1742.429 | 621.026 |

Adaptive loses to persistence at every full-sample horizon. On common origins it
loses to expanding pooled at every horizon and beats persistence only at h1.
Those differences show why changing origin composition cannot be ignored. All
unfavorable results are retained, with no selection of a favorable headline.

```sh
python -m empirical.v22.rolling_origin_evaluate --output runs/labor-rolling-origin-development.json
python -m unittest tests.test_empirical_labor_rolling_origin -v
```

The CLI verifies the retained source hashes/regenerated CSV, refuses overwrite
and input-tree writes, and preserves source provenance. The retained report is
`validation/empirical_labor_rolling_origin/development.json`.

This is **exploratory already-inspected development evaluation**, not a new
holdout. Overlapping windows and reused observations are dependent; no IID
confidence interval or p-value is supplied. Revised-vintage seasonal factors can
use later information, so chronological fitting is not historical real-time
forecasting. Closed paths omit external scope changes. More origins in this short
period do not establish prospective accuracy, regime robustness, causal effects,
or whole-society validity. Half life remains 12 months without optimization.
