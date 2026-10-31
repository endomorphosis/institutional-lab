# Resource-funded conflict ecology (v0.5)

## Status and model boundary

`institutional_lab.conflict.ConflictWorld` **extends the v0.4 `StressWorld`**, not
an independent payoff game. It retains its biomass renewal, production, governance,
private/public stores, monitoring, meals, birth and death accounting, abstract
allele transmission, ownership inheritance, migration and institutional copying.
Only one extension hook was added to the baseline: `_can_work(person)`, whose
v0.4 implementation still returns `person.hunger < 2`. Setting
`conflict_enabled=False` reproduces the original physical, demographic, governance,
allele and trace state exactly for the same seed and baseline parameters.

The new state describes synthetic social identities and material actions. It is
**not human racial genetics**, an empirical war model, a theorem that ingroup aid
requires outgroup hostility, or an evolutionary-stability certificate. Read
[the research boundary](CONFLICT_RESEARCH.md), [v0.4 assumptions](MULTILEVEL_STRESS.md),
and the separately recorded experiment results before interpreting comparisons.

## API and interventions

```python
from dataclasses import replace
from institutional_lab.conflict import ConflictConfig, ConflictWorld, run

config = ConflictConfig(environment='abundant', horizon=30,
                        defection_temptation=5, trace=True)
report = run(seed=0, config=config)
peace = run(seed=0, config=replace(config, theft_probability=0,
                                raid_probability=0, defense_investment=0))
```

All `StressConfig` fields remain available. Main additional fields:

| Field | Default | Meaning |
|---|---:|---|
| `conflict_enabled` | true | Enable conflict/social mechanisms; false is the exact v0.4 control |
| `interpersonal_enabled`, `raids_enabled` | true | Enable pairwise actions/signaling and territorial raids separately |
| `identity_alignment` | `crosscut` | Independent label permutations, or `aligned` axes |
| `ancestry_bias`, `ideology_bias`, `organization_bias` | .4, .3, .3 | Relative weights in social similarity |
| `ingroup_aid_bias`, `outgroup_hostility` | 1, 0 | Separate aid favoritism and hostile-target weighting |
| `aid_probability`, `aid_amount` | .35, 2 | Aid opportunity and maximum food transfer |
| `theft_probability`, `theft_amount` | .2, 6 | Theft opportunity and maximum loot |
| `theft_cost`, `theft_penalty` | 1, 1 | Attempt fee and failed-attempt restitution |
| `defense_investment`, `defense_effectiveness` | 1, 1 | Per-adult guard-food budget and strength per food |
| `raid_probability`, `raid_cost` | .35, 2 | Group raid opportunity and total party fee |
| `raid_loot_cap`, `raid_party_size` | 12, 3 | Maximum loot and active fighters per side |
| `casualty_probability`, `casualty_aversion` | .1, 2 | Combat risk coefficient and food-equivalent preference penalty |
| `verification_scope` | `badge_claims` | Check claimed badges only; optional `all_recipients` screens every aid recipient |
| `verification_probability`, `verification_accuracy` | .5, .9 | Probability of a check and its symmetric accuracy |
| `verification_cost`, `badge_cost` | 1, 1 | Food fees for a check and one-tick visible badge |
| `badge_spoof_probability` | .25 | Chance of claiming a badge without last-tick cooperation evidence |
| `ideology_learning`, `organization_learning` | .05, .05 | Separate probabilities of copying a better-fed peer's label |
| `cross_group_contact` | .25 | Chance of sampling contacts across the whole world rather than the local group |
| `harvest_participation_by_society` | (1,1,1) | Explicit site-specific production-participation intervention |
| `raid_probability_by_society`, `theft_probability_by_society` | `None` | Optional three-probability site overrides |

Probabilities and fees are validated. Tuples require three probabilities. There is
no automatic best-response optimizer, evolved aggression parameter, or fitted
coefficient hidden behind these settings. Baseline food/production choices matter:
for example temptation two can deplete surplus rapidly even with abundant biomass;
temptation five is a distinct productive-control intervention, not a renamed
abundance condition.

## Identities, behavioral policies and evidence

Each person has three separate label axes, each taking arbitrary values 0–3:

* **Ancestry:** the inherited neutral v0.4 tag, copied from one parent by the existing
  demographic rule. It is not the behavioral allele and it cannot confer strength,
  productivity or an inherent predatory policy.
* **Ideology:** a mutable label, initially independent of behavior. It has no modeled
  semantic doctrine. A child copies a parent's label independently of the allele.
* **Organization:** a separate mutable membership label, not the territorial site,
  polity, owner franchise or regime. Organizations have no independent assets,
  hierarchy or organizational reproduction in this version.

An aligned initialization sets ideology and organization equal to ancestry.
Crosscut initialization independently permutes the same ancestral label arrays.
Thus the treatments preserve each label's initial marginal counts and the entire
v0.4 physical state. They change overlap, not category abundance. Ideology and
organization may later copy different labels from a better-fed local adult using
snapshot label states. Ancestry stays fixed for existing people; migration carries
all labels, existing ownership and private food under the v0.4 rules.

For two people, affinity is the weighted fraction of equal label axes. Zero total
weight yields neutral affinity .5: that removes identity *differentiation*, but is
not identical to setting `ingroup_aid_bias=0`, which removes all favoritism penalties.
No identity variable modifies harvest or combat strength. Outgroup-hostility
weighting is separately configurable and is **zero by default**.

The inherited world's C/F/E/D cultural strategies still affect public production
and can copy better-fed peers. Here C and E have the same base aid factor, F scales
its aid by perceived reliability, and D has aid factor .15. Those mappings are
stipulated hypotheses. **Theft opportunities are not ordered by C/F/E/D**: the same
configured opportunity rate applies to every actor, subject to food and anticipated
returns. Group raiding likewise has no ancestry or ideology-specific policy.

## Tick sequence and labor

Each tick executes these phases:

1. Capable adults buy guard service from private food above a reserved two-unit meal.
2. If interpersonal mechanisms are enabled, adults acquire one-tick badges, then
   take randomized contact, aid and possible theft opportunities.
3. If raids are enabled, groups take raid opportunities in shuffled order. Costs,
   loot and adult combat deaths settle immediately.
4. Surviving attackers and selected active defenders forgo their production action.
   Optional site harvest restrictions exclude additional workers.
5. The inherited v0.4 tick executes: inheritance, biomass growth, production,
   monitoring, institutional copying, governance, family support, maintenance,
   aging/death, births, cultural learning, migration and extinction records.
6. New children receive social labels; ideology and organizational learning occur.
   Group resource/conflict trajectory rows are recorded if `trace=True`.

Conflict therefore precedes current-tick renewal and harvesting. Newborns appear
**after** conflict and first face it on the following tick. Only capable adults
fight directly; children can lose private food to theft/plunder or suffer subsequent
food shortages. The labor-displacement metric counts surviving combatants who
otherwise could work; dead combatants also cease production but are not counted a
second time as surviving displaced labor.

Guard service lasts one tick and may protect against several actions. Paying it
does not itself remove a production opportunity; food is its modeled effort cost.
A group can defend multiple attacks, but a person already involved in fighting
cannot subsequently join an offensive party that tick. This is a coarse labor
constraint, not a continuous-time combat scheduler.

## Pairwise aid, badges and theft

Aid samples needy contacts with weights increasing in public reputation and the
visible badge. It moves up to `aid_amount` existing food from surplus above the
donor's reserved meal toward a recipient's four-unit store. Its probability equals

`aid_probability × cultural_factor × (.25 + .75 × favoritism)`

where `favoritism = 1 − ingroup_aid_bias × (1 − affinity)`. There is no aid production
bonus and no new food. An actor that gives aid does not then steal in the same
interpersonal action opportunity.

A badge is a paid, **genetically unlinked and spoofable** social claim. Genuine evidence means the
person participated in last tick's public-production opportunity and chose its
cooperative action. It does not certify quantity delivered: exhausted biomass can
limit output. It also does not certify nonviolence or universal altruism. A person
can raid in one tick and contribute in another. Founders have no invented prior
proof; incapacity and displaced work expire prior proof to **unknown**, not observed
defection. Children do not buy badges.

Default `badge_claims` verification applies only to a recipient actually claiming
a badge. An unbadged recipient—including an unbadged child or incapacitated
person—is not screened and causes no verification fee. The optional
`all_recipients` scope instead screens every intended aid recipient. That is a
separate proof-of-contribution rationing intervention, not merely spoof detection,
and can exclude dependents and people without work opportunities.

Costly verification independently observes this last-tick cooperative-attempt
status with configurable symmetric error. It can reject genuine contributors or
accept known noncontributors. Checks of unknown evidence have separate accepted
and rejected counters; they are not counted as observed-noncontributor false
negatives. Lack of evidence is not a moral classification. A donor who cannot
finance a check continues using the fallible badge/reputation signal.

Behavioral reputation is a different mechanism: a **perfectly shared centralized
history** of observed aid (positive) and theft/raiding (negative), updated by the
EWMA `new = .75 × old + .25 × observation`, initially .5. It is not private belief,
noisy gossip, inferred intent or an empirical rating system. Badge trust can
exceed a person's poor reputation; verification is consequently a distinct
intervention rather than a duplicate name for reputation.

For theft, let `d` be the target's paid individual defense times its effectiveness:

* success probability `p = 1 / (2 + d)`;
* bounded loot `L = min(theft_amount, target_food)`;
* anticipated failure fine `F = min(theft_penalty, max(0, actor_food − theft_cost))`;
* material margin `pL − theft_cost − (1−p)F`.

Only a strictly positive margin and an affordable upfront fee permit an attempt.
A success transfers bounded loot. A failure transfers the actual affordable fine
from actor to target. Defense and the fee are food outflows; neither loot nor the
fine destroys food. Optional outgroup hostility weights *which* target is sampled,
not the food payoff or success probability.

## Conditional raids, losses and depletion

A group has an externally configured raid opportunity, not a permanent predator
identity. Up to `raid_party_size` available capable adults form a party. Potential
targets are populated groups in **other jurisdictions**. With `A` attackers,
`D = min(capable target adults, raid_party_size) + paid group guard strength`,
and `L = min(raid_loot_cap, target private food)`, the model uses:

* success probability `p = A / (A + D)`;
* expected attacker combat deaths `q × ((1−p) + .25p) × A`;
* choice margin `pL − raid_cost − expected_attacker_deaths × casualty_aversion`.

The attack fee is a total party fee, pooled from its members' private surplus. It
must be paid **upfront**; anticipated loot cannot finance an unaffordable attempt.
A group abstains if no target has positive margin. Positive-margin targets are
sampled in proportion to their margin, optionally weighted by outgroup hostility.
These are myopic loot-minus-fees/risk heuristics: **the choice margin omits forgone
production and downstream demographic losses**, even though those costs actually
occur in the world. It is not optimal expected net welfare or equilibrium choice.

Winning transfers bounded food from randomly ordered target residents and divides
it among the party. This is stolen stock, never newly generated output. On a win,
attackers face casualty probability `.25q` and active defenders `q`; on a loss,
attackers face `q` and active defenders `.25q`. Casualties are drawn independently.
At most `raid_party_size` defenders fight and lose a work opportunity; the rest
can still contribute paid guard strength. There are no innate combat bonuses.

Deaths update the **existing** society/group death counts and directional allele
death ledger. Remaining food goes to the deceased person's own jurisdiction bank.
Owner shares pass through the inherited estate rule. Food is not silently
annihilated by death. Successive raids can reduce a target's lootable stores,
making later raids unattractive; fewer workers and food losses can reduce its
future production and reproduction. Renewing biomass remains in the existing
resource system. No rule assumes cycles, coexistence, collapse, or a winner.

Public treasuries and biomass cannot be directly plundered in this version: raids
loot private food only. That may make public reserves relatively protected and is
an important boundary for institutional interpretation. No conquest, territorial
transfer, siege, weapons production, diplomacy, deterrence signaling, institutions'
war authorization vote, military command hierarchy, or long-run coalition planning
is modeled.

## Accounting, events and metrics

Every tick checks initial biomass/food plus cumulative renewable input against
current biomass/food plus **all** inherited and conflict outflows. Private stores,
treasuries and biomass are bounded; payments fail atomically if they cannot be
funded. Global and per-jurisdiction population identities and the v0.4 allele
identity are checked as well. Shares retain issuer-specific conservation.

The report keeps all v0.4 outputs and adds:

* `identities`, initial/final label marginals, and `initial_identity_hash`;
* `recent_public_contribution`: true/false/unknown attempt evidence;
* `conflict_metrics`: aid/theft/raid counts and food, guard spending, casualties,
  verification/error/unknown counts, badge counts, learning and labor displacement;
* `group_conflict`: own harvested output, incoming/outgoing loot and aid, attack
  and defense food costs, casualties, raids, target events and role changes;
* `conflict_events`: funded cost payers, aid, theft/fines, raid parties/defenders/
  victims/recipients, verification evidence, combat estates and label changes;
* `group_trajectories` when tracing: one row per tick/group, containing population,
  biomass, private food, realized per-tick harvest and cumulative conflict metrics.

Trajectory roles are `raider`, `target`, `both` or `peaceful`. Role switches count
changes between successive *nonpeaceful* roles, not every peaceful interruption.
These are retrospective action categories, not group genomes. Own production,
loot receipts, food fees, welfare, demographic descendants, institutional copying
and allele changes must be reported separately.

The inherited physical initialization hash ignores new label alignment and regime
assignment, while the separate identity hash records social initialization. The
conflict mechanisms use a separate seeded RNG, leaving v0.4's RNG unchanged when
disabled. Ablations consume different later conflict random draws: same-seed worlds
share initial conditions, **not guaranteed identical later shocks**. Detailed audit
events are diagnostic records, not a cryptographic replay/refinement certificate.

## Remaining scientific work

This extension supplies testable mechanisms and controlled interventions, not a
complete theory of intergroup conflict. Fixed attack opportunities and heuristic
choices must not be called learned equilibria. Next strategic extensions would
need explicit policy spaces, cultural/genetic transmission boundaries, counter-
policies, rare and clustered invasions, best-response/search diagnostics and longer
horizon sensitivity. Empirical calibration and policy conclusions require evidence
outside this synthetic model. The separate Lean statements prove only their
stated finite algebraic abstractions, not whole-program or whole-model ESS results.
