# Finite-update occupancy versus ever reaching an institutional strategy target

This separate opt-in diagnostic fills a gap left by stationary distributions and
expected first-passage times: neither reports the probability of reaching a target
by a particular update horizon. It reuses all twelve signed-PV labor/exit scenarios,
with the same fixed parameters and verified retained source data. Old reports and
defaults are unchanged.

## Two different probabilities

`transient_assessment(rows, start=i, target=j, horizon=h)` returns exact rational
final state probabilities, target occupancy at every update and the first-hit CDF.
The CDF is `P(tau_j <= h)`, including time zero. Starting at the target means this
probability is 1 at every horizon, while later occupancy can fall below 1. The actual
chain continues mutating after a hit. An auxiliary chain makes only the target
absorbing to compute the CDF; it does not change the actual dynamics.

Exact horizons are bounded to 0..4, with 3..5 states. Existing strict exact
birth–death validation and 4096-bit row/12000-bit intermediate/result budgets apply.
Long rational exponentiation would rapidly exceed useful serialization sizes.

`numerical_transient(rows, start=i, target=j, horizons=(25,100,500))` instead uses
binary64 probabilities and arithmetic with `math.fsum`. It supports up to 20
strictly increasing selected horizons in 0..1000. Positive row probabilities that
underflow to zero are rejected. It never clips probabilities or renormalizes
mass. Observed mass drift, probability extrema and CDF monotonicity drift are
reported. These diagnostics **are not guaranteed numerical error bounds**.

The runner audits the numerical four-update output against the exact oracle,
retains canonical exact diagnostic hashes, and records compact numerical
snapshots at 4, 25, 100, 500 updates from all-D, mixed and all-H starts. It also
reports total variation to the exact stationary law converted to binary64.
This is a distance at selected horizons, not a certified mixing-time bound.
Exact display approximations do not feed exact calculations; the long-horizon
computation itself intentionally uses numerical arithmetic.

## A meaningful conditional contrast

Fitted-core, ample-slot, upper-loss stress, starting all-D:

| Updates | At all-H now | Ever hit all-H |
|---:|---:|---:|
|25|0.053117|0.055147|
|100|0.273530|0.296326|
|500|0.706930|0.854646|

These differ despite the same stationary mean honor fraction of about .815.
The stationary all-H probability is approximately .780415, the like-for-like
occupancy comparator. Mean honor fraction is **not** stationary probability of
all-H; the report
retains the full stationary distribution for like-for-like comparisons. A large
long-run average does not imply rapid initial success, and ever reaching all-H
does not imply remaining there.

## Assumptions, units and nonclaims

Updates are not calendar months. N=4 counts strategy owners, not resident mass,
labor states or source sample size. All L/B/S/g/loss inputs are stipulated
decision-date PV per adult-equivalent. Repeated fixed payoff comparisons are not
a cash-flow ledger repeatedly charging a twelve-month loss. The baseline and
affine fitness offset affect selection substantively. Exit capacity is held
externally fixed, not jointly cleared across competing owners. All previous
CPS/SHED transport, fiscal reward, unknown association and divisible-mass witness
assumptions remain. There is no empirical timing calibration, causal regime
ranking, stationary/transient uncertainty envelope or whole-society validation.

```
python -m empirical.v24.institutional_transient --output /tmp/transient.json
python -m unittest discover -s tests -p test_institutional_transient.py
```

The runner verifies retained source hashes and refuses overwrite or input-tree
outputs. The retained compact report is
`validation/institutional_transient/stress_assessment.json`.
Tests independently enumerate all paths of small chains, compare numerical DP
to exact oracles, check zero horizon/already-hit targets, occupancy≤ever-hit,
CDF monotonicity, conservation/drift, immutable input, underflow/parameter guards,
report reproduction and CLI protections. No new source, default or Lean proof.
