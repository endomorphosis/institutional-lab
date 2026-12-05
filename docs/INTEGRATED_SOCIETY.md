# Integrated society research engine — software 0.19.0

`IntegratedSocietyWorld` is a new opt-in interacting Python model. It does not remove the exclusions from the historical `InstitutionalMechanismWorld`, reuse the v0.18 assay's conclusions, or claim empirical human fidelity.

## Run it

```sh
python -m institutional_lab.cli integrated --environment abundant --ticks 12 --seed 0 --output run.json
python -m institutional_lab.cli integrated --config examples/integrated_config.json --ticks 8 --output run.json
```

The JSON configuration accepts explicit `IntegratedConfig` fields. Optional `--actions FILE` accepts a JSON list of three validated institution action announcements, and `--regimes` accepts three initial rule identifiers (`neo_monarchy`, `resident_vote`, `hereditary`). Static diversion announcements stay bound to their announcing actor, not future successors. Record the Git revision when comparing exploratory runs. CLI environment/trace options override their corresponding file fields; any supplied configuration `horizon` must match `--ticks`. The output includes the actual configuration, seed, completed ticks, population/inventory checkpoints and full model report. These are exploratory/development outputs, not fresh held-out evidence.

Library entry points:

```python
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
world = IntegratedSocietyWorld(seed=0, config=IntegratedConfig(environment="abundant"))
world.set_actions([{"rebate": 1, "divert": False, "restrict_exit": False} for _ in range(3)])
world.step()
world.check()
report = world.report()
```

## What interacts

- Interpersonal aid, theft, verification and spoofable visible signals; arbitrary tag, learned ideological and organizational affiliations.
- Paid intergroup raids, defense, displacement, casualties, treaty escrow and credit, with inherited authorization/learning rules.
- Resistance, extraction, grievance, concessions, security expenditure, collective action and political replacement.
- Hypothetical inherited dispositions, marker/linkage/recombination, mutation and gene–culture transmission. These are not identified human genes, diagnoses or real ethnic categories.
- Private/cooperative production, variable reproductive costs, pair formation/consent, kin exclusions, status preferences, one/two-partner capacity, parental care and endowments, mortality and descendants.
- Renewable biomass plus exact finite-material, equipment-life, recycling, energy and productive-labor accounts.
- One political-controller office shared by governance and paid executive actions; fixed claim slots with descendant succession and dormant escrow.
- Actual treasury-cash distribution, explicit levies, household movement, current-funded admission and paid exit restriction.
- Individual stewardship and an explicit funded public resource-protection mandate. The default resource planner is a public-only policy; a supplied `TickPlan` can fund privately owned construction/operation with owner authorization and owner-only service. The legacy prospective integer capital/reserve optimizer is replaced, not silently executed twice.

## Explicit sequence and lags

1. Opening actor-bound audit/vacancy handling and claim succession.
2. The existing rich world executes conflict before circular production/care, meals/mortality and reproduction; then identity/strategy/culture and political resistance layers close their native phases.
3. Claim/office reconciliation, explicit tax and treasury-cash distribution occur after those political actions, not inside the birth loop.
4. Comparable decision observations are frozen for household movement; physical admission is rechecked on each application.
5. Actual movement fees/moves and final observations/conservation checks close the outer step.

Opening private financing is a configured compulsory above-meal levy, not fictitious voluntary consent. Its actually paid burden is observed in that political round after extraction. Closing tax/rebate signals enter the next round; they retain their origin when a person migrates. These signals change information/decision state only and do not consume the food twice. Rebate relief offsets the social burden signal, not the inherited gross grievance formula.

Native histories retain their own phase semantics. Do not read an inherited pre-close snapshot as a post-migration balance. Final integrated observations contain net food-stock changes including movement fees and observed maintenance meals; net changes are **not reconstructed causal transaction receipts**.

## Accounting and authority contracts

Private harvest belongs to its harvester. The optional new tax is a fixed, above-meal levy on actual post-politics holdings, not a percentage of gross production. Cash distributions are bounded by actual unrestricted treasury food above reserve and a declared limit. Initial wealth, loot, loans, estates and production are not retrospectively relabelled operating income. **A cash dividend is not proof of profit or return on investment.**

New adapter transfers have explicit debit/credit journal legs and reconciliation scopes. Inherited actions retain their original event ledgers and physical checks. There is no invented residual transfer to balance missing entries. Aggregate food/biomass accounting includes treaty and claim escrows; outstanding credit is a claim, not extra food.

Claims are distinct from office: a replacement does not confiscate the claim book or inherit another actor's announced diversion. Pending removal targets its actor, not whichever successor happens to occupy the office. Current claims provide the shareholder-franchise weights. Admission checks current food buffers and treasury liquidity; it does not forecast cooperation or promise survival, production, childcare or future fertility.

Productive shifts are disjoint across committed care, industry, governance and harvest, and respect conflict displacement. The later political round has a separately declared bounded abstract time budget. Legacy rule imitation/mutation remains a heuristic learning channel; it is not a fully costed constitutional/legal transition model. It is not a complete empirical person-hour/physiological energy model.

## Evidence and honest failures

The full isolated release check passed 1,074 Python tests, native sanitizer and differential checks, and both Lean layers. See `validation/integrated_development/RELEASE_VALIDATION.json`.

See `validation/integrated_development/` for the fixed seed-0 matrix, full compressed evidence, source hashes and targeted contract descriptions. All 15 numerical trajectories passed at the recorded checkpoint. Thirteen of the 15 originally specified positive-event sets triggered; two did not trigger a required raid/displacement or repression event. Those coverage gaps remain in the report rather than being erased. Separate, explicitly constructed full-step tests exercise the paid raid/labor and paid security/repression contracts.

Additional targeted tests cover actual successor dividends, dormant escrow deposits, real private construction followed by owner service, stale audit/authority binding, fiscal feedback timing, actual paid births/endowments, immediate hidden-genotype non-leakage, identity-label symmetry with bias disabled, admission purity and failure paths. These are engineering fixtures, not population samples or statistical estimates. Some legal configurations collapse quickly; the implementation does not hide extinction or tune every setting into stability.

`lean/IntegratedLedger.lean` adds conditional ledger/composition theorems with regression examples and axiom audit. The allele-copy theorem is parameterized by copies per individual: the runtime uses one binary copy per person per locus; the two-copy regression is a separate mathematical illustration, not its genetic model. They do not refine the whole Python engine, validate its behavioral coefficients, or prove an ESS.

## Fidelity limits and next research work

- Three jurisdictions, one physical site each; fixed initial rule families and heuristic decisions, not an optimized general equilibrium or arbitrary constitutional system.
- Fixed founder claim slots and modeled succession, not a complete ownership market, legal system or endogenous polity-entry model.
- Abstract reproductive roles and time units; no calibrated human gestation, age-specific behavior or identified genetic architecture.
- Default public resource planning plus explicit custom private plans; no learned universal investment optimizer. Military equipment destruction/trading and all private-estate consent cases are not implied by food raids.
- Conditional current-buffer migration; no calibrated housing market, transport network or guarantee against future conflict.
- No full native/PufferLib implementation of this rich world. Existing native tests remain for their bounded kernel.
- Empirical calibration, scale/convergence studies, model comparison and preregistered held-out validation remain necessary before describing this as a high-fidelity model of actual human societies.

The integrated model is a better mechanism-testing substrate. More interacting code alone does not confirm or disprove neomonarchism or any other governmental theory.

## Fixed-cohort paired exit assay

[Paired exit/cohort diagnostics](PAIRED_EXIT_COHORT.md) compare cloned integrated
initial states with household exit disabled/enabled. They retain mortality,
fixed-initial-person consumption, survivor-selected averages, entrants and actual
movement separately, with explicit post-divergence RNG limitations. The retained
synthetic paths show mixed outcomes, not an institutional or welfare ranking.

## Regime placement × household exit

The [balanced placement assay](REGIME_PLACEMENT_EXIT.md) crosses all six
assignments of the three regimes with system-wide household exit on/off.
For each held hereditary location it compares a neo-monarchy/resident-vote
swap, retaining fixed-founder meals and survival separately from the changing
resident stock. In this synthetic panel the founder-meal gap changes sign
on average, but individual swaps disagree. No new empirical calibration.

## Opt-in receiving-site admission policy

The [receiving-site adapter](DESTINATION_ADMISSION_CEILINGS.md) can apply
different admission-only limits at physically indexed sites without
changing the shared hard capacity or existing default. It is a mechanism
for later matched comparisons, not an empirical housing or exit model.
