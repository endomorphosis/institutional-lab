# Resource-funded multilevel stress model (v0.4)

## Scope and interpretation

`multilevel.py` is a new, independent biomass/food model. It does not silently
reuse the earlier mineral/energy kernel or the v0.3 expected-payoff game. Its
purpose is to make environmental limits, maintenance, paid work, inherited
behavior, childhood, public allocation and institutional procedures interact.
Every quantity is synthetic. Ticks are not years and behavioral alleles are not
measured human genes. Tags are arbitrary, not named ethnic populations.

There are three jurisdictions, two groups per jurisdiction and six founders per
group by default. Sites/groups are fixed; groups do not fission or biologically
reproduce. Institutional copying is a separate cultural rule. Population size,
food security and institutional duration are not assumed equivalent to fitness.

## Ecology and exact accounting

Per-group `(initial biomass, capacity, maximum renewable input per tick)`:

- Abundant: `(300, 500, 120)`.
- Constrained: `(60, 100, 20)`.
- Scarce: `(20, 50, 5)`.

Renewal is capped by capacity and explicitly counted as external biological input,
including recovery from zero stock. This is not a closed thermodynamic system or
logistic biology. Biomass converts one-for-one into food, then some food is consumed
as the cost of effort. All remaining food belongs to people or jurisdiction banks.
After every tick, initial inventory plus renewable input must equal current biomass
and food plus all cumulative outflows. Transfers, fines, inheritance and migration
cannot create food. Death returns remaining private stores to the jurisdiction.

The abundant renewal rate covers the maximum 24-person group's requests even at
private harvest five. The constrained rate is near six founders' combined minimum
maintenance and effort demand, eighteen, leaving little room for children and
reproduction. Scarce renewal falls below initial maintenance demand. Initial stocks
buffer shortfalls. Population changes and behavioral choices can make an input
label unlike realized conditions; report biomass-limited actions, requested versus
realized harvest, actual meals/maintenance need and gross harvest/need separately.
Gross harvest includes food subsequently consumed as effort and is not net adequacy.

## Behavioral and inherited pressures

At an action opportunity, `genetic_strength` is the probability that a binary
inherited propensity determines cooperation. Otherwise a cultural rule is used:

- C: contribute to the public pool unconditionally.
- D: retain private harvest.
- F: contribute while the group's recent capable-agent cooperation is at least half.
- E: contribute if at least half the current group shares the actor's arbitrary tag.

These group-level public-good heuristics are **not** the pairwise strategies from
v0.3. In particular, F is not a fully informed moral evaluator and E does not direct
individual donations by tag. No ethnocentrism theorem follows from their names.

Cooperation requests four biomass units; private extraction requests
`defection_temptation`. Random actor order resolves contention for depleted stocks.
One available harvested unit is consumed as effort; remaining cooperative output
enters the bank and private output remains with the actor. Scarcity cannot produce
negative stocks. Two consecutive hunger periods cause work incapacity, which is
not treated as voluntary defection. The effort-from-harvest convention avoids
assuming starving agents can never resume work even when food is available.

D is private foraging/noncontribution, not zero-effort theft. At temptation five,
private extraction can exceed public extraction per actor; all-D viability is
therefore possible in abundant worlds. The model has no indispensable defense or
infrastructure public good. It does not exhaust the concept of social parasitism.

Monitoring costs one food unit per group when affordable from collected resources.
It identifies private-retaining actions with configurable probability. The
contributors allocation excludes detected private retainers; universal and owner
allocation follow their own rules. Monitoring is collectively funded, not the
individual fixed fee of the v0.3 E/F/D/H model. This changes the enforcement-finance
mechanism and must not be presented as a direct replication of that game.

## Governance, not labels as productivity bonuses

Founder owners are sampled independently of cultural behavior, age, tags and genes;
the initial executive is selected from nonowners when available, identically across
regimes. This prevents assigning owners cooperative dispositions by construction.

All regimes face the same six allocation proposals: spend or reserve one third,
then distribute among all residents, nondetected contributors, or living owners.
Remainders rotate rather than permanently favoring low IDs. Owners retain
issuer-specific shares through migration; deceased owners' shares are inherited.

- Neo-monarchy approximation: owner-weighted policy ballots and a removable delegate.
- Resident vote: adult residents choose by equal-weight policy ballots; executive removable.
- Hereditary: the ruler selects the policy; succession favors surviving adult children.

Common policy preferences weight own nutrition, private surplus, children, and an
explicit owner reserve/resident-retention term. The horizon parameter is a crude
continuation proxy, **not** a solved long-horizon discounted return on investment.
Delegate selection uses an observable contribution/nutrition/seniority heuristic;
this is not endogenous shareholder hiring, strategic elections or competence learning.
There is no capital market, sovereign security sector or investor portfolio model.
Consequently this is a mechanism stress test, not a full test of all Patchwork claims.

An executive can divert up to two bank units before allocation if its modeled
private benefit exceeds an expected penalty/continuation-loss proxy. Detection can
return a fine to the bank and replace removable executives. Sanctions and private
gains are distinct; transfers alone are not aggregate resource destruction.

## Demography and cultural transmission

Maintenance costs two food per person per tick. Three consecutive insufficient
meals or reaching maximum age twelve causes death. Maturity is age two. Living
parents can transfer private food to local dependent children, so private-foraging
agents are not structurally unable to rear offspring.

Fed adult pairs with enough private stores may pay four food total to create one
child, subject to group capacity24 and birth probability0.35. This is a deliberately
simplified two-parent birth rule with childhood but **no gestation or sex-specific
fertility model**. Newborns receive zero invented food and zero nutrition score;
their first maintenance is next tick. A child's allele is sampled from one parent's,
then mutates separately from its inherited cultural rule. This is haploid toy
transmission, not diploid polygenic human genetics. Births, local maturation,
parenthood events and inherited allele copies are different counts.

The model checks the identity relating initial allele-one count, inherited births,
directional mutation events, deaths and final living allele-one count. Culture can
also copy better-fed peers without changing genes. Allele-frequency change alone
is not labeled selection: mutation, sampling, mortality and reproduction are retained.

## Groups, exit and institutional change

Adults may pay an exit cost to enter an existing better-fed group in another
jurisdiction if capacity allows. This is constrained adult migration, not frictionless
exit with every dependent and asset. Baseline nutrition comparisons exclude
newborns that have not yet eaten.

Every five ticks a jurisdiction may pay an adoption cost and copy a better-fed
jurisdiction's rule. Comparisons use previous-tick nutrition and snapshot regimes
and lineages, avoiding sequential copying artifacts. Only populated jurisdictions
with adults can adopt. The criterion is stipulated cultural imitation, not a
biological reproductive law for societies. Record adoptions and institutional
lineages separately from genetic ancestry and polity survival.

## Reproduction commands and analysis

```sh
python -m institutional_lab.cli stress --environment scarce --seed 0 --horizon 30 --trace --output examples/stress_single.json
python examples/generate_stress.py --help
```

The runner records a 48-cell factorial, rare-allele challenges with neutral-expression
controls, one-of-three institutional challenges, and viability controls. The latter
institutional entry share is substantial, **not rare invasion**. Allele challenges
disable exit and mating stays within groups; introduced alleles cannot spread
between groups. Report focal-group outcomes separately. Global allele fixation
can consequently require other groups' extinction. A one-in-six founder-group
introduction is not the vanishing-mutant limit of a formal ESS definition. Same-seed initial
states and cyclic site assignments are matched, but later random events may diverge.
Regime comparisons are by initial assignment, not selected final winners. Rotations
are averaged within seed before uncertainty summaries. Intervals describe model
seed variation and are not multiple-testing-adjusted evidence about real countries.

See recorded results and `VALIDATION.md`. No finite horizon, favorable mean welfare,
or cultural adoption count is a group- or society-level ESS certificate.
