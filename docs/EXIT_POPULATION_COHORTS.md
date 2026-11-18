# Whole-population exit accounting by entry cohort

The founder-only horizon assay cannot describe policy-dependent entrants. This
addition partitions each arm's whole realized population into initial people and
first-appearance cohorts. It changes no simulation dynamics, defaults or older
reports. `run_pair(..., track_entry_cohorts=True)` opts into the ledger; default
output stays unchanged. `python3 -m institutional_lab.exit_population_assay`
reproduces `validation/exit_population/report.json` for the same eight scenarios,
two randomization protocols and 24-tick horizon used in the horizon diagnostic.

## What is counted

The ledger starts with the common initial living IDs. After each completed tick it
requires persistent registered IDs, no resurrection, and exactly one nutrition
row for every opening-alive person. Newly registered IDs must be alive at their
first closing; missing old IDs or a new ID already dead at that first close are
rejected. Validation precedes mutation. This interface assumes the engine's
meals/deaths-before-births timing, not arbitrary immigration or within-tick
birth-and-death histories. The current integrated engine's new IDs are births;
the generic ledger labels them entry rather than inferring a biological lineage.

Cohort zero is founders; positive entry tick is first appearance at tick close.
Each cohort reports registered, living and dead people, realized meals, opening
alive exposure, closing alive time and potential post-entry slots. If n people
enter at tick e and the report ends at T, their potential slots are n*(T-e).
Founders use e=0. Death-tick meals count. Final-tick newborns are registered and
living but have zero opening exposure and zero potential post-entry slots, so
both meal rates are `null`, not zero. After death potential slots remain but meals
are zero; this is an accounting convention, not a welfare judgment.

Closing-alive time **includes the entry tick**, while opening exposure and
potential slots exclude it. It can therefore exceed potential slots. The exact
telescoping identities are:

* Founder opening minus closing time = founder deaths.
* Each positive entry cohort closing minus opening time = its final living count.
* Whole-population closing minus opening time = final living minus initial people.

Registered = living + dead, and every whole-population count/sum equals founder
plus entrant counts/sums. The paired runner's separate recorder-based founder and
entrant meal/exposure summaries are checked against this partition. Identity
tracking, not a terminal survivor filter, keeps dead entrants in cumulative totals.

## Retained contrasts

All values below are enabled minus disabled at tick 24. Every case is retained,
not only these illustrations:

| Environment, seed, protocol | Founder meals | Entrant meals | Total meals | Registered entrant count |
|---|---:|---:|---:|---:|
| Abundant, 0, continuous | +38 | -33 | +5 | -3 |
| Abundant, 0, keyed | +52 | -135 | -83 | -9 |
| Constrained, 2, continuous | +19 | -69 | -50 | -6 |
| Constrained, 2, keyed | +30 | +21 | +51 | 0 |

In two retained cases a positive founder meal contrast becomes a negative whole
population contrast. That is a change in the measured population, not evidence
that one policy reduces each person's nutrition. Total meals respond to both
number of people and their realized exposure/consumption. Equal registered entry
counts do not imply the same identities, birth timing or survival histories.

## Limits and verification

Initial founders are paired, but entrants are policy-dependent. Matching entry
tick or numeric ID across arms does not create a common counterfactual person.
The report does not compute individual entrant treatment effects, lineage-based
fitness, a welfare aggregate or a calibrated fertility model. Continuous and keyed
RNG schedules are distinct processes; tick-keying still does not align every
person/event. Four seeds per environment are a synthetic development grid, not
empirical observations or an uncertainty estimate.

Tests cover entry/death timing, final-tick zero denominators, extinction, invalid
transitions with atomic failure, observational-only opt-in behavior under both
RNG protocols, all cohort accounting identities and complete report reproduction.
No Lean proof or human causal claim is added.
