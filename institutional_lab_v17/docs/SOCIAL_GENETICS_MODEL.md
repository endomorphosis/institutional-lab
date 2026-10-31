# v0.9: inherited social reaction norms

## What this extension means

`institutional_lab/social_genetics.py` adds a bounded hypothetical inheritance
experiment to `ResistanceWorld` v0.8. It does **not** identify human genes for
altruism, exploitation, ethnicity, clinical sociopathy, resistance or political
competence. It does not assign innate differences to ancestral populations or
promise any group immunity from exploitation. A selfish-gene accounting
perspective concerns differential transmission; it is not synonymous with selfish
individual behavior, conscious gene intent, or an endorsement of discrimination.

The implementation separates:

1. **A public synthetic marker**, its recognition and costly helping response.
2. **A discriminatory exploitation preference** affecting the actor's utility.
3. **Resistance to observed loss**, which can concern the actor and recognized
   matching interaction partners, including loss caused by a matching exploiter.
4. **Inherited ancestry tags**, **recognized genealogical relations**, **learned
   norms**, **institutions**, and **allele-origin tracing**. These are different
   data structures and are not substitutes for one another.

This follows the v0.7 visible-signal/help design but uses a new, separately
accounted three-component bundle rather than silently rewriting the v0.7 loci.
The original v0.7 signal module and v0.8 ancestry-based extraction remain
unchanged legacy mechanisms. Enabling both signal modules is an explicit
composite model, not a claim that ancestry is a green-beard signal.

## Public API and controls

```python
from institutional_lab.social_genetics import (
    SocialGeneticsConfig, SocialGeneticsWorld, SOCIAL_LOCI, run,
)

config = SocialGeneticsConfig(
    social_expression='both',       # off | individual | state | both
    social_assortment='marker',     # marker | kin | tag
    social_linkage='linked',        # linked | unlinked
    social_recombination=.02,
    social_recognition_error=.05,
)
world = SocialGeneticsWorld(seed=7, config=config,
    social_trait_override={'individuals': {0: {'marker': 1, 'help': 0}}})
world.introduce_social_trait(0, 'resistance', 1, label='focal')
world.step()
report = world.report()
```

`run` takes the same arguments and runs `config.horizon` ticks. Constructors also
accept the inherited `regimes`, `initial_override`, and `trait_override` arguments.
`social_trait_override` accepts `loci` (all founders), `individuals` (specific
founders), or a shorthand dictionary of new locus values. Values must be integer
zero or one, not booleans. Founder overrides are experiments, not empirical
estimates or ancestry-based assignments.

| New configuration | Default | Meaning |
|---|---:|---|
| `social_genetics_enabled` | `True` | Full new layer on/off |
| `social_expression` | `both` | Which new behavioral channels operate |
| `social_genetic_weight` | `1.0` | Common expression multiplier in [0,1] |
| `social_assortment` | `marker` | Public cue / close pedigree / ancestry-tag assay |
| `social_linkage` | `linked` | Coupled versus independent parental sampling |
| `social_recombination` | `.02` | Boundary-switch probability when linked, [0,.5] |
| `social_recognition_error` | `.05` | Public-match classification flip probability |
| `social_mutation` | `.01` | Independent per-locus newborn mutation |
| `social_help_strength` | `.5` | Helping probability/utility multiplier |
| `social_exploitation_strength` | `2.0` | Nonmaterial value of perceived nonmatch loss |
| `social_resistance_strength` | `8.0` | Burden-conditioned protection/reform value |
| `social_state_transfer` | `2` | Maximum food transferred by new state proposal |
| `social_state_cost` | `1` | Real administration food consumed if authorized |
| `social_defense_cost` | `1` | Real food consumed per personal guard purchase |
| `social_defense_units` | `1` | Personal theft protection purchased |

Costs/quantities are positive integers capped at 1,000,000; the two nonprobability
strength parameters are finite in [0,1,000,000]. These explicit numerical-safety
bounds are not empirical parameter estimates. Weights and probabilities are
finite and validated. Linked inheritance with rate .5 has the same source distribution as
unlinked inheritance. Neither setting guarantees cooperation or any long-run
winner.

**Exact controls:** `social_genetics_enabled=False` leaves the v0.8 trajectory,
old histories and old RNG streams identical; no new outflow buckets are added.
`social_expression='off'` or `social_genetic_weight=0` keeps new birth/death/
inheritance accounting but leaves old physical behavior identical. These turn
**only the new v0.9 behavior off**. Earlier cooperation genes, v0.7 trait weights,
cultural strategies and v0.8 political mechanisms remain unless their separate
controls are disabled. State expression requires the inherited political phase
(`resistance_enabled`); individual interactions require their inherited conflict
and interpersonal phases. v0.9 helping works with `coevolution_enabled=False`.

## Loci, observation and false beards

`SOCIAL_LOCI = ('marker', 'recognition', 'help', 'exploitation', 'resistance')`.
Founders receive independent binary draws on a new RNG stream, independent of
ancestry tags, institutions, old genes and cultural states. Finite samples can
still have accidental correlations. Local mating can subsequently produce
associations; independence is an initialization rule, not an equilibrium claim.

The marker allele expresses one of two publicly visible marker values. Matching
means equality of displayed markers, not only possession of allele one.
`observable_social_marker(pid)` reads a phenotype cache. Actions never inspect a
target's hidden recognition/help/exploitation/resistance alleles. A **false beard**
can display the donor's marker while lacking its helping response. It can receive
actual aid; displaying a marker does not certify cooperation or moral character.

`social_match(actor, target)` uses exactly one selected assay:

- `marker`: equality of the public synthetic markers;
- `tag`: equality of the original arbitrary ancestry labels;
- `kin`: the same individual, parent/child, or shared recorded parent, not an
  inference of genealogical relatedness from ethnicity or marker similarity.

`recognized_social_match` flips this public relation with probability `e`.
A keyed hash of seed, phase tick and directed dyad produces one reproducible
observation per dyad/tick. Repeated forecasts and diagnostic queries do not
consume or perturb RNG streams. The actor's own recognition allele is a separate
response gate. At `e=.5`, observed match is uninformative in expectation; a single
cached realization is not its expectation. At `e=1`, the classifier is inverted,
not perfectly accurate.

## Individual expression

Let `w` be the genetic weight, `H` the actor's help allele, `R` its recognition
allele, `s` the help strength, `M` its perceived match, and `p` the inherited aid
probability. The new probability is

`p_new = p + (1-p) * w * H * R * s * M`.

All factors lie in [0,1]. This probability cannot exceed one or reduce baseline
help. The same donor reserve, recipient need, actual food transfer, and paid
behavioral verification apply. A target's helping allele is not consulted.
Legacy verification concerns observed contribution, not genetic authenticity.

The exploitation utility increment is

`exploitation_strength * w * exploitation_actor * recognition_actor * (1-M)`.

It changes an actual theft threshold, not the theft technology. The inherited
choice opportunity/target sampling, payment, risk, penalty and stolen food remain.
It is explicitly a nonmaterial preference; adding it to `expected_net` does not
create food or make it an expected physical return.

Individual resistance observes the actor's previous-tick theft loss and the
publicly reported losses of recognized matching members of its current work
group. Set `signal=min(1,(own_loss+matching_peer_mean_loss)/2)`. No observation of
the exploiter's genotype or identity is required. A guard is purchased only if

`(p_old_theft - p_new_theft) * w * resistance_actor * resistance_strength * signal
  - defense_cost > 0`

and the actor can pay while retaining two food units. Payment is consumed in the
`social_defense` ledger. The purchase increases personal theft defense, not group
raid capacity. It expires with the inherited defense reset. Positive residual
risk remains. This is a stipulated protection valuation, not a calibrated
forecast of future victimization.

## Institutional expression: persons, ballots, paid policies

There is **no state genotype**, genome average, racial group will or institution-
specific biological advantage. After original v0.8 extraction and before its
contacts/grievance/mobilization, the new state phase offers at most one proposal.

The proposer occupies a rotating agenda slot among actual enfranchised persons
with positive weight. Equal agenda access among enfranchised actors is distinct
from the inherited ballot weights: a hereditary incumbent, resident adults, or
shareholders (including eligible external owners) keep their existing franchise.

An actor with recognition and helping expression can propose funded help to its
neediest perceived matching resident below four food units. An actor with
recognition and exploitation expression can propose a surplus-only levy on a
perceived nonmatching adult, paid to that proposing actor. These are additional
options, not replacements for v0.8 extraction or baseline public allocation.

The actor selects its own highest-scoring positive-utility proposal. The existing
`decision()` applies strict weighted-majority approval; dissenters/nonvoters are
not silently assigned votes. The inherited explicit authorization-bypass control
remains separately labeled in decision events.

Each voter's score contains:

- its own material/shadow-resource change;
- its own helping expression times changes accruing to recognized matches;
  positive receipts to hungry people get the stipulated need multiplier
  `1+max(0,2-current_food)`, while losses have unit weight;
- its own exploitation expression times losses to perceived nonmatches;
- its own resistance expression times matching partners' proposed loss, but only
  scaled by its **already observed** political-burden signal.

The need multiplier makes nutrition relief different from equally valued surplus
redistribution; it is a declared utility hypothesis, not fitted human welfare.
No target's behavioral genome is read. A target who is itself enfranchised can,
of course, evaluate its own disposition on its own ballot.

For help, `_funding_plan` first uses the treasury and then surplus-only resident
levies. It funds the actual transfer **plus** administration. The proposal's
`deltas` are complete **utility-valued incidence**, not a list of literal food
movements: treasury cost has equal-resident shadow incidence including children.
Actual bank/private sources are separately recorded in the funding plan. The
preflighted commitment immediately pays the recipient and consumes only the
administration cost. Events say `purpose='social_help'`, not treaty escrow. The
matching strategic decision contains the full funding plan, preserving the
inherited independent authorization/levy audit.

For extraction, the target loses at most its food above two; the proposer receives
that amount and pays administration from its own surplus. A positive genotype
cannot override insolvency, a negative ballot, or the food floor. Transfers update
observed political burdens and proposer rents before the inherited response.

## Political resistance: marginal action, not immunity

The actor observes its own current payment minus relief plus repression, and the
same public losses of perceived matching **actual discussion contacts**. Define
`signal` as for individual resistance. The new reform-value increment is

`B_social = w * resistance_actor * resistance_strength * signal`.

The inherited participation net changes by exactly

`(P(success|join)-P(success|abstain)) * B_social`.

There is no intrinsic genetic expressive payoff. The inherited cultural
expressive norm remains separate. Participation still requires actual organization
food, sufficient reserves, and possible sanctions. Contest technology, guard
purchase, concession, capture and transition funding remain unchanged. A person
may abstain, fail, pay without winning, or help install another exploitative
incumbent. It can resist losses caused by a matching exploiter: no outgroup
attacker prerequisite is imposed. Peer protection remains selective when the
matching control is selective; it is not automatically universal fairness.

## Inheritance, selection and audit

Newborn sources for `marker`, `recognition`, and `help` follow a two-boundary
parental-source chain. The marker source is sampled fairly from the two parents.
Each subsequent source switches to the other parent with the configured linked
recombination rate, or .5 under `unlinked`. Exploitation and resistance sample
parents independently. Independent mutation can flip every inherited locus.
Each birth records parents, per-locus sources, pre-mutation alleles, realized
crossovers, mutations, and resulting genome. Cultural copying never rewrites
these genotypes. Audited experimental introductions are explicit interventions;
per-person authoritative genotype records catch even equal-count unauthorized
allele swaps, including changes to stored dead-parent genotypes.

Each locus and allele obeys the exact event identity:

`current = initial + inherited_births + incoming_mutations - outgoing_mutations
           - deaths + incoming_interventions - outgoing_interventions`.

Deaths are counted once. The original physical, demographic, share, loan, escrow,
and biological ledgers continue to run. New costs have exact outflow counters.

The new Price decomposition wraps the **whole** inherited tick. Individual
fitness weights are survival plus one-half realized newborn parenthood, grouped
by **start-of-tick** location. Selection splits into within/between components;
transmission splits into parental sampling/recombination and mutation. Empty or
extinct populations have explicit undefined values rather than fake frequencies.
An exact accounting residual is not a causal evolutionary explanation or proof
of group adaptation. Politics does not add post-accounting deaths or offspring.

`introduce_social_trait` supports rare-versus-neutral paired interventions.
`_social_origin_markers` follows the selected parental source at the introduced
locus; the origin label can remain after allele mutation. Origin frequency, focal
allele frequency, original focal-group marker frequency (with an observed local
population denominator), total offspring, matured offspring and survival are separate
outcomes, not interchangeable fitness definitions or pedigree shares.

## Reports and interpretation

Reports include `initial_social_trait_hash`, initial/current genomes and counts,
`social_trait_ledger`, birth/death/intervention events, `social_events`, per-tick
`social_trajectories`, `social_selection_decomposition`, and introduction outcomes
and trajectories. Old reports retain their historical fields.

`individual_aid_food` and `individual_stolen_food` count **all actual aid/theft
through the enabled channel**, including inherited influences. They do not
attribute every unit to the new gene. Use matched interventions to estimate a
model-specific causal difference. State food counters describe only the new
state proposals; old political extraction is still separately measured.

Mechanism tests verify implementation contracts, not empirical human genetics.
Read `SOCIAL_GENETICS_INFERENCE_LIMITS.md` and the frozen experiment design before
interpreting aggregate runs. No desired winner, universal stability result,
clinical classification or real-government ranking follows from this model.
