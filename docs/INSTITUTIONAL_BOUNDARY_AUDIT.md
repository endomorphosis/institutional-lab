# Institutional labels at which boundary?

A fair test of institutional mechanisms needs a measurement contract as well as
a policy contrast. The existing integrated nutrition rows have scope
`final_after_migration`, but their `group` deliberately retains the person's
**opening group**. Joining those rows to the closing resident roster or closing
constitution can silently assign the same measured meal to a different label.
This audit makes that timing distinction observable without changing dynamics.

Run `python3 -m institutional_lab.exit_boundary_assay` to reproduce
`validation/exit_boundaries/report.json`. It retains24 paired cases: both existing
environments, seeds0/1, all six initial regime placements,12 ticks and continuous
RNG. The48 worlds reproduce the prior unrequested-barrier placement scenarios.
The `track_institutional_boundaries=True` option adds the audit; default paired
output and old reports remain unchanged.

## Measurement contract

Before each step, the audit captures the site and current constitutional label
for every opening-alive person. After the step it captures the site, current
constitutional label and alive/dead state for every registered person. The
nutrition rows must cover opening-alive people exactly once, use that tick,
retain the opening group and contain valid completed meal counts. Invalid input
is rejected before changing audit totals.

Cells cross opening site, closing site, opening label, closing label,
founder/entrant status and alive/dead at close. They retain person-tick counts and
realized meal sums. Founder/entrant partitions reconcile with the paired runner's
separate nutrition summaries. Death-tick rows remain included; final-tick
newborns have no opening nutrition row. Empty exposure partitions have zero sums,
not invented person observations.

These are **boundary labels, not measured treatment doses**. Constitutional
changes can occur inside the step. An opening label is not guaranteed to govern
every production, distribution or political event during that tick. A closing
label associated with a dead person's recorded site may describe events after
their death. The audit therefore flags attribution ambiguity; it does not
"correct" meals into a proven causal institution category. Phase-specific
mechanism exposure would need additional event-level measurements.

## Retained aggregate audit

The following sums combine24 arm runs per exit setting. Repeated simulations and
person-ticks are not independent empirical observations or one pooled society.

| Boundary comparison | Exit disabled | Exit enabled |
|---|---:|---:|
| Completed person-tick rows |11,267|10,740|
| Rows with different opening/closing site |0|360|
| Meals on those different-site rows |0|717|
| Rows with different opening/closing constitutional label |1,061|1,096|
| Meals on those different-label rows |2,022|2,088|
| Same-site rows with changed constitutional label |1,061|773|

Thus even when exit is disabled and nobody changes sites, current institution
labels can change inside a tick. Conversely, changing sites need not change the
constitutional label. Location change and rule change are distinct measurements.
The360 different-site rows under enabled exit cannot safely be interpreted as
having received their recorded meals at their closing destinations merely
because the row scope says `final_after_migration`.

These totals do not establish benefits or harms of migration or any constitution.
They show why a current-resident or closing-label outcome comparison can differ
from an opening-roster comparison. Migration, mortality, entrants and political
changes are endogenous to the simulated paths. Conditioning on them is not a
substitute for an authorized, well-defined experimental contrast.

## Verification and limits

Tests cover separate movement/rule-change cases, death-tick inclusion, omission
of same-tick newborn exposure, aggregate partitions, opening-group validation,
atomic failures, observational-only opt-in under both RNG protocols and complete
report reproduction. Independent reconstruction checks engine boundary snapshots
and unchanged prior observation hashes. Ordinary engine invariants stay enabled.

This is a synthetic measurement audit preparing cleaner future empirical tests.
It supplies no empirical institutional outcome data, within-tick exposure time,
causal attribution, institutional ranking, welfare scalar or evolutionary
stability proof. Initial regime placement remains distinct from later current
labels. Stateful RNG alignment and the small development grid retain earlier
assay limitations.

[Meal-phase observer](MEAL_PHASE_OBSERVER.md) measures consumption-loop labels
directly and keeps people who never reached that phase explicitly unlabelled.
