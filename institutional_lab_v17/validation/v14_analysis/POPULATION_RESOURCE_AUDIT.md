# Population/resource design audit of sealed v0.13

## Verdict
The arithmetic conservation checks are consistent; the design is **not yet a validated population/resource causal model**. The integrated full-stress engine excludes the operational energy/recycling mechanisms already present in the separate `kernel.World`. Its demographic crash cannot simply be attributed to running out of minerals, and adding recycling alone is not an established remedy. No governance ranking follows.

## Independent retained-data and exact-parity replay evidence
All 432 retained worlds were replayed with a read-only snapshot wrapper. Every complete compact row matched exactly, including the complete report, instance/RNG-state and cohort hashes. No original source was changed; bytecode writing was disabled. All trajectories end at actual demographic extinction; no resource tails were invented. Commands (workspace root):

```
PYTHONDONTWRITEBYTECODE=1 python v14_analysis/audit_replays.py
python v14_analysis/summarize_observer.py
```

| Ecology (144 worlds each) | Extinction tick median | Biomass at extinction, mean (range) | Unbuilt minerals mean (initial 72) | Worlds with zero minerals | Born matured / ever worked / reproduced |
|---|---:|---:|---:|---:|---:|
| Abundant | 37 | 2998.15 (2994–3000), capacity 3000 | 18.94 | 8 | 2783 / 2736 / 805 |
| Constrained | 12 | 89.31 (0–324), capacity 600 | 59.58 | 0 | 780 / 560 / 0 |
| Scarce | 8 | 5.19 (0–29), capacity 300 | 65.26 | 0 | 88 / 2 / 0 |

- Initial mineral units: **31,104**. Final unbuilt: **20,705 (66.57%)**; retired: **10,391**; active: **8**. This independently reconciles the **10,399** builds. Global depletion of virgin minerals did not occur in 424/432 worlds. Local scarcity and earlier timing are separate questions.
- Global biomass was zero at extinction in **98/432** worlds (0 abundant, 16 constrained, 82 scarce); nonzero biomass alone is not proof of recoverable production because of localization, labor constraints and low-stock growth floors.
- Final food: **1,888** units (1,882 abundant, 6 constrained, 0 scarce), positive in **61** extinct worlds. These inventories can include inaccessible/escrowed stores; they are not automatically distributable meals. Abundant biomass remains essentially full, but biomass is not already harvested edible food.
- Death classifications across all founders and births: **14,393 starvation-only**, **166 starvation+maximum-age**, **4,392 maximum-age-only**, **869 combat**, total **19,820 = 15,552 founders + 4,268 births**. These are implemented proximate death rules, not inferred deep causes. Simultaneous starvation/age is not assigned exclusively to either cause.
- Abundant deaths include 3,159 starvation-only and 4,380 age-only; constrained 5,872 starvation-only and 12 age-only; scarce 5,362 starvation-only and no age-only deaths. “All died of starvation” is false, as is “all ran out of nonrenewables.”
- Recruitment failure is stronger than maturity counts reveal: scarce has 88 maturity survivors but only 2 ever passing the labor gate. No constrained/scarce-born individual reproduced. Maturity crossing is not productive replacement.

## Distribution/access observations, not causal attribution
At post-step endpoints, **15,538** person-observations had hunger≥2 and private food<2. In **3,629** such observations there was enough contemporaneous bank plus *other same-society persons’ private food above two units* to cover that person's shortfall. This occurred in **363/432** worlds (144 abundant, 137 constrained, 82 scarce).

This is a conservative candidate-access diagnostic in some respects (excludes reserves/escrow and nonlocal stores), but not a simultaneous feasible allocation: the same surplus can be counted for multiple needy persons; transfer rules, timing and consent are not overridden. It does not prove 3,629 preventable deaths or estimate a redistribution intervention. Mean post-tick living-person private-food Gini (unweighted across nonzero-food ticks) is 0.574 abundant, 0.716 constrained, 0.746 scarce. These inequality diagnostics exclude public/escrow stores and are affected by changing population size; they are not institutional causal effects.

## Minimal model requirements before governance interpretation
1. **Separate stocks/flows and unit contracts.** Edible food, biological biomass, virgin mineral, in-use material, recoverable scrap, unrecoverable loss and energy must be separate ledgers. Constant renewable energy is an external flow with explicit collection/capacity/dispatch costs, not free material creation. Recycling must consume declared energy/labor and preserve mass.
2. **Feasible demographic food budget.** Default cooperator harvest 4 minus effort 1 supplies 3/adult; a bonded pair's 6 net food is entirely used by maintenance 4 and bond cost 2 before children, reproduction or other overhead. Default defector harvest 2 minus effort 1 is below own maintenance. Capital/initial stores/transfers can modify this, so this is a structural budget warning, not impossibility theorem. Specify productive surplus and supported dependency ratios before interpreting recruitment failure.
3. **Nutrition/recruitment contract.** Track food adequacy, work incapacity, timing of recovery, parental care through dependency, maturity, actual work, and reproductive replacement separately. Hunger2 removes labor before the next deficient meal kills; this needs tested rescue behavior, rather than an assumed automatic recovery from resource abundance.
4. **Renewal at small stocks.** Integer logistic regrowth can produce zero growth in nonzero low stocks and zero is absorbing. Decide whether biological extirpation, dormancy, fractional biomass, immigration/reseeding or cultivated recovery is intended. Label this assumption; do not quietly add replenishment as a fix.
5. **Planning that prices the modeled resource costs.** A read-only controlled probe with every adult at hunger2 yielded zero capable workers but forecast 18 food for group0; the forecast does not filter current labor incapacity. State/private capital heuristics must account for household food slack, finite useful life, operating costs, material recycling, actual beneficiaries and recruitment needs. A gross-harvest forecast is not net social ROI or owner cash-flow optimization.
6. **Capacity and demographic initialization.** Existing treasury allocation can stop when no living adult controller exists, leaving orphan juveniles without that food pathway; test this explicitly (incidence was not measured here). Founder age/role composition, isolated kin pools, maturity delay, recruitment capacity and stochastic replacement all need explicit treatment. Finite stochastic populations can still die out under feasible resources; successful controls establish implementation capability, not guaranteed persistence.

## Preregistered positive and negative controls
- **Exact mass/energy/food conservation:** hand-calculated one-tick and multi-cycle fixtures; fail on duplicated scrap, free recycling, negative stores, uncharged construction/effort or energy overdraw. Test zero and perfect recovery separately, with finite external energy in both.
- **Stationary feasible resource/population control:** an explicitly artificial deterministic, staggered age-cohort schedule with replacement births=deaths, juvenile support across maturity delay, sufficient food/labor/energy, and capital replacement. Verify bounded stocks and productive recruitment across many replacement cycles. Do not enforce births or immortal agents in the ordinary experimental model.
- **Underfunded negative control:** use the identical accounting with food/energy below maintenance/replacement needs; verify declining stores and the expected shortage mechanism. No rescue by hidden external food/person injection.
- **Hunger/transfer control:** paired local-resource fixtures with and without a feasible meal transfer to a hunger2 adult/newly mature child. Verify regained work only under the stated timing/feeding rule. Add scarce-global-food fixture where redistribution cannot solve the deficit.
- **Recycling isolation:** with abundant virgin minerals, recycling on/off should not materially help through a mineral-scarcity channel before scarcity binds. With scarce virgin minerals and recoverable scrap, funded recycling should extend material service; no energy or no scrap should block it. These controls prevent declaring recycling a universal cure.
- **Renewal numeric boundary:** test biomass0,1 and values around the integer-floor threshold; distinguish genuine chosen ecological absorption from numerical truncation. Fractional-resolution variants should be declared before comparison.
- **Recruitment control:** record offspring reaching maturity with hunger≥2, first work, first net-positive production, first reproduction and actual replacement ratio. Start deterministic feasibility controls with balanced roles and sufficiently large unrelated mating pools; then isolate random role imbalance, kin constraints and fertility stochasticity as separate factors.
- **Layer budget isolation:** retain original all-layer baseline; compare single toggles and factorial interactions for bond cost, extraction productivity, care, maintenance timing, capital, conflict and allocation. Do not retune until a preferred governance regime wins. Freeze configs/seeds/outcomes before runs and report all conditions.

## Artifacts and limitations
`retained_stock_summary.json`, `observer_summary.json`, `observer_replays.jsonl.gz`, `audit_replays.py`, `summarize_observer.py`, `replay.log`; code-level companions `resource_code_audit.md` and `demographic_code_audit.md`. Replay parity establishes observer noninterference, not empirical realism or causal identification. This audit does not implement a corrected model, estimate human parameters, or claim infinite-horizon survival.
