# v0.10: reproductive strategies and resource dynamics

## Scope and terminology

This extension replaces only the baseline ecological/demographic phase, through
an explicit inheritance mixin before `StressWorld`. The pre-existing conflict,
strategic, gene-culture, resistance and social-genetic wrappers remain in their
original order. Historical engine files are unchanged. `reproductive_enabled=False`
uses the original kernel and original random-number path, with no new food-ledger
buckets. New metadata is separate.

The model does not identify human genes or classify human populations as r- or
K-selected. It separates **fertility effort and spacing**, **parental investment**,
**observable-status mate choice**, **simultaneous partner capacity** and
**resource stewardship/planning**. These are five independent hypothetical binary
loci, initialized independently of ancestry tags, existing social loci, property
ownership and government. They are not a demographic or moral ranking of groups.

“Hypergamy” here is operationalized narrowly as a material-status preference in
mutually accepted matching, not an empirically established universal sex rule.
“Bigamy” is not a legal variable: capacity two permits two concurrent reproductive
bonds. It does not imply marriage, coercion, paternity uncertainty or sexual conduct.

## API

`ReproductiveConfig` extends `SocialGeneticsConfig`.
`ReproductiveWorld(seed, config, regimes, initial_override, trait_override,
social_trait_override, reproductive_trait_override)` runs the complete layered
model. `run(...)` returns a JSON-compatible report.

The five locus names are `fertility`, `investment`, `status_choice`,
`pair_capacity`, `stewardship`. Founder overrides accept a global `loci` mapping
and/or `individuals` mappings, or a shorthand mapping of locus names to bits.
An adult can receive a rare introduction between ticks through
`introduce_reproductive_trait(pid, locus, value, label)`. Introducing the existing
value creates a neutral same-locus origin marker without changing behavior or
consuming random draws. Every intervention is recorded in the allele ledger.

CLI: `python -m institutional_lab.cli reproductive-ecology --environment abundant
--horizon 60 --roles complementary --output report.json`.

## Reproduction and matching

All potential partners must be living adults in the same society. By default
cross-group search within a society is allowed; `cross_group_mating=False`
restricts search to the same spatial group. Search is free, but maintaining a
bond is not. Parent–child and sibling/half-sibling pairs are excluded using actual
pedigrees. This does not exclude all distant relatives. Ethnic tags are not kin.

Current food stores are observable status. An actor with `status_choice=1`
accepts a target only if target food + `status_threshold` >= actor food. Positive
thresholds are downward tolerance, zero rejects downward status, and negative
thresholds demand a strictly higher status. Actors with preference also rank
available acceptable partners by status. Both actors must accept. Consequently,
a population in which everyone strictly insists on a higher-status partner has
no mutually acceptable pairs, by construction. This is a compatibility boundary,
not a finding about human hypergamy.

Pairs persist while living adult eligibility, residence, kin and both acceptance
conditions hold. The matching algorithm is random-order sequential, not a solved
stable-marriage market. Capacity is `min(partnership_limit,1+pair_capacity)`.
Each maintained pair costs both partners `bond_maintenance_cost` food every tick,
while preserving two units for their immediate sustenance. Unaffordable bonds
dissolve. Formation/search itself has no separate fee. Existing pairs can be
rejected as status changes. Degree-two person-ticks, unsuccessful bonds and births
through a second processed bond are logged separately from the capacity allele.

The default `reproductive_roles='symmetric'` retains an abstract two-parent model:
each partner is limited to at most one birth per tick and must satisfy their own
spacing rule. Optional `complementary` mode draws an independent immutable role
0/1 for each founder and newborn. Opposite roles are required. Role 0 alone has
the spacing/cooldown constraint, a minimal gestation proxy; role 1 may fund births
with both partners. Both still pay birth costs and provide care. These roles are
not assigned from genotype, ancestry, government or status. There are no claimed
human gestation times, sex-specific preferences or reproductive-age estimates.

Fertility allele zero uses probability .25 and spacing 3 ticks; allele one uses
.65 and spacing 1 tick by default. A pair's conception attempt probability is the
mean of the two values. Each biological parent must be fully nourished, the
applicable spacing must pass, and one parent's group must have room. A baby's
residence is uniformly selected from available parent groups. Reproduction costs
both parents half the inherited `reproduction_cost` (default 4 total). No birth
is created if either cannot pay. Attempt counts are not successful birth counts.

An investing parent additionally transfers `investment_endowment` (default 2)
food to the newborn. This remains in the baby's inventory, not an outflow.
An adult's subsequent care budget is 1 or 3 per tick by investment allele. It is
shared across all co-resident-society immature children, prioritizing unmet food
needs, and paid only from the parent's food above two units. More offspring and
multiple bonds can dilute this finite budget. The existing separate unconditional
parent-care pass is replaced, not added a second time.

Maintenance, aging and deaths precede births exactly as in the historical kernel.
Newborns are alive at the end of the tick; parent and child inheritance bookkeeping
occurs before the existing Price decompositions. The new-kernel `matured_offspring`
statistic requires surviving the tick on which the abstract maturity age is crossed.
The disabled historical kernel retains its original crossing-only counter. Living
mature origin-carrier counts are a distinct outcome.

## Renewable and finite resources

Renewable growth is

`min(growth_ceiling, capacity-stock, floor(stock * regrowth_fraction))`.

The configured decimal fraction is interpreted exactly using `Fraction(str(x))`.
Growth is an external renewable input to the existing food/biomass ledger; harvest
only transfers biomass into food. Every harvest still pays the original one-unit
effort cost when any biomass is harvested. Zero stock is absorbing, as are stocks
whose growth product is below one because of integer flooring. No immigration of
biomass, ecosystem recovery, rainfall, trade or technology-created food is assumed.

Stewardship allele one sets a private reserve at a configured fraction of carrying
capacity. Public reserve policy is separately proposed through the actual franchise.
Its benefit is a paired finite-horizon stock/harvest forecast, with and without the
reserve, not all baseline regrowth counted as a policy benefit. Approval must also
cover the real funding burden. `reserve_enforcement_cost` defaults to one food,
funded treasury-first then a surplus levy. Each actual harvest is constrained by
that public reserve with probability `reserve_enforcement_probability` (default
.8); otherwise only the actor's own reserve applies. Enforcement efficacy is
exogenous and does not model strategic concealment or a full policing game.

Every spatial group also begins with a finite mineral stock (default 12). A unit
can be extracted into one durable harvesting-capital unit, costing two food by
default. Capital increases harvest **capacity**, not renewable stock or food
creation. Public capital adds capacity to every local worker. Private capital
adds capacity only to its owner at that group. A unit expires after four ticks,
entering the retired-material ledger, with no recycling. Private assets can be
stranded when an owner dies or exits. Stock + active capital + retired material
always equals initial minerals. No perpetual positive extraction is possible from
this finite stock without an explicitly added inflow.

Private and public investment use paired forecasts with and without a new unit.
Forecasts extrapolate observed prior restraint, last cooperation and a fixed adult
pool. They never read another person's hidden stewardship allele. Private returns
include predicted private food plus an equal-resident shadow value of additional
public food. Public ballots similarly use equal-resident net food value; owners
living elsewhere have no fictitious private food entitlement. Forecasts subtract
harvest effort, account for depletion and capital expiration, and ignore future
births, deaths, strategic responses and allocation changes. They are heuristic
beliefs, not actual realized welfare or perfect optimization.

Stewardship also extends the forecast horizon from 1 to `planning_horizon` (default
3). It therefore bundles restraint and planning; their separate causal roles
require ablations. Public reserves can be disabled independently; private/public
capital and all resource planning can also be disabled. Longer planning does not
create a production bonus and can finance capacity that accelerates depletion.

## Transmission, markers and stability

At each locus a child samples one biological parent's allele independently, then
mutates at `reproductive_mutation`. Event ledgers separately record inherited
alleles, both mutation directions, deaths and interventions. Immutable genome
records detect unauthorized same-count swaps. Origin markers follow the exact
sampled parent at their own locus; they are not whole-person ancestry or ethnic
membership. Mutation can separate an allele from its origin tag.

Reports include founder offspring and matured-offspring changes, living mature
origin mass, individual origin survival, focal spatial-group and society origin
mass, stock paths, paid care/bond/enforcement/capital costs and institutional
outcomes. A neutral-label control at the same locus and same introduction point
is necessary to separate selection from background extinction and drift.

An ESS requires resistance to all admissible rare invaders under a specified game
and environment. A finite list of pairwise stochastic invasion assays does not
prove that universal property. A lineage can spread while society collapses; a
society can persist while a minority strategy disappears; a stable institution can
impose reproductive losses on some residents. These outcomes must not be collapsed
into one “winning government” score. Resource depletion also makes the environment
nonstationary, so post-mineral and transient invasion outcomes must be distinguished.

## Verification boundaries

The inherited food, allele, social and political ledgers remain checked. Additional
checks conserve minerals, paid bond/capital/reserve costs, new-locus counts and
complete demographic totals. Unit tests cover disabled parity, mutual/kin/role
matching, zero fertility, paid bonds, role-specific cooldowns, care/endowment
transfers, neutral-marker equivalence, genome integrity, exact decimal regrowth,
finite stocks and forecast purity. Independent audit tests exercise the MRO and
reconstruct physical/allelic events rather than trusting report balance fields.

These tests establish implementation consistency under the stated assumptions.
They do not establish empirical human inheritance, calibrated demographic
parameters, equilibrium mate choice, full resource markets or a government ESS.
