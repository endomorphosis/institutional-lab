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
