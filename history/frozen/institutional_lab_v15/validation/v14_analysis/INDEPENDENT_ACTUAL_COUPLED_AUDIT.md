# Independent audit of actual coupled controls

## Verdict
**The corrected three-arm, 120-tick bounded coupling check passes under the declared
model.** This now exercises ordinary `RecruitmentWorld` births/aging/mating and
actual circular-adapter resource transactions together; it is not merely the
separate scheduled-birth reference. It does **not** establish stochastic
stationarity, complete biological childcare sufficiency, empirical calibration,
ESS, a necessary demographic benefit from industry, or governance superiority.
The 128-world factorial remains unrun and needs a distinct review/freeze; this
bounded pass is not automatic authorization or causal sufficiency for that study.

## Independent replay and path checks

`audit_actual_coupled_controls.py` reconstructed all three declared seed0 cases
and replayed 120 ticks each under optimized Python. It checks, without relying
only on `world.check()`:

- Startup inventory unchanged by the declared food-to-biomass/bank reallocation.
- Every subsequent inventory delta plus actual outflows equals named biological
  regrowth; no unnamed food influx. Industrial energy never creates biomass.
- Every new person ID corresponds to an ordinary birth event; newborn age0,
  endowment0, actual living and fully fed parents, birth food cost4. The adapter
  uses precisely `RecruitmentWorld._pair_and_reproduce`, not a forced-birth method.
- Every proposed caregiver is an eligible actual parent of a real dependent;
  no empty assignments or duplicate child claims in the corrected controller.
  Industry and care use named, capable adults without overlap. Accepted reserved
  adults never appear among harvest workers. Rejected energy plans release labor.
- Site industrial mass stays6 (global18), independently summed from all material
  stocks and equipment mass. Delivered electricity equals storage + available +
  use + curtailment; heat equals use, not material loss. Positive site energy use
  is exactly2/tick, negative use0. Birth outflow1440/arm and positive process
  food720/arm are charged separately from maintenance17280/arm.
- Every retained per-tick population, resource report, biomass, food/bank and
  harvest-worker list exactly matches the independent replay.

Evidence: `independent_coupled_recheck_attempt2.json` and its empty error log.
Attempt1's audit-only `dict.total()` typo and traceback are retained; correcting
that audit expression to `sum(values())` changed no model or retained result.

Both energy2 arms have72 people throughout,360 paid ordinary births,360 age-only
deaths and360 accepted site plans. All360 material retire/recycle/build cycles
are funded. The fertility0.65 arm is only a one-seed smoke case, not a survival
probability estimate; multiple pairs compete for a bounded number of vacancies.

## Stocks and the finite-buffer question

Actual initialized edible food is564 and total biomass1200 (400/site). Positive
food never drops below564; it finishes675 and693. More specifically:

| Arm | Food tick96 →120 | Food range ticks97–120 | Total biomass tick96 →120 |
|---|---:|---:|---:|
| Fertility1 / energy2 |657 →675|657–675|1296 →1292|
| Fertility0.65 / energy2 |669 →693|672–693|1296 →1292|
| Fertility1 / energy1 |2868 →3444|2892–3444|1200 →1200|

The final lifespan window is not sustained by a steadily declining edible startup
buffer: positive food increases18/24 units and combined biomass+food increases14/20.
Small biomass fluctuation is not ore depletion or an extra food source. Initial
food and favorable demographic structure nevertheless help establishment; these
finite observations do not remove dependence on initialization or prove an
infinite-horizon invariant/stationary distribution.

## Negative control and care boundaries

Energy1 rejects all120 tick plans, incurs no industrial food/energy costs, executes
no recycling, and reserves no care/industry shifts. Base harvest then supports
population72 and increasing food. Thus this is a **resource-feasibility negative**,
not a demographic-collapse negative or isolation of machinery's demographic
causal benefit. Care release is part of atomic-plan semantics, so this comparison
also changes effective labor allocation. Do not retune it merely to force death.

Positive arms reserve1403/1397 actual parent-care shifts but have24/17 dependent
child-ticks with no eligible parent; public allocation feeds children and parental
food transfer is0. Reserved time is not a second food expenditure. These cases do
not enforce indispensable child-specific care time or demonstrate biological
sufficiency of the one-shift-per-assigned-parent abstraction. In the energy-negative
arm all proposed care is canceled, not merely the reported no-parent cases. Food
alone can support dependent survival under the existing rules. This is a material
model limit, not a concealed successful childcare mechanism.

## Corrections and provenance

The preserved empty-care attempt differs from the corrected controller by exactly
one expression: `len(assignments[pid])` becomes `len(assignments.get(pid, ()))`.
The old defaultdict read inserted unselected parents; `.get` does not. Frozen
parameters, seeds, horizons and physical/birth methods did not change. Old outputs
must not be pooled as independent replicates.

A further independent finding: `initial['groups'] = w.groups` was a mutable alias,
and the purported initial hash was computed after execution. Retained pre-fix
'initial' group fields therefore contained final biomass/counters. This contaminates
snapshot provenance, **not** the simulation. True initialization is independently
reconstructed at biomass400/site and inventory1764. The snapshot-only correction now deep-copies groups and computes the hash before
stepping. Independent comparison confirms exactly `initial` and `initial_hash`
changed in all three JSON artifacts; all other fields match exactly. Corrected
hashes independently recompute, and biomass is400/site. Prior aliased artifacts
remain under `*_initial_alias_attempt`; see `independent_initial_snapshot_parity.json`.

The inherited ancestry reporter's prior `KeyError: 8` is preserved in earlier
attempts. A subsequently authorized reporting-only override in the NEW adapter
now validates the full pedigree DAG and traverses topologically. All initially
present IDs are separate ancestry-boundary roots, while only post-initial births
inherit half-parent shares. Historical kin links are retained for behavior, not
erased or double-counted across that reporting boundary. This fixes the adapter's
reporting blocker, not the historical engine or population dynamics.

Empty `CareAssignment(children=())` previously represented conservatively idle
labor but was not declared standby care. A parent-authorized one-line guard now
rejects it as `empty_care`; prechange sources/logs and amended hashes are retained
in `empty_care_guard_amendment/`. Corrected valid trajectories all use nonempty
assignments. Independent replays after the guard pass all360 ticks with identical
retained trajectories (`independent_coupled_recheck_amended.json`), not merely an
assumption of unchanged behavior.

## Next gate

Before substantive factorial interpretation, specify whether childcare is a
mandatory child-level physical requirement, choose a resource-dependence question
that the controls actually isolate, repair/label the ancestry reporting limitation,
and freeze the exact code/config/outcome matrix with every attempted arm retained.
Do not claim circular machinery caused demographic viability from this twin, and
do not derive governance rankings from this bounded implementation check.


## Independent reporting amendment verification

Adapter source hash `f42790ae5de5bf911960261375eb9e320f38c6a8882bf98ae488204ae4a5dad7`
was reviewed: changes are a read-only `_lineage_success` override, queue import,
and explicit report metadata. No birth, resource, care or controller method changes.
`audit_lineage_reporting.py` independently rebuilds all three120-tick worlds,
then compares complete instance/RNG snapshots before and after `report()`. All
are unchanged (immutable technology's identity and representation are retained
in place of its unpickleable mapping proxy). Each of72 reported roots matches
an independently recursive **Fraction** ancestry oracle, and initial kin links
remain unchanged. Evidence: `independent_lineage_report_results.json`.

Independent comparisons of all three saved amended artifacts identify exactly
one changed top-level field, `final_report`; every config, initial snapshot,
trajectory, cohort, controller plan and summary remains identical
(`independent_lineage_trajectory_parity.json`). Eight reporting regressions also
pass under optimized Python (`independent_lineage_regression.log`), covering
legacy parentless-founder parity, arbitrary parent order, malformed DAG rejection
and initial-related-root non-double-counting. This reporting blocker is resolved
for the adapter. It does not change the mandatory-childcare limitation, survival
interpretation, or status of the unrun128-world factorial.
