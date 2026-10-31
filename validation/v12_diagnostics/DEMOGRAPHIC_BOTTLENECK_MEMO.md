# Exploratory demographic diagnosis (not a new viability screen)

Scope: frozen v0.11 sources read only; no political or invasion treatments, parameter search, engine edits, or gate relaxation. All paths below are relative to `institutional_lab/`. Observational replays predeclared in the script: seed100, low_friction_bond0_age24, all three ecologies × all four fertility/care vectors, 72 ticks. They reuse discovery worlds and are not independent evidence. Observer methods only count state and call the unchanged parent implementation. Complete report hashes are checked against original raw rows.

## Findings and actionable distinctions

1. **A zero-price bond is not a liquidity-free bond.** `reproductive_ecology.py:113–129` consumes maintenance before matching; lines385–388 require each endpoint's *remaining* food≥2+bond cost. With bond cost0 an adult who was fully fed but has residual food0/1 cannot keep a bond. This is an explicit future-food reserve, not another physical sink. The existing bond0 ablation removes expenditure but not the floor. Care separately preserves2 before the meal (317–329); the two decisions therefore protect different temporal reserves. A repair should expose/document the bond reserve as its own parameter and instrument how many feasible matches it excludes, rather than silently equating zero cost with unconstrained mating.

2. **Maturation is too early to identify juvenile-care survival.** Maturity2 and hunger-death3 (`multilevel.py:38–39`; `reproductive_ecology.py:115–128`) allow a zero-food newborn to survive both juvenile ticks and count as matured. Harvest checks adulthood before aging (81–85), so its first work opportunity occurs the following tick and may save it before hunger3 death. This is a timing/model-identification problem, not proof that the maturity statistic is incorrectly implemented. Original384 totals: abundant21,208 births/21,070 maturations; constrained1,911/1,911; scarce1,060/1,060, despite extinction of every constrained/scarce world. Recent adult replacement still matters but total maturation cannot demonstrate effective care.

3. **High investment pre-funds the entire childhood.** Both parents transfer2 each at birth (408–424), giving newborn4; two juvenile meals cost4. In every high-investment homogeneous replay, children have zero unmet pre-care food need, so ongoing high-care budget3 never needs to activate. In scarce10 replay all18 offspring mature underfed;9 mature at hunger2. Thus endowment vs ongoing care vs post-maturation survival must be separated before interpreting investment effects. Minimal science repair: independent endowment/care factors and stage-resolved nutrition/survival reporting. A longer immature phase, explicit juvenile survival condition or altered starvation latency would be a *new model assumption*, not a validated bug fix; predeclare alternatives and retest resource feasibility.

4. **Mating opportunity is available more often than funded reproduction.** Same-society unrelated mutually acceptable partner availability was measured before capacity/sequential matching, so it is a permissive opportunity measure, not actual match success. In the four scarce replays there are835 adult matching-stage person-ticks:493 have residual food<2;483 have some mutually acceptable partner but no mutually affordable one. Only14 have no same-society peer,0 have peers that are all close kin,20 have nonkin peers but no mutual acceptance. In constrained replays, all-kin limitation is1 person-tick among1,344. Kin is therefore active but not the main early cause of these scarce/constrained collapses. In abundant10, all-kin limitation107/3,321 is real; low population and closed societies can create late mate scarcity. Do not remove pedigree restrictions to manufacture persistence. If population rescue/migration is scientifically intended, add an explicit mechanism and retain closed-population controls.

5. **Fertility has a meaningful replacement clock even with unlimited food.** With a stable exclusive symmetric pair, low fertility p=.25 and interval3 implies mean successful-birth interval (3−1)+1/.25=6 ticks; high fertility p=.65 interval1 gives≈1.54. With maturity2/lifespan12, roughly10 adult-age ticks supply fewer than2 expected low-fertility births per stable pair on a steady renewal approximation, before partner death, care, liquidity, kin, or stochastic extinction. This is not an exact finite-life expected count: initial waiting and tick ordering matter. Lifespan24 is an explicit alternative, not human calibration. Capacity2, partner turnover and overlapping cooldowns change pair-level rates. Minimal repair: report exact nutrition, spacing, capacity, probability and affordability attrition at birth decision time; measure adults surviving multiple post-maturity ticks, not just birth counts. Do not fit p or lifespan to produce a favored government.

6. **Aggregate supply and private access are distinct bottlenecks.** Cooperative harvest4 loses effort1 and deposits3 into public bank; defection harvest5 deposits4 privately (`reproductive_ecology.py:93–104`). Government allocation, monitoring and reserve decisions precede care and meals. Allocation can favor all residents, undetected contributors, or owners, including nonresident owners (`multilevel.py:199–219,241–265`); adequate total biomass therefore does not guarantee paired adults' post-meal liquidity. At bond1 a degree-one fully fed cooperator's3 net units cover maintenance2+bond1 with no reproductive margin absent redistribution/starting inventory. At bond0 the net margin1 exists, but a birth needs2 per low-investment parent or4 per high-investment parent after matching. Children also consume resources without harvesting, and finite groups may hit capacity. Track food by recipient/age plus production, allocation and each sink; do not treat care/endowment transfers as extra aggregate costs.

7. **Resource-related mechanisms were not all exercised.** Original384 reports have zero private/public capital construction (initial minerals0 by design), zero reserve authorizations/enforcement/cost, but private stewardship harvest restraint remains possible (`reproductive_ecology.py:264–315`). Thus capital investment or enacted public conservation cannot explain these outcomes, nor can the screen validate their usefulness. Renewable flooring and zero-stock absorption remain genuine hazards. Baseline constrained growth ceiling20/group is below six fully fed adults'18 maintenance+effort plus6 bond endpoints=24 at bond1; scarce ceiling5 is below maintenance12 alone. These are conditional local budgets, not a universal extinction theorem; lower population can alter feasibility.

## Existing diagnostic mechanism totals (384 original worlds, not replays pooled)

| Ecology (128 worlds each) | Birth opportunities | Probability-passed attempts | Unaffordable births | Unaffordable bonds | Kin rejection candidate visits | Status/acceptance rejection visits |
|---|---:|---:|---:|---:|---:|---:|
| abundant |65,462|30,001|8,793|95,180|250,115|501,330|
| constrained |5,303|2,399|488|17,232|9,713|26,381|
| scarce |2,980|1,368|308|12,144|3,466|10,128|

Candidate-visit counts repeat individuals/pairs and are **not denominators or independent rejection probabilities**. Birth-opportunity counts already exclude nutrition, spacing and room failures; their totals cannot reveal which exclusion was dominant. Existing `status_rejections` is a generic mutual-acceptance bucket, including incompatible roles if complementary mode were used; this screen uses symmetric roles. Pair formation counts include same-tick unaffordable dissolutions, so high matching churn is not evidence of stable bonds.

## Minimum next scientific increment

First add read-only, exact sequential decision-stage counters and stage-resolved survival outputs. Then predeclare a small mechanism-identification design that separates post-meal bond reserve, newborn endowment, ongoing care, immature duration, and resource/private-budget feasibility. Preserve the v0.11 record and label all alternatives exploratory until a fresh viability design and held-out seeds are frozen. Do not start political winner/invasion testing unless a baseline meets a declared adequate viability criterion. No proposed parameter change has been tested here, and no causal rescue claim follows from these observations.

## Reproduction / artifacts

From `/workspace/scratch/f3c063132eda`:

```sh
PYTHONDONTWRITEBYTECODE=1 python v12_diagnostics/diagnose_demography.py > v12_diagnostics/demography_stdout.json
```

`demography_evidence.json` contains original-world aggregate metrics, all12 replay observers and complete-report equality checks. `diagnose_demography.py` includes the prospective factor declaration. Original source results: `docs/VIABLE_INVASION_RESULTS.md`, `docs/REPRODUCTIVE_ECOLOGY_MODEL.md`, `examples/viable_invasion_v011_diagnostics_part*.jsonl.gz`. No original source/data artifact was written by this work.

## Post-maturation follow-through (same replay cells; observer extended, no new treatment)

Following the root's request, the observer also follows each offspring alive at end-of-tick maturity through +1,+3,+6 ticks, censoring cohorts without sufficient horizon. This is post-result diagnostic extension, not prospective independent testing. All12 complete-report hashes still match the original records.

| Ecology / vector | Alive +1 / observable cohort | Alive +3 / observable cohort | Alive +6 / observable cohort |
|---|---:|---:|---:|
| abundant00 |193/200|174/198|161/190|
| abundant01 |261/261|234/255|209/241|
| abundant10 |215/257|156/257|140/257|
| abundant11 |218/218|164/218|138/218|
| constrained00 |10/12|1/12|0/12|
| constrained01 |11/11|4/11|0/11|
| constrained10 |19/32|2/32|1/32|
| constrained11 |24/24|5/24|0/24|
| scarce00 |5/9|0/9|0/9|
| scarce01 |4/4|0/4|0/4|
| scarce10 |9/18|0/18|0/18|
| scarce11 |10/10|0/10|0/10|

All77 observed first-postmaturity-tick deaths have terminal hunger≥3 (not age-limit death). High-investment endowment avoids that first adult-tick cliff in these cells but **every scarce offspring is dead by maturity+3**, including investment1 offspring. This is strong evidence of immediate post-juvenile resource failure, not a successful persistent high-care population. No genotype causal effect is estimated from unmatched divergent stochastic trajectories.

The requested candidate next design is explicit bond-reserve-food0 vs legacy2 and maturity4 vs legacy2, keeping all other authorized factors fixed. These are model alternatives, not ledger fixes; they are only proposals here and were NOT implemented or tested. Maturity4 would create an actual unfunded juvenile interval even for endowment4, but also adds two nonproductive dependent ticks and reduces adult reproductive years at fixed maximum age. Any outcome must separate those linked consequences; improved care identifiability is not guaranteed demographic rescue.
