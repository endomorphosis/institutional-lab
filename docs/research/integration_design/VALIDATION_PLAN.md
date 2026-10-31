# Unified society validation design

Design review of `institutional_lab_monorepo`, branch `feature/integrated-society`, base `6930819` (2026-10-31). **Proposed tests, not executed findings or empirical claims.** No frozen study reruns, external access, or implementation changes were made for this document.

## Acceptance rule

A unified model is not demonstrated by accepting feature flags, reporting nonzero aggregate counters, or running the old component engines separately. Each scenario below must execute the new production `step()` path, witness actual resource/person/control changes, and link events across layers by tick, phase, actor, recipient, jurisdiction, and transaction ID. Component tests using private methods are useful subordinate contracts, not substitutes. The full scenario must pass with every relevant mechanism simultaneously enabled. A missing witness fails coverage rather than silently passing an invariant over an empty list.

Use a fresh synthetic seed-0 builder under a new development-only validation directory. Do not import `validation.v14_controls`, `validation.v16_headroom`, retained fixtures, study runners, or holdout assignments. Record exact config, initial physical state, scripted decisions, technology, and code revision. No parameter/seed search for favorable outputs. Fixture adjustments are development changes explicitly documented before running.

## What current code/tests provide—and do not provide

* `CircularRecruitmentWorld(RecruitmentWorld)` already sits above reproductive/social-genetic/resistance layers. `TickPlan`, `SitePlan`, `CareAssignment`, `GovernanceAssignment` and exact `ResourcePlan`/`ResourceState` offer useful actual resource contracts; they are not proof of simultaneous institutional finance integration.
* `InstitutionalMechanismWorld(FinanceMixin, MigrationMixin, CircularRecruitmentWorld)` **explicitly rejects** active conflict, resistance, social genetics, genetic/cultural cooperation variation, non-C cultures, endowment, bond cost/reserve, and pair limits other than one. Its three-site/three-jurisdiction and funded-governance restrictions are real. Removing guards alone is not an integration.
* The old institution layer's four-unit birth allowance and signed surplus accounting assume that neutral model. A private defector's harvest cannot become distributable public revenue merely because it appears in total production.
* `tests/test_circular_recruitment.py`: local `config`/`make_world` helpers disable conflict/resistance/social genetics and fertility, use seed 3; adapt construction ideas, not defaults. Valuable contracts include labor displacement, zero-energy rejection, shared-bank overcommit and finite equipment service.
* `tests/test_conflict.py`: actual theft/raid/defense/death checks; `_raid` can prove component accounting, but must not be used to claim endogenous unified authorization. `tests/test_resistance.py::ready_victory` increments victory counters directly: categorically not acceptable as a turnover witness.
* `tests/test_social_genetics.py`: `ConstantDraw`, `zero_world`, audited `introduce_social_trait`; tests separate public markers from hidden help/exploitation loci and verify paid state action. A stub implementing only `random()` cannot replace a general RNG used for shuffle/choice/getstate.
* `tests/test_reproductive_ecology.py`: mutation ledger, pure forecast, paid bonds/endowment, role constraints, kin exclusions. Some birth-loop assertions are vacuous without a birth witness; strengthen in the new suite.
* `tests/test_claims_finance_v17.py::FinancialWorld` is a `SimpleNamespace`-based finance harness, not the integrated physical world. Reuse exact-fraction, dormant escrow, merged-heir, cross-site claims and issuer-attribution assertions.
* `tests/test_household_migration_v17.py::fixture` imports the v16 frozen builder, changes `__class__`, and uses constructed observation rows. Do not reuse this builder. Its `abundant_bank` redistributes real food rather than minting it; adopt that accounting discipline. Constructed rows are appropriate only for unit tests of scoring, not migration integration evidence.
* `CoupledWorld` in `coupled.py` is a separate kernel/demography adapter, not the required all-layer society object.

### Scheduler and API constraints to freeze before implementation

Current `ConflictWorld.step` resets exclusion sets, pays defense, interpersonal actions and raids **before** calling the reproductive kernel. The kernel increments tick, plans circular production, harvests, governs, cares, consumes/ages/kills, and reproduces. `ResistanceWorld.step` acts **after** its inherited step. Institution settlement and post-settlement migration introduce another outer layer. Tests must specify actual phase boundaries: the same numeric tick does not prove ordering.

Required new observability: canonical phase stamps; actual per-person food credits/debits; public treasury sources; equipment/material ownership transfers; per-role labor reservations; forecast quote versus commit IDs; authorized policy/control-change events; parent/genome birth records; claim slot/issuer identity and succession. Capture event deltas, not only final totals. Prefer a documented decision-provider/scripted-draw interface that supplies choices/draws while running genuine affordability/authorization/commit logic. Never script a successful outcome, manufacture a birth/death event, set a victory metric, or bypass admission. If no injection interface is chosen, write paired component contracts plus a seed-0 integration witness with transparent limitations rather than claiming deterministic coverage.

New fixture initialization should validate and hash state once, initialize ledgers from that state, then forbid unjournaled mutation. `from_initialized_circular` currently permits only an exact tick-zero CircularRecruitmentWorld and deep-copies all state except immutable technology; do not force new semantics through `__class__` replacement. Old baseline parity is required only where the new API explicitly promises it; enabling a genuinely new scheduler is not expected to reproduce old traces.

## Numerical invariants (hard release gates)

Check after every committed phase and tick, plus independent reconstruction from immutable events:

1. Food/biomass conservation in declared units: opening inventory + declared external inflow/regrowth = closing inventory + actual sinks. Harvest is conversion, theft/tax/aid/endowment/estate/claims are transfers, and effort/maintenance/process/transport/security/bond/reproduction costs are sinks. Include every escrow exactly once; ledger debts are not physical food. No unexplained balancing item.
2. Treasury and private stock conservation independently; exact source-to-destination entries for taxes, claims, diversion, seizure, refunds, credit and confiscation. Finite public cash limits payouts regardless of private production or the sign of an accounting allowance. Signed allowances may be negative; never mask deficits by clipping their audit balance.
3. Exact rational material balance including virgin/refined/scrap/equipment/recovery/loss/export; finite equipment ages once per tick; no recycling above the stated recovery recipe. Energy budget and delivered capacity enforced; zero stocks do not regenerate unless an explicit recipe permits it.
4. Per-person labor feasibility across harvest, industry, care, governance, raids, defense, resistance and repression. Declare which activities occupy shifts and which are incremental paid choices; no phantom blanket exclusion for every food payment. A dead, displaced, already assigned, hungry-ineligible or nonresident worker cannot satisfy a new assignment. No shift gets used twice.
5. Demography = founders + births - deaths; each person has one identity, residence, alive/dead status and one death/estate execution. Every newborn has existing actual parents and all enabled trait ledgers. Every death cause synchronizes all ledgers, ownership and claims once.
6. Claim slot identity/fraction stays exact; beneficiaries and controllers are separate records. Dormancy/escrow/succession preserve issuer and do not mint rights. Material ownership, executive authority and residency must never be accidentally equated.
7. All quotes/forecasts are pure: compare complete relevant state and every RNG state, not just report output. Failed transactions leave committed stocks/roles unchanged (rejection events are allowed). A paid failed attempt retains only its declared attempt costs.
8. Repeated seed-0 build + decisions yields identical state and event trace; all event/report fields JSON-serialize without NaN/infinity or lossy rational coercion. Disabled-layer parity includes RNG streams only when promised by API.

## Six interaction scenarios

Use three sites initially, 8–12 people per site, explicit adulthood/ages/parentage and distinct issuer, controller and private-owner identities. A larger population is allowed only where a minimum role count is justified. All cash is initialized in the opening ledger or conservatively redistributed. Limit scenario horizons to 1–6 ticks except the descendant lifecycle (bounded by declared accelerated maturity/age settings, at most 24 ticks). These bounds are test horizons, not model sustainability evidence.

### S1. Mixed cooperation/defection → tax → claims and financing

**Arrange:** site A has funded governance, cooperative public harvesters, at least one private defector, a private owner, and two claim slots including a nonresident beneficiary. Use identical productivity opportunities for C and D actors; declared tax schedule and monitoring/detection options. Fund an actual equipment operation and next-opening reserve from identifiable sources.

**Execute/witness:** a C harvest credits treasury, a D harvest credits private food, an actual tax transfers a declared amount, process/governance costs debit actual payers, and residual settlement pays at least one positive exact-block claim. Join harvest → tax → reserve → settlement records for the same site/tick. Next tick demonstrate retained funds can actually fund the quoted opening operation.

**Assert:** public claim allowance derives only from its declared receipts and costs; private gross harvest is not public distributable cash; tax does not double-count the harvested unit; net claimant return subtracts its real financing costs separately from gross receipts. Claim settlement cannot sweep unrelated private reserves. Under a declared redistribution policy, show it as an explicit transfer, not an implicit normalization.

**Negative/ablations:** tax=0 leaves private production private; no C workers and no taxable cash gives no unfunded claim payout; bank below reserve blocks distribution; non-divisible claim fractions retain a remainder; observed diversion may cause removal but unobserved diversion does not magically trigger it. Remove defection only and compare receipt attribution, not an assumed welfare improvement.

### S2. War/theft → finite circular stocks → labor and ownership

**Arrange:** positive target food, profitable theft/raid opportunity, finite virgin stock plus recoverable scrap, expiring equipment, one private equipment owner, and a controller plan initially requesting an actor who may become a raider/defender. Include independent eligible industry/care workers so feasible alternatives exist.

**Execute/witness:** one authorized paid raid and one paid theft actually occur; conflict excludes a real worker; a circular plan is rejected or replanned because of that exclusion; a different feasible plan commits and produces finite resource use/service. Follow loot into the victim/raider food ledger and resulting tax/claim affordability. Include a casualty branch affecting a private owner/claimant and subsequent estate/succession, not merely an arbitrary non-owner death.

**Assert:** loot is transfer minus declared costs, conflict never mines/manufactures free material, finite stock and energy still bind, killed/displaced actors cannot later work, no stale equipment-owner consent survives death or ownership transfer. Industry, governance and care cannot reserve an already committed combat shift. If order gives combat priority, reject/replan before industry commit; if industry gets priority, combat may not reuse its workers.

**Negative/ablations:** high paid defense deters raid without a raid fee; no surplus cannot pay attack/spoof/defense; zero delivered energy rejects production without reserving labor; depleted virgin stock cannot be mined but an actually funded recycling recipe can operate; a one-unit aggregate food overcommit rejects atomically. Disable raids (not theft) and inspect only causal raid costs/exclusions; do not require identical later trajectories.

### S3. Extraction → grievance → resistance/repression → durable turnover

**Arrange:** distinct executive, owner, claim beneficiaries, and nonelite actors. Explicit extraction makes real unequal burdens. Funded security and feasible coalition participation are both available; transmission traits can affect marginal propensity but cannot create affordability or votes. A proposal requires an actual franchise.

**Execute/witness:** extraction transfer, grievance update from observed burden, paid elite security/repression or concession, actual paid coalition attempt, resolution, transition cost, and a real controller change. Use two declared resolution branches for victory and defeat; do not manually set victory counters. Then step again: the new controller makes a funded authorized decision, old controller cannot authorize it, and legacy governance does not silently restore the old one.

**Assert:** repression consumes its costs and promised security is backed by actual eligible people; fines cannot exceed collectible funds; concession reduces grievance only after payment. Control change and property/claim transfer are distinct: preserve them unless an explicit expropriation policy commits a separately journaled transfer. If ownership turns over, prove who owns and authorizes equipment next tick. Attribution records actual current controller, not regime label alone.

**Negative/ablations:** unaffordable transition blocks replacement even after contest success; zero security capacity emits no phantom guard offer; zero observed burden removes trait-derived grievance increment; resistance off leaves extraction accounting intact but creates no coalition; repression off removes repression costs/roles, not a guarantee of victory. An ineligible/dead/foreign caller cannot enter the franchise.

### S4. Mating/plural bonds → birth/endowment → all trait transmission

**Arrange:** mutually consenting eligible adults with genuinely compatible roles, three non-close-kin candidates, plural-bond capacity 2, nonzero bond costs and investment endowment, contrasting parental general/social/reproductive loci, and zero mutation in the primary branch. Include a real dependent with actual guardian care, funded governance and a claim issuer.

**Execute/witness:** a real degree-2 funded bond configuration; paid maintenance on both bonds; an actual birth with food endowment; care/industry/harvest tradeoff; inheritance records for every enabled trait family. Let the child survive and mature under paid meals/care, then exercise one inherited behavioral disposition and become eligible for the declared succession rule. A separate complementary-role branch covers second-bond births if those roles support them; symmetric-role spacing need not permit two births per parent per tick.

**Assert:** birth cost is sunk exactly once; endowment is parents/public authorized grant → child transfer, not a sink and not minted food; bond fees charged per declared bond; grants cannot double-fund one parent's same birth resource. Track actual parents, kin rules and inherited alleles, not tags/ancestry as proxies. Mutation=0 yields parental values under the declared recombination rule; mutation=1 yields logged flips for eligible binary loci. All family-specific birth/death ledgers reconcile after an eventual death.

**Negative/ablations:** infertility yields zero births despite maintained bonds; food shortfall rejects birth, not negative endowment; role/kin/status/capacity mismatch rejects pairing; one-sided consent cannot form a bond; plural limit=1 removes degree-2 bonds; endowment=0 removes only its transfer; zero care/meal resources cannot be rescued by a grant that was never affordable. Trait-expression off still inherits tracked alleles but produces no hidden trait utility.

### S5. Migration/admission → cross-site claims → descendants

**Arrange:** origin and destination have actual prior-tick receipt/consumption observations with a strict class-matched advantage, adequate destination governance/capacity/opening liquidity, and a claimholding adult guardian with a dependent. The other parent is not forced into the household if current custody rule selects one guardian. Claims remain issued by origin.

**Execute/witness:** production/settlement generates observed advantage; genuine admission quote and paid household move; next-tick origin claim pays the nonresident beneficiary; actual death triggers descendant succession; successor at destination receives a later origin-issued payout or documented escrow if ineligible. Follow residence, food, claim IDs and care eligibility across these events. This is a multi-tick causal test, not an injected observation table.

**Assert:** count seats per person, transport fees per specified adult, and each member's own observed class. No private property or public plant teleports because residency changes. No duplicate move in a tick; observations/custody freeze for simultaneous decisions. Claim rights and lineage survive migration without duplicate records. Postmove admission cash includes already incurred conflict/tax/bond costs and reserves birth/meal commitments according to declared ordering.

**Negative/ablations:** zero fee waives transport only—not capacity, funded admission, strict advantage or arrival liquidity; insufficient seats rejects the whole household; no observed class rejects instead of inventing income; stale/fabricated payment quote rejects; no unrelated heir receives dormant rights; migration off preserves local claim payments and births.

### S6. Greenbeard/falsebeard signals → fairness and ideological/organizational bias

**Arrange:** a donor with recognition/help disposition; two observable-marker-matched recipients, one genuinely helpful and one exploiter; equal physical need and public evidence. Cross ancestry, ideology and organization independently. Add an actual badge spoofer with paid spoof cost and recent contribution evidence. Do not conflate social-genetic marker, costly badge, culture, organization or pedigree.

**Execute/witness:** actual aid is allocated through observed marker/evidence, a falsebeard receives aid when indistinguishable under the declared information set, and a funded verification branch rejects a known spoofer (plus an error branch accepts one). Follow recipient food into tax/claims or extraction and then an authorized policy choice whose declared fairness/ideology weights alter the choice at equal material feasibility. Hidden target helpfulness must not leak into a cue-only decision.

**Assert:** aid/spoof/verification costs are real; no mind-reading; beneficiary weighting cannot override authority or solvency. Compare identical-state proposals with fairness/ideological/organizational weights separately zeroed. With all identity preference coefficients zero, relabel identities without changing material trajectory or RNG usage where the interface promises such neutrality. General inherited help/recognition and culturally learned attitudes remain distinct.

**Negative/ablations:** stale/nonworking contribution evidence becomes unknown, not trusted cooperation; insolvent donor cannot pay aid/verification; mismatched marker or recognition off removes the match bonus; changing hidden target loci alone does not alter a public-cue-only forecast; bias-off does not erase legitimate physical/need differences. Do not assert that any ideology, lineage, organization or genotype is universally superior.

## Small bounded ecological matrix (not a study)

Run the six scenarios in one intended witness envelope each, plus a common combined lifecycle scenario in three numerical envelopes. Define envelopes from exact demand/budget quantities, not labels alone:

| Envelope | Resource setup | Required combined evidence |
|---|---|---|
| Abundance | finite harvest stock and opening cash exceed declared one-tick production + food commitments; positive energy/material headroom | all enabled families execute at least one positive action across horizon; actual birth and intergenerational records, funded claims, conflict and coalition/control event |
| Constraint | make exactly one declared bottleneck tight (energy or eligible shifts), keep others feasible | one feasible commit and one genuine resource rejection, conflict/industry/care competition, positive but limited transfers; no requirement all mechanisms fire every tick |
| Scarcity | below opening energy/cash/meal or regenerative stock threshold, with initial positive reserves sufficient for at least one paid action | explicit denial/shortfall/unaffordable birth/move, conservation through starvation/death/escrow; no forced positive births or turnover |

Declare exact initial quantities and expected inequalities before each run. Share demographic/social setup across envelopes; vary only listed resource quantities. Default total: 6 focused witnesses + 3 combined envelopes + 6 single-subsystem ablations of the abundant combined case = **15 bounded development trajectories**, each seed 0, plus the deterministic negative/unit contracts above. Six ablations: private variation/tax channel; raids/theft; resistance/repression; reproductive behavioral expression (not deleting existing people/traits); migration; public-signal/bias expression. If an ablation bundles switches, name all of them and do not interpret it as a single causal coefficient. A finer paired coefficient check belongs in a deterministic unit scenario, not an expanding matrix.

For births/descendants a 24-tick maximum requires choosing development maturity/maximum-age parameters up front; do not run until a lucky birth or success occurs. Combined abundance is a coverage fixture, not an allegedly representative ecology. If some mutually exclusive outcomes require branches, give each branch a fixed explicit script and account for it as an additional contract, never a hidden seed search.

## Calibration versus correctness

Hard gates are feasibility, causal event witnesses, exact accounting, identity consistency, quotation purity, deterministic reproduction and proper zero controls. Probability formulas can be checked at fixed states against exact expected values, including resistance marginal pivotality and casualty probabilities. Forced/scripted success only validates a resolution branch, not its prevalence.

Not hard gates: abundance always causes peace, scarcity always causes war, resistance always wins, migration improves everyone, plural bonds raise population, help alleles spread, or a particular regime has highest welfare. Those are behavioral hypotheses requiring a separately authorized/predeclared study, exposure accounting and statistical design. The present suite may report observed activation counts and individual outcomes for debugging, with no ranking, equilibrium, sustainability or human-genetics inference.

## Implementation completion checklist

- New unified API/config documented; all excluded legacy combinations either implemented with explicit semantics or rejected honestly.
- New synthetic builder validates initial ledgers; no frozen helpers imported or study runner invoked.
- Six genuine causal witnesses, three resource envelopes, explicit ablations and negative cases pass; report skipped/unimplemented cases as gaps, not success.
- Independent event reconstruction catches deliberately injected double-credit, duplicated role, stale owner, duplicate death and hidden-locus-read defects (mutation tests or small negative fixtures).
- One ledger reconciles all outflow buckets and escrows after the final outer phase; report generation has no exception-suppression fallback that hides incomplete lineage/accounting.
- Test manifests list commands and test names; do not blindly run full discovery if it invokes frozen studies. Current component suites are references, not authorization to rerun their historical research fixtures.
- No publication or frozen study rerun implied by completing these development checks.
