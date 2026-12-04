# Does a leader's earlier spell improve the next succession forecast?

A simulator with competition for effective control can let an old leader
return. The [existing entry-clock forecast](ARCHIGOS_COMPETING_RISKS.md) sees
only how the current spell began, not whether the person held power before.
This benchmark tests the incremental value of recording a return and asks
whether the answer depends on how the archive measures one.

## Two definitions, one frozen comparison

Use the pinned [author-hosted Archigos 4.1 release](https://rochester.edu/college/faculty/hgoemans/data.htm).
For the main definition, classify an entry as a return if the same archive
person ID in the same state code has a spell that started strictly earlier
and ended no later than the index start date, excluding observation cutoffs
coded Still in Office. Count an earlier spell ending on the same calendar day
as the new start. Search all archive rows, including those before 1950 or
with ineligible entry types. A negative flag means *no qualifying archived
row*, not necessarily a first career spell. The alternate definition uses
the source's `prevtimesinoffice > 0` indicator without reconstructing dates.
The two flags disagree on 37 of 3,409 archive spells (4 training, 6 held out,
1 right edge). The exact counts disagree on 55. Neither definition is an
external validation of the other; chronology, archive coverage, changes in
state codes, and archive coding can all matter.

Retain regular and irregular entries, fit unsmoothed frequencies on the
same 652 starts in 1950–74, and keep 944 starts in 1980–2009 and 196 in
2010–15 for evaluation only. Compare entry-only against entry plus return,
separately for each definition. An empty training cell falls back to the
entry-only forecast. Under the dated definition only 14 irregular-entry
returns occur in training, 11 in the older holdout, and none at the right
edge. Repeated people remain spells, not independent draws. No state or
person effects are fitted.

## Held-out prediction and censoring

Use the same five outcomes and inclusive calendar anniversaries as the
[competing-risk benchmark](ARCHIGOS_COMPETING_RISKS.md). Also score one
absorbing trajectory across both horizons, not two independent draws
([trajectory definitions](ARCHIGOS_JOINT_TRAJECTORIES.md)).
Score entry-only minus entry-plus-return using the sum of squared one-hot
coordinate errors. Positive means that the return split improved the score.
For each unresolved spell use the same admissible label or trajectory for
both forecasts. The resulting bounds are sharp for independent choices
within the archived recordwise supports; they are not sampling intervals.

| Target | 1980–2009 dated | 1980–2009 counter | 2010–15 dated bounds | 2010–15 counter bounds |
| --- | ---: | ---: | ---: | ---: |
| First anniversary | +0.000719 | +0.000805 | [−0.000696, +0.002575] | [−0.000337, +0.002345] |
| Fifth anniversary | −0.000426 | +0.000822 | [−0.032445, +0.026539] | [−0.027020, +0.024118] |
| Coherent joint path | +0.000709 | +0.001840 | [−0.028819, +0.022064] | [−0.024234, +0.020392] |

The five-year ranking reverses with just ten training/holdout flag
disagreements; the joint path score favors the split in the older holdout
under either definition, but neither modern interval identifies a winner.
On the dated holdout, for example, the joint improvement among 137
regular-entry returns (+0.009210 per spell) coexists with a weaker score
among 701 regular entries without a qualifying prior spell (−0.001061).
Keep the entry-only forecast as a comparator rather than installing the
split as a historical calibration default.

**Formal boundary.** [Lean 4](../lean/ArchigosReturnClock.lean) proves that
adding rows whose starts are at or after the index start cannot change the
dated prior count, that a same-day terminal boundary is included under the
specified identity and start rules, and that an eligible prior row remains
eligible as the same person's observation date advances. These are
properties of the predicate, not a proof of archive accuracy, predictive
performance, or the absence of retrospective coding effects.

**Use in a simulation.** Retain person and state identities across handoffs
and compare spell forecasts using the same observation rule. This is
descriptive evidence about an effective-leader archive. It does not identify
a causal effect of prior experience, reentry incentives, shareholder control,
regime type, or hereditary succession. It changes no simulation default
and launches no new worlds.

Reproduce with pandas 2.2.3 and the pinned Stata 14 release:
`python3 -m empirical.archigos_return_clock.assay /path/to/Archigos_4.1_stata14.dta`.
Exact aggregate results and forecasts are in the [receipt](../empirical/archigos_return_clock/report.json).

The [fit-versus-routing audit](ARCHIGOS_RETURN_ROUTING.md) crosses the
two definitions to isolate each contribution to the five-year reversal.

The [shrinkage check](ARCHIGOS_RETURN_SHRINKAGE.md) asks whether partially
applying the five-year return split improves on entry-only forecasting.
