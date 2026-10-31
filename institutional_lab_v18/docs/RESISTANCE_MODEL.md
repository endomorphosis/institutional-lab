# v0.8: Internal political resistance

## What this increment does—and does not claim

`ResistanceWorld` extends the complete v0.7 ecology. It adds real resource
extraction, differentiated treatment, culturally learned opposition, collective
action with free-riding incentives, paid security and concessions, and costly
political replacement. It does **not** presume that a monarchy loses, that a
successful revolt installs democracy, or that descendants genetically resist
any particular institutional arrangement.

There is **no new inherited resistance locus**. Founder opposition norms are
independently initialized on a dedicated random stream, without reading ancestry,
regime, ownership, or the v0.7 genome. Births receive the parents' average learned
norm, not their grievances. Horizontal discussion changes norms and grievances.
The preexisting v0.7 loci still affect the inherited ecology; they are not evidence
of genetic anti-domination. Its `verification` dimension remains contribution
checking, never an inferred fairness preference. The new political decisions do
not inspect any target genome.

This is a bounded, uncalibrated mechanism model, not a historical forecast,
ethnic ranking, equilibrium solution, or ESS certificate.

## API and compatibility

```python
from institutional_lab.resistance import ResistanceConfig, ResistanceWorld, run

config = ResistanceConfig(horizon=30, resistance_enabled=True)
report = run(seed=2, config=config)
```

Constructor and `run` accept the v0.7 `regimes`, `initial_override`, and
`trait_override` arguments. Existing v0.2–v0.7 entry points and defaults are not
changed. With `resistance_enabled=False`, inherited stocks, events, report fields,
and all five inherited RNG streams match `CoevolutionWorld` exactly (apart from
model/config/limit metadata and additional inert political reporting).

### New configuration

| Parameter | Default | Meaning |
|---|---:|---|
| `extraction_cap` | 2 | Maximum candidate per-adult levy, not a forced levy |
| `extraction_favoritism` | .5 | Discount for the incumbent's arbitrary social tag under the optional targeted schedule |
| `extraction_risk_weight` | 1.5 | Incumbent forecast penalty for extraction under expressed grievance |
| `grievance_learning` | .35 | Weight on observed own experience |
| `grievance_decay` | .1 | Per-tick prior grievance forgetting |
| `resistance_social_learning` | .2 | Horizontal norm and peer-grievance diffusion rate |
| `resistance_network_degree` | 4 | Maximum distinct resident contacts per adult |
| `resistance_cross_group` | .35 | Probability of seeking a contact in another local group; fallback if unavailable |
| `resistance_norm_weight` | 1 | Expressive participation value multiplier |
| `constitutional_voice_weight` | 1 | Separate preference for concrete franchise coverage; zero removes it |
| `resistance_benefit` | 8 | Grievance-scaled subjective aspiration, not measured eventual benefit |
| `resistance_cost` | 1 | Actual food consumed by each participant |
| `repression_cost` | 1 | Food service cost per contracted guard |
| `repression_fine` | 1 | Maximum surplus-only fine after a failed challenge |
| `security_wage` | 1 | Actual transfer to a contracted guard |
| `security_capacity` | 3 | Maximum available contracts, not guaranteed recruitment |
| `concession_budget` | 3 | Maximum candidate concession transfer |
| `transition_cost` | 2 | Actual food consumed only by an installed replacement |
| `capture_strength` | .5 | Food-based influence in the challengers' constitutional ballot |

Costs, caps, capacity and degree are nonnegative integers. Probabilities are in
`[0,1]`; other weights must be finite and nonnegative. Existing exit, scarcity,
identity alignment, genetic-expression, and institutional-copying settings remain
available. Zero voice weight is not the same as zero expressive participation
weight; zero social learning leaves direct experience and vertical culture intact.

## Order of events

Each tick first runs v0.7 conflict, production, governance, meals, reproduction,
death, migration, learning, and biological selection accounting. It then:

1. Synchronizes political cultural birth/death records and logs inherited changes.
2. Chooses and executes a levy using the current institution's electorate.
3. Samples a discussion network, updates grievance and opposition norms.
4. Evaluates feasible incumbent concessions or paid security.
5. Makes simultaneous costly participation decisions from counterfactual forecasts.
6. Resolves a contest, sanctions, and a funded constitutional transition if possible.
7. Records postpolitical stock/trajectory snapshots.

Political sanctions are **nonlethal**. They do not invalidate the completed Price
accounting. Politics changes food available for subsequent ticks; organizing has
an explicit food cost, not a second harvest/work-displacement charge. No finite
political time budget, imprisonment, clandestine cells, rival opposition slates,
professional army, violence mortality, or external revolutionary intervention is
modeled. Those remain open extensions rather than hidden assumptions.

## Extraction, treatment, and accounting

The endogenous policy menu contains zero extraction and every integer levy through
`extraction_cap`, with uniform and optionally favored-tag schedules. Every regime
has the same feasible menu. Its existing electorate chooses by weighted plurality:
resident adults, eligible adult shareholders, or the incumbent controller.

Payments come only from **nonelite adults' private food above a two-unit floor**.
The recipients are the local adult shareholders and controller. Payments and
receipts match exactly; no food appears through taxes, dividends, or capture.
This is extra private-store extraction, **not** a replacement for inherited public
production, ration allocation, or baseline executive diversion. The protected
floor limits the model's ability to represent severe coercive impoverishment.
Zero extra extraction does not imply zero inherited inequality or exploitation.
Tax collection itself assumes compliance and has no extra administrative cost;
security changes the later contest, not the feasibility of the initial levy.

The policy utility includes private receipts/payments, a declared grievance-linked
risk of lost rents, inherited doctrine solidarity, and a social-tag targeting
preference controlled by `extraction_favoritism`. A tag never supplies an innate
trait. Differential burden reports the additional charge relative to the favored
schedule, not a genetic difference or objectively established ethnic hierarchy.

All transfers are integer food. Organization, security service, and transition
costs enter `political_organization`, `political_repression`, and
`political_transition` outflows. Wages, concessions, fines, and levies are transfers.
The existing global biomass/food identity still holds exactly.

## Grievance and information

Own experienced grievance observation is the bounded sum of:

- `0.5 * actual levy paid`;
- `0.25 * differential selective burden`;
- `0.25 * unmet nutrition` for people old enough to have faced a meal;
- `0.5 * last political fine`.

Newborns are not assigned deprivation merely because they have not yet faced a
meal. The old grievance decays; direct experience is exponentially smoothed;
contacts then diffuse expressed grievance and learned opposition norms.
Concession food lowers its recipient's grievance by a declared `.25` per unit,
with a floor at zero. These response weights are hypotheses, not estimates.

**Information is asymmetric by assumption:** incumbents can observe a public
census of expressed grievance; residents extrapolate others' willingness from
sampled discussion contacts and previous participation. Expressed grievance is
not a genetically observable disposition. Networks are within a society and may
bridge local groups; cross-group settings alter contact opportunities, not
intergroup political worth. Contacts are resampled each tick, not persistent
friendship or organizational infrastructure.

## Collective action: the marginal incentive

For a focal non-incumbent adult, beliefs extrapolate a binomial number `K` of other
eligible supporters from contacts' prior joins and expressed grievances. The
incumbent and known paid guards cannot join; the focal actor is excluded from `K`.
The declared contest technology is

`P(success | k, guards, elites) = k² / [k² + (1 + 2 guards + .25 elites)²]`.

The fixed `1 + .25 elites` term is **institutional inertia**, not purchased force.
Only the additional guard term is funded. The ratio is computed stably for large
finite inputs. A zero-person coalition has zero success probability.

The actor's participation score is

`[E P(K+1) − E P(K)] * B + expressive − food_cost − expected_fine`,

where `B = resistance_benefit * grievance − 2 * current_tick_rent`, and
`expressive = resistance_norm_weight * learned_norm * grievance`.

This uses **marginal pivotality**, not the entire `P(win) * B`. Benefits from a
successful change accrue to abstainers too. The separate expressive payoff is
explicitly nonmaterial. Expected fines apply only with paid guards, are conditional
on failure, and cannot exceed the focal actor's available postorganization
surplus. Participation requires a strictly positive score **and** enough food to
pay without crossing the floor.

`B` is a subjective reform aspiration. The eventual regime can disappoint it;
there is no guaranteed real redistribution or liberation payoff. The binomial
independence and extrapolation assumptions are not rational-expectations forecasts.
The `free_riders` counter means solvent positive-aspiration abstainers, **not** an
identified motive, actual realized benefit, or evidence that abstention legitimizes
the incumbent. Risk and coordination failure can explain the same observation.

## Incumbent response and loyalty

The response menu is no action, affordable guard contracts, and affordable
concessions. It chooses the greatest positive declared rent-preservation value.
The controller spends private surplus; other incumbent elites contribute only
within a declared willingness budget based on current rents minus reform value.
This is limited coalition loyalty, not optimized donor bargaining.

Prospective guards compare wages against the **incremental** effect their service
has on reform success and any feasible foregone joining option. They can reject a
contract. Guard alternative value is not the full public reform benefit, avoiding
the same free-riding error corrected in challenger incentives. Paid guards cannot
also organize the challenge. Fines are surplus-only transfers to the incumbent
following failed contests, and only if guards were contracted. The base model's
older executive-diversion detection still uses its inherited accountability rule;
this extension does not relabel that rule as funded policing.

## Replacement is neither free nor necessarily democratic

A winning contest and an installed government are separate events. Transition
must be funded from the captured treasury and coalition surplus; an unfunded
transition is explicitly blocked. A funded winner chooses a successor and then
votes among **all three** procedures. Each challenger values its normalized
individual formal voice plus its learned norm times actual resident franchise
coverage. `constitutional_voice_weight=0` removes that broad-coverage preference.
Coverage is measured from the proposed electorate, not a name-based production
bonus; owner voting normalizes over eligible living adult shareholders, including
nonresident shareholders inherited from earlier layers.

Each challenger has influence `1 + capture_strength * private_surplus`.
A wealthy successor can secure concentrated control, while a broad coalition can
choose broader representation. Existing ownership shares remain conserved; the
model does not conjure redistribution or destroy existing property claims.

The conservative `elite_capture` indicator means **resource weighting overturns
the same coalition's equal-person ballot toward a narrower resident franchise**.
A hereditary destination alone is not counted as capture; old-elite retention is
reported separately. This indicator misses other real capture mechanisms.
Leader replacement, regime change, inherited institutional copying, retained
elites, and postreplacement extraction are distinct measurements. A newly installed
controller persists under ordinary controller selection, but can later die, be
removed by inherited governance, or be replaced again. Political changes do not
silently change the inherited institutional-imitation lineage identifier.

## Reports and validation

- `initial_political_hash` and founder norms establish matched initialization.
- `political_states` gives learned norms, grievances, and recent experience.
- `resistance_events` exposes levy alternatives/ballots, grievance learning,
  guard offers, actual responses, complete participation utilities, contests,
  replacement ballots/funding, and political birth/death records.
- `resistance_metrics` contains cumulative mechanism activations and resource flows.
- `resistance_trajectories` gives every society every tick, including population,
  adults, postpolitical private food, nutrition consumption/need, initial/current
  regime, controller, grievance/norm means, extraction, guards, participation,
  transitions, and capture. Extinction gives `null` means, not low grievance.
- Existing trace stock fields are refreshed after politics. Inherited event
  histories retain their original phase semantics.

Mechanism tests cover disabled parity, founder independence, transfer conservation,
meal floors, separate culture/experience, marginal pivotality and free riding,
funded security, feasible transition/capture, actual birth/death accounting,
postpolitical traces, and extinction semantics. Independent audit and semantics
checks supplement these tests. Passing them supports implementation consistency,
not empirical realism or any moral verdict on a real political system.
