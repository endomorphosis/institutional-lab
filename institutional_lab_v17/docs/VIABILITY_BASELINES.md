# v0.11: demographic replacement and resource-budget baselines

This note specifies a synthetic feasibility screen. It does not fit human
fertility, longevity, marriage or genetic parameters. All abstract ticks and food
units remain those of the existing engine. Aggregate human demographic evidence
is a separate validation target, not a license to reinterpret a tick as a year.
No v0.10 engine or frozen study file is changed by these helpers.

## 1. Why the previous collapse was not an ESS result

The existing production budget can leave little reproductive surplus. A
cooperative adult requests four biomass units. A successful harvest consumes one
unit as effort, leaving three food units. Full maintenance consumes two, and one
maintained bond costs each partner one. Under those declared actions, all three
units are used before conception costs, dependent maintenance, security, political
organization or capital investment. Private harvesting at the study's request of
five can leave more surplus, but distribution, depletion and conflict determine
who actually retains it.

The constrained ecology's **maximum** regrowth is 20 units per physical group.
Six fully nourished harvesting founders with three funded bonds need 12 units of
maintenance + 6 effort + 6 bond costs = **24**, before any birth or other sink.
The scarce maximum regrowth of 5 is below the same six people's maintenance alone.
Initial biomass and food stores can conceal these deficits temporarily. Capital
raises extraction capacity but does not create biomass or increase the regrowth
cap. Renewable growth can also be below its cap because it depends on the stock.

These are conditional budget bounds, **not extinction theorems**. Population,
action frequency, nutrition, funded partnerships and imports can change. Group
food transfers and society-wide public allocation mean a local budget requires
explicit net imports. A smaller population may have a different feasible budget.
Allowing temporary hunger is another difference between full maintenance and
actual survival in the engine.

`food_demand` and `budget_margin` expose this accounting:

- Full maintenance: twice the living population.
- Effort: one unit per strictly positive harvesting action.
- Bonds: twice funded bond count times the per-endpoint cost.
- Births: birth count times the reproduction cost.
- Other sinks: separately declared real consumption/expenditure.

Parental care and newborn endowments are **transfers**, not additional sinks.
Counting them again would manufacture a deficit. The recipient's subsequent food
consumption is counted as maintenance. A negative nondepleting budget margin
shows the specified fully fed action pattern needs inventory drawdown, imports or
behavior/population adjustment; it does not prove a moral or political winner.

## 2. Fixed candidate families

The diagnostic grid has eight profiles in this order:

1. Full mechanisms, paid bonds, maximum age 12.
2. Full mechanisms, paid bonds, maximum age 24.
3. Full mechanisms, free bonds, maximum age 12.
4. Full mechanisms, free bonds, maximum age 24.
5–8. The same order in the low-friction mechanism ablation.

Paid bonds cost one food unit per endpoint per tick; free bonds cost zero.
Maximum age changes the declared reproductive window and generation turnover; it
is not a calibrated life expectancy or a free assumption that longer life is best.
Every profile has zero initial minerals, so the screen cannot be supported by a
nonrenewable capital boom. Existing renewable stocks and growth laws remain.

The low-friction ablation sets `conflict_enabled=False`,
`resistance_enabled=False`, and `social_expression='off'`. It retains actual
institutional food-allocation rules, demographic budgets, inherited loci, care,
matching, resource planning and other inherited mechanisms not disabled by those
switches. It is a **bundled mechanism ablation**, not a pure estimate of war cost,
a society without politics, or a calibrated peaceful society. In particular,
baseline executive diversion and franchise-dependent allocation are not removed.
The full profiles have priority in the fixed selection order, and paid-bond
profiles have priority within each mechanism family.

The fixed grid crosses these eight profiles with three ecologies, all four
fertility/investment resident vectors (00, 01, 10, 11), and discovery seeds
100–103: **384 worlds**, each 72 ticks. One world contains the original three
institutional assignments. Outcomes do not determine which profile is run next.
Seventy-two ticks exceeds the maximum founder lifespan in every profile, but
several finite lifetimes still do not prove an ecological or genetic equilibrium.

## 3. Operational gate, frozen before discovery outcomes

`viability_gate` uses snapshots at the endpoint, 12 ticks earlier and 24 ticks
earlier. It requires all of the following:

- At least 12 living agents and 6 adults at the endpoint.
- At least one surviving maturation in the last 12 ticks.
- Last-12-tick surviving maturations at least equal deaths of tick-start adults.
- Endpoint population at least 75% of population 12 ticks earlier.
- Positive biomass in every group occupied at the endpoint.
- Over the last **24** ticks, total regrowth is at least total harvest across the
  groups occupied at the endpoint.
- Over those same 24 ticks, edible food in public banks plus living residents'
  stores does not decrease in aggregate across societies occupied at the endpoint.
  Food stranded in an empty society cannot satisfy this condition.
- Total edible food globally, including treaty escrow, also does not decrease
  over those 24 ticks. It is measured as the engine's complete inventory minus
  biomass, not merely public-bank and personal balances.

The biomass condition excludes recovery in empty groups from financing the
screen. The occupied-society available-food condition checks local store liquidation;
the separate complete-food condition additionally prevents release of previously
funded escrow from masquerading as replenishment. The initial biomass and
available-food conditions were fixed before discovery outcomes. The escrow
correction has the distinct provenance described below. It replaces the weaker draft 80%-of-harvest global coverage condition
**before any discovery outcomes**. That older ratio is retained only as a
separately labeled descriptive diagnostic, never a gate. Group growth is derived
from the exact biomass identity, current stock + cumulative harvest − initial
stock, and independently reconciled with total growth.

Adult deaths must be counted by retaining the living adult IDs at the start of a
tick and observing which die during it. A juvenile can age to the maturity
threshold and die in the same tick without surviving maturation; classifying all
dead agents by their final age would incorrectly count such a death as replacement
of an established adult. The v0.10 kernel already counts only surviving
maturations. The helper takes the correctly accumulated adult-death count; it does
not infer it from final ages.

The gate is global. It does **not** require every jurisdiction to survive or all
reproductive roles to remain numerous in every site. Per-site populations and
adult counts, role composition, founder survivors, food adequacy, food inventory
changes and occupied-group resource flows are retained to reveal that limitation.
The finite-window gate can pass a population that has declined by up to 25%, a
population with a changing age distribution, or one with unequal access to
nondecreasing aggregate food stores. These are explicit counterexamples to calling it stationarity.
It identifies a candidate environment in which an invasion assay is meaningful
enough to attempt, not a certified stable resident strategy.

## 4. Fixed selection and independent testing

For each ecology, select the first profile in the fixed order for which at least
one of the four joint resident strategies passes in at least three of the four
discovery seeds. Retain every profile's pass count for **all four** residents.
Selection does not compare or maximize the outcomes of named governments. It can
nevertheless select a profile where some strategies or sites fail; report those
failures and do not generalize the selected profile to all governments.

If no profile qualifies, selection is explicitly `None`. Do not silently relax
the gate, choose a failing profile, add favorable seeds, or use held-out outcomes
to return to a different candidate. Four discovery seeds give a noisy screen, not
a measured probability that the candidate is viable. Held-out invasion seeds and
all eligibility failures must be retained separately. The selected configuration
and the stage-two protocol are fixed before those outcomes are inspected.

Rare-mutant outcomes remain conditioned on a declared resident environment and
focal opportunity. A successful screen does not convert a finite one-person
intervention into an infinitesimal mutant or establish resistance to every
possible policy, coalition or genetic strategy. Joint fertility/care vectors
must remain distinct from single-locus origin tags: recombination can separate and
later reassemble a two-locus combination.

## 5. Implementation and validation scope

`institutional_lab/viability_baselines.py` contains pure budget arithmetic,
read-only snapshots, fixed profile ordering, the gate, and strict complete-grid
selection. It does not step, edit or replace the historical engines. Tests cover
budget-transfer accounting, exact gate boundaries, malformed/duplicate snapshots,
empty versus occupied stocks and food stores, absence of maturation, complete-grid enforcement,
no-pass outcomes and fixed-order selection rather than the highest observed score.

These checks establish what the screen does. Human empirical validation still
requires a declared time scale, age-specific fertility and mortality, and a
resource/household data-generating model. The separate empirical target note
records what can and cannot be compared with available aggregate demographic data.

## 6. Retained accounting correction, not a new independent sample

The initial discovery execution was frozen before outcomes. An independent audit
identified that available food (public banks plus personal stores) excludes treaty
escrow, although the engine's physical inventory includes it. A release of escrow
could keep available balances flat while total food is consumed. The correction
request was made before outcome inspection. During the subsequent process-status
check, the completed attempt's no-profile-selected result was inadvertently
exposed. The original frozen sources and outputs are retained separately rather
than erased or represented as never run.

The corrected gate adds complete-food nondepletion without relaxing any existing
condition, changing a profile, reordering candidates or selecting different seeds.
It can reject a previously passing record, but cannot make a previously failed
record pass. The same 384 physical trajectories are replayed and their full-engine
report hashes compared with the retained attempt. These are corrected analyses
and verification replays, **not 768 independent worlds**. The stage-two prefix
was also aligned to the diagnostic 72-tick horizon; the protocol records that
change separately. No held-out assay is forced if no profile qualifies.
