# v0.14 opt-in circular resource adapter

## Purpose and boundary

`circular_recruitment.CircularRecruitmentWorld` integrates exact industrial stocks
and paid finite equipment service into the ordinary `RecruitmentWorld` production,
food, aging, mating, birth, and allele-accounting pipeline. It is a **synthetic
physical feasibility adapter**, not a calibrated demographic model, a stationary
population proof, or a governance ranking. Recycling does not make food and does
not diagnose the previously observed extinctions: the retained audit found 66.57%
of virgin minerals unused at extinction, and abundant-world biomass near capacity.

The input is a constant **delivered renewable electricity** quantity per site per
tick. External generation capital, incident radiation capture, stellar evolution,
fossils and chemical fuels are outside this boundary. Ecological production is the
separate, inherited biomass influx, not a second claim on the same modeled electric
input. Species chemical-potential differences are deliberately unmodeled; process
energy becomes rejected heat once. No thermodynamic calibration is claimed.

## Files and compatibility

- `circular_resources.py`: exact physical transaction kernel.
- `circular_recruitment.py`: subclass/hooks, whole-adult-shift allocation and funding.
- `tests/test_circular_resources.py`, `tests/test_circular_recruitment.py`: controls.

Use `recruitment_world(..., circular_enabled=False)` for the disabled path: this
returns an actual `RecruitmentWorld`, with no added attributes, config fields or RNG
draws. The enabled class is a separate explicit import. Historical engines are not
edited. Disabled complete `__dict__` (including RNG states) and report parity are
tested over multiple steps. Enabled material validation replaces the obsolete
`virgin + active machine count + retired count` equation; the other reproductive,
food, social and genetic checks remain. No transient fake integer ledger is used.

## Stocks, bootstrap and exact ledgers

One representative industrial species is tracked, not interchangeable nutrients:
virgin target content, extracted content, refined stock, active **and expired
uncollected** equipment mass, collected scrap, dispersed material and material
inaccessible under the declared technology. All use `fractions.Fraction`.

`V + O + R + sum(equipment.mass) + S + D + U = initial_mass`.

Refining, collection and recycling losses route exactly to D/U. There is no recovery
recipe for either in this version; D is distinguished for future recoverability,
not destroyed. There is no transit, import/export or ownership-transfer recipe.

The industrial bootstrap is deliberately **manual primitive processing**: mining,
refining, fabrication, collection and recycling use funded adult labor and energy,
subject to declared finite per-site recipe ceilings. There is no hidden industrial
plant stock or claim these coefficients describe actual ore processing. A zero
recipe capacity blocks that process. Harvest equipment alone is explicit tracked
material capital. Supplied initial equipment/refined/scrap buffers count in
`initial_mass`; they are initial conditions, not gratis outputs after time zero.
All machinery must match the declared per-machine mass.

`initial_storage + cumulative_delivered = storage + available_energy + cumulative_used + cumulative_spill`.

`heat_rejected = cumulative_used`; spill is electricity exported/curtailed beyond the
modeled service boundary. Thus the modeled energy boundary also reconciles storage
change + heat + spill. Storage is explicitly lossless, finite-capacity, and fully
discharged into the tick budget; remaining electricity is stored then spilled. This
is not a full ecological/chemical energy balance.

The inherited food/biomass ledger is separate: actual biomass production is a named
influx; harvest moves biomass to edible stores; meals, harvest effort and incremental
industry food are outflows. Industry never increases biomass or food. Baseline two
food units/person/tick are still charged once by normal maintenance. `Recipe.food`
is additional industrial activity support, not another copy of baseline meals.
The implementation rejects fractional food funding because the inherited edible
food engine is integer-valued; fractional **industrial material/energy** remain exact.

## Atomic phase, lifetime and finite service

1. Conflict/displacement runs through inherited mechanisms.
2. Tick opens, adds delivered electricity, and snapshots industrial stocks.
3. Controller returns `TickPlan(sites, care)`; all sites and shared food/worker claims
   are preflighted before any recipe, funding or worker reservation is committed.
4. Each site has at most one accepted `ResourcePlan`. All inputs reserve against the
   initial site snapshot: new ore cannot refine, new refined cannot build, and new
   scrap cannot recycle in this phase. Rejected plans consume no stocks/food/labor.
5. Operation may precede retirement of the same old equipment in the atomic phase;
   ownership/service is read from the old snapshot. Collection is not automatic.
6. Remaining electric input is stored/spilled. Paid service is allocated, then normal
   biomass growth/harvest, distribution, care, maintenance, deaths and births run.

`Equipment(built=t, expires=t+L)` supplies service at `t+1 ... t+L`, exactly L ticks.
New builds cannot operate immediately. Calendar expiry disables service but leaves
mass embodied until a funded retirement order. Collection has explicit Recipe
energy/labor/food costs and its own yield. Repair is deliberately **unsupported**:
there is no free lifetime reset, free condition restoration or hidden repair stock.

`operate(quantity=q, equipment_id=e)` buys q integer extra-harvest tokens, limited
by `service_per_equipment` and the aggregate operation ceiling. Each token can add
one unit to one eligible worker's requested harvest; it never adds biomass. Manual
base harvest remains available without machines. A token is charged once, cannot
be copied across a public workforce, and may be wasted when no eligible user or
biomass is available. Per-worker bonus is bounded by legacy `capital_limit`.
Public tokens use deterministic rotating-PID least-bonus allocation. Private tokens
only serve their owner. Reports distinguish paid, allocated and unused tokens.

## Actual adult labor, food and access contract

A `SitePlan(group, resources, workers, food_sources, authorizers)` explicitly names
actual living local mature adults with hunger <2 and no inherited displacement or
participation exclusion. Each adult has one **indivisible whole-tick shift**. The
sum of exact recipe labor cannot exceed named shifts. Fractional requirements still
reserve full workers; unused reserved labor is reported, not reused in harvest.
Duplicate workers, care/industry overlap and insufficient labor reject the entire
tick plan. No detached population-independent industrial labor endowment exists.

`CareAssignment(caregiver, children)` reserves a whole adult shift before harvest.
Children must be that caregiver's local-society living dependents. The existing care
food budget and meal reserve still bound transfers after governance. No assignments
means no parental care transfer; the default controller is deliberately an empty
plan, not an automatic hidden labor allocator. A caregiver can support only the
finite care-food budget. This is a coarse time-cost abstraction, not fractional
childcare physiology. Voting/decision time is explicitly idealized as zero;
reproduction retains its existing food cost without an additional separate shift.
Do not present this narrow adapter as a complete labor-time model of all institutions.

Food sources are `(person_id, integer_amount)` or `(None, amount)` for the site's
society bank. Personal sources must be living residents and retain two meal units;
shared bank/private claims are aggregated across all sites before commit. The
controller is the experiment's explicit authorization policy for these food claims;
it is not evidence of a political vote or owner consent emergent from incentives.
`authorizers` explicitly represents consenting living local equipment owners;
private operation/collection/build assignments require it. Public equipment and
site stocks are under the controller's site mandate. Dead or departed owners'
private capital remains physically present but inaccessible in this initial
access model. Death never deletes mass. No silent expropriation or estate transfer
of equipment is implemented.

Legacy autonomous capital/reserve planning is replaced, not combined with these
orders. Inherited personal harvest-restraint behavior is retained when its existing
configuration enables it. Future work may make governments propose these plans;
there are currently no regime-specific recipe advantages or an industrial ROI
optimizer. The capable-worker forecast excludes hunger2, displaced and already
reserved adults, limits current service to paid tokens, and assumes no future
unfunded build. It remains a bounded harvest heuristic, not household net surplus.

## Reporting and tests

Physical reports encode exact rational strings (e.g. `2/3`), never rounded floats.
Adapter `exact_json` preserves integers and converts noninteger Fractions losslessly.
`mineral_ledger` explicitly says it is replaced by the circular ledger; legacy
`minerals` trajectory fields are virgin-only diagnostics, not a conservation proof.
`capital` records include exact mass; counts are not substituted for mass.
Technology coefficients and food/labor/energy commitment events are reported.

Run:

```
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_circular_resources tests.test_circular_recruitment
PYTHONDONTWRITEBYTECODE=1 python -O -m unittest tests.test_circular_resources tests.test_circular_recruitment
```

The tests establish exact accounting, positive perfect loops, loss/underfunding
failures, snapshot lag, lifetime service, finite public throughput, actual industrial
harvest displacement, care displacement for normally born children, food funding,
private access, incapable-worker forecasts, JSON encoding, and disabled full-state
parity. They **do not alone establish stationary integrated population replacement**.
An independently derived deterministic cohort/material witness must state its own
labor/care scheduling and buffers; it must not be substituted for a proof that the
ordinary stochastic mating/distribution kernel sustains the same cohort orbit.
No comparative stochastic sweep or governance winner is warranted from these tests.

## Reporting-only initial-population ancestry boundary

The enabled adapter's `_lineage_success` uses **every ID in `initial_genomes` as a
separate initial-population ancestry root**. Initial individuals may already be
related, including juveniles whose parent IDs occur later in dictionary order.
Their historical parent links remain unchanged for mating/kinship behavior and are
validated as part of the full pedigree graph. Those links do not propagate ancestry
shares across the initialization boundary: otherwise an initial child and that
child's initial parents would double-count the same initial population origin.
Only births after initialization inherit one half of each parent's pedigree shares.

This is a pedigree-origin contribution relative to the chosen initial-population
boundary, **not a genetic-relatedness coefficient, historical founder ancestry, or
linked-locus origin accounting**. `lineage_ancestry_boundary` in the complete report
states that interpretation. The legacy `lineage_success` row schema is retained;
ordinary parentless-founder cases produce exactly the old lineage output.

The calculation is read-only and uses topological order rather than person-ID or
insertion order. Missing parent records, missing parentage for a post-initial
person, non-pair/duplicate parent specifications, missing initial roots and cycles
(including historical cycles among initial individuals) raise explicit errors.
No parent links, world state, RNG state, births, resource transactions, controllers
or parameters are changed by reporting. This extension makes previously blocked
complete reports available; it supplies no new population-viability evidence.

The [copper accounting benchmark](COPPER_RECYCLING_ACCOUNTING.md) keeps
published U.S. scrap denominators separate and demonstrates that equal
returned metal can mask distinct collection and processing constraints
in this kernel. It supplies no fitted recipe or engine default.
