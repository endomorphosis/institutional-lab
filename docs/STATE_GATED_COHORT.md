# Current-state eligibility gates in evolving cohorts

`institutional_lab.state_gated_cohort.simulate_state_gated_cohort` adds an
explicit `state_gates` table and `admission_rule` (`priority` or
`uniform_lottery`) to the bounded cohort simulator. All existing static APIs,
outputs and seeded paths remain unchanged. `gated_ensemble` uses the same
single-configuration replicate estimator, exact moments, conditional MCSE,
seed and aggregate-work guards. Gates and admission rule are included in
normalized configuration provenance and trajectory hashes.

The table must have exactly E/U/N keys. Each row must have exactly boolean
`affordable`, `demand_H`, `demand_D` fields, with demand_H implying demand_D.
Effective flags are the logical AND of immutable resident baseline flags and
the current state's gates. Thus a gate cannot override baseline inability or
unwillingness. All-true gates recover the static behavior exactly; the new API
adds schema, provenance, assumptions and effective-flag audit metadata only.

## Timing and mechanisms

At the start of each opportunity, the current pre-policy labor state determines
effective flags once. The same flags are used for every counterfactual policy's
utility and the realized policy's admission. Lottery utility still averages
retained PV using k/m inclusion probabilities. Owners revise asynchronously;
allocation happens once; survivors then draw labor transitions. A resulting
labor-state change affects eligibility **only at the next opportunity**.
Departed residents never transition or re-enter. Baseline flags are not
replaced with effective flags: temporary ineligibility must not become permanent.

The audit includes `effective_pre_policy_flags` keyed by remaining resident ID.
Pre/post records retain baseline traits. Eligibility gates do not alter the
pre-exit current-count extraction convention: an ineligible resident can still
pay stipulated extraction under D. Subsequent receipts use survivor states,
with the same discount timing and exclusion of terminal PV as before.

A state gate is a synthetic hypothesis, not estimated unemployment-related
relocation affordability or willingness. In this implementation both
unaffordability and absence of demand block eligibility, with no additional
cost, utility or labor consequence. Accordingly a U-unaffordable gate and a
U-no-demand gate can generate identical observable exits, policy behavior and
fiscal flows despite different labels. The code preserves their distinct
provenance and audit flags; it does not manufacture an identified distinction.

## Retained comparison

```
python -m empirical.v24.state_gated_cohort --output /tmp/state-gates.json
python -m unittest discover -s tests -p test_state_gated_cohort.py -q
```

The runner uses the same verified pooled 2022–2023 CPS transition matrix and
synthetic 20-resident roster as previous cohort comparisons. Sixteen declared
seeds 0..15, rewards 6/1/2, gain 40, discount 19/20, rolling horizon 12, noise
1/10, initial HH and twelve opportunities remain fixed. It compares neutral,
U-unaffordable, and U-no-demand tables under priority and lottery at capacities
0/5/20. No alternative source universe, joint affordability estimate, or SHED
calibration is introduced.

In these runs, capacity-20 mean occupancy is 16.25 for neutral gates and 17.875
for either restrictive U gate. This is a conditional sample result, not a
monotonicity theorem or a causal claim that restricting eligibility increases
exit. Eligibility changes owner incentives, the timing of departures and
subsequent random-number consumption. Common seeds are not matched causal
counterfactuals. U-unaffordable and U-no-demand outputs agree apart from their
provenance/effective-flag distinctions. The run-level uncertainty statements
remain conditional simulation precision, not empirical confidence intervals.

CPS supplies labor transition marginals, not these joint behavioral gates,
owner values, fiscal rewards, admission institutions or policy cadence. Its
core previously lost to persistence in inspected development forecasts. The
clock bridge and independent policy-invariant labor dynamics remain imposed
assumptions, with no causal institutional, welfare or whole-society validation.

Tests check strict schemas and nesting, neutral parity, state-change timing,
baseline ceilings, empty/departed behavior, input/global-RNG immutability,
independent replay through static one-step counterfactuals with the same RNG,
exact fiscal reconciliation, distinct configuration hashes for observationally
equivalent gates, source-linked report reproduction and safe CLI output.
