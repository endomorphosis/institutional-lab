# Pre-origin labor estimation-window sensitivity

`empirical.v22.window_sensitivity` evaluates six explicit pre-origin fits, without
changing existing models, reports, defaults or source snapshots. The forecast
origin is December 2023; the six scenarios cross pooled and recency-weighted
estimators with 12, 18 and 24 contiguous months ending at that origin. Their starts
are January 2023, July 2022 and January 2022. Every adaptive fit uses the same 12-month
half life. **Window truncation and recency weighting are different choices**;
neither is optimized here. Fit exposures, calendars, probabilities and differences
from pooled 24-month are retained.

All matrices are frozen at the origin, with the same observed December 2023 E/U/N
stocks. They forecast endpoints 1, 3, 6 and 12 months ahead without future stock resets
or refitting. Persistence retains those origin stocks. All signed errors and
state-averaged endpoint MAEs are kept; there is no winner selection or replacement
of defaults based on already-inspected 2024 outcomes.

| Fit | h1 MAE | h3 MAE | h6 MAE | h12 MAE |
|---|---:|---:|---:|---:|
| Pooled 12 | 150.000 | 275.169 | 582.575 | 941.825 |
| Adaptive 12 | 150.000 | 287.075 | 472.359 | 775.342 |
| Pooled 18 | 150.000 | 326.943 | 594.620 | 942.391 |
| Adaptive 18 | 150.000 | 299.976 | 505.047 | 812.943 |
| Pooled 24 | 150.000 | 311.460 | 580.541 | 924.547 |
| Adaptive 24 | 150.000 | 299.121 | 502.709 | 809.644 |
| Persistence | 200.000 | 432.333 | 281.333 | 549.333 |

These six choices are runner-defined after data inspection, not preregistered.
Units are thousands of people per state endpoint. In particular h12 scores only
December 2024, not the previous fixed-origin report's average across all 12 monthly
endpoints (so these numbers are different estimands). All fits lose to persistence
at 6 and 12 months despite beating it at 1 and 3 months. Endpoint errors include
omitted external population/survey-scope changes because paths are closed. Equal
h1 MAEs do not imply identical predicted compositions.

## Separate conditional finite-cohort moments

For each fit and horizon the existing `endpoint_moments` API computes analytic
mean/covariance for the **same stipulated synthetic initial counts (600,50,350)**.
This is not a random CPS sample or the observed national stock vector scaled by
an estimated sampling mechanism. It is an explicitly separate normalized-size
simulation scenario, with core transitions fixed to each fitted matrix.

For h12, across the six fits, expected synthetic counts range:

- E: 608.474–609.379
- U: 22.499–22.946
- N: 367.812–368.663

Each fit's conditional covariance is retained separately. For example pooled 24-month
has diagonal variances approximately (214.876,22.085,210.155) persons squared.
These variances describe independent-person stochastic realization **conditional
on one fixed matrix**, not uncertainty about that matrix, source survey data or
model specification. The expected-count spread is a deterministic sensitivity
comparison across choices, not a distribution of model probabilities. It is not
combined with conditional covariance, averaged into an ensemble, or interpreted
as a confidence/credible interval. Units differ: means are synthetic persons,
variances persons squared, while observed forecasts above are thousand-person
stocks. Their raw magnitudes must not be conflated.

The sensitivity range intentionally excludes persistence, which is retained as a
separate comparator. Statewise forecast/mean and matrix-entry ranges retain IDs of every exact
extremizing fit. Different components can come from different fits; the assembled
minimum/maximum vector or matrix **need not be any coherent model**. Envelope
matrices are never passed to the simulator. Persistence moments are shown too:
conditional covariance is zero for its deterministic identity path, not a claim
of zero real-world forecasting uncertainty.

## Reproduction and limits

```sh
python -m empirical.v22.window_sensitivity --output runs/labor-window-sensitivity.json
python -m unittest tests.test_empirical_labor_window_sensitivity -v
```

The CLI verifies retained source hashes/regenerated CSV, refuses overwrites and
writes outside the empirical input tree. The retained report is
`validation/empirical_labor_window_sensitivity/development.json`. Tests verify
exact windows, source/input guards, error/range arithmetic, report reproduction,
input immutability and invariance of all fits/predictions/moments to changes in
future 2024 rows (only scores change).

This is **already-inspected development sensitivity**, not a new holdout or a
model-selection recommendation. Revised vintages and seasonal factors can use
later information, so chronological estimation alone does not recreate a real-time
forecast. No uncertainty interval, causal estimate, regime robustness, population
joint identification or whole-society validation is established.
