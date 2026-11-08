# Explicit open finite labor cohort

`empirical_labor_open_cohort` is a separate opt-in simulator and analytic moment
API. Existing closed simulator outputs and society defaults are unchanged.
It combines a fixed validated CPS-core E/U/N matrix with **supplied** per-origin
exit probabilities and an exact-length deterministic integer arrival schedule.
These gross exits/entrants are scenarios, not inferred BLS signed O controls,
migration estimates, demographic events or new calibration.

**N means not in the labor force, within the E/U/N universe.** E/U-to-N movement
is already a core transition. The fourth state, outside, means departure from the
tracked cohort/universe, not ordinary labor-force exit. Outside absorbs and counts
cumulative departures. The same departed person does not return; scheduled arrivals
are new independent entrants. No identity linkage or causal demographic mapping
is inferred.

```python
from institutional_lab.empirical_labor_open_cohort import (
    simulate_open_cohort, open_endpoint_moments)
inputs = dict(exit_probabilities=(.01,.02,.01),
              arrivals=[(5,1,2)]*12, horizon_months=12)
trace = simulate_open_cohort((600,50,350), fitted_matrix, seed=7, **inputs)
moments = open_endpoint_moments((600,50,350), fitted_matrix, **inputs)
```

Each initial resident first exits with the supplied probability for their origin
state. Survivors transition using that origin's core matrix row. The implementation
uses one equivalent four-way categorical draw, then aggregates integer flows.
End-of-month arrivals are added afterwards and cannot exit or transition until
the next month. Counts are synchronous, with no same-step double moves. The exact
integer ledger is `active_final = active_initial + cumulative_arrivals - exits`.
Every month's origin exits, surviving 3×3 flows and arrival counts are retained.

The core matrix is validated/canonicalized as in the closed simulator. The applied
four-way probabilities are widths of cumulative thresholds
`retention*p0`, `retention*(p0+p1)`, `retention`, where retention is one minus the
supplied exit probability. Zero and certain exits remain exact. Supplied and
applied core matrices, supplied exit probabilities, the full schedule and the
augmented matrix are reported in both simulation and moments outputs. Finite
floating-point/pseudorandom resolution is not an exact continuous-uniform oracle.

Counts/arrivals must be three nonnegative nonboolean integers; exit probabilities
must be three finite numbers in [0,1]; seeds are bounded integers as in the closed
API. Horizon is 0–1200 and the schedule must have exactly that many entries,
including an empty schedule for zero months. Before loops, validation bounds the
initial cohort plus **all** arrivals by 2,000,000, and sums the possible active
population before each month's arrivals (assuming no departures) to enforce at
most 2,000,000 person-month draws. It rejects excess even if supplied exits would
probably reduce actual work. No unbounded population loops, new dependencies or
global RNG changes are introduced. Inputs are not mutated.

## Conditional moments with random survivor totals

The augmented four-state transition Q contains surviving core probabilities,
origin exits and an absorbing outside row. For each deterministic-size independent
entry cohort g, let q_g be its current four-state distribution. Maintain the
nonnegative symmetric Gram matrix:

```
G = sum_g n_g q_g q_g^T
G_next = Q^T G Q + diag(end_of_month_arrivals_EUN, 0)
```

Initially G is diagonal with the fixed initial counts. Because every q_g sums to
one, its row sums give the augmented mean. Covariance off-diagonals are `-Gjk`;
each diagonal sums its off-diagonal positive pair weights. Thus the four-state
covariance is a graph Laplacian, computed with mirrored pair entries and no
negative-variance clipping. The active 3×3 submatrix has a **random total**, so its
entries generally sum to positive survivor-total variance. The complete 4-state
rows sum to zero: active plus outside equals the deterministic total introduced.
The outside variance equals active-total variance.

This constant-size recurrence is O(horizon), not a sum over all arrival cohorts
at every endpoint. Floating Gram-total drift is reported and normalized only
within checked 1e−12 relative tolerance; excessive drift raises. Expected active,
outside and arrival accounting residuals are retained monthly. Formulas are
analytic conditional moments evaluated in floating point, not empirical survey
uncertainty. Last-month deterministic arrivals shift means without adding that
month's transition variance. With zero exits and arrivals the closed model's
law and moments are recovered within floating precision; exact seeded trace
identity across the two APIs is not promised.

## Retained demonstration

```sh
python -m empirical.v22.open_cohort_demo --output runs/open-labor-cohort.json
python -m unittest tests.test_empirical_labor_open_cohort -v
```

The runner verifies retained sources, fits only January 2022–December 2023 CPS core
flows and stipulates synthetic initial counts (600,50,350), exit probabilities
(.01,.02,.01), and monthly arrivals (5,1,2) for 12 months. Across 100 explicit seeds,
its expected final active stocks are approximately (596.915,23.271,353.987), expected
cumulative exits 121.827, and deterministic cumulative arrivals 96. The seeded
average active stocks are (594.60,22.46,354.96). Expected active total 974.173 plus
outside 121.827 equals 1,096 introduced residents.

`validation/empirical_labor_open_cohort/demonstration.json` retains exact scenario
inputs, moments, all seed endpoints and the first full integer trace. These are
conditional simulator results, not observed entrant distributions, a holdout,
causal institutional effects or whole-society validity. There is no automatic
ACS household, age/sex population or empirical society coupling. CLI outputs
must be new files outside source directories; retained source snapshots and
prior reports are untouched.
