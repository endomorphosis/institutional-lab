# v0.7 gene–culture competition: what the evidence can establish

This extension is a **synthetic inheritance-and-decision experiment**, not a
measurement of human genes, ethnic groups, or the historical performance of
political systems. Its added behavioral dimensions make previously bundled
mechanisms separable. They do not make the simulation empirically calibrated.

The relevant question is conditional: *under which explicit resource,
information, inheritance, preference and institutional assumptions does a
procedure resist exploitation and improve specified outcomes?* Neither a
pro-monarchy nor an anti-government winner is built into the interpretation.

## 1. Keep the modeled objects distinct

| Object | Meaning in this model | Not established by its existence |
|---|---|---|
| Inherited behavioral bit | A stipulated, transmissible individual disposition with a declared action pathway | An identified human variant, polygenic score, heritability estimate, or inevitable behavior |
| Cultural trait | A separately stored disposition that may be transmitted at birth and learned later | A biological allele or proof that all real culture follows payoff imitation |
| Ancestry label | An arbitrary social marker used by an explicit matching rule | Race, ethnicity, a behavioral genotype, or intrinsic group competence |
| Ideology | A label and declared preferences in the existing strategic layer | A validated ideology scale or genetically fixed political identity |
| Institution | A voting, allocation, succession and copying procedure | A whole real constitution, capital market or state |
| Linked marker/cooperation mechanism | An experimentally stipulated association and inheritance rule | Evidence of a human genetic green-beard system |

The new behavioral axes are **ingroup help, outgroup hostility and verification**.
Verification is screening of observable cooperation claims, **not a fairness
locus**. One must not infer hostility from help to insiders, fairness from public
production or screening, or universal benevolence from refusal to raid. Even if
two axes correlate after a run, that association needs a mechanism decomposition
rather than a new name. Existing solidarity preferences and levy incidence are
also distinct from a general moral-fairness measure.

Founder traits must be drawn without conditioning on ancestry or regime. This
means **independence of the initialization mechanism**, not exact zero sample
correlation in a small random population. A designed invasion or linked-marker
treatment is an intervention and must be labeled as such, not misrepresented
as the neutral founder distribution. No result supports claims of intrinsic
behavioral differences among real ethnic or ancestral groups.

## 2. A trait must change a decision, not merely its label

An implementation check should hold material state, identities, other traits and
random draws fixed and change one actor's relevant trait. It should verify both
the decision quantity and an actual action near a decision threshold. A changed
utility score alone is not evidence of changed conduct; an action counter alone
does not establish a beneficial outcome.

- **Help:** inspect eligible dyads, social similarity, probability, actual food
  transfer, donor meal reserve and recipient need. A contact/need denominator is
  needed to distinguish reluctance from no opportunity.
  In this implementation, increasing `ingroup_help` reduces aid to dissimilar
  recipients while leaving identical-recipient aid unchanged. It is a
  **favoritism/outsider-withholding parameter**, not increased total generosity.
  With need, reputation, signals and other channels held fixed, its nonnegative
  range permits no bias or ingroup favoritism, not explicit outgroup favoritism.
  Testing a reversed conditional preference would require a different, signed
  decision mechanism; an empirical reversal cannot be fitted by merely turning
  this particular weight down.
- **Hostility:** inspect attempted harm or authorization, not only a preference
  for selecting one victim over another. Preferences must not secretly alter
  physical combat odds, productivity, target food or ancestry competence.
  The new raid utility premium is weighted by target dissimilarity; it vanishes
  for identity-identical targets. The separate theft opportunity multiplier is
  actor-level, while theft target weighting and nonmaterial utility additionally
  depend on dissimilarity. These remain bounded decision rules, not optimal policy.
- **Verification:** inspect who is screened, the evidence available, false
  acceptance/rejection and actual costs. Excluding an unobserved or needy
  recipient does not establish fair treatment or genetic moral discernment.
- **Information:** the actor's own inherited disposition may affect its behavior;
  reading the target's hidden behavioral genotype as an observation is different.
  Target evaluation must use declared observable markers, behavior, reputation
  and material information rather than silent genetic mindreading.

The zero-expression control is important. When a trait's expression and any
associated visible-marker pathway are disabled, changing that trait must not
change material or behavioral trajectories under a matched random stream.
Ancestry or visible-marker treatments can still matter through separately
enabled pathways; specify which pathways were actually neutralized. Genetic
neutrality does not imply cultural neutrality, or vice versa.

## 3. Inheritance, learning and accounting are different events

For every inherited binary dimension, audit the live count identity:

```text
final live ones = initial live ones + inherited birth ones
                  + mutation 0→1 − mutation 1→0 − deaths carrying one
```

Migration changes local frequencies, not the world count. Cultural dimensions
need their own birth, mutation, copying/innovation and death terms. Copying a
trait that is already identical is an exposure or attempted copy, not a change
in the count. A death cannot be counted twice merely because it is both a combat
event and a demographic event. A newborn's trait must be recorded before a
subsequent check or action can use it.

The legacy public-production allele and C/F/D/E policies remain distinct from
new dimensions. Reporting their sum as one genetic or cultural score would
conceal different causal pathways. Mutation and recombination are also distinct:
mutation changes a transmitted bit; recombination changes which parental
associations are transmitted. A modeled linkage parameter is not an estimated
human recombination rate or a locus map.

Exact resource conservation remains an independent requirement:

```text
initial stocks + actual renewable input
  = current biomass + private food + treasury + escrow + consumed outflows

credit principal issued = outstanding claims + principal repaid + writeoffs

initial people + births − deaths = living people
```

Credit claims are not additional food. Trait utilities, perceived welfare,
inequality penalties and expected returns are not physical outflows. A balanced
ledger establishes accounting validity, not ecological or economic realism.

## 4. Frequency change is not automatically genetic selection

Record at least births, deaths, mutations and migration separately. A local
trait frequency can rise because carriers reproduced, noncarriers died,
carriers entered, noncarriers left, culture was copied, or the denominator shrank.
World frequency removes migration as a count-changing mechanism but still
mixes reproduction, viability and mutation.

Useful fitness summaries distinguish:

1. resource balance and meals, which are material outcomes;
2. raw children, which count reproductive events;
3. children reaching maturity, a different delayed endpoint;
4. surviving descendants or transmitted trait copies, which need lineage and
   transmission accounting rather than a parent's simple child count.

An individual's food, survival or offspring association with a trait is not by
itself a causal genetic effect. Control interventions can isolate a pathway
inside this model; they do not identify human causal effects.

### Within- and between-group decomposition

A decomposition must declare the population, grouping time, weights, trait and
fitness measure. With founder trait `z`, founder offspring count `w`, and groups
fixed at the start, the descriptive covariance identity is:

```text
Cov(z, w) = Cov_group(mean(z), mean(w))
            + mean_group(Cov_within_group(z, w))
```

Group terms use population-share weights and the same covariance denominator.
This algebraic identity can hold without proving causal group selection.
Changing group membership or reporting only survivors changes the estimand;
post-migration resident averages are not interchangeable with origin groups.
Nor does institutional rule copying create biological group offspring.

The implemented per-tick decomposition uses **survival plus one-half of newborn
parenthood** as each start-of-tick individual's weight, not raw offspring count.
Newborns enter after this tick's death phase. These parental credits sum to final
population; their covariance is divided by mean weight. An explicit transmission
residual includes realized parental sampling, recombination and mutation, so
selection plus transmission equals the live frequency change. The reported
within/between terms use start-of-tick groups. Empty starting or ending
populations have undefined frequency decompositions, not zero evidence of
selection. See [the formalization](COEVOLUTION_FORMALIZATION.md).

A within/between covariance in **offspring counts** alone would not be an exact
decomposition of final living allele frequency. Correlation
with group productivity may reflect resource heterogeneity, initial wealth,
site assignment, kin assortment or demographic composition. Report those
possibilities instead of relabeling every between-group association “group
selection.”

## 5. Rare introduction is not a local cluster, and neither is an ESS

For each invasion treatment state the resident background, introduced trait,
carrier count, global frequency, frequency in each occupied group, spatial
placement, culture, marker state, mutation and migration settings. A trait that
is globally rare may already be common in its contact group. Clustered and
dispersed introductions test different assortment hypotheses.

Keep at least these comparisons distinct:

- one rare carrier versus a matched resident control;
- the same carrier count dispersed versus concentrated;
- the reverse introduction (resident and mutant traits exchanged);
- inherited-trait introduction versus cultural introduction;
- expression disabled, mutation disabled and learning disabled controls.

A finite run in a finite population can establish a **finite-horizon growth,
survival or extinction outcome under the specified introduction**, with
uncertainty over independent simulation seeds. It does not establish an invasion
fitness limit, fixation probability without a terminal observation, Nash
equilibrium, or evolutionary stable strategy. A positive endpoint after a
single introduction is not “uninvadability.” Continued mutation can replenish a
trait after the introduced lineage dies; culture can spread without biological
descendants. Track carrier frequency and introduced lineage separately if the
claim concerns lineage success.

Linked-marker success must be compared with marker/cooperation decoupling,
recombination, false signals, observation error and ordinary identity matching.
A benefit that depends on a stipulated reliable marker is evidence about that
stipulation. It cannot establish that the marker exists in people or that a
human ancestry category predicts cooperative genotype.

The recorded introduction pilot uses one founder: 1/36 globally but already 1/6
in its initial contact group, with migration disabled. It does **not** yet compare
equal-count concentrated and dispersed clusters, nor establish a global
well-mixed rare-invasion limit. Report local and global marker fates separately;
local fixation is not global fixation. Its measured same-locus neutral-origin
baseline is preferable to assuming a `1/N` fixation probability in this
age-structured, unequal-reproduction setting. Cultural origin mass records
fractional learned-profile influence, not an immutable ideology lineage.

## 6. Institutional conclusions must be capable of changing sign

Use the same feasible actions, ecology, initial resources and trait distribution
for each institutional procedure, rotating regime assignments across sites.
Report resident outcomes, owner outcomes and combatant/noncombatant burdens
separately where the mechanism differentiates them. Higher owner returns and
higher universal nutrition are not the same objective.

The existing model's protected treasuries, trusted escrow custodian, compulsory
authorized levies, voluntary soldiers, restricted policy menu and food-based
imitation remain assumptions, not conclusions. Extra inherited preferences do
not remove them. An institution can perform well under one combination and
poorly under another without inconsistency.

Before interpreting runs, specify the proposed neomonarchist claim and its
failure criterion. Examples include nutrition shortfall, direct combat loss,
resistance to a rare exploitative disposition, or exploitation of residents by
nonresident owners. Keep negative and positive results, extinct worlds and
zero-opportunity cases. Do not tune preference strengths until a favored
institution wins, condition only on surviving regimes, or equate costly cultural
adoption with welfare improvement.

## 7. What remains before empirical claims

Choose a narrow observed setting, measurement unit and time scale; specify what
each observable corresponds to; obtain documented data; fit only on development
data; compare alternative mechanisms and simple baselines; test held-out
observables and report discrepancies. Multiple parameter sets may fit one
aggregate, especially when genetic and cultural dispositions enter the same
decision formula. Behavior alone cannot separate those latent channels in this
synthetic model.

No human genetic dataset is imported or fitted by this extension. No parameter
is a measured heritability, selection coefficient or human ancestral-group
difference. Literature motivation, unit tests, formal accounting proofs and
qualitative patterns address different evidence levels and cannot substitute
for that missing validation.

**Permissible conclusion:** “This experiment identifies a conditional mechanism
and its failures in an auditable synthetic gene–culture model.”

**Not established:** “Human biology proves, or refutes, the universal superiority
of neomonarchy or any other governmental form.”

## Independent implementation checks

`tests/test_coevolution_audit.py` independently exercises disabled-v0.6 parity,
zero-expression genetic interventions, action thresholds, no hidden-target-genome
information, separate cultural changes, transmission/event reconstruction,
same-locus neutral-origin controls, visible signal versus hidden receptor,
linkage sources, exact-rational selection reconstruction, migration-only and
death-only counterfactuals, extinction and physical/financial/demographic
conservation. Run it with:

```sh
python -m unittest discover -s tests -p test_coevolution_audit.py -v
```

These are executable implementation claims, not human empirical validation or
evidence that all untested policy variants are uninvadable.
