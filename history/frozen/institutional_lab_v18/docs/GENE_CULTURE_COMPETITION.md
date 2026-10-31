# v0.7: bounded gene–culture competition

`institutional_lab.coevolution` adds `CoevolutionConfig`, `CoevolutionWorld` and
`run` to `StrategicWorld` without changing v0.4–v0.6 source. This is an **abstract
mechanism experiment**, not a calibrated model of human genetics or evidence that
any ethnic group has an inherited behavioral disposition. Ticks are not years;
these loci are invented binary state variables. The existing government labels
select procedures, never trait distributions, competence, productivity or combat
bonuses. No new government is declared the winner.

```python
from institutional_lab.coevolution import CoevolutionConfig, CoevolutionWorld
world = CoevolutionWorld(7, CoevolutionConfig(horizon=30))
world.introduce_trait(0, 'ingroup_help', 1, label='focal_help_origin')
for _ in range(world.config.horizon):
    world.step()
result = world.report()
assert result['ledger']['balance'] == 0
```

## Three distinct inheritance/transmission systems

1. The v0.4 public-production allele and `C/F/D/E` cultural policies remain exactly
   the inherited machinery. Their old `genetic_strength`, mutation and learning
   parameters still apply. The new loci do not replace this older binary allele.
2. Five **haploid abstract research loci** are stored in `genomes[pid]`:
   `ingroup_help`, `outgroup_hostility`, `verification`, `signal`, `signal_help`.
   The first three are separate, not a single universal prosociality gene.
3. `attitudes[pid]` contains separately transmitted continuous preferences for the
   first three dimensions. Mutable ideology labels have declared doctrine vectors;
   cultural strategies, attitudes, ideology, organization, and institutional rule
   copying are distinct processes, not synonyms for genetic descent.

Founder loci use an independent RNG, with separate unbiased draws, independent of
ancestry-like tags, cultural labels, ownership, regime, and the older production
allele. Finite populations can have chance correlations. After initialization,
local mating, selection, migration and cultural transmission may create
correlations; independence is not forcibly maintained forever. Founder attitudes
start at `.5`. Ideologies start with the unchanged v0.5 identity initialization.
The same seed produces the same initial physical/trait states under regime/site
rotations and expression-weight changes. Regime assignment is not genetic destiny.

## Expression is not heritability

For each behavioral dimension, let `g` be the actor's own binary locus, `a` their
learned attitude, `d` their declared ideology's attitude, and `e` public context.
With ideological preferences enabled, `c = (a+d)/2`; otherwise `c=a`.

```
phenotype = .5 + genetic_weight*(g-.5)
               + cultural_weight*(c-.5)
               + environment_weight*(e-.5)
```

All weights are nonnegative, sum to **at most one**, and have defaults
`.35/.45/.20`. Unassigned weight is the neutral value `.5`, not renormalized.
`trait_genetic_weight=0` therefore removes expression of these predispositions
without increasing cultural or environmental coefficients. To remove the *older*
production allele's expression as well, separately set `genetic_strength=0`.
These are chosen response coefficients, **not human heritability estimates**.

Public contexts are respectively: fraction of local residents with less than two
food; one minus biomass/capacity; one minus group contribution history. They are
explicit hypotheses about need, resource pressure and suspicion, not measured
psychological laws. `phenotype_components` exposes the decomposition for research.
It is not an information channel available to another simulated agent.

## Actual behavioral effects

- **Aid selectivity:** the inherited aid chance and cultural policy factor are
  multiplied by `.25 + .75*(1 - ingroup_aid_bias*help*(1-affinity))`.
  Higher help predisposition here means stronger *relative ingroup favoritism*:
  it suppresses outgroup aid while leaving fully matched recipients' base chance
  unchanged. It is **not** a universal generosity bonus, an added food source, or
  an automatic preference for all public spending. All aid still transfers
  existing donor surplus above the meal reserve to a needy recipient.
- **Hostility:** the existing theft opportunity rate is multiplied by
  `.5+hostility` and capped at one. Theft target weights increase with food and
  actor–target social dissimilarity. The actor's theft utility adds
  `hostility_utility_scale*hostility*(1-affinity)`. Consequently hostility can
  motivate a materially loss-making theft; the inherited `expected_net` theft
  event field now includes this nonmaterial preference and is not food profit.
  Actual theft odds, fees, fines and transferred loot are unchanged.
- **Strategic raids:** each voter's utility adds
  `hostility_utility_scale*hostility*mean(target dissimilarity)`. There is **no**
  new premium against fully matching targets. Existing declared doctrine values
  remain separate. Work opportunity forecasts do not read targets' or colleagues'
  hidden genomes; public troop counts and observed behavior remain the inputs.
- **Verification:** donor screening probability is the existing configured
  probability times their verification phenotype. It still costs food, inspects
  noisy previous contribution evidence, and can wrongly reject unknown/nonworking
  recipients. This is a verification propensity, **not universal moral fairness**.

Genes of recipients or adversaries are not read by aid, theft, forecasting or
screening. Own preferences can guide own choices. Treaty partners' promise
credibility continues to use public doctrine, not a newly revealed genetic trait.
Reports expose researcher-only hidden state for audit; agents cannot query reports.
The previous ancestry/ideology/organization affinity weighting remains explicit;
ancestry labels carry no productivity or military capability bonuses.

## Resource-funded reproduction and exact counts

The inherited birth rule selects two fed local parents with affordable stores,
charges their actual food and creates a zero-food child subject to capacity. New
traits do not add fertility bonuses or change the biological life cycle. Each
first-three locus is independently copied from one of the child's two parents.
A separate allele flip occurs with `trait_mutation` at each locus. The event records
both source parent and pre-/post-mutation values, not just the final child's type.

For each locus, both zero and one counts are checked exactly. For allele one:

```
final living ones = initial ones + births inheriting one
                    + mutations 0→1 - mutations 1→0 - deaths carrying one
                    + interventions 0→1 - interventions 1→0
```

Combat deaths and inline inherited starvation/age deaths are both counted once.
An inherited step has intermediate checks before newborn trait synchronization;
only the *new* trait checks defer until synchronization. All legacy resource,
share, demographic, production-allele, escrow and credit checks remain active.
The new layer never mints food or creates additional claims on physical inventory.

A child independently chooses one parent's full attitude profile using the cultural
RNG. Each attitude can then receive a bounded random change with probability
`attitude_mutation`. Adults may copy a currently better-fed resident peer with
probability `attitude_learning`, blending by `attitude_learning_rate`; all copies
use a pre-copy snapshot to prevent iteration-order cascades. Existing ideological
copying continues; `ideology_innovation` separately switches an adult to another
synthetic ideology label. These rules change subsequent behavior without rewriting
genomes. Copying food-successful peers is a stipulated rule, not proof of rational
or morally superior doctrines. Horizontal learning can be disabled while retaining
vertical cultural transmission, and all innovation rates can be disabled.

## Optional explicit signal/help linkage

`signal_linkage='disabled'` by default. The old paid, spoofable contribution badge
is **not** this locus and is not retrospectively called a genetic green beard.
With `tight` or `recombining`, the signal locus expresses an explicitly visible
synthetic marker. Donors carrying the `signal_help` allele increase their aid
probability to marked recipients by:

```
(1-base_aid_probability) * signal_help_strength
                         * trait_genetic_weight * own_signal_help_allele
```

This deliberately stipulated signal–recognition–aid association has no mapping to
ethnicity or real human biology. The recipient's help allele remains hidden.
There is no signal-production cost in this version, so outcome claims must retain
that limitation. It affects aid, not the inherited public-production allele.

A child's signal copies one parent. Under `tight`, the help locus copies that same
parent; under `recombining` its source switches to the other with probability
`signal_recombination` in `[0,.5]`. Independent mutation can break even tight
linkage. The disabled module still inherits these loci, but does not express them.
Tests begin with coupled polymorphic `00/11` founders and mutation zero; tight
inheritance preserves the pairing, whereas recombination can create `01/10`.
This verifies transmission mechanics, **not evolutionary superiority or stability**.
Main regime comparisons should not silently activate a signal-specific advantage.

## Reproduction, survival, culture and group covariance are different outcomes

`lineage_success` reports founder survival, current food, direct offspring,
matured offspring and fractional living pedigree-descendant shares separately.
The latter average each parent's ancestry contribution, excluding the founder's
own survival. It is not a count of inherited copies of a particular locus.
`initial_group`, `initial_society`, and `initial_ideology` retain origin membership
rather than attributing descendant success to whichever label survives at the end.

The per-tick `selection_decomposition` uses every start-of-tick living person and
**fixed start-of-tick group membership**. Let `z_i` be their locus, and
`w_i = survived_i + newborn_parenthood_count_i/2`. Thus `sum(w_i)=N_after`.

```
mean_after - mean_before
    = Cov(w,z)/mean(w) + transmission
selection = within_start_group + between_start_group
selection = survival_selection + reproduction_selection
transmission = sampling_transmission + mutation_transmission
```

Within-group covariance is population-weighted; between-group covariance concerns
group means. Transmission records realized parental allele sampling/recombination
relative to the parental average plus directional mutation, **not selection**.
Every residual is checked numerically; the independent audit reconstructs the
identity using exact rational arithmetic. Extinction/empty-start denominators
return `None`, not zero success or fixation. Migration can change local composition
without creating global selection; the fixed group partition avoids attributing
an individual's move to a new group's reproduction in the same interval.

This is an overlapping-generation descriptive Price decomposition, not a causal
identification strategy. Groups are fixed sites, not reproducing organisms.
Between-group covariance does not establish group adaptation, and success of an
institutional label is separate from genetic reproductive success.

## Rare introductions and neutral drift controls

`introduce_trait(pid,locus,value,label)` is an exact counted intervention between
ticks. It tags the introduced allele's **same-locus parental origin**. Children
inherit that tag only when they choose the marked parent at that locus. A mutation
can change the allele without erasing its origin tag; origin frequency and allele
frequency are therefore reported separately. A same-value introduction is a neutral
marker with **identical behavior and RNG** to an unmarked world.

`introduce_culture(..., attitudes=(help,hostility,verification), label=...)` tags
an attitude profile's cultural influence. Children copy its source parent's mass;
peer blending mixes influence mass with the same coefficient as attitudes. This
can spread without births and dilute continuously. It labels attitude copying,
**not** independent ideology labels, cultural strategy choices or every biological
descendant. Subsequent innovation can change profile content while preserving
historical influence; clean assays disable innovation. Optional ideology/strategy
interventions are recorded but the marker still specifically tracks attitudes.

Introductions record original age, food, reproductive counts and trait state.
`introduction_trajectories` includes tick zero and every later tick, marker mass,
frequency, population, fixed focal-group statistics and group breakdowns. Cultural
`marked_individuals` counts any positive influence; it must not be mistaken for
fully converted people. Global extinction and focal-site extinction are distinct.
One founder among six locally (one among 36 globally by default) is finite rarity,
not the vanishing-mutant ESS limit. Same-founder neutral controls retain the same
resident ecology; disabling all expression instead is a different intervention.

## Compatibility and interpretation

`coevolution_enabled=False` delegates all behavior unchanged and consumes none of
the existing three RNG streams. Tests compare complete inherited report fields,
physical trajectories and RNG states to v0.6. Added inactive metadata is not a
claim of byte-identical entire JSON. Signal and attitude diagnostics are inactive
metadata in disabled runs, not evolving biological records.

Use neutral same-seed initial states, regime/site rotations, predeclared outcomes,
all seeds including extinctions, separate discovery/holdout runs, and expression/
learning/innovation controls. `genetic_expression_l1` is the sum of absolute
centered genetic contributions over **living person-ticks and the three expressed
dimensions**; it measures exposure to a coefficient, not a causal effect size,
realized behavioral change or benefit. Action opportunity counters likewise do
not establish mechanism importance. Pure diagnostic calls do not alter RNG.

The current model still lacks calibrated fertility, realistic kinship, open
markets, general warfare/conquest, endogenous technology, naturalistic cognition
and causal estimates for government procedures. Cultural persistence, biological
survival, food, reproductive success, invasion and institutional adoption are not
interchangeable. No positive result, finite horizon or theorem about accounting
alone establishes an ESS or affirms/denies neomonarchism for real societies. See
`COEVOLUTION_FORMALIZATION.md`, `COEVOLUTION_INFERENCE_LIMITS.md` and the separately
frozen experiment protocol/results for the narrower claims actually checked.
