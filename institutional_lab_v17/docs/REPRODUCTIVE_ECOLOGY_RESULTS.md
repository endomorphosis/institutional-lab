# v0.10 reproductive and resource-strategy results

## What was tested

The source-frozen pilot completed **2,952 worlds**, with a 12-tick resident burn-in and 36-tick follow-up. It tests hypothetical inherited strategies, not identified human genes or ethnic types. The finite population, finite horizon, changing mineral stocks and limited mutant menu do not establish an ABM ESS.

Freeze UTC: `2026-10-30T04:04:29.164414+00:00`. Scientific source bundle: `3a20da35b5494d306a7ab9b94fbf5d497f9906be87f22054a88663691c39e4cf`.

Individual assays have eight independent seeds; kin, complementary-role, combination, institutional and assumption suites have four. Three rotations/sites are averaged within each seed. Confidence intervals are unadjusted descriptive simulation intervals. All planned comparisons, including undefined and opposite-direction outcomes, are retained.

| Suite | Worlds | Introduced | No eligible focal adult | Not an introduction |
| --- | --- | --- | --- | --- |
| individual | 1440 | 498 | 942 | 0 |
| kin | 288 | 104 | 184 | 0 |
| roles | 288 | 96 | 192 | 0 |
| bundles | 288 | 96 | 192 | 0 |
| institutions | 324 | 108 | 216 | 0 |
| resources | 324 | 0 | 0 | 324 |

## Main findings

Across 66 planned final-origin contrasts, 44 were undefined and 22 had intervals including zero. This does not establish neutrality or evolutionary stability.

The strongest broad failure was loss of a viable resident population under the constrained and scarce settings. Abundant-world outcomes were sensitive to renewable regeneration, mineral availability and the cost of maintaining bonds. These are conditional properties of the model, not estimates of human reproductive strategies.

## Resident failure and exposure

A resident world that has already lost its eligible adults cannot supply a rare-mutant assay. Those runs remain in the results as non-exposure, never mutant defeat. Living adults do not prove a stationary or reproductively replacing population. The table also flags introduced runs with no matured offspring during burn-in.

| Suite | Ecology | Exposed | All worlds | Exposed: no burn-in maturation | Extinct at horizon | Mean final population |
| --- | --- | --- | --- | --- | --- | --- |
| individual | abundant | 476 | 480 | 0 | 117 | 18.8813 |
| individual | constrained | 22 | 480 | 0 | 480 | 0 |
| individual | scarce | 0 | 480 | 0 | 480 | 0 |
| kin | abundant | 96 | 96 | 0 | 21 | 18.0521 |
| kin | constrained | 8 | 96 | 0 | 96 | 0 |
| kin | scarce | 0 | 96 | 0 | 96 | 0 |
| roles | abundant | 96 | 96 | 0 | 32 | 15.9271 |
| roles | constrained | 0 | 96 | 0 | 96 | 0 |
| roles | scarce | 0 | 96 | 0 | 96 | 0 |
| bundles | abundant | 96 | 96 | 0 | 37 | 13.9479 |
| bundles | constrained | 0 | 96 | 0 | 96 | 0 |
| bundles | scarce | 0 | 96 | 0 | 96 | 0 |
| institutions | abundant | 108 | 108 | 0 | 13 | 16.9074 |
| institutions | constrained | 0 | 108 | 0 | 108 | 0 |
| institutions | scarce | 0 | 108 | 0 | 108 | 0 |
| resources | abundant | 0 | 108 | 0 | 32 | 20.6296 |
| resources | constrained | 0 | 108 | 0 | 108 | 0 |
| resources | scarce | 0 | 108 | 0 | 108 | 0 |

## Strategy invasion contrasts

The following tables use complete three-rotation seed blocks. A missing rotation makes that seed undefined for the metric. The JSON summaries separately retain exposure-conditioned comparisons and their denominators; those are a different estimand. A zero interval caused by loss/extinction is a floor, not proof of neutrality or ESS. A positive finite-horizon origin contrast is conditional evidence about the intervention, not an asymptotic growth rate.

### individual

| Rare strategy / resident ecology | Origin mass difference | 95% interval | Defined seeds | Interpretation |
| --- | --- | --- | --- | --- |
| abundant/rare_high_fertility | 0.0 | [0.0, 0.0] | 8 | unresolved |
| abundant/rare_low_fertility | -0.2083 | [-0.701, 0.2843] | 8 | unresolved |
| abundant/rare_high_investment | -0.5 | [-1.1987, 0.1987] | 8 | unresolved |
| abundant/rare_low_investment | 0.4583 | [-0.1547, 1.0714] | 8 | unresolved |
| abundant/rare_high_status_choice | 0.4167 | [-0.0939, 0.9273] | 8 | unresolved |
| abundant/rare_low_status_choice | 0.2381 | [-0.5319, 1.0081] | 7 | unresolved |
| abundant/rare_high_pair_capacity | 1.6667 | [-0.9176, 4.251] | 8 | unresolved |
| abundant/rare_low_pair_capacity | 0.0417 | [-0.0569, 0.1402] | 8 | unresolved |
| abundant/rare_high_stewardship | 0.1667 | [-0.2274, 0.5608] | 8 | unresolved |
| abundant/rare_low_stewardship | 0.4286 | [-0.6201, 1.4772] | 7 | unresolved |
| constrained/rare_high_fertility | undefined | undefined | 0 | undefined |
| constrained/rare_low_fertility | undefined | undefined | 0 | undefined |
| constrained/rare_high_investment | undefined | undefined | 0 | undefined |
| constrained/rare_low_investment | undefined | undefined | 0 | undefined |
| constrained/rare_high_status_choice | undefined | undefined | 0 | undefined |
| constrained/rare_low_status_choice | undefined | undefined | 0 | undefined |
| constrained/rare_high_pair_capacity | undefined | undefined | 0 | undefined |
| constrained/rare_low_pair_capacity | undefined | undefined | 0 | undefined |
| constrained/rare_high_stewardship | undefined | undefined | 0 | undefined |
| constrained/rare_low_stewardship | undefined | undefined | 0 | undefined |
| scarce/rare_high_fertility | undefined | undefined | 0 | undefined |
| scarce/rare_low_fertility | undefined | undefined | 0 | undefined |
| scarce/rare_high_investment | undefined | undefined | 0 | undefined |
| scarce/rare_low_investment | undefined | undefined | 0 | undefined |
| scarce/rare_high_status_choice | undefined | undefined | 0 | undefined |
| scarce/rare_low_status_choice | undefined | undefined | 0 | undefined |
| scarce/rare_high_pair_capacity | undefined | undefined | 0 | undefined |
| scarce/rare_low_pair_capacity | undefined | undefined | 0 | undefined |
| scarce/rare_high_stewardship | undefined | undefined | 0 | undefined |
| scarce/rare_low_stewardship | undefined | undefined | 0 | undefined |

### kin

Clusters contain living adult parents, children and shared-parent siblings, not ethnic or spatial groups. They do not fission or reproduce as groups.

| Rare strategy / resident ecology | Origin mass difference | 95% interval | Defined seeds | Interpretation |
| --- | --- | --- | --- | --- |
| abundant/rare_high_investment | -2.0 | [-5.2118, 1.2118] | 4 | unresolved |
| abundant/rare_low_investment | 5.4167 | [-5.8464, 16.6798] | 4 | unresolved |
| abundant/rare_high_stewardship | 3.5 | [-5.7124, 12.7124] | 4 | unresolved |
| abundant/rare_low_stewardship | 1.3333 | [-2.9099, 5.5766] | 4 | unresolved |
| constrained/rare_high_investment | undefined | undefined | 0 | undefined |
| constrained/rare_low_investment | undefined | undefined | 0 | undefined |
| constrained/rare_high_stewardship | undefined | undefined | 0 | undefined |
| constrained/rare_low_stewardship | undefined | undefined | 0 | undefined |
| scarce/rare_high_investment | undefined | undefined | 0 | undefined |
| scarce/rare_low_investment | undefined | undefined | 0 | undefined |
| scarce/rare_high_stewardship | undefined | undefined | 0 | undefined |
| scarce/rare_low_stewardship | undefined | undefined | 0 | undefined |

### roles

Opposite abstract reproductive roles are required; only role 0 has the modeled birth interval. Role-conditioned contrasts are retained separately and have small, variable exposure.

| Rare strategy / resident ecology | Origin mass difference | 95% interval | Defined seeds | Interpretation |
| --- | --- | --- | --- | --- |
| abundant/rare_high_pair_capacity | 0.1667 | [-0.3637, 0.6971] | 4 | unresolved |
| abundant/rare_low_pair_capacity | 0.0 | [0.0, 0.0] | 4 | unresolved |
| abundant/rare_high_status_choice | 0.0 | [0.0, 0.0] | 4 | unresolved |
| abundant/rare_low_status_choice | 0.0 | [0.0, 0.0] | 4 | unresolved |
| constrained/rare_high_pair_capacity | undefined | undefined | 0 | undefined |
| constrained/rare_low_pair_capacity | undefined | undefined | 0 | undefined |
| constrained/rare_high_status_choice | undefined | undefined | 0 | undefined |
| constrained/rare_low_status_choice | undefined | undefined | 0 | undefined |
| scarce/rare_high_pair_capacity | undefined | undefined | 0 | undefined |
| scarce/rare_low_pair_capacity | undefined | undefined | 0 | undefined |
| scarce/rare_high_status_choice | undefined | undefined | 0 | undefined |
| scarce/rare_low_status_choice | undefined | undefined | 0 | undefined |

### bundles

The origin outcome is the intersection of two independently transmitted origins. Temporary loss of the joint combination can reverse by recombination; irreversible loss requires a marginal origin to vanish. Marginal paths and joint phenotype frequencies are retained.

| Rare strategy / resident ecology | Origin mass difference | 95% interval | Defined seeds | Interpretation |
| --- | --- | --- | --- | --- |
| abundant/rare_high_fertility_investment | 0.0 | [0.0, 0.0] | 4 | unresolved |
| abundant/rare_low_fertility_investment | 0.0 | [0.0, 0.0] | 4 | unresolved |
| abundant/rare_high_pair_capacity_status_choice | 0.4167 | [-0.9094, 1.7427] | 4 | unresolved |
| abundant/rare_low_pair_capacity_status_choice | -0.3333 | [-1.3941, 0.7275] | 4 | unresolved |
| constrained/rare_high_fertility_investment | undefined | undefined | 0 | undefined |
| constrained/rare_low_fertility_investment | undefined | undefined | 0 | undefined |
| constrained/rare_high_pair_capacity_status_choice | undefined | undefined | 0 | undefined |
| constrained/rare_low_pair_capacity_status_choice | undefined | undefined | 0 | undefined |
| scarce/rare_high_fertility_investment | undefined | undefined | 0 | undefined |
| scarce/rare_low_fertility_investment | undefined | undefined | 0 | undefined |
| scarce/rare_high_pair_capacity_status_choice | undefined | undefined | 0 | undefined |
| scarce/rare_low_pair_capacity_status_choice | undefined | undefined | 0 | undefined |

## Institutional persistence

A single institution is replaced in a world assigned uniformly to a regime at initialization. Endogenous constitutional changes can make the burn-in background nonuniform before intervention. This is a matched finite one-of-three experiment, not a guaranteed homogeneous-resident or rare genetic invasion. The primary metric counts occupied sites retaining both the introduced origin label and its rule. Origin labels alone can survive constitutional changes. The raw number of sites using the named challenger starts at different levels for neutral and challenger worlds, so it is descriptive only and excluded from paired contrasts.

Validation reconstructed all 36 distinct institutional burn-in worlds and matched all 324 retained pre-intervention hashes. The assigned initial rule remained uniform at intervention in 17/36 prefix worlds. The frozen protocol's uniform-resident wording was therefore not realized in every run; the results are labeled by initial assignment. In 22 introduced neutral arms, the intervention actively restored the initial rule. Such contrasts compare forced challenger assignment against forced initial-rule restoration rather than leaving the evolved status quo unchanged.

| Challenger / resident ecology | Occupied-origin-rule difference | 95% interval | Defined seeds | Interpretation |
| --- | --- | --- | --- | --- |
| abundant/neo_monarchy_to_resident_vote | 0.25 | [-0.2578, 0.7578] | 4 | unresolved |
| abundant/neo_monarchy_to_hereditary | 0.1667 | [-0.1396, 0.4729] | 4 | unresolved |
| abundant/resident_vote_to_neo_monarchy | -0.25 | [-0.5152, 0.0152] | 4 | unresolved |
| abundant/resident_vote_to_hereditary | 0.0 | [-0.4331, 0.4331] | 4 | unresolved |
| abundant/hereditary_to_neo_monarchy | -0.0833 | [-0.3485, 0.1819] | 4 | unresolved |
| abundant/hereditary_to_resident_vote | 0.5 | [0.1938, 0.8062] | 4 | positive |
| constrained/neo_monarchy_to_resident_vote | undefined | undefined | 0 | undefined |
| constrained/neo_monarchy_to_hereditary | undefined | undefined | 0 | undefined |
| constrained/resident_vote_to_neo_monarchy | undefined | undefined | 0 | undefined |
| constrained/resident_vote_to_hereditary | undefined | undefined | 0 | undefined |
| constrained/hereditary_to_neo_monarchy | undefined | undefined | 0 | undefined |
| constrained/hereditary_to_resident_vote | undefined | undefined | 0 | undefined |
| scarce/neo_monarchy_to_resident_vote | undefined | undefined | 0 | undefined |
| scarce/neo_monarchy_to_hereditary | undefined | undefined | 0 | undefined |
| scarce/resident_vote_to_neo_monarchy | undefined | undefined | 0 | undefined |
| scarce/resident_vote_to_hereditary | undefined | undefined | 0 | undefined |
| scarce/hereditary_to_neo_monarchy | undefined | undefined | 0 | undefined |
| scarce/hereditary_to_resident_vote | undefined | undefined | 0 | undefined |

## Resource and mating assumptions

These profiles vary regeneration, initial mineral availability, care, selectivity, planning, bond costs and exit. Short planning retains voluntary stewardship restraint; permissive status retains richer-partner ranking. They do not repeat every rare-mutant contrast under every assumption. Cheap exit changes migration in a mixed-regime world; it is not a complete test of neocameralist ownership and exit theory. Symmetric strict upward preferences can make mutual acceptance impossible by construction; that compatibility result is not a universal human claim.

| Profile / ecology | Post-burn population-time difference | 95% interval | Defined seeds |
| --- | --- | --- | --- |
| abundant/slow_regrowth | -1072.5833 | [-1687.0728, -458.0938] | 4 |
| abundant/renewable_only | -743.25 | [-1407.3628, -79.1372] | 4 |
| abundant/care_channel_off | 539.25 | [-509.9652, 1588.4652] | 4 |
| abundant/strict_upward | -303.1667 | [-1078.7613, 472.428] | 4 |
| abundant/permissive_status | 266.6667 | [-871.8631, 1405.1964] | 4 |
| abundant/short_planning | 352.3333 | [-409.7738, 1114.4405] | 4 |
| abundant/free_bonds | 1468.3333 | [474.2047, 2462.4619] | 4 |
| abundant/cheap_exit | 532.0 | [-332.8698, 1396.8698] | 4 |
| constrained/slow_regrowth | 0.0 | [0.0, 0.0] | 4 |
| constrained/renewable_only | 0.0 | [0.0, 0.0] | 4 |
| constrained/care_channel_off | 0.0 | [0.0, 0.0] | 4 |
| constrained/strict_upward | 0.0 | [0.0, 0.0] | 4 |
| constrained/permissive_status | 0.0 | [0.0, 0.0] | 4 |
| constrained/short_planning | 0.0 | [0.0, 0.0] | 4 |
| constrained/free_bonds | 0.0 | [0.0, 0.0] | 4 |
| constrained/cheap_exit | 0.0 | [0.0, 0.0] | 4 |
| scarce/slow_regrowth | 0.0 | [0.0, 0.0] | 4 |
| scarce/renewable_only | 0.0 | [0.0, 0.0] | 4 |
| scarce/care_channel_off | 0.0 | [0.0, 0.0] | 4 |
| scarce/strict_upward | 0.0 | [0.0, 0.0] | 4 |
| scarce/permissive_status | 0.0 | [0.0, 0.0] | 4 |
| scarce/short_planning | 0.0 | [0.0, 0.0] | 4 |
| scarce/free_bonds | 0.0 | [0.0, 0.0] | 4 |
| scarce/cheap_exit | 0.0 | [0.0, 0.0] | 4 |

## Mechanism activation and exact accounting

All retained worlds passed independent-from-status arithmetic checks of food/biomass, minerals/capital retirement, and the five new locus ledgers. The final release also includes the separate audit report; accounting correctness is not empirical model validation.

| New mechanism counter | Across all worlds |
| --- | --- |
| reproductive.birth_attempts | 222009 |
| reproductive.birth_endowment_food | 189952 |
| reproductive.birth_opportunities | 409069 |
| reproductive.birth_unaffordable | 63154 |
| reproductive.births | 158855 |
| reproductive.bond_food_cost | 1144166 |
| reproductive.capital_food_cost | 168702 |
| reproductive.capital_retired | 84351 |
| reproductive.care_food | 136644 |
| reproductive.deaths | 247409 |
| reproductive.degree_two_person_ticks | 296390 |
| reproductive.kin_rejections | 1591923 |
| reproductive.mutations | 0 |
| reproductive.pair_dissolutions | 934213 |
| reproductive.pair_formations | 938586 |
| reproductive.private_capital_built | 30968 |
| reproductive.reserve_authorizations | 3 |
| reproductive.reserve_enforced_actions | 12 |
| reproductive.reserve_food_cost | 3 |
| reproductive.reserve_unenforced_actions | 1 |
| reproductive.second_bond_births | 36913 |
| reproductive.state_capital_built | 53383 |
| reproductive.status_rejections | 3039064 |
| reproductive.unaffordable_bonds | 755050 |

Public reserve enforcement was weakly exposed: 3 authorizations and 12 enforced harvest actions across all worlds. Public capital investment was active, but these runs do not broadly test the effectiveness of reserve enforcement.

Initially positive mineral stocks were fully exhausted in 591/2,916 worlds. Mineral-free controls start at zero and are not counted as extraction-induced depletion.

Exposed pedigree-cluster sizes ranged from 1 to 10 adults (mean 4.769); perturbations are not uniformly 1/6 of a population.

## Exact conditional ESS statements

The separate two-strategy game uses exact rational payoffs and the classical two-condition ESS criterion. All 625 integer matrices over [-2,2], both ordered residents (1,250 cases), pass exact small-mutant-share checks. Coordination has two pure ESS, anti-coordination has an interior ESS, and exact neutrality is not strict ESS.

For the hypothetical resource-restraint game, restraint is ESS exactly when **b + p > c + g**, for nonnegative sanction and enforcement costs. Here b is the ecological reproductive-value benefit, p the sanction on an overharvester, c the restraint cost, and g the private overharvest gain. Equality fails the second ESS condition in this game. These are conditional Lean-checked game statements, not estimated ABM payoffs.

| Resource game | Parameters u,b,c,g,p,k | Pure ESS [restraint,overharvest] | Classification |
| --- | --- | --- | --- |
| enforced_bistability | 0,3,2,2,2,1 | [True, True] | bistability |
| weak_enforcement_overharvest | 0,3,2,2,0,0 | [False, True] | pure_one_ess |
| strong_ecological_return_restraint | 0,6,2,2,0,0 | [True, False] | pure_zero_ess |

## What remains unresolved

- Finite mineral economies generally change over time. Renewable-only worlds still need an established stationary distribution before asymptotic invasion analysis.
- Eight/four independent seeds and a restricted mutant menu cannot rule out untested strategies, coalitions or long-run reversals.
- Single-locus and two selected two-locus challenges do not exhaust the 32 possible five-locus profiles or arbitrary reaction norms.
- Kin relatedness is a recorded short pedigree, not a complete genetic relatedness matrix. Group fission, multi-generation inclusive fitness and reproductive-value weighting remain absent.
- Status is observed current food. Symmetric and two-role mating are bounded hypotheses, not calibrated human mate choice, gestation, legal marriage or sex differences.
- Institutions are implemented franchise procedures. Residual ownership, enforcement, migration, war and policy learning remain simplified; no general neo-monarchy verdict follows.
- Matured parenthood can include offspring conceived before intervention. The separate origin paths are the genetic transmission measure.

## Reproduction and retained evidence

All 6 prespecified exact full-report/compact-row replays passed. Every raw shard has at most 128 worlds and is checksummed. Detailed new-layer histories are retained for seed 0 / rotation 0 in every condition; bulky legacy histories are regenerated from source and seed rather than retained for every world.

Run the frozen module into a new output directory; it refuses to overwrite a design freeze:

`python -m institutional_lab.reproductive_ecology_experiments --workers 4 --output-dir /tmp/v010-reproduction`

See `reproductive_ecology_v010_design.json`, all six suite summaries and raw shards, `reproductive_ecology_v010_artifacts.json`, `REPRODUCTIVE_ECOLOGY_RESULTS_TABLES.md`, and the independent validation artifacts.
