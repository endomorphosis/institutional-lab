# Survivor labor evolution inside an actual relocation process

The prior coupled law kept each resident's labor-state PV label fixed. This
separate tiny exact model lets surviving residents change labor states while
retaining policy revision, shrinking rosters and persistent destination stocks.
It preserves all previous defaults and reports.

## Tick order and clock assumption

1. Value each current resident using a fixed E/U/N expected-owner-PV table.
2. Compute all four myopic policy counterfactuals using current rosters and free
   slots, choose one owner uniformly and apply noisy best response with uniform ties.
3. Realize simultaneous shared-priority exits and permanently occupy destination slots.
4. Independently apply one exact E/U/N core transition to each **survivor only**.

A departed resident stays outside and never transitions, returns, or releases a
slot. Labor-state changes can alter the next tick's policy incentives. Demand,
affordability, ownership and priority remain explicit fixed synthetic attributes.

One source **monthly** labor transition per policy opportunity is a stipulated
clock bridge, not an estimated institutional cadence or calibrated calendar
forecast. The exact conditional independence assumption for two residents is
also not identified from aggregate CPS transitions. The transition matrix is
policy-invariant: no institutional causal employment effect or correlated labor
shocks are inferred. Source-derived core transitions are empirical inputs, not
validated forecasts; earlier inspected development comparisons lost to persistence.

## Exact bounded API and outputs

`evolving_distribution` accepts at most two residents and three ticks. State is
the joint policy plus each resident's E/U/N/outside label. Resident alignment is
canonical strict-priority order and invariant to caller iteration order.
Initial labor labels must match resident IDs exactly, must be E/U/N, and the
resident's duplicated PV must equal its supplied initial-state value. Mismatches
are rejected, not silently corrected.

Transition probabilities must be exact integers/Fractions, nonnegative and sum
exactly to one; input numerator/denominator lengths are capped at 32 bits. State
PV inputs use the prior 2048-bit budget, epsilon denominator at 32 bits, and
computed probabilities/expectations at 12000 bits before serialization. No float
rationalization or global integer-conversion-limit override is used. With at most
64 joint states, branching is bounded by two owners × two actions × nine survivor
labor outcomes per state per tick. Empty populations and zero ticks are valid.

The output retains the exact terminal joint law, occupancy distribution, moved
probability per resident, expected remaining counts and expected **current**
remaining owner PV. Count/probability identities still hold. Initial fixed-PV
conservation does **not** hold when survivors revalue. Cumulative removed PV and
revaluation balances are deliberately omitted rather than implying a false cash
or value conservation law. Current owner PV is not resident welfare or destination
benefit; fixed valuation beliefs are reused, not a realized reward ledger.

## Source-linked process comparison

The runner uses verified pooled January 2022–December 2023 CPS transitions and the
existing fitted 12-period valuation table from stipulated net rewards 6/1/2 and
discount 19/20. Same initial U/E residents, gain 40 per current resident, initial
HH, epsilon 1/10 and capacities 1/2 as before. It compares:

- fitted labor evolution;
- identity labor evolution **holding fitted valuation beliefs fixed**.

The latter isolates process evolution and is not a separately recalibrated or
fully coherent identity-belief model. It reproduces the previous frozen law's
joint mask/policy marginal exactly.

After three opportunities:

| Process / slots | P(owner 0 U initially moved) | P(owner 1 E initially moved) |
|---|---:|---:|
|Fitted /1|.719240|.060830|
|Identity /1|.831250|.043750|
|Fitted /2|.737848|.114401|
|Identity /2|.855297|.073141|

Labels such as `o0_U` and `o1_E` identify initial residents, not their necessarily
current labor states. Effects are heterogeneous, not uniformly “more exit.”

These are conditional model comparisons, not causal labor/migration effects or
empirical uncertainty intervals. Only the retained transition evidence is
empirically sourced; joint attributes, fiscal receipts, ownership and behavioral
rules are not identified. SHED is not used. No whole-society claim is made.

## Reproduction and independent tests

```
python -m empirical.v24.evolving_labor_exit --output /tmp/evolving.json
python -m unittest discover -s tests -p test_evolving_labor_exit.py
```

Retained report: `validation/evolving_labor_exit/stress_assessment.json`.
The CLI verifies sources, links the original fixture, and refuses overwrite or
input-tree output. Tests enumerate tiny unmerged policy/labor paths independently,
verify survivor-only timing analytically at one tick, identity parity through
three ticks, exact count/probability conservation, canonical alignment, immutable
inputs and malformed/budget guards. A deliberately reduced result cap exercises
the rejection path, not a claim ordinary fixtures exceed the default 12000 bits.
Future 2024 source perturbations leave fit/assessment unchanged. Source/provenance
and CLI/report reproduction are checked. No old artifacts or Lean claims change.
