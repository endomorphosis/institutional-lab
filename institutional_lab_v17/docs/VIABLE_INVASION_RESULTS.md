# v0.11 viability and clean-control results

## Scope and provenance

The corrected analysis contains **384 distinct diagnostic worlds**, each72 ticks. Profiles were not fitted to human data. The fixed grid varies bond cost, maximum lifespan, a bundled conflict/resistance/social-expression ablation, three resource environments and all four fertility–care resident vectors. Four discovery seeds are used in each cell.

Corrected source bundle: `d051cd0760ab566db4f7aec3967da7ffd8ddaf8d17d5626a012c2a1a2d19af65`. Corrected replay freeze: `2026-10-30T05:02:20.517040+00:00`.

The first attempt completed before an intended engineering stop took effect. A terminal-log check exposed its selection result after two correction requests: include treaty escrow in total edible inventory and match held-out burn-in to the72-tick diagnostic age. The entire initial attempt and its exact frozen sources are retained. This is a **disclosed accounting correction/replay, not an untouched preregistration or a second independent sample**. No diagnostic physical parameters, seeds, profiles or selection order were changed. The audit compares all original and corrected complete engine/state hashes.

## Fixed selection outcome

| Ecology | Selected profile |
| --- | --- |
| abundant | None |
| constrained | None |
| scarce | None |

The held-out design contains **0 worlds**. A profile needed at least3 of4 gate passes for at least one resident vector. The first eligible profile in a fixed order would be selected. All other results remain visible. If no profile qualifies, no held-out mutation or institutional outcome is invented.

The four-strategy mutation menu and true status-quo institutional controls are implemented and unit-tested. An unexecuted guarded assay is not evidence of their long-run outcomes. The diagnostics test homogeneous resident vectors, not their invasion by challengers.

## Resident profiles

00=lower fertility/lower care;01=lower fertility/higher care;10=higher fertility/lower care;11=higher fertility/higher care. These are hypothetical independent strategy settings, not human genetic classes. Maximum-age24 is an explicit modeling alternative, not a measured lifespan.

| Ecology / profile | Gate passes00 |01 |10 |11 | Eligible |
| --- | ---: | ---: | ---: | ---: | --- |
| abundant/full_bond1_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| abundant/full_bond1_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| abundant/full_bond0_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| abundant/full_bond0_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| abundant/low_friction_bond1_age12 | 0/4 | 0/4 | 0/4 | 1/4 | False |
| abundant/low_friction_bond1_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| abundant/low_friction_bond0_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| abundant/low_friction_bond0_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| constrained/full_bond1_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| constrained/full_bond1_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| constrained/full_bond0_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| constrained/full_bond0_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| constrained/low_friction_bond1_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| constrained/low_friction_bond1_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| constrained/low_friction_bond0_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| constrained/low_friction_bond0_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| scarce/full_bond1_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| scarce/full_bond1_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| scarce/full_bond0_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| scarce/full_bond0_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| scarce/low_friction_bond1_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| scarce/low_friction_bond1_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| scarce/low_friction_bond0_age12 | 0/4 | 0/4 | 0/4 | 0/4 | False |
| scarce/low_friction_bond0_age24 | 0/4 | 0/4 | 0/4 | 0/4 | False |

Passing worlds are reported as diagnostics, not selected winners:
- abundant/low_friction_bond1_age12/11, seed101: final population28, site populations[0, 23, 5]. A pooled-world gate can pass while a site is extinct; this is not evidence that every government or society survived.

## Failure map

Gate components are conjunctive. Failure counts overlap and must not be added as separate worlds. The screen is deliberately finite and operational, not a stationarity test. Passing still permits some population decline and does not establish stability of every society.

| Ecology | Worlds | Passed | Extinct at72 | Mean final population | Founders alive at72 |
| --- | ---: | ---: | ---: | ---: | ---: |
| abundant | 128 | 1 | 78 | 11.000 | 0 |
| constrained | 128 | 0 | 128 | 0.000 | 0 |
| scarce | 128 | 0 | 128 | 0.000 | 0 |

| Gate failure | Abundant | Constrained | Scarce |
| --- | ---: | ---: | ---: |
| adult_floor | 83 | 128 | 128 |
| adult_replacement | 47 | 0 | 0 |
| global_total_food_nondepletion | 102 | 1 | 0 |
| occupied_food_nondepletion | 33 | 0 | 0 |
| occupied_group_stock | 27 | 0 | 0 |
| occupied_resource_nondepletion | 44 | 0 | 0 |
| population_floor | 87 | 128 | 128 |
| population_retention | 40 | 0 | 0 |
| recent_maturation_positive | 77 | 128 | 128 |

## What the budget diagnosis means

A baseline cooperative harvest of4 pays1 unit of effort, leaving3 units. Adult maintenance2 plus one bond endpoint cost1 leaves no private margin for reproduction or dependent care absent transfers or other income. This is a budget identity under stated actions, not proof that every cooperator must fail. Care transfers and newborn endowments move food rather than create an additional system-wide sink.

The constrained maximum regrowth20 per group is smaller than a six-adult fully fed budget of12 maintenance +6 positive-harvest effort +6 bond endpoints =24, even before birth costs. Scarce maximum regrowth5 is below six-adult maintenance12 alone. Population, actions, food transfers and unmet need can change, so these are conditional starting-budget infeasibilities, not universal extinction theorems.

The new screen therefore checks recent adult replacement and population retention after founders age out, positive occupied-group stock, nondepleting24-tick occupied-group biomass, nondepleting available food in occupied societies, and nondepleting total edible inventory including escrow. Empty-group regrowth, abandoned treasuries and escrow release cannot alone turn a deficient active economy into a passing case.

## Interpretation

A no-pass result means none of this finite menu met the declared robustness threshold. It does **not** show that no viable human society or evolutionary strategy exists, nor that the gate is a proven necessary condition for biological persistence. It also does not disprove all parameter choices of the simulator. No post-result relaxation or additional parameter search was used to manufacture a passing baseline.

Inherited-origin ancestry is distinct from actual phenotype. Single-bit challenges use their changed-locus origin; two-bit challenges retain both marginal origins and their intersection. Actual00/01/10/11 phenotype counts are recorded separately. Recombination can preserve or reassemble a strategy after loss of a particular joint ancestry tag.

Institutional controls now leave actual evolved rules untouched, with only behavior-neutral lineage tagging. Named-rule treatments record the actual incumbent; installing an already-incumbent rule is a no-change control, not a novel invasion. The old forced-restoration confound is removed from the new API, but implementation tests alone are not empirical evidence that a government is ESS.

Even testing all four pure vectors would not exhaust continuous strategies, conditional policies or all mixed-mutant coalitions. The separate Lean companion proves conditional bookkeeping/control/feasibility statements and demonstrates why pure-mutant tie tests can miss mixed invaders. No full-simulator ESS follows.

## Reproducibility

The corrected manifest retains 11 artifacts and 3 prescribed exact replays. All diagnostic raw rows retain full configuration, histories, gates, physical/genetic ledgers, complete-report/state hashes and event-stream hashes. The seed100 subset retains complete new-layer events. Omitted legacy histories require replay.

Run `python -m institutional_lab.viable_invasion_experiments --output-dir /tmp/viability-reproduction --workers 4` with a fresh output directory. The original completed-but-superseded attempt is not pooled as additional independent evidence.

See [complete condition-level failures and site trajectories](VIABLE_INVASION_FAILURE_TABLES.md). Failure counts overlap; no cell is hidden because it fails.
