# Actual coupled population/resource control

Latest status: the reporting-only ancestry amendment now supplies complete reports in `coupled_results_lineage_report/`. Every output field except the newly available final report matches the prior corrected control exactly. Historical reporter-error discussion below describes preserved earlier attempts, not a remaining blocker.

## Retained corrected results
Exactly the three preregistered seed0/horizon120 cases were run. No parameter search, governance comparison, forced birth or post-initial stock/population injection occurred. Initial conditions, source hashes, full tick records, real parent-care/industry IDs and cohort histories are retained. All food/material/energy validators passed every completed tick.

| Arm | Living at120 | Births / deaths | Born matured / positive harvest / reproduced | Committed site plans | Rejected tick plans |
|---|---:|---:|---:|---:|---:|
| Fertility1, energy2 |72|360 /360|348 /345 /292|360|0|
| Fertility1, energy1|72|360 /360|348 /345 /292|0|120 energy|
| Fertility0.65, energy2 smoke|72|360 /360|348 /345 /287|360|0|

Every death in these corrected runs was maximum-age-only. Population remained72 on every tick, with ordinary affordable births replacing ordinary age deaths. Each society's carrying capacity24 helps bound the number of successful births; many eligible pairs can attempt a vacancy, so fertility0.65 per pair does not imply a35% chance of missing aggregate replacement. This is a single bounded seed, not a statistical survival estimate or ordinary-default model stationarity.

Positive arms each recycle/build/retire one mass unit/site/tick:360 total unit turnovers, no virgin extraction, no losses, total industrial mass18 conserved. Industrial delivery/use720 and process food720 across three sites are charged. Actual eligible worker IDs pay the industry/care opportunity costs and do not also harvest. First-generation and later newborns actually harvest and reproduce, not merely cross maturity.

The p1/E2 food stock spans564..675, ending675; p0.65/E2 spans564..693, ending693. Site biomass spans412..432 and ends[428,432,432] /[432,428,432]. These are bounded **observed** finite traces, not exact resource recurrence proofs. Unchanged logistic production with K500,r0.2,growth cap120 is used, rather than treating the nominal cap120 as feasible sustained throughput. The initial B400 point permits80 renewal; scarcity or fewer workers subsequently changes actual harvest/growth.

## Why the energy-negative population also survives
Every energy1 plan is rejected atomically before costs or worker reservation. Both proposed industrial and care shifts are released; base cooperator harvesting can reach80/site without machinery. Biomass stays400 and final edible food grows to3444. Therefore this twin validates energy infeasibility and non-execution, **not** the claim that industrial-energy scarcity must kill the population. The chosen base-production system does not need circular machinery for food viability. It would be incorrect to interpret its survival as successful unfunded recycling, or to retune it until the negative population dies.

## Care and reporting limitations
- Positive arms reserve1403 /1397 actual-parent care shifts. Public allocations already satisfy juvenile meals, so extra parental food transfers are0. Care is not fictitiously charged twice.
- There are24 /17 child-tick observations without an eligible parent. Those children can survive through ordinary public food allocation: this adapter does not enforce a universal mandatory childcare-time requirement. The runs establish actual available parent-care/industry accounting, **not** complete care coverage or a biologically sufficient childcare model. The exact artificial reference separately funds full care coverage.
- Final inherited `world.report()` encounters an ancestry-ordering KeyError8: initial juvenile founder IDs precede their initialized parent IDs. Their genealogy is acyclic, but the legacy reporter assumes parent-first order. The exception is recorded, not hidden. Direct cohort/tick records and all step validators remain available. This reporter limitation is not claimed repaired.
- The three120-tick cases are bounded integration controls; the128-world factorial remains unrun and requires its own review/freeze. They do not establish empirical calibration, ESS, or governance superiority.

## Preserved failed attempts and correction
The first simulation's report exception traceback is retained. An additional inspection caught a controller bug: least-load lookup in a defaultdict inserted unselected parents with empty child lists, inadvertently reserving extra care shifts. The attempted source, outputs, logs and freeze remain under `*_empty_care_attempt`. The correction uses non-mutating `.get(pid, ())`; parameters, random seed, horizon, birth and physical mechanics were unchanged. The corrected source was re-frozen before rerunning all three declared arms. The failed-attempt outputs must not be pooled as independent samples or used for the intended-fixture conclusions.

Three regression tests pass, including replay of the full positive120-tick case, no empty/unrelated/overlapping care assignments at initialization, real reserved-worker exclusion from harvesting, and energy rejection without costs or compulsory population decline.

## Initial-state provenance correction and startup-buffer check
Independent audit found the original `initial.groups` was a live alias, so the alleged initial hash included final group values. Those results/source/hash/logs are preserved under `*_initial_alias_attempt`; their initial hash must not be used as initial-state provenance. The corrected capture deep-copies groups and computes its hash **before stepping**. Identical seed/config replays reproduce every non-initial output field exactly; every initial field except groups is also identical. `COUPLED_PROVENANCE_REPLAY_CHECK.json` records this comparison, and regression tests now ensure the initial snapshot cannot mutate.

| Arm | Food at initialization | Food tick96→120 | Biomass tick96→120 | Combined food+biomass change, last24 ticks |
|---|---:|---:|---:|---:|
| Fertility1 /energy2 |564|657→675 (+18)|1296→1292 (-4)|+14|
| Fertility0.65 /energy2 |564|669→693 (+24)|1296→1292 (-4)|+20|
| Energy1 twin |564|2868→3444 (+576)|1200→1200|+576|

Initial aggregate biomass is1200. Positive-arm biomass in this last window fluctuates within1288..1296 /1292..1296, above initial stock, rather than showing monotone net resource exhaustion. The population outcome is therefore **not solely supported by net drawdown of the initial combined food/biomass buffer over the observed run or last24-tick window**. Biomass itself declines4 across the selected endpoints; do not describe it as monotonically nondepleting. A short positive aggregate balance still does not prove indefinite stationarity, exclude future recruitment/kin failures, or establish empirical realism.

## Empty-care adapter guard parity
The adapter now rejects empty caregiver assignments with reason`empty_care` (amended source freeze retained). All three corrected-controller cases were replayed again without any parameter change into `coupled_results_empty_care_guard/`. Their complete JSON outputs, including corrected initial metadata, are **byte-identical** to the pre-guard provenance-corrected results. `COUPLED_GUARD_PARITY_CHECK.json` records hashes. The guard therefore prevents the earlier empty-assignment mistake without changing any of these valid plans. These are verification replays of the same three worlds, not additional independent observations.


## Reporting-only ancestry amendment
The opt-in adapter now treats every initially present person as an ancestry-accounting root, while retaining historical initial parent links for unchanged kin behavior and validating the full pedigree DAG. Post-initial births inherit half each parent's ancestry shares. This is an explicit initialization-relative pedigree convention, not a claim about genetic relatedness. It removes the inherited PID-order assumption without changing the historical engines, controller, RNG, physical laws, demographic methods, or fixture parameters.

The same three corrected cases were rerun into `coupled_results_lineage_report/`. Complete output equality excluding only `final_report` holds for all three: initial snapshots/hashes, configuration, all tick trajectories, cohort histories, parent-care plans, and summaries are unchanged. Each new final report is complete and carries `lineage_ancestry_boundary` metadata; no `report_error` remains. `COUPLED_LINEAGE_PARITY_CHECK.json` records checks and output hashes. Prior outputs and test expectations are preserved under the lineage amendment evidence directory. These are engineering verification replays, not independent samples or additional experimental arms.
