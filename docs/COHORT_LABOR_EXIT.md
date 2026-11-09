# Sampled cohort trajectories beyond the two-resident exact model

`institutional_lab.cohort_labor_exit.simulate_cohort` supports at most 100
residents and 12 opportunities, with a 1,200 resident-opportunity input budget.
It is a separate opt-in implementation, not a change to the tiny exact law or
any default society model. Each output is one realized conditional synthetic
trajectory, not an exact expectation or an empirically calibrated population.

Resident dictionaries have exactly `id`, `owner`, `labor_state`, `priority`,
`affordable`, `demand_H`, and `demand_D`. Owners are integers 0/1, states E/U/N,
priorities unique nonnegative integers, and flags boolean with nested demand.
There is no redundant fixed owner-PV input: current values are derived from the
supplied exact transition matrix, nonnegative net rewards, discount, and rolling
horizon. Net rewards **exclude extraction**. Other arguments are integer capacity,
two nonnegative per-current-resident gains, unsigned 64-bit seed, ticks, exact
positive epsilon, and initial HH/HD/DH/DD profile. Empty rosters are supported.

## Timing and accounting

At each opportunity t:

1. Compute all four policy utilities from the current residents, current labor
   values and free slots. Utility is retained continuation PV plus current-count
   extraction gain for D. Empty owners have no tax base or extraction gain.
2. Uniformly select one owner in the asynchronous noisy-best-response law.
   The implementation samples the equivalent merged distribution of resulting
   profiles; it does not record an unidentified latent owner draw on a self-loop.
3. Realize simultaneous eligible departures in strict global priority order.
   Slots remain occupied, residents move at most once, and no one returns.
4. Independently transition each survivor's labor state using the supplied row.
5. Record extraction on the **pre-exit** counts at discount delta^t and net
   receipts from **post-transition survivors** at delta^(t+1). Departing people
   can pay extraction in their departure opportunity but earn no later origin
   receipts. No intermediate repeated levy or terminal PV is added.

Each step audits pre/post rosters, current utility table, action probabilities,
new departures, occupied slots, and both realized discounted flows. Unique IDs
partition the initial roster exactly into origins and destination. Continuation
PV is a no-further-exit myopic decision proxy, not Bellman-optimal planning;
changing labor values do not imply conservation of a fixed PV ledger. Fiscal
flows are stipulated conditional accounting, not observed revenue, destination
benefit, or resident welfare.

## Exact sampling, bounds and reproducibility

The seeded local Python RNG samples integer weights using the exact common
probability denominator. No binary64 probabilities or global RNG are used.
Input matrix/reward/discount fractions retain the existing 32-bit limits and
valuation horizon 0..12. Epsilon has a 32-bit denominator. Sampling common
denominators are bounded to 128 bits, and derived accounting to 12,000 bits.
Validation occurs before simulation. Canonical priority order determines labor
draw order and makes input permutations reproducible. Audit rows are detached.
Random integer rejection sampling has its usual probabilistic runtime; the
person-opportunity budget bounds model steps, not a hard real-time guarantee.

## Retained demonstration

```
python -m empirical.v24.cohort_labor_exit --output /tmp/cohort-example.json
python -m unittest discover -s tests -p test_cohort_labor_exit.py -q
```

The runner verifies retained CPS sources and uses the exact pooled 2022–2023
core. Twenty synthetic residents alternate owner 0/U and owner 1/E in strict
priority, ten per owner, all affordable, D-only demand. Rewards are 6/1/2,
discount 19/20, rolling horizon 12, extraction gain 40 per current resident,
noise 1/10, initial HH, and 12 opportunities. Seeds 7/19/41 are declared, not
selected for results. Capacity 0 blocks all exits; capacities 5 and 20 fill in
all three displayed paths. This is not an exact probability-of-fill estimate.
Reusing seeds across capacities does not create matched causal contrasts:
departures change how many subsequent random numbers are consumed.

CPS supplies only a marginal transition input, not joint affordability,
priorities, ownership, fiscal rewards or policy cadence. SHED is not used. One
source-month labor transition per opportunity is an imposed clock bridge;
policy-invariant independent survivor transitions omit common shocks and
institutional employment effects. Earlier inspected development forecasts lost
to persistence, so this integration does not validate the transition model.

Tests independently replay policy probabilities, priority allocation, labor
draws and discounted flows; check tiny exact-law support, deterministic timing,
RNG/input immutability, prefix invariance, the 100-by-12 boundary, detached
history, CLI protection and report reproduction. Reduced-budget mocks test
controlled rejection without claiming ordinary fixtures exceed the default cap.
