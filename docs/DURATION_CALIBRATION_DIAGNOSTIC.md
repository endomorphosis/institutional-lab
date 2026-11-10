# Duration schedules versus the pooled CPS table

This exploratory development diagnostic checks whether a stipulated mix of
age-specific labor transition rows reproduces the pooled source row. It does
**not** estimate spell durations or validate a duration model.

Implementation: [`empirical/v24/duration_calibration_diagnostic.py`](../empirical/v24/duration_calibration_diagnostic.py).
Retained result: [`validation/duration_calibration_diagnostic/development.json`](../validation/duration_calibration_diagnostic/development.json).

## Measurements and assumptions

The target is the existing `fit_window(path, 24)` normalization of rounded BLS
CPS represented-core E/U/N flows. Its **Jan2022–Dec2023 destination-month labels**
cover Dec2021→Jan2022 through Nov2023→Dec2023 transitions. This is not the
Jan2023–Dec2024 window used by the separate observed-core-turnover diagnostic.

For each origin s and destination d, C[s,d] sums the 24 source flow estimates.
Define X[s] = sum_d C[s,d] and P[s,d] = C[s,d]/X[s]. The pooled core-origin
exposures X are 3,825,695 for E, 144,849 for U and 2,387,804 for N, in thousands
of represented-core person-transitions. They sum repeated monthly flow masses,
**not unique persons**, a December 2023 population or measured spell-age counts.
P is an exposure-weighted pooled row, not an observation-date transition
probability or an age-one estimate.

At the initial comparison each origin state has the **stipulated** conditional
age mix w[s,1] = w[s,2] = 1/2. The age-one matrix equals P only as an explicit
unvalidated bridge. Age-two rows preserve destination proportions conditional
on exit while multiplying exit odds by 1/2, 1 or 2, using the existing
`tilt_later_hazards` function. Neither weights nor multipliers are observed or
fitted. No measured age prevalence or stationary age distribution is supplied.
The half/half mix is not demonstrated dynamically realizable as the pooled age
distribution over these 24 months. It is a stipulated accounting mixture.

The compatibility calculation is

    Pbar[s,d] = sum_a w[s,a] P_age[a,s,d]
    residual[s,d] = Pbar[s,d] - P[s,d]

The report retains all three schedules, age weights, implied matrices, every
signed cell residual and these descriptive scores:

- Row L1: sum_d abs(residual[s,d]).
- Row total variation (TV): one-half of row L1.
- Row mean absolute cell residual: row L1 divided by three.
- Equal-row means: average the corresponding row score over E, U and N.
- Exposure-weighted means: average with weights X[s]/sum_s X[s], held identical
  across schedules.
- Maximum absolute cell residual over all nine cells.

The units are dimensionless probability differences: **1 = 100 percentage
points**. Equal-row mean absolute cell residual averages all nine absolute
cell discrepancies. Measured pooled core exposure only weights origin states;
it does not supply or estimate the age mix. L1 and TV are discrepancies between
conditional distributions, not counts of different people, estimated sampling
uncertainty or test statistics.

## Retained development result

The JSON contains exact rational values; this display rounds to nine decimals.

| Age-two exit odds | Equal-row TV | Equal-row mean absolute cell residual | Exposure-weighted TV | Exposure-weighted mean absolute cell residual |
|---|---:|---:|---:|---:|
| Half | 0.036632719 | 0.024421813 | 0.013552348 | 0.009034899 |
| Unchanged | 0 | 0 | 0 | 0 |
| Double | 0.042552316 | 0.028368210 | 0.023385821 | 0.015590547 |

U-row TV is about 0.084778954 with half odds and 0.081303636 with double odds.
Keeping the pooled row at age one therefore does not preserve the pooled table
when nonzero age-two mass has changed hazards. The unchanged case matches by
construction; it is a numerical reference, not empirical evidence favoring
homogeneous hazards. No schedules are refitted, winner selected or defaults
changed.

Even zero pooled discrepancy would not establish agreement with any individual
month, future transition table or observed spell lengths. Age composition
changes through survival, state transitions and entry. No stationary or
calendar-time consistency is imposed.

## Exact non-identification witness

A construction shows that satisfying this one-step condition does not identify
two-step initial-spell survival, **even with the same stipulated age mix fixed
across both models**.

The retained U row is `(q,p,r) = (13887,22626,11770)/48283` in E/U/N order.
Set epsilon = min(q,p)/2 = 13887/96566. At each initial state half of mass is
assigned age one and half age two. Age three has zero initial weight but is
needed by age-two survivors on their second transition.

- A has U row `(q-epsilon,p+epsilon,r)` at age one and
  `(q+epsilon,p-epsilon,r)` at age two.
- B swaps these two rows.
- Both use the pooled row at age three. All E and N rows equal the source rows
  at every supplied age.

Every row is nonnegative and normalized. The same half/half mixture gives
exactly P in **every cell** for both schedules. Both have one-step uninterrupted
U probability p. Their two-step no-first-exit probabilities differ:

    S_A = [(p+epsilon)(p-epsilon) + (p-epsilon)p]/2
        = 3274223715/18649984712 ≈ 0.1755617372
    S_B = [(p-epsilon)(p+epsilon) + (p+epsilon)p]/2
        = 4531052763/18649984712 ≈ 0.2429520899
    S_B - S_A = p * epsilon > 0

These events require U→U→U. Exits followed by returns do not count. The
implementation uses the existing prevalent-duration propagator and checks the
explicit formulas. Independent tests enumerate every two-step path without
reusing the propagator's recurrence.

This is an exact constructed algebraic example of non-identification from one
pooled one-step table. It does not assert that either schedule describes actual
unemployed people, matches every month or shares longer-run observables with
the other schedule.
It is an algebraic row-mixture reconstruction, not a full data-generating model
fitting the monthly sequence, observed stocks or stationarity.

## Evolving the stipulated mix

A further closed-model calculation gives both schedules the same initial state
shares X/sum(X), solely as a convenient stipulated proxy. These are normalized
pooled person-transition exposures, **not measured population stock shares**.
Within every state the initial spell-age mix remains half at ages one and two.
At each modeled transition a stayer ages by one; a switcher enters the new
state at age one. No outside entry or exit is modeled. The first transition
therefore matches the pooled P for either schedule, by construction.

After that step, the model recomputes each conditional age mix using the mass
actually in that origin state, then forms a new mixture of its age-specific
rows. All three next-origin masses are positive in this example. The helper
rejects a zero next-origin mass rather than assigning a spurious conditional
row; it also requires exactly three supplied ages, zero initial age-three mass,
and retains the existing 128-bit input limit, with a larger 12000-bit budget for derived age weights and state shares. The
retained result stores the joint state-age masses, new conditional weights,
rows and residuals, and second-step marginal shares. It also reports a
hypothetical comparator that applies P twice to the same initial shares.

For A and B, respectively, the next-origin U-row TV from P is approximately
0.0321782 and 0.0528970; the E and N rows still match P in this construction.
Relative to the repeated-P comparator, the modeled second-step U share differs
by about +0.0007317 and -0.0012028 (probability units). These values depend on
the stipulated starting shares and schedules, not a universal direction or
an estimate of the true deviation. They show why a one-step mixture match alone
does not guarantee dynamic agreement, but do not establish that the pooled
2022–2023 row should match any particular subsequent month. No 2024 forecast
validation or calibrated spell-age distribution is claimed. Tests independently
enumerate all two-step paths, including returns.

## Reproduction and source protection

Run from the repository root, choosing a new output path:

```sh
python -m empirical.v24.duration_calibration_diagnostic --output runs/duration-calibration.json
python -m unittest tests.test_duration_calibration_diagnostic -v
python -O -m unittest tests.test_duration_calibration_diagnostic -v
```

The CLI verifies retained source hashes and raw-response-to-CSV derivation
offline before evaluation. It records the CSV hash, source manifest, pooled
core-row hash and exact fit hash. It refuses existing outputs and paths inside
the empirical or historical trees, including resolved symlink paths. There is
no source refresh, network request, historical rewrite or overwrite flag.
The saved report is a reproducible **exploratory development result**, not a
new validation protocol or untouched holdout.

Tests reconstruct the fit, exposure weights, tilted rows and all scores directly
from the CSV. They cover complete witness paths, state-specific and zero age
weights, zero origin-exposure weights, exact-type and normalization guards,
one/twelve-age boundaries, input immutability, calendar failures, reproducible
CLI bytes, source hashes and source protection.

Valid changes to December 2021 flows, all 2024 flows and stock levels leave
`evaluate` unchanged. The reused loader still validates the complete input
schema, numeric validity and calendar; the CLI still verifies and hashes the
whole retained file. This is not a claim that post-2023 rows are never read,
or that the revised vintage was available in 2023.

## Evidence boundary

- **Empirical measurements:** rounded, revised, seasonally adjusted aggregate
  survey flow estimates and their explicit pooled normalization. These are not
  independent individual histories or exact population probabilities.
- **Model calculations:** compatibility residuals and witness survival,
  conditional on chosen age distributions and schedules. Rational arithmetic
  is exact for these inputs.
- **Formal results:** no Lean theorem or new formal verification is added.
  Executable identities, independent tests and the algebra above are not
  formal proof certificates or empirical validation.

No durations, significance tests, IID intervals, causal effects, new
observations, external validation or whole-society validity are established.
Core rows exclude movements outside the represented civilian noninstitutional
age-16+ universe; state spells need not be job spells. Heterogeneity, selection,
frailty and age-mix evolution remain unidentified. Historical evidence and
unfavorable prediction benchmarks are unchanged.
