# Integrated society engine: architecture decision proposal

Read-only source audit of canonical `institutional_lab_monorepo`, HEAD `6930819`, 2026-10-31. No model source or frozen evidence changed. This document proposes a new opt-in model contract, not a scientific result. “High fidelity” means explicitly covered interacting conditional mechanisms, not empirically validated human behavior.

## 1. What already composes, and what does not

Runtime-inspected MRO:

```
InstitutionalMechanismWorld
 FinanceMixin
 MigrationMixin
 CircularRecruitmentWorld
 RecruitmentWorld
 ReproductiveWorld
 SocialGeneticsWorld
 ResistanceWorld
 CoevolutionWorld
 StrategicWorld
 ConflictWorld
 _ReproductiveKernel
 StressWorld
 object
```

Every named layer is already in the ancestry. Adding more inheritance is not integration. `_ReproductiveKernel(StressWorld)` is deliberately placed after ConflictWorld by C3 linearization, substituting the demographic/resource loop when reproduction is enabled. Circular and Recruitment do not implement `step`; they override resource and mating hooks. Finance and Migration provide helpers called from the mechanism layer.

### Actual step order (enabled branches)

1. Institutional mechanism applies executive transitions for upcoming tick and snapshots food, personal class, outflows, reproductive event cursor.
2. Reproductive wrapper sets `_re_in_step`.
3. Social genetics snapshots living genomes and initializes current losses.
4. Resistance snapshots old regime/controller.
5. Coevolution snapshots genomes and birth cursor.
6. Conflict initializes phase tick `tick+1`, work/displacement and raid state; defense, interpersonal interactions, raids, intervention displacement run **before** the kernel increments the tick.
   - Strategic defense dispatch first transfers estates, settles treaties, runs credit, negotiates treaties, then funds defense.
   - Social-genetics defense dispatch adds paid individual defense.
7. Reproductive kernel increments tick once; circular planning/preflight/commit; estates; renewable regrowth; labor-constrained harvest; paid monitoring; institutional copying; governance; dependent care; maintenance/aging/mortality; pairing/reproduction; ordinary cultural copying; legacy exit; extinction; inherited trace/check.
   - Circular planning reserves care/industry/governance workers and closes resource ticks before harvest; service tokens apply to harvest. It resets legacy state reserves rather than composing both reserve policies.
   - Mechanism `_govern` replaces ordinary governance with meal-shortfall filling. `_transfer_estates` and `_copy_institutions` are disabled on the enabled mechanism path.
   - Mechanism `_pair_and_reproduce` runs `_after_mortality`, mating, allowances and births. `_after_births` then performs **surplus accrual → residual settlement → observations → household migration → personal reconciliation**, inside the kernel.
8. Conflict refreshes recent contributions, synchronizes identities (virtual dispatch also initializes new trait records), learns identities, writes group traces.
9. Strategic policy learning.
10. Coevolution trait synchronization, attitude learning, selection decomposition and introductions.
11. Resistance political synchronization; per-society extraction → contacts → grievance learning → response/concessions/repression → mobilization/replacement; refreshes selected ancestor trace fields.
12. Social-genetic synchronization/selection/loss history/trajectories.
13. Reproductive synchronization/introductions/trajectories.
14. Mechanism final check.

If reproduction is disabled, `_ReproductiveKernel.step` delegates to original StressWorld step (without circular resource integration). If trait/political flags are disabled their wrappers delegate; some feature activity also depends on parent activation (e.g. strategic/co-evolution/social active properties), so requesting a flag alone is not evidence its mechanism executed.

**Critical consequence:** mechanism closeout occurs before resistance and several learning phases. Turning flags on would settle too early and reconcile before late transfers; merely moving the final check would not fix this.

## 2. Exact restrictive contracts and why they exist

`institutional_mechanisms.py:_initialize_mechanisms` rejects:

| Restriction | Underlying contract that a new engine must replace or retain |
|---|---|
| Not exactly three groups with group i in society i | Bank/site/jurisdiction indices and hard-coded loops coincide throughout finance, birth allowance and migration. Retain initial topology until generalized explicitly. |
| Governance extension not enabled | Settlement, exit and enforcement require paid governance receipts. |
| Legacy exit, institutional learning/mutation, or monitoring cost nonzero | Avoid second movement phase, unpriced institutional replacement and unaccounted costs. New engine needs one costed implementation per mechanism. |
| Conflict, resistance or social genetics enabled | Their direct stock writes, deaths, political control and timing are outside mechanism receipts/attribution. |
| Genetic work influence, cultural learning/mutation, or any initial culture other than C | Current issuer surplus assumes all harvest belongs to common pool. Defection produces private food that cannot also become distributable issuer revenue. |
| Reproduction cost != 4; endowment/bond cost/bond reserve nonzero | Birth allowance and receipt logic hard-code 2 per parent; extra costs/transfers are absent from reconciliation. |
| Pair limit != 1 for any initial adult | Allowances reserve one funded opportunity per pair without shared-parent multi-pair resource commitments. |
| Population above declared birth ceiling | Hard population cap, not ecological carrying-capacity proof. |

Other bounded mechanism constraints: liquidity reserve >=4; allowance exactly4; rebates exactly three values from {0,1,2}; admission horizon exactly1; tick-zero promotion requires exact CircularRecruitmentWorld type; claims initialize once with four distinct living local adult quarter claimants per site. These are fixture scope, not universal laws.

`_accrue_resource_surplus` rejects any private harvest at runtime and compares all outflow increments with only effort + meals + births + industry + governance. It excludes initial wealth, estates and transfers from income, correctly. Defense, raid expenses, verification, diplomacy, social-defense, political organization/repression/transition, monitoring, endowment/bond/reserve expenses need explicit treatment. Food transferred as aid, loot, credit principal, concessions or inheritance is not destruction. Treaty escrow is included in StrategicWorld inventory; claim escrow is included in mechanism inventory. Omitting either creates false conservation failures.

`_reconcile_personal_food` requires every person's ending food equal opening food plus recorded credits minus debits; legacy mutations usually lack `_pflow` receipts. It must capture pre-kernel combat deaths and late political transfers, not only post-care age/hunger deaths. Snapshots and endogenous observations must cover newborn endowments, dead persons and movers consistently.

Political authority is currently split: resistance/strategic franchise uses `societies[si]['controller']`, `regime`, and legacy `holdings`; mechanism uses `executives`, `pending_removals`, and ClaimBook beneficiaries. Resistance can replace one ruler while settlement pays another. Legacy estates are disabled in mechanism, so ownership franchise would diverge further. A single authoritative office record and explicit claim-based franchise adapter are required; claims and office must not be silently confiscated or equated.

Circular material check deliberately replaces the reproductive integer mineral/capital-count equation; its physical mass is exact Fraction-valued and distinct from biomass/food. Legacy `_build_capital` raises because construction requires funded ResourcePlan. No free private/state capital building can be re-enabled by toggling flags. Worker reservations are already disjoint for care/industry/governance/harvest; integrated defense/repression work must join that budget or explicitly declare their distinct time budget, not gain free parallel labor.

Admission is currently a pure **conditional cooperative one-tick** quote, not a guarantee: public equipment only, fixed replacement policy targeting four machines, zero operate labor/food, integer opening food, no future-food financing, current observed cooperation, actual liquidity, capacity, household continuity and paid movement. Any non-public equipment or unsupported recipe is rejected. Extend its assumptions explicitly; do not weaken these rejections. Funded exit restriction is an actual incremental worker+food assignment, not a policy boolean. Requested restriction without committed enforcement cannot block exit.

## 3. Minimal safe new opt-in architecture

Add `integrated_society.py` (public config/world), `integrated_ledger.py` (transactions), and optionally `integrated_phases.py` (phase adapters). Preserve existing classes, old constructors, default CLI dispatch, tests and frozen bytes. Give new reports a distinct model/schema ID and an explicit mechanism/assumption manifest. Do not label this v0.18 assay or reuse its results.

Prefer a new scheduler on the CircularRecruitment state substrate plus explicit integrated finance/politics adapters; do not subclass InstitutionalMechanismWorld and simply bypass its initializer guards. Reuse pure scoring, mating eligibility, resource quote/commit, claim allocation and allele helpers. Legacy mutating methods may be reused only behind adapters whose complete transfers/deaths/labor are captured and verified. Direct copied algorithms should carry source provenance and differential tests, not pretend to remain source-parity legacy code.

### One published event order

The first supported order should retain legacy causal lags where possible, while moving closeout to the true end:

1. Open tick once; apply due executive audit/vacancy transitions; settle due estates, claim succession, treaties and credit; snapshot all participants and observation contexts.
2. Quote/fund defense and diplomacy, interpersonal interactions and war; record casualties, loot and displaced workers. Repair vacant offices before decisions that require a living incumbent.
3. Preflight/commit industry, care, governance and any exit enforcement from remaining labor/food; growth and service-constrained harvest; contribution detection/monitoring.
4. Costed governance allocation and dependent care; meals, aging/mortality; succession.
5. Pair formation/dissolution; bond bills, reserve eligibility, funded birth allocation, realized births/endowments. Initialize identities and **all** trait/political records at birth before later hooks can read them.
6. Identity/strategic/cultural learning and political extraction, response and coalition contest with explicit snapshot semantics; death/vacancy reconciliation. For compatibility with old resistance timing, political grievance influences the next tick's work, not already completed work.
7. Accrue tagged issuer surplus; funded residual settlement/audit scheduling; claim succession/escrow release. No second political extraction after this closeout.
8. Freeze comparable person/class observations; evaluate and atomically commit household migration using conditional forecasts. Movement costs adjust issuer allowance exactly once, if the chosen accounting contract assigns them there. No recursive migration or same-tick repeated moves.
9. Final allele/demographic/selection accounting, immutable terminal traces, independent conservation/reconciliation audit; close tick.

Alternative orders are different model contracts, not harmless refactors. Test event order and document lag semantics. Post-production political action needs an explicit labor/time contract: a reserved shift taken from this tick's harvest, or a declared separate bounded phase budget. Do not assume zero-time politics while advertising universal labor accounting.

### Required hook contracts

- `quote_action(snapshot, request) -> Quote`: pure, no RNG consumption or state mutation, explicit actor eligibility, authority, payer/resource/labor claims, expiry/version, forecast conditions. Reject incompatible combinations with structured reason.
- `commit_action(quote) -> tuple[Event,...]`: revalidate quote version, atomic all-or-none resource debit/credit, reserve labor once, no overdraft. Failed action cannot partly mutate or consume decision RNG unexpectedly.
- `transfer_food(source_account, destination_account, amount, cause, issuer, actor, phase)`: exact integer transfer with both legs; food accounts include people, site banks, treaty escrow, claim escrow. `consume_food` uses a named sink. Harvest converts actual biomass into food and effort, never a forecast.
- `death(person, cause)`: idempotent; one demographic death, one estate transfer, each allele-ledger death once, pair invalidation, office vacancy and claim succession. All mortality pathways use it.
- `birth(parents, destination, funding)`: two distinct mutually eligible living adults, kin/role/interval/status constraints, capacity/quota and jointly funded pair commitments; creation then inheritance and mutation recorded once; child endowment is transfer, birth cost is sink.
- `authority(site, action, snapshot)`: one office authority; explicitly maps shareholder franchise from live claim exposure; resident democracy/appointed executive selection remain distinct choices. Audit removals target named incumbent, not a later replacement. Revolution changes office/regime through one event, not two competing fields.
- `observe_person(pid, window)`: separates own harvest, public allocation, private gifts/loot, debt/escrow, meals, effort and other paid costs, distress and voluntary defection. Includes reference cohort/time/location and source events.
- `close_tick()`: validates phase cursor, all food accounts, material and energy separately, labor reservations, population and each locus. Emits complete terminal observations only once.

## 4. Private defection and fairness attribution

Maintain two separate quantities: conserved physical food and distributable issuer allowance. Default proposed private-property contract: a defector's net harvest belongs to that person, cooperative deposits belong to the site bank; only explicit enacted/funded taxes transfer private property to the issuer. An issuer cannot claim private harvest as revenue and then pay dividends from unrelated starting wealth.

Choose and name a conservative distributable rule before coding: tagged public production/tax income less issuer-paid real operating/maintenance/birth/political costs, with signed loss carryforward and actual bank liquidity cap. Keep full societal net-resource surplus as a separate diagnostic (it includes private production/consumption), never use that total as corporate profit or automatic dividend allowance. Taxes/loot must be tagged transfers and their eligibility for distributions declared; default prohibit treating loot, loan principal, estates, escrow release and initial wealth as recurring operating income. Financing contributions get issuer-specific claimant cost attribution; private meal costs do not automatically debit a public issuer's profit a second time.

Fairness needs observed action provenance: incapable, caring, defending, displaced or institutionally reserved people are not voluntary defectors. Store the cooperation decision in the harvest event, not read mutable `last_cooperated` later. Paid verification has scope and imperfect information; tags/identity cues are not access to hidden alleles. Affinity/recognition and moral preferences affect choice probabilities/utilities, not physical transfers without a funded action. The stand-alone exact fairness games are analytical comparators, not another food-producing loop to run in parallel.

## 5. Acceptance tests and scope priorities

### P0: composition safety before feature breadth

- Frozen-history hash verification and full existing Python suite; no old constructor or disabled-path report/RNG changes. Source-parity tests for Recruitment remain intact.
- Assert runtime MRO and a single tick increment; golden event-order trace; each phase and settlement once. Reject unknown or unsupported enabled features, rather than reporting them active.
- Independent replay of transaction journal reconstructs all stocks and outflows; reject missing leg, duplicate event, negative stock, partial failed commits and untagged issuer revenue.
- Tiny deterministic all-layers fixture must activate conflict, private defection, resistance, trait inheritance, resource processing, birth, settlement and migration **somewhere in the run**; distinguish enabled, attempted, funded and realized counts. Do not rely on random activation alone.
- Paired no-feature and one-feature adapters differential tests against existing engines where semantics intentionally match; explicitly document changed order where equivalence is not promised.

### P1: interactions that must ship together

- Private defection with monitoring/fairness and claims: private harvest never inflates issuer allowance; public production never double counted; incapable worker not sanctioned; gifts/loans/estates not sales.
- War casualties before care; orphaned care, dead controller, deceased creditor/claimant, estate, treaty bond, birth eligibility and all allele ledgers reconcile.
- Raid displacement competes with industry/care/governance; unfunded defense cannot act; all battle and political expenses classified.
- Resistance overturns incumbent before settlement; stipend goes to effective authority; pending audit of old incumbent cannot remove successor; claim ownership remains unchanged absent explicit policy.
- Newborn trait synchronization; recombination/mutation boundary cases; cultural learning changes no genotype; identity classification and observed-marker channels never reveal hidden genes; migration affects local but not global allele counts.
- Pair limits one and two, complementary/symmetric roles, close kin, intervals, cross-site pairing, status, shared-parent reserve and endowment; no twice-spent birth subsidy. Newborn cannot work or vote.
- Exact finite material mass, recycling loss/inaccessible stocks, energy limits, equipment retirement, no same-phase free new equipment service, zero biomass recovery rule, private/public service access.
- Migration after final payments; living household atomicity, fees, capacity, stale quote rejection, no same-tick remigration, portable claims remain tied to issuer, escrow succession; failed quote changes neither world nor RNG.
- Owner exit restrictions require committed incremental resources; war-caused loss of enforcement labor invalidates unfunded plan; uncommitted restriction never blocks. Trace whose authority requested restriction and who is affected.

### P2: broaden only after P0/P1

General many-site jurisdictions, richer admission forecasts/technology, autonomous institutional policy selection, endogenous war/industry labor optimizers and broader cultural rules. None is required to claim the initial integrated mechanism package exists; all limits must remain visible. Full integration should include the existing bounded war/treaty/credit, resistance, trait/culture, mating/recruitment, finite/renewable resource, funded governance/claims/migration/exit-enforcement mechanisms, not promise every separate analytical toy model shares a world.

Verification scope here: source inspection plus runtime MRO introspection only. No new scientific held-out run, network, credentials, parameter fitting or empirical-human-validation claim. No external blocker found; blockers are the precise internal contracts above. Implementation needs a declared new accounting/authority/time-order contract, not permission to remove safety guards.

## Implementation checkpoint (2026-10-31 06:38 UTC)

The new opt-in implementation is now in `institutional_lab/integrated_society.py`
and `integrated_ledger.py`; existing world classes and guards were not edited.
Public entry points are `IntegratedConfig`, `IntegratedSocietyWorld`, and
`build_integrated_world(seed=0, **config_overrides)`.

The implementation deliberately chooses **actual treasury-cash distributions**,
not the proposed profit-like issuer allowance. Actual available bank food above
reserve is capped per tick; private gross harvest is not public revenue. Explicit
above-meal closing taxes and configured compulsory opening-financing levies are
separate actions. No individual consent is inferred. Actual paid opening losses
enter political observation after extraction in the same round; closing taxes
and resident rebates enter the next round. These are information records, not
additional costs or rents. Rebate relief offsets social burden signals, not the
inherited gross grievance formula. Origin-tagged experiences travel with movers.

The rich CircularRecruitment MRO remains the core scheduler, with opening and
true post-politics adapters; no mechanism superclass initializer is bypassed.
A precise journal reconciles adapter-only windows and claim-succession micro-
scopes. Inherited mechanisms retain native conservation/trait/event checks;
net-food observations are explicitly state differences, never manufactured
transaction receipts. Final observations include movement fees, and meal
observations include people who ate before age/hunger death. Newborn meals are
not invented. Native intermediate traces retain their original phase semantics.

The sole office is the inherited society controller; claim books supply the
franchise view. Announced diversion and pending removal are actor-bound. Audit
disqualification lasts its effective round and prevents both ordinary appointment
and installation of a disqualified projected coalition winner, without charging
an unperformed transition. Paid claims preserve issuer identity across migration.

Explicit circular plans support public or privately owned construction and
service through real costs and owner authorizers. The default controller chooses
public investment only; this is a policy, not an engine ownership limitation.
Individual stewardship has its own switch and is expressed independently of the
removed legacy optimizer. A `protect_resource` action requires a committed extra
production worker plus actual bank food, and applies probabilistic enforcement.
Legacy mineral-unit capital and prospective reserve-planning interfaces remain
rejected rather than falsely combined with the exact circular material kernel.

Own focused test file `tests/test_integrated_society_core.py` has 17 passing
controls as of this checkpoint, including paid private build→later owner-only
service, paid public reserve vs individual stewardship, fiscal lags, true
post-migration observations, audit/coalition eligibility, journal omission and
unknown-sink failures. Independent accounting and cross-layer tests are owned by
other agents; their final artifact hashes/results supersede this checkpoint.
This checkpoint is software evidence, not a new scientific assay.
