# v0.9 inherited social dispositions: inference limits

This is a **synthetic mechanism experiment**, not a human-genetics model. Its
binary inherited dispositions are stipulated simulation variables. No human
variants, ethnic allele frequencies, heritability estimates, clinical diagnoses,
or causal effects of ancestry are measured, imported, inferred, or fitted.

The question is conditional: when do specified information, inheritance,
resource and decision rules support costly help, exploitation, or resistance?
An outcome is evidence about those rules, not about the biological character of
a real population or the universal merit of a form of government.

## 1. Separate concepts before interpreting a result

| Object | Operational interpretation | Invalid substitution |
|---|---|---|
| Inherited disposition | An individual's transmissible bit with a declared expression rule | A discovered human gene or an inevitable behavior |
| Social identity / ancestry tag | An arbitrary label used by explicit similarity rules | A biological behavioral type |
| Greenbeard-like mechanism | Displayed marker, recognition, and costly help associated by declared inheritance | Any preference for a socially defined ingroup |
| False beard | Display retained while helping is absent or disconnected | An entire ethnicity or a clinical diagnosis |
| Exploitation disposition | An actor's stipulated utility or decision bias, tested against paid actions | Sociopathy, or the meaning of all gene-level selection |
| Resistance disposition | An actor's bounded, costly response to specified observable threats | An immunity to manipulation or a group that cannot lose |
| State-mediated expression | Individual preferences aggregated through a stated franchise and funded policy | A state with a biological genome |

“Selfish gene” is not used here as a synonym for a selfish organism, outgroup
hostility, or a psychiatric condition. The implemented exploitation variable is
a narrower modeling choice. Likewise, resistance is not equivalent to welfare,
justice, universal fairness, or a guarantee that resistance is effective.

Founder genomes must be generated without conditioning on ancestry, identity
alignment, institutional label, productivity or site quality. This requirement
concerns the initialization mechanism: a finite random sample may still show
chance correlations. A deliberately correlated founder treatment or introduction
is an intervention and must be labeled as one, not passed off as neutral data.

## 2. What the cited research does—and does not—support

**An actual nonhuman greenbeard.** Queller, Ponte, Bozzaro and Strassmann (2003)
identify a *Dictyostelium discoideum* mechanism in which the csA product's
homophilic adhesion connects preferential association and altruistic behavior.
This motivates distinguishing marker recognition from arbitrary social-tag
favoritism. It does not identify a human ethnic cooperation allele.
[Primary study, Science, DOI 10.1126/science.1077742](https://pubmed.ncbi.nlm.nih.gov/12511650/).

**False beards are a substantive alternative.** Lehmann, Katoh-Kurasawa,
Kundert and Shaulsky (2024) report that disrupting rapgapB in *D. discoideum*
allows cheating with compatible tgrB1–tgrC1 partners while preserving the
recognition relationship. The experiment motivates testing signal–help
decoupling rather than allowing an observer to read hidden altruism perfectly.
It is not evidence of this pathway in human politics.
[Primary study, iScience, DOI 10.1016/j.isci.2024.111125](https://pubmed.ncbi.nlm.nih.gov/39502291/).

**Linkage effects are conditional, not monotonically beneficial.** Jansen and
van Baalen (2006) model a case in which inseparable recognition and altruism
produce unstable dynamics, whereas looser association and multiple changing
marker types permit persistence. Thus tighter linkage need not always improve
cooperation. The present simulator is not a replication of their full model:
its marker alphabet, inheritance, population structure and decision rules must
be reported separately.
[Primary theoretical study, Nature, DOI 10.1038/nature04387](https://pubmed.ncbi.nlm.nih.gov/16572169/).

The source records and abstracts were inspected on 2026-10-30. These studies
motivate mechanism alternatives; they do not calibrate any simulator parameter.
In particular, neither experimental amoeba results nor a theoretical recognition
model establish genetic differences between human ethnic groups or genetically
determined political institutions.

## 3. Require a causal pathway, not a renamed score

An actor's own disposition may affect its decisions. Changing a recipient's
hidden help, exploitation or resistance bit must not change the actor's
information, targeting or expected payoff unless a separately modeled,
observable action or signal changes. A recipient's declared visible marker is
observable; its latent willingness to help is not. Researcher diagnostics may
inspect hidden variables but must not silently feed them into decisions.

A greenbeard test must vary display, recognition and help separately, include a
marker-bearing nonhelper, and compare matching with nonmatching markers while
holding ordinary social affinity fixed. An ancestry favoritism test instead
holds marker behavior fixed and changes the declared identity relationship.
Conflating these tests would make a marker mechanism indistinguishable from
ordinary ethnic favoritism by construction.

Trait effects should be established at three levels:

1. **Expression:** the stipulated preference or action probability changes.
2. **Action:** at a controlled threshold, an actual decision changes under the
   same observation and random draw.
3. **Payment and consequence:** the action transfers or consumes actual food,
   time or other tracked resources; recipient and payer incidence is reported.

A numerical preference for helping does not establish altruistic behavior or a
fitness cost. A resource cost does not itself prove reduced lifetime fitness.
An exploitation preference may fail to produce an attempt, an attempt may fail,
and a successful transfer may still be outweighed by its costs. An opportunity
or policy that never occurs must not be described as successful restraint.

State-mediated actions require an explicit franchise, eligible decision makers,
aggregation rule, feasible policy and payer/recipient ledger. Nonvoters may
bear policy costs even when they cannot influence authorization. A favorable
policy for owners is not automatically favorable for residents, outsiders or
the whole population. Public expenditure is not automatically voluntary
individual altruism by each taxpayer.

Resistance must be defeasible and costly. Screening, defense, protest,
withholding, exit and collective veto are different mechanisms; name only those
actually implemented. Do not convert a disposition into perfect target-genotype
detection, a free combat bonus, or an institutional immunity. Its efficacy,
burden, false positives, lost cooperation and substitution to other exploitation
channels must be measured rather than assumed.

### Implemented observation and valuation scope

The new marker is **binary matching color**, not marker present versus absent:
both 0–0 and 1–1 count as matches. Neither color has a privileged behavioral or
productive meaning. The `marker`, arbitrary ancestry `tag`, and close-pedigree
`kin` modes are alternative matching rules, not equivalent biological concepts.
Close pedigree here means parent–child or shared parent; unrelated founders have
no inferred genealogical kinship. Opportunity counts matter when comparing these
modes. Recognition noise is a reproducible directed-dyad/tick error in observing
the declared cue, not a fitted human perceptual error rate.

The new helping tendency increases an otherwise available, meal-reserving aid
probability; it does not guarantee help in the absence of a needy recipient,
surplus food, or successful screening. False beards arise from the genotype
combination and transmission architecture; this is not a general model of
strategic marker fabrication. Older contribution badges and older signal loci
remain separate mechanisms.

Individual resistance observes prior-tick theft losses, including publicly
reported losses of matched current work-group neighbors. It purchases temporary
personal defense, not an innate change to combat ability. State resistance
observes actual burden, relief and repression through the existing contact
network. Its extra valuation is multiplied by the marginal effect of joining on
contest success; the inherited political mechanism still charges food and can
fail. The model does not infer an aggressor's motives, distinguish every just
tax from abuse, or solve the welfare-optimal level of resistance.

State help uses the existing treasury-first funding mechanism, potentially
including compulsory resident payments; state extraction transfers a resident's
surplus to an enfranchised proposer and charges administration. Ballot utilities
can include an equal-resident shadow value of treasury food. Such valuation
terms are not literal changes to each person's private inventory. Actual
treasury/private payment records must be used to reconcile material incidence.
The state is a decision-and-transfer channel, not an additional inherited unit.
Helping utilities also give greater weight to positive changes for a person
below two food units; this stipulated need weighting is not an estimated human
utility function. New resistance objections to a matched person's proposed loss
are gated by observed burden, not unobserved motives or automatic immunity.

The `individual_aid_food` and `individual_stolen_food` counters include all
realized inherited-plus-new actions while their channel is active. They are not
the amount caused solely by a social locus. Mechanism counterfactuals and matched
experiment contrasts are required to attribute a difference. Numerical caps on
the new strengths and transaction sizes prevent extreme floating-point overflow;
they are implementation limits, not empirical upper bounds on behavior.

## 4. Preserve inheritance and exact accounting

Mutation, recombination, deliberate introduction, cultural learning and
institutional copying are different events. A transmitted bit is not rewritten
by ordinary learning. Recombination changes parental associations; mutation
changes the inherited value. Record the actual parental source of every locus,
pre-mutation inheritance, mutation and resulting newborn genotype. Record each
death once, including deaths from combat and deaths outside the normal tick.

For every binary inherited locus, independently reconstruct:

```text
final live ones = initial live ones + inherited birth ones
                  + mutation 0→1 − mutation 1→0 − deaths carrying one
                  + intervention 0→1 − intervention 1→0
```

Migration may change a jurisdiction's count but not the world count. Population
accounting, food conservation, ownership shares, loan principal and treaty
escrow retain their separate invariants. An extra trait cannot generate free
food, forgive a debt silently, count a person twice, or fund an action with a
utility score. Conservation establishes bookkeeping validity, not realism.

Frequency change must be separated into survival, reproduction, transmission,
mutation and interventions. A within/between decomposition uses a declared
grouping time and population weights. An exact covariance identity is not proof
of causal group selection. Empty-population frequencies are undefined, not
zero-valued evidence of stability. Institutional copying is not biological
reproduction; social-label persistence is not genetic-lineage survival.

## 5. Controls needed before a mechanism conclusion

- Disable the entire layer and require exact v0.8 behavior, including random
  streams and events that existed before this extension.
- Set new genetic expression to zero without disabling cultural mechanisms;
  verify that changing hidden new bits does not change material trajectories.
  State whether visible-marker pathways were neutralized too.
- Separate individual-only and state-only expression, then enable both. Avoid
  treating the combined result as an identified effect of either channel.
- Compare true helpers, marker-bearing nonhelpers, unmarked helpers and
  nonhelpers; alter recognition independently of recipient help.
- Vary linkage/recombination, mutation, observation or spoofing mechanisms, and
  ordinary identity matching. Do not generalize a perfectly reliable-marker
  treatment to noisy or strategically manipulable signals.
- Compare costly resistance with its disabled counterfactual. Count failed
  attempts and actual payment, not merely active-disposition carriers.
- Keep resources, sites and founder draws matched across institutions; rotate
  institutional labels over sites and preserve failures and extinct worlds.

For introductions, report resident background, introduced value, carrier count,
local and global frequencies, placement, marker coupling, expression, mutation,
migration and learning. Include the reverse direction (0 into 1 as well as 1
into 0), a same-locus neutral-origin control, and matched dispersed versus
clustered placements when making assortment claims. A same-value origin label
must change bookkeeping only, not conduct or the random stream.

Carrier frequency and founder-origin lineage are distinct: recurrent mutation
can recreate a trait after an introduced lineage disappears. Finite-horizon
survival, growth or fixation under a restricted strategy set is not a universal
evolutionarily stable strategy or uninvadability certificate. Local fixation is
not global fixation, and a globally rare carrier can be locally common.

## 6. Protect the experiment from its desired conclusion

Freeze the source, parameter choices, seeds, pairing rules and estimands before
inspecting outcome rankings. Retain source hashes and verify them when reading
results. A source hash establishes which bytes were used, not scientific truth;
tests and formal statements likewise establish only their specified claims.
Any later change needs a newly identified run, not silent reuse of old results.

Report all prespecified regimes and outcomes without selecting the parameter
combination that favors a preferred winner. Resident nutrition, owner returns,
cooperation, domination, persistence, lineage transmission and invasion
resistance are different endpoints. A sign reversal under different assumptions
is informative, not grounds for removing a treatment.

**Permissible conclusion:** under specified synthetic inheritance, information,
resource and franchise rules, a named pathway changes measured behavior or
finite-horizon outcomes, with stated failures and uncertainty.

**Not established:** real ethnicities possess these genes; an inherited trait
diagnoses sociopathy; any population is immune to exploitation; or human biology
proves the superiority or inferiority of monarchy, democracy, or another regime.

## 7. Independent implementation checks

`tests/test_social_genetics_audit.py` tests exact disabled-v0.8 parity (including
inherited random streams), founder independence, off-expression neutrality,
unobserved-recipient-genome independence, marker-color exchange symmetry,
false-beard aid, paid theft and both resistance channels, public funding and
franchise rejection. It separately reconstructs all new allele event counts,
parental sources and exact-rational selection terms; checks neutral origin
markers, migration and extinction; and attempts individual genotype tampering,
including aggregate-preserving swaps and edits to dead parents.

```sh
python -m unittest discover -s tests -p test_social_genetics_audit.py -v
python validation/v09_social_genetics_fuzz.py
```

The deterministic stress runner retains its configurations, source hashes and
results in `validation/v09_social_genetics_fuzz.json`. Its varied ecologies,
upstream enable switches, expression modes, matching rules, inheritance/noise
extremes and costs stress implementation invariants. These tests do not estimate
human behavioral effects, establish efficacy across the entire parameter space,
or constitute a second sample of the separately frozen outcome experiment.
