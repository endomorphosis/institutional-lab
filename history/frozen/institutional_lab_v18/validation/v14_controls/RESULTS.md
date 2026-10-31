# Controlled population/resource results

## What is established
The artificial exact reference completes240 ticks (10 maximum-age lifetimes):240 paid births,240 age deaths, population24,20 adults,4 dependents. Every post-tick stock is exactly biomass144, food24, refined1, scrap1 and equipment mass4; virgin extraction0, inaccessible loss0. The six material units remain accounted for. Industrial electricity480 is spent and booked as heat480; no electricity creates food or material. All food/biomass inflows are explicitly declared biological production.

Of240 newborns,236 reach maturity,235 actually work and235 actually parent by the horizon. The final4 have not matured and the next recruit matures after that tick's work phase, explaining the one-step difference; these are not failures hidden by maturity counts. Persons retain IDs, finite lives and parent histories. Parents are the youngest two harvest adults, not simulated kin-constrained stochastic matching; this is a constructive reference, not ordinary fertility behavior.

### Exact recurrence, not just a finite trace
At each tick boundary the live age multiset is `{0,...,23}`. Feed and increment gives`{1,...,24}`; remove the unique age24 individual and insert one funded age0 newborn gives the initial multiset. Thus the20/4 labor/dependency ratio repeats. The food recurrence is`F'=F+72-18-48-4-2=F`; biomass recurrence`B'=B+72-72=B`, with growth capacity216 satisfied at B144. The equipment expiry-offset multiset at the pre-tick snapshot is`{0,1,2,3}`. Last-use service precedes collection; retire the earliest cohort and build one expiring4 ticks later, then advance the clock: the same offsets return. Old-snapshot recycle1/build1/retire1 imply `R'=R-1+1`, `S'=S-1+1`, `K'=K-1+1`. Material and dispatch identities are checked by the production transaction kernel. This induction proves the stated ideal stationary reference, not real-world indefinite viability.

## Negative controls
| Change only | First infeasible full replacement plan | Mechanism |
|---|---|---|
| Industrial delivered energy2→1 | tick1 | two-unit energy charge cannot be funded |
| Recycling yield1→1/2 | tick2 | one recycle loses1/2 to explicit inaccessible stock; next old refined stock1/2 cannot fund unit build |
| Biological production72→60 | tick15 | biomass buffer144 and food buffer24 are exhausted; food available42 versus54 required after effort |

These cases stop at the first infeasible stationary plan, before bypassing its budget. They do **not** report population extinction or simulate its subsequent trajectory. More flexible controls might postpone service reduction; no optimum or universal collapse claim follows.

## Actual integrated hunger/meal-access experiment
The separate8-case harness runs the existing `RecruitmentWorld` food, harvest, maintenance, aging and death rules. It overrides distribution only, with all initial edible stock obtained by a tracked transfer from biomass. Both an adult at age5/hunger2 and a pre-maturity juvenile at age3/hunger2 harvest0 on tick1. A preexisting bank4 with a2-unit deficit-targeted meal permits survival and actual harvest4 on tick2. Disable transfer under the identical physical inventory and the target dies on tick1. Enable transfer with zero edible food globally and it also dies on tick1. Abundant biomass is not a meal while everyone is work-incapacitated. Food ledgers pass in every case. This establishes the modeled rescue timing, not an effect size in the retained432 worlds.

## Limits and next gate
The reference's fractional labor budget includes four child-care units and one-half reproductive labor unit, but the integrated circular adapter reserves whole persons for work. The reference therefore must not be presented as a validated integrated stochastic population replacement result. Ordinary stochastic births, role/kin constraints, governance and conflict remain separate. The128-world paired factorial is preregistered but NOT run: independent audit, integration-specific positive control and a source/config freeze must precede it. No regimes are ranked, and no historical protocol or retained results were edited.

Reproduction: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python validation/v14_controls/population_reference.py`; similarly `hunger_controls.py`. Regression suite: `python -m unittest discover -s tests -p 'test_population_resource_controls.py' -v`; all3 tests also pass under`python -O`.

## Separately declared whole-worker variant
After the fractional reference, the whole-worker variant was declared and source-hashed before execution (`whole_worker_prerun_freeze.txt`). It reserves14 harvesters,4 caregivers,2 industrial workers; four machines provide12 bounded extra harvest requests, all drawn from actual biomass. Gross68 minus effort14 funds54. It also completes240 ticks with the same fixed24-person cohort and bounded stocks,240 births/deaths,236 born matured and235 born actually worked.221 newborns actually parent (caregiver parents first reproduce later at age18; the remaining observations are right-censored). Industrial energy totals480, no material depletion. Per-person named assignments and machine expiry-offset recurrence are logged and checked.

Important distinct assumption: incremental birth labor is explicitly0 in this second variant, while reproduction still costs4 food and four child-care labor units are funded. The first fractional reference charges1/2 reproductive labor. The whole-worker result does not validate a simultaneous20-unit plan demanding14 full harvest+4 full care+2 full industry+1/2 additional birth labor. The coefficients and fertility schedule are artificial; ordinary `RecruitmentWorld` stochastic fertility is not replaced. This better matches the adapter's whole-worker reservation contract, but adapter tests and independent audit remain necessary.

## Later bounded integrated control
`COUPLED_PROTOCOL.md` / `COUPLED_RESULTS.md` now report three separately predeclared actual-adapter120-tick cases using ordinary birth/age mechanics. Corrected positive and0.65smoke cases maintain population72 with paid material turnover. They are not the128-world factorial, which remains unrun. Full-care coverage and inherited ancestry-report limitations are explicitly reported. The earlier fractional reference is retained as superseded/reference-only relative to the primary whole-worker contract, not an independent replicate.
