# Circular resource specification for a population-dynamics audit

Status: design only; no v13 source changes or implementation. Scope: constant external renewable-energy input; no stellar evolution or astronomical horizon arguments. Synthetic coefficients below define test fixtures, not human calibration.

## 1. What the existing code actually establishes

`docs/REPRODUCTIVE_ECOLOGY_MODEL.md:100–131` and `institutional_lab/reproductive_ecology.py:210–307` define stock-dependent biomass regrowth, harvest transfers to food, and virgin minerals converted directly into harvesting capital. Capital retires after a configured lifetime into a permanently inaccessible retired-material counter. The mineral identity is correct for that linear model, but circular production, mining/refining stages and an industrial-energy allocation budget are absent from this integrated engine. A positive extraction rate cannot continue there because the model specifies no reuse pathway. That is not evidence against a renewable-powered circular society.

Do not claim the whole repository lacks recycling: the separate `institutional_lab/kernel.py` already represents ore/material/plants/solar/scrap/waste, an energy budget, recycling, labor costs and atomic batches. It is not the integrated reproductive kernel. Its `mine` recipe combines extraction and refining; its recycling is ideal; its labor endowment is not derived from the actual adult population. Reuse its transaction/invariant pattern, not its coefficients or disconnected labor supply.

The integrated food ledger correctly avoids mineral-to-food creation. Preserve that. Existing capital increases each eligible worker's requested harvest rather than adding biomass. Explicitly decide whether a capital unit is a shared non-rival productivity improvement or a throughput-limited machine: a machine must not give unlimited service to arbitrarily many workers without congestion/capacity accounting.

## 2. Minimal model boundary and units

Implement one conserved representative industrial material first, in exact rational mass units. This is a declared single-material abstraction, not a claim that metal, fertilizer, water and fuels are interchangeable. Use a vector of material species if substitution or essential nutrient shortages are investigated later.

State per site:

- `V`: virgin in-ground target-material content (finite). This is not gross rock tonnage.
- `O`: extracted but unrefined target-material content; distinguishes mining from refining.
- `R`: refined, usable material inventory.
- `K[type, cohort, owner]`: material embodied in active equipment; store mass separately from service condition and machine count.
- `S`: collected recoverable scrap.
- `D[class]`: dispersed, contaminated or uncollected material still inside the accounting boundary, classified by recoverability and recovery costs.
- `U`: material explicitly inaccessible under the current model technology/boundary; no outgoing recipe in that scenario. “Unrecoverable” is an assumption about access/technology, not destruction of matter.
- Transit inventories, if transport exists, remain in global totals but cannot also be used at origin/destination.

Energy is a FLOW per tick, not a mineral stock. Specify constant incident supply `J_bar * dt`, renewable conversion efficiency, capture capacity and any stored-energy state explicitly. If the user's assumption instead means constant **delivered** electricity, use that as the system boundary and do not additionally charge or model its external generating capital. Name these two alternatives; do not silently switch between them.

For an endogenous energy sector, industrial delivery is bounded by incident power and maintained capture equipment. Solar evolution remains excluded. Allocate incident input between ecological production and industrial capture (or define separate non-overlapping constant inputs); do not spend the same sunlight twice.

## 3. Conservative production recipes

Every recipe is an atomic reservation of input stocks, energy, labor, food support and machine service. Reserve from a named phase snapshot; outputs become usable only in the next declared phase/tick. Never repeatedly recycle the same material within one batch or fund today's energy production with an unbuilt generator.

| Operation | Material transfers | Required scarce inputs |
|---|---|---|
| Mine | `V -> O`, with any extraction loss explicitly routed to `D/U` | energy, worker time, mining capacity |
| Refine | `O -> y_ref R + (1-y_ref) D/U` | energy, labor, refinery capacity |
| Build | `R -> K + manufacturing scrap/loss` with exact matching mass | energy, labor, fabrication capacity |
| Maintain/repair | changes condition/lifetime; replacement material moves `R -> K`, removed parts `K -> S/D/U` | energy, labor, service capacity; no free mass or rejuvenation |
| Retire/collect | `K -> c S + (1-c) D/U` | collection labor/energy where modeled |
| Recycle | `S -> y_rec R + (1-y_rec) D/U` | energy, labor, recycling capacity |
| Recover dispersion | specified `D -> R/O/S + residual D/U` | class-specific energy, labor, recovery capacity |

Yields are in `[0,1]`. Distinguish collection efficiency from processing yield. Specify destination fractions summing exactly to one; residuals cannot disappear through rounding. Failed processing need not be permanently lost: return unprocessed residues to an explicit stock when another pass is possible. Mining is extraction of virgin stock; refining makes it usable; recycling recovers previously used material. These activities are not synonyms.

A maintenance payment cannot indefinitely reset an item unless this is a declared ideal repair technology with all energy, material and labor requirements met. With normal wear, condition governs available service and eventual retirement. Ownership changes and death never delete material: abandoned equipment remains physically present, with access rules separately determining usability.

## 4. Exact ledgers and feasibility checks

Use integer micro-units or rational arithmetic in the accounting core. If integer actions cannot realize a fraction, keep residual stocks/remainders explicitly. Do not floor positive biomass growth to zero accidentally. The regime-independent validator runs after every accepted transaction and tick, including optimized Python mode.

**Tracked industrial mass:**

`V + O + R + sum(K.mass) + S + sum(D) + U + transit = M_initial + imports - exports`.

For multiple species, check this identity independently per species. Count equipment by embedded mass, not as one mass unit regardless of its recipe. Finance, enforcement, title changes and technology labels cannot alter this identity.

**Energy:** distinguish a usable-energy allocation identity from a complete physical-energy ledger. The minimum dispatch check is

`delivered_renewable + storage_discharge + fuel_energy_delivered = process_energy + final_energy_services + storage_charge + curtailed_energy`,

with conversion/storage losses separately recorded and physical storage updated by the specified efficiencies. Do not call this electricity-dispatch identity a full first-law proof. To claim an exact energy ledger for the modeled boundary, also book source energy, chemical-energy changes in fuels/biomass/materials, storage changes and rejected heat:

`external_energy_in + imports_energy - exports_energy = change(stored_energy + chemical_energy) + cumulative_heat_rejected + other_energy_out`.

Each process recipe must satisfy its corresponding energy identity, including changes in chemical potential where represented. Internal work is not an additional energy source; its eventual heat is counted once. A deliberately simplified material model may take the industrial species to have no modeled chemical-energy differences, charging positive process energy entirely to heat; label that an accounting abstraction rather than thermodynamic calibration. Entropy is exported with waste heat; energy is not recycled with 100% work recovery.

**Food/biomass:** retain the independently conserved inventory identity

`biomass + all food stores + transit food + cumulative food/biomass outflows = initial inventory + cumulative actual biological production`.

This is a biomass/food accounting boundary with biological production as a named influx, not closed elemental-mass conservation of an ecosystem. For a closed ecosystem extension, include atmospheric/water/nutrient/body/waste reservoirs and element-wise transfers. Production must obey ecological capacity and photosynthetic-energy constraints (with energy-content units and efficiency); industrial energy alone never creates biomass. Harvest removes actual biomass; conversion losses are booked. Consumption, spoilage, care and industrial-worker support cannot spend the same food twice.

**Shared constraints:** total labor hours allocated to harvest, mining, refining, repair, recycling, care, governance, enforcement and travel cannot exceed the actual available adults' productive time after incapacity and care commitments. Machine throughput and energy limits apply to aggregate orders, including public machinery. Industrial workers require real food; distinguish baseline maintenance food already charged to every person from incremental activity food, avoiding double charging. Childcare has a real time cost even when a food transfer is also required.

## 5. What is possible under constant external energy

A constant external energy supply can support continuing material circulation in an ideal closed material loop, subject to enough capture/processing capacity, labor, food and recoverable inventory. Positive energy dissipation does not itself imply material destruction. Test this admissible positive control rather than imposing universal resource exhaustion by construction.

Conversely, if a closed material loop loses a fixed fraction `ell > 0` irreversibly on every completed circulation, surviving recoverable material after `n` circulations is `M0*(1-ell)^n`. If positive service requires a fixed minimum mass and continuing turnover, that ideal no-loss steady state is unavailable without replenishment, recovery or changed requirements. This is a conditional model result, not a universal claim that every society must disappear. “Some positive loss each cycle” alone is insufficient for that limit if fractions decrease so their infinite product stays positive; a fixed positive fraction or suitable cumulative-loss condition is required. Recoverable `D` can return at explicit cost; `U` cannot in a scenario defining it inaccessible.

No positive virgin extraction is needed at a zero-loss material steady state. Finite ore does not imply finite total renewable energy input. Finite fossil hydrocarbons are different again: burning them depletes a chemical-energy stock, even if carbon remains in an environmental reservoir. Synthetic fuels require feedstock, conversion energy, machinery and labor; they are energy carriers, not a new primary-energy source. Keep fossil/synthetic fuel chemistry out of the first implementation unless an experiment requires it. If added, track feedstock/product/environmental species and round-trip losses explicitly.

## 6. Narrow implementation/API proposal (approval required)

One `circular_resources.py` transaction module plus a small adapter in the reproductive world is sufficient. Do not redesign the institutional or genetic model simultaneously.

- `ResourceState`: the stocks, equipment cohorts/condition, and cumulative ledgers above.
- `ResourceTechnology`: immutable dimensional recipe coefficients, yields and capacities; no regime-specific bonuses.
- `ResourcePlan`: proposed per-site activities, claimants, energy allocations, labor/care allocations and funding commitments.
- `quote_plan(state, plan, available_labor, food_claims)`: pure feasibility/cost/result forecast with reason codes; no state mutation or private-information access.
- `commit_plan(...) -> ResourceTransition`: atomic validated execution, exact event deltas and shortfalls. Infeasible plans leave state unchanged; a rationing policy must be explicit and audited rather than an arbitrary hidden iteration-order privilege.
- `check_ledgers()` and `service_capacity(owner, site)`: the only physical accounting/capacity interface used by the population kernel.

Institutions propose funding, access, reserves and work allocations. The common physical kernel validates all of them identically. Forecasts must subtract energy, food, labor, maintenance and displaced-care/harvest opportunities; recycling is not an automatic free benefit. Explain planning horizon, depletion knowledge and access assumptions. Separate authorizing a policy, funding it and actually executing it.

## 7. Required deterministic controls before comparative stochastic runs

1. **Constructed sustainable population/resource positive control.** Derive a stationary age-cohort vector with maturity delay; initialize juvenile and adult cohorts, equipment age cohorts and pipeline inventories consistently. Set deterministic replacement births equal scheduled deaths; no concealed immigrants or perpetual founder food. Births, dependent food, care hours and maturation must execute through normal mechanisms, not by resetting population after each tick. Demonstrate an explicit feasible per-tick food, energy, material, labor and capacity budget. With perfect collection/recovery and adequate renewable input, hold biomass/food buffers and equipment service stationary (or in an exactly specified periodic orbit), virgin extraction zero, and functional recruits equal deaths. Test the transition equation/period return exactly; a long finite trace alone is not a proof of stationarity. This is a synthetic feasibility witness, not a human demographic estimate or institutional winner.
2. **Energy scarcity.** Reduce only delivered energy below the derived maintenance/recycling requirement; record binding constraint, rejected work and subsequent equipment/food effects. Additional energy must not mint material or food.
3. **Labor/care scarcity.** Hold energy ample, allocate too many adults to industry/enforcement, and verify displaced harvest/care and recruitment consequences. An adult cannot work full time in every sector.
4. **Material loss.** Introduce declared fixed unrecoverable yield/collection loss. Confirm exact growth of `U`, depletion/makeup extraction where applicable and eventual capacity shortfall when the constructed demand requires more recoverable mass than remains. Compare with recoverable dispersal whose recovery is affordable/unaffordable.
5. **Capacity and lag.** Enough total material/energy but no installed recycler, insufficient refinery capacity, or missing working inventory must block the corresponding flow. New plants cannot bootstrap their own same-phase construction inputs.
6. **Food/ecology scarcity.** Too little biological production, depleted reproductive biomass, or limited essential nutrient input must block population maintenance despite ample energy/material. Separately test low-stock recovery versus a declared ecological threshold; avoid undocumented integer-induced absorbing states.
7. **Enforcement failure.** Use the same physical resources and policies, but relax actual harvest-reserve compliance or collection participation. Show that paid enforcement does not automatically enforce; actual actions and costs determine ecological loss. Do not make one regime physically more productive by name.
8. **Access failure.** Enough world material but inaccessible private/abandoned stocks produces local shortage, not mass disappearance. Distinguish institutional exclusion from physical scarcity.
9. **Atomicity/invariance.** Failed plans, permuted order lists, ownership transfers, deaths, movement and roundoff must preserve ledgers. Report resource scarcity, demographic recruitment failure, institutional invasion and stochastic extinction separately.

The demographic auditor identifies a crucial integration warning: the existing default cooperating pair's net food output can be fully exhausted by adult maintenance and bond costs before children. The parallel demographic auditor also reports that retained terminal mineral stocks remain substantial and abundant-world biomass is near capacity; these findings are not independently re-run in this specification. The missing recycling pathway therefore does not by itself diagnose the observed rapid demographic collapse. Circular machinery cannot fix an infeasible household budget by itself. The positive control must demonstrate joint demographic and resource feasibility before any regime ranking or persistence interpretation.

## 8. Primary-source checks; no imported calibration

- [DOE: Hydrogen Production—Electrolysis](https://www.energy.gov/cmei/fuels/hydrogen-production-electrolysis): electricity drives conversion of water to hydrogen and oxygen; supports distinguishing synthetic fuel production from primary energy. Viewed 2026-10-30.
- [USGS-hosted Graedel et al. (2011), What do we know about metal recycling rates?](https://www.usgs.gov/publications/what-do-we-know-about-metal-recycling-rates): distinguishes end-of-life recycling, recycled content and old-scrap ratios, and discusses collection/processing limitations. These historical empirical rates are not simulation coefficients. Viewed 2026-10-30.
- [NREL, Circular Economy for Energy Materials](https://www.nrel.gov/docs/fy21osti/78908.pdf): distinguishes material deconstruction/remanufacture from linear disposal and highlights end-of-life design for energy technologies. Its circular-economy vision is not a proof of zero-loss practical recycling. Viewed 2026-10-30.
- [Helbig, Thorenz & Tuma (2020), Quantitative assessment of dissipative losses of 18 metals](https://doi.org/10.1016/j.resconrec.2019.104537): original research distinguishes dissipative flows across material life cycles. Publisher abstract/search text was available; full author-postprint retrieval timed out, so no unverified detailed coefficient or quantitative result is used.

These sources verify qualitative process distinctions, not the model's numerical choices. The conservation equations, fixed-loss derivation and feasibility controls are proposed analytical model requirements. No user files were published, no paid compute used, and no implementation was performed.
