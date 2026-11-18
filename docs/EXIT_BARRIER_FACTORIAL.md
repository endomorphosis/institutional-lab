# Fairer exit-mechanism comparison: permission × costly barrier requests

A simple exit-enabled versus exit-disabled comparison does not isolate the costs
of enforcing a barrier. This diagnostic retains all four configurations:

| Cell | Exit permission | Persistent `restrict_exit` request at every site |
|---|---|---|
|00|disabled|off|
|01|disabled|on|
|10|enabled|off|
|11|enabled|on|

The design crosses all six initial regime-to-site permutations with both existing
environments and predeclared development seeds0/1:24 four-cell cases,96 arm runs,
12 ticks each. It uses the existing continuous RNG protocol. It is a bounded
mechanism test, not a seed search or an empirical institutional tournament. The
seed set is smaller than earlier four-seed diagnostics and does not establish
robustness across randomization protocols or larger populations.

Run `python3 -m institutional_lab.exit_barrier_factorial` to reproduce
`validation/exit_barrier_factorial/report.json`. The optional `site_actions`
argument to `run_pair` sets the same validated persistent actions in both cloned
exit arms, after initialization. Default calls and prior retained reports remain
unchanged. Each four-cell case checks common pre-action state/RNG hashes and
stream inventory. Equal initial streams do not guarantee later person/event
alignment after pathways diverge.

## Requested is not funded, and enforcement is not free

In the existing engine a requested barrier needs available labor and actual bank
food after baseline governance funding. A committed barrier adds one food unit
and one labor shift to governance. It blocks exit only when actually committed
at the origin that tick. This diagnostic changes neither those rules nor the
admission/transport/matched-observation rules for movement.

The report records committed barrier site-ticks, associated food and reserved
labor. These are already included in governance accounting; they are not added
again to outflows. In retained requested-barrier arms only13..31 of36 possible
site-ticks actually commit. Requests therefore neither guarantee constant
suppression nor imply zero financial or production-opportunity cost.

Crucially, cell01 still pays feasible enforcement costs even though exit is
already disabled. This deliberately redundant configuration identifies the
consequences of requesting/operating the enforcement machinery without enabled
movement. It is not an assumption that a rational authority would choose it.

## Four-cell contrasts

For any retained outcome Y, the exit contrast without requests is Y10−Y00;
with requests it is Y11−Y01. Their difference is the interaction:

    interaction = Y11 - Y01 - Y10 + Y00.

The report also retains the barrier contrast at each exit setting. This is a
synthetic configuration factorial, not statistical identification of human
causality. In particular the interaction is not a pure movement-blocking effect:
funding, production, demography, political dynamics and stateful RNG draw order
can all change with the configuration.

Equal-case summaries average12 cases per environment (six placements × two
seeds). No confidence interval or independence across placements is asserted.

| Mean contrast | Abundant | Constrained |
|---|---:|---:|
| Barrier on−off, exit disabled: founder meals |−61.6667|+0.4167|
| Exit on−off, no barrier requests: founder meals |+5.25|−13.5|
| Exit on−off, barrier requests: founder meals |+21|−23.0833|
| Interaction: founder meals |+15.75|−9.5833|
| Barrier on−off, exit enabled: committed person moves |−4.25|−4.0833|

These averages hide heterogeneous cases. Abundant survival interaction averages
zero but ranges from−14 to+11 initial survivors. Fewer moves is not automatically
better or worse, and the cost of enforcement does not force every meal contrast
to be negative in this interacting model. All24 cases, four raw cells, founder
summaries, observation hashes, rejection counts and exact rational summaries are
retained, rather than selecting favorable placements.

## Limits and verification

Founder outcomes follow the common initial cohort, including death-tick meals,
and exclude entrants. They are not whole-population welfare. Institutional labels
are initial placement controls; later residents and political paths may change.
There is no empirical calibration, causal human policy estimate, genetic fitness,
ESS proof or claim that one regime wins. Constant requests are externally set,
not a fitted or strategically optimized authority policy.

Tests check four-cell arithmetic, unchanged default output and action-input
preservation, funded cost identities, action validation, complete placement
balance, disabled-exit zero movement, no-request zero barriers and full report
reproduction. Independent reconstruction audits direct engine outcomes and
barrier events. All ordinary engine conservation checks remain enabled.

[Decision-focused exit diagnostic](EXIT_DECISION_DIAGNOSTIC.md) tests how
origin-only labor-transition forecast errors affect a stipulated one-period
retain/extract choice, without treating labor transitions as institutional exits.
