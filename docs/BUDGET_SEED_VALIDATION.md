# Fresh-seed validation of frozen finite-budget policies

This tests replication within the simulator, not a new policy or empirical estimate. The two development seeds (0 and 1) informed the preceding studies. Before computing this panel, `design.json` froze eight new seeds from SHA256 of UTF-8 `institutional-lab/budget-validation/v1:` plus decimal indices 0 through 7, taking the first four bytes as an unsigned big-endian integer. No seed was screened, dropped or replaced after outcomes. This is held out from the preceding policy-development examples, not a preregistered study or a random sample of real societies.

## Fixed design

Both abundant and constrained environments use all eight seeds, the inherited three regimes/settings, 12 ticks, and unchanged engine defaults. No-grant has zero external escrow. Readiness and lowest-private-stock each have 120 external food units with release cap 20 per tick. Actual releases are checked rather than assumed equal: all 16 active pairs release 20 on ticks 1–6, then zero, exhausting 120. The policies run persistently; later state, births, deaths, scoring and RNG consumption can diverge. Identical initial RNG streams do not mean synchronized person-level later shocks.

The original two paired runners are reused unchanged. Their duplicated readiness arm must agree exactly in retained cohort outcomes, releases, journals, observations and final RNG hashes. Compact report records all three arms, all per-seed paired deltas, exact sign/tie counts, ranges and rational means. Full-pair hashes permit replay without retaining large traces. Prior reports remain frozen.

## Results

Each sign triple is **negative / zero / positive** among eight paired seeds. Means are exact simulation counts per seed, not percentages. Person-moves count events (a person may move repeatedly), not distinct people. Founder meals include all initially living people and their actual death-tick meals; survivors refer to that fixed initial cohort at tick 12, not selected movers or survivors-only consumption.

| Environment | Difference | Person-moves mean; signs | Founder meals mean; signs | Founder survivors mean; signs |
|---|---|---|---|---|
| abundant | readiness minus no grant | 61/4; 0/0/8 | 223/8; 3/0/5 | 19/8; 3/0/5 |
| abundant | lowest private stock minus no grant | 121/8; 0/0/8 | 327/8; 2/0/6 | 31/8; 1/1/6 |
| abundant | lowest private stock minus readiness | -1/8; 4/2/2 | 13; 1/2/5 | 3/2; 3/0/5 |
| constrained | readiness minus no grant | 25/2; 0/0/8 | 183/4; 0/0/8 | 3/4; 3/1/4 |
| constrained | lowest private stock minus no grant | 123/8; 0/0/8 | 147/4; 0/0/8 | -1/8; 2/3/3 |
| constrained | lowest private stock minus readiness | 23/8; 3/0/5 | -9; 5/0/3 | -7/8; 4/2/2 |

Both funded rules increase person-move events relative to no grant in every retained seed/environment. This replicates the development examples' mobility direction, but does not isolate mobility from the food endowment. Founder survival remains mixed, including nulls and reversals, despite uniformly increased founder meals in the constrained environment. Lowest-stock versus readiness does not have a uniform ranking: even its constrained positive mean mobility difference accompanies a negative mean founder-meal and survivor difference. All null/reversed comparisons remain in the report; no result-driven seed expansion was performed.

## Interpretation and limitations

The empirical distribution across these eight deterministic seeds is descriptive coverage only. It is not an estimated sampling distribution: no confidence interval, p-value, population sign probability, random-seed superpopulation guarantee or real-world inference is attached. Both environments reuse seeds, and outcomes/contrasts share arms; they are not independent replications for pooled inference. The domain-separated list prevents outcome-based choice within this panel but cannot remove design choices informed by earlier simulations.

Lowest-stock is an alternative food allocation, not forced nutrition or a migration prohibition; ordinary food can pay transport or be consumed later. Current grants occur after current meals and do not rewrite historical observations. Total-person outcomes include unmatched endogenous entrants and are separate from fixed-founder outcomes. Neither grant is self-financing. Equal active-arm release schedules control delivered external units in this panel only, not institutional incidence, timing of subsequent consumption, natural mediation, utility, welfare, or optimal opportunity cost. These are conditional model results, not Lean proofs or empirical validation of political theory.

## Reproduce

`python -m institutional_lab.budget_seed_validation` emits the report.
`python -m unittest discover -s tests -p test_budget_seed_validation.py -v` checks the frozen seed design, exact statistics, full replay, paired deltas and escrow accounting. `make check` runs the aggregate gate.

## Fiscal mechanism, rather than movement as payoff

[The fiscal accounting audit](MIGRATION_FISCAL_AUDIT.md) separately replays the original development seeds to measure actual taxes, cash receipts and treasury stocks. It identifies the missing extraction-payoff counterfactual without treating movement counts as owner losses. The fresh-seed report above is unchanged.
