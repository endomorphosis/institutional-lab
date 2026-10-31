# Viable invasion assays: conditional formal results

## Scope

`lean/ViableInvasion.lean` adds exact analytical results about demographic
replacement, physical budgets, intervention controls and strategy-space coverage.
These are not a proof of the complete Python simulator, an empirical calibration,
a guarantee that a selected baseline is stationary, or an institutional ESS.
Historical theorem files remain unchanged; the build and audit include the new
module. `validation/v11_formal_semantics.py` independently checks exact-rational
interpretations and explicit counterexamples.

## 1. Population replacement and ecological feasibility

The accounting identity is:

**end population = initial population + births − deaths + arrivals − departures.**

Nondecline is equivalent to births + arrivals ≥ deaths + departures. In a closed
population, births below deaths imply decline. Positive terminal population alone
is insufficient: 100 residents with no births and one death still leave 99.
Immigration can mask failure to replace residents biologically. Neither a positive
census nor a large number of births is by itself an invasion-fitness estimate.

Food obligations must use consistent units. Maintenance, bond services,
reproductive expenditure, defense and administration consume resources. Transfers
of food to children are **not** an additional physical loss when the same food is
later counted as consumption. The `foodNeed` abstraction is valid only for mutually
exclusive consumption categories; it must not be populated by adding care
transfers to the maintenance that consumes those transfers.

A nonnegative food balance requires obligations ≤ initial food + harvested food.
Additional bond costs can turn a feasible budget into an infeasible one. This is
a necessary accounting condition, not an assertion that eliminating bonds improves
all biological or social outcomes. Renewable stock likewise cannot stay
nonnegative if cumulative extraction exceeds initial stock plus regeneration.

The final operational screen requires aggregate regeneration across the set of ending-occupied groups
to cover that set's aggregate harvest over the declared resource window. Given the
exact stock identity, the verified inequality then implies aggregate nondepletion for that
fixed set over **that window**. It does not prove future nondepletion, correct resource
allocation, or survival of every jurisdiction. Resource growth in empty groups
must not mask depletion of inhabited groups. Surplus in one inhabited group can
still offset a deficit in another; this is not per-jurisdiction sustainability.

The population-retention component remains a permissive finite screen: 16 people
falling to 12 meet a 75% retention threshold. An independent runtime counterexample
passes the other components with stable adults and resource stocks while total
population declines. Thus passing the tightened gate still does not demonstrate
stationarity, long-run replacement of all age classes or an ESS.

## 2. Two-stage demographic replacement

Consider a **fixed-coefficient analytical projection**, with juveniles J, adults A,
and a common positive scale q:

- J′ = f A / q.
- A′ = (s J + a A) / q.

Here f/q is newly recruited juveniles per adult during the projection interval;
s/q is the fraction of juveniles surviving and maturing into adults; a/q is the
fraction of adults retained. For demographic interpretation, f ≥ 0, 0 ≤ s ≤ q,
0 ≤ a ≤ q, and q > 0. The current two-stage abstraction has no juvenile retention:
each juvenile either matures or disappears during one projection interval.
That simplification is not the full simulator's age structure.

**Count each biological birth once.** Summing both parents' `offspring` fields
counts a birth twice and is not an estimator for f A. Recruitment also differs
from eventual mature offspring. A female-only life table would require female
recruitment and consistent female stage counts; all-sex counts cannot simply be
inserted into a sex-specific fertility schedule. Reproductive-role ratios, partner
availability, resources and density are held fixed in this analytical projection.

Define W = s J + q A. The verified exact drift identity is:

**q(W′ − W) = A [s f + q a − q²].**

For A > 0, the sign of weighted demographic drift therefore equals the sign of
s f + q a − q². The positive threshold is equivalently:

**s f > q(q − a).**

For example, q=10, juvenile survival s=5 and adult retention a=8 give a boundary
at f=4. Recruitment f=5 gives positive drift; f=3 gives negative drift. These
figures are dimensionless examples, not estimated human rates. A positive fixed
point with A>0 must lie on the boundary. Projection monotonicity is verified for
nonnegative coefficients.

When A=0 but juveniles remain, this weighted one-step drift is zero, even though
juveniles may enter the adult pool in the next step. Do not classify such a
population as stationary from a single interval. When s=0, the weighted total can
ignore juveniles; its interpretation as a strictly positive population weighting
requires s>0 as well as q>0. No theorem here derives a spectral radius for the
actual simulator or guarantees nonlinear ecological persistence from this fixed
matrix threshold.

The weights describe demographic stage accounting, **not** the reproductive value
of every allele or parent. Locus transmission, recombination, sex/role structure
and pedigree association remain separate measurements in invasion experiments.

## 3. A genuinely unchanged institutional control

An explicit abstract assay state contains current regime, food, population and an
origin-tracking label. A control only replaces the tracking label. Its physical
projection (current regime, food, population) is exactly unchanged.

Installing the **actual current regime** matches that control in this abstraction.
Restoring an initial regime differs whenever the current regime changed during
burn-in. This captures the v0.10 interpretation defect: a historical label is not
necessarily the resident constitution at intervention. The theorem does not by
itself verify all fields of Python state or its random streams; runtime pairing
and control tests must check those separately. Tracking labels may alter later
reported ancestry without changing physical choices, so full reports including
labels need not be byte-identical to completely uninstrumented worlds.

The installation abstraction preserves food and population instantaneously. This
is an externally imposed experimental intervention, not a claim that political
replacement is naturally free, legitimate or costless. Its subsequent effects
must be measured relative to the unchanged actual state.

## 4. Full strategy space and mixed challengers

A resident's strict first-order superiority against every pure alternative in a
complete finite matrix extends to mixtures by linearity. The new theorem checks
the two-alternative weighted case with nonnegative weights and positive total
mass. This does not extend to an incomplete menu of strategies.

Second-order ties require extra care. The following complete three-strategy
payoff matrix provides a verified counterexample (row player receives payoff):

| | Resident | Mutant A | Mutant B |
|---|---:|---:|---:|
| Resident | 0 | 1 | 1 |
| Mutant A | 0 | 0 | 4 |
| Mutant B | 0 | 4 | 0 |

The resident ties each pure mutant against itself and beats each pure mutant in
its corresponding second-order comparison. Yet a 50:50 mixture of A and B also
ties against the resident, earns 2 against itself, and gives the resident only 1.
The mixture therefore violates the ESS second condition and can invade at any
positive small mixture share. Exact rational checks explicitly evaluate this for
100 different rare shares.

Consequently, testing the four fertility–care combinations is a material coverage
improvement, but does not establish robustness to every continuous trait,
conditional policy, mixed strategy, recombining multilocus population, kin
coalition or institution. The fixed-game counterexample is not an observed claim
that a corresponding coalition invaded the agent-based model.

## 5. Empirical denominator boundary

The separate `empirical/v11` benchmark retains official age-specific fertility
rates per 1,000 females and an all-sex period life table. These denominators and
observation years are distinct. They are not combined into net reproduction or
used to fit f, s, a or the simulator's abstract tick length. See
`DEMOGRAPHIC_EMPIRICAL_BOUNDARIES.md`; descriptive human data do not turn the
analytical projection into a calibrated human or political model.
