# Opt-in duration-dependent labor-state propagation

For a measured check of whether a stipulated age mix reproduces the pooled CPS
table, see the [duration-calibration compatibility diagnostic](DURATION_CALIBRATION_DIAGNOSTIC.md).
It reports exact cell discrepancies and a same-table/different-survival witness.
It does not estimate ages or hazards from the aggregate flows.

`duration_labor` propagates exact joint mass over E/U/N and consecutive periods
in the current state. Same-state steps increment age; any state change resets
age to one. The initial state has age one explicitly, rather than silently
assuming the unknown elapsed-duration mix of survey respondents. Inputs supply
one matrix for each age 1..12, with horizons 0..12. The endpoint may have age13,
but no transition out of that age is needed within the supported horizon.

Every step retains state shares, state-age masses and uninterrupted initial-
state survival. Expected occupancy counts indices0..h-1. Homogeneous repeated
matrices exactly recover the preceding Markov spell diagnostic. Inputs use
128-bit normalized fractions and propagated masses have a 12,000-bit guard;
no simulation draws, population-sized loops or default model changes occur.

```
python -m empirical.v24.duration_labor --output /tmp/duration.json
python -m unittest discover -s tests -p test_duration_labor.py -v
```

The retained sensitivity uses the pooled 24-month source matrix for age one.
At ages>=2, each state's exit odds are multiplied by 1/2, 1 or 2, preserving
relative destinations conditional on exit. Absorbing/zero-stay states stay
well-defined. These multipliers are illustrative assumptions, not confidence
limits. Aggregate source rows are not age-one estimates: even the first-step
bridge is unvalidated. Later aggregate transitions need not match source rows.

For initial U, results after 12 transitions are:

| Later exit odds | Endpoint U | Uninterrupted U | U periods, indices0..11 |
| --- | ---: | ---: | ---: |
| Half | 1.824616% | 0.335053% | 2.409653 |
| Unchanged | 2.319268% | 0.011214% | 2.075293 |
| Double | 3.657015% | 0.000103% | 1.986011 |

All three share the same first-step state distribution. Higher exit odds reduce
uninterrupted U survival here, yet raise endpoint U membership because all
states' later hazards and return paths change. This illustrates why endpoint
shares, spell survival and accumulated occupancy are distinct outputs, not a
validated unemployment-duration response to policy.

Independent path enumeration checks age resets, survival and occupancy. Tests
also verify homogeneous reduction, absorbing/deterministic boundaries, guards,
first-step equality, report reproduction and CLI protection. No individual spell
data, elapsed-duration sampling correction, frailty, open-population mechanisms,
Lean theorem, causal institutional comparison or society validation is claimed.
The existing aggregate empirical fit and unfavorable forecast benchmarks remain
unchanged; this is a separate opt-in sensitivity mechanism.

## Prevalent initial spells

`prevalent_duration_labor(initial_state, initial_age_weights, age_matrices,
horizon)` is a separate opt-in generalization. The weight at zero-based index k is the
initial mass at consecutive age k+1 within the same E, U or N state. Supply up
to 12 weights, normalized and nonnegative, and up to 23 age-indexed transition
matrices, with at least `max_positive_initial_age + horizon - 1` matrices for a
positive horizon. At horizon zero no matrices are needed. Each state-age mass
is advanced exactly; the returned no-first-exit mass follows each starting age
separately, so a later return does not count as uninterrupted survival. The
existing age-one API and default models are unchanged.

For a small constructed example, let E be absorbing, U have a one-half chance
of remaining U at ages one and two, and a three-quarter chance at age three.
Starting at U age one versus age two gives identical first-step state shares,
but the two-step U shares are 1/4 and 3/8 respectively. These are model results
under stipulated matrices and ages, not empirical estimates. The model does
not infer the initial age mix, correct length-biased sampling, estimate hazards
from CPS aggregates, establish causal effects, or validate a whole society.
An independent path enumeration and the age-one reduction test check the new
implementation; no formal proof is claimed.

```
python -m unittest tests.test_prevalent_duration_labor -v
```

The prevalent model also reports `first_exit_history`: for each transition,
E/U/N destination masses for the **first** departure from the initial spell,
their cumulative totals, and the remaining uninterrupted mass. These partition
the stipulated initial mass exactly at each step. The initial-state destination
entry is always zero; later returns and repeat departures cannot be counted as
first exits. At horizon zero the first-exit history is empty. Destination masses
are unconditional probabilities under the supplied age mix and matrices, not
observed frequencies or causal estimates. No new formal proof or empirical spell
validation is asserted.

Each first-exit entry also gives `at_risk_mass` before that transition and
`conditional_destination_hazards`: the step's first-exit destination masses
divided by that pre-transition uninterrupted mass, in E/U/N order. The risk
set excludes those who exited and later returned. If no mass remains at risk,
the entire hazard vector is null (undefined), not zero. When mass is at risk,
zero means no transition to that destination. Hazard sums are the probability
of any first exit conditional on survival to the beginning of the step. A
changing survivor age mix can change these hazards even with fixed age-specific
matrices. These are exact model probabilities under stipulated inputs, not
empirically estimated hazards, confidence bounds, or formal proofs.

## First exits by fixed initial-age group

Each `first_exit_history` record also contains `initial_age_groups`, in the
same order as `initial_age_weights`, including zero-weight entries. A group's
`initial_age` is its consecutive spell age **at observation start**, not its
current age, demographic age, or first-destination entry time. `initial_mass`
is its fixed initial weight. These groups are separate from the
`first_destination_spell_cohorts` described below.

Each group reports:

- `pre_transition_risk_mass`: group mass still in its uninterrupted initial
  spell immediately before this step.
- `destination_mass`: that step's first departures by E/U/N destination.
- `conditional_destination_hazards`: destination mass divided by the group's
  pre-transition risk. The entire vector is null when risk is zero.
- `cumulative_destination_mass`: first departures by E/U/N destination from
  observation start through the current endpoint, counted only once.
- `conditional_cumulative_exit_incidence`: cumulative destination mass divided
  by the group's **fixed initial mass**, not its remaining risk.
- `uninterrupted_mass` and `conditional_survival`: surviving group mass at the
  endpoint and that mass divided by the fixed initial mass.

All masses are shares of the full unit initial population; they are not
renormalized within groups. Cumulative incidence and survival are null for a
zero-initial-mass group. A positive group with no risk remaining instead keeps
its defined cumulative incidence and has zero survival, although its hazards
are null. An absorbing positive group has zero hazards and zero incidence, not
null values. The initial-state destination is always zero. Returns and repeat
departures never replenish risk or add another first exit.

For every group, cumulative destination mass sums to initial mass minus
uninterrupted mass. For a positive group, conditional incidence sums to one
minus conditional survival; incidence cannot decrease. Group risks, exits,
cumulative exits, and survivors sum exactly to their existing pooled fields.
Pooled hazards weight group hazards by **current risk**, whereas pooled
cumulative incidence weights group incidence by **initial mass**. Simply
averaging hazards using initial weights generally gives the wrong answer.

For an exact constructed example, start in U with weights 1/4 at age one and
3/4 at age two. Let E and N be absorbing. U's E/U/N rows at ages one, two and
three are `(1/2, 1/2, 0)`, `(0, 3/4, 1/4)` and `(1/4, 1/4, 1/2)`.
At step two:

| Initial age | Initial mass | Risk before step | First exits on step, E/U/N | Cumulative exits, E/U/N | Conditional incidence, E/U/N | Conditional survival |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1/4 | 1/8 | (0, 0, 1/32) | (1/8, 0, 1/32) | (1/2, 0, 1/8) | 3/8 |
| 2 | 3/4 | 9/16 | (9/64, 0, 9/32) | (9/64, 0, 15/32) | (3/16, 0, 5/8) | 3/16 |

The pooled risk is 11/16, giving hazards `(9/44, 0, 5/11)`. The pooled
cumulative incidence is `(17/64, 0, 1/2)`. For E alone, an initial-weighted
average of the step-two hazards would be 3/16, not the correct 9/44. This
demonstrates the different conditioning populations without simulation error.

The implementation retains the original survivor recurrence and derives each
group's risk from its unique uninterrupted age `initial_age + step - 1`.
Zero-weight groups do not require additional transition matrices. No group
records exist at horizon zero, and all earlier outputs and input bounds are
preserved. Exact tests cover complete short paths from all E/U/N origins,
competing destinations, returns, depleted and absent groups, prefix consistency,
mixture scaling, and the maximum twelve initial ages and twelve transitions.

These are future first exits conditional on being observed in the initial
state at the stipulated age, not incidence over a complete spell from onset.
No pre-observation path, length-bias correction, censoring estimator, frailty,
calendar-time effect, or age-specific CPS estimate is inferred. The transition
law depends only on current state and current spell age, so changing other
groups' weights does not change a positive group's conditional probabilities.
This is exact model accounting under assumptions, not observed individual
durations, causal evidence, a new formal proof, or whole-society validation.

```
python -m unittest discover -s tests -p test_initial_age_first_exits.py -v
```

## First-exit destination and later endpoint

Each `first_exit_history` entry additionally reports `destination_endpoint_mass`,
a three-by-three table with first-exit destinations in E/U/N row order and the
current endpoint states in E/U/N column order. Its entry `(d, s)` is the joint
probability of first leaving the initial state for `d` by this step and being in
state `s` at this step. The first destination is never overwritten by a later
return or another departure. Initial spells that have not ended are excluded
from this table, and the initial-state destination row is always zero.

For every step, each row sums exactly to the corresponding
`cumulative_destination_mass`. Each column, plus the uninterrupted mass for the
initial-state column only, sums exactly to that step's `state_shares`.
`conditional_endpoint_shares_by_destination` divides each row by its cumulative
first-exit mass. Its conditioning event is **first exit to this destination by
the current step**, not first exit exactly at this step and not eventual exit
beyond the horizon. A row is null when that event has zero probability. Thus
even if the initial-spell risk set is exhausted and all subsequent hazards are
null, endpoint rows for destinations reached earlier can remain well-defined.
At horizon zero there are no first exits and `first_exit_history` stays empty.

The labelled propagation retains current state and age as well as the first
destination. Existing labelled mass takes one transition, then new first exits
are added in their destination at age one; they do not take a second transition
in that step. The same exact-arithmetic guards and horizon bounds apply. The
existing outputs and default models are unchanged; these fields are additive.

A constructed two-step example shows why the joint table adds information.
Start in U and exit at the first step to E or N with probability one-half each.
In one model, E and N are absorbing. In another, E and N swap at every step.
Both have the same first-exit destination masses and hazards, two-step endpoint
shares (one-half E, one-half N), and expected state occupancy. But among those whose first exit was
to E, the probability of endpoint E at step two is one in the first model and
zero in the second. Their joint tables distinguish these paths even though
those marginal summaries agree. Their state-age distributions can differ.

Endpoint E after a first exit to E does **not** imply uninterrupted employment:
the path U → E → N → U → E has the same first destination and final E state.
These conditional distributions also select people who exited by the chosen
horizon, so their changes across horizons are not causal effects or measures
of durable recovery. They are exact probabilities under the stipulated inputs,
not empirical estimates, completed-spell statistics, or a formal proof.

Tests compare the joint table and its conditional rows against complete short
paths for all three initial states. Additional checks cover competing exits,
returns and repeat departures, zero-mass rows, zero horizon, maximum supported
age and horizon, and exact mixture linearity of the unconditional joint masses.
Conditional rows use weights proportional to the cumulative exit mass, rather
than a naive average under the original initial-age weights.

## Uninterrupted first-destination spells

Each `first_exit_history` entry also reports
`uninterrupted_first_destination_mass`, in E/U/N order. Entry `d` is the
probability of first exiting the initial state to `d` by the current step and
then remaining in `d` without interruption through that step. The transition
into `d` starts its spell at age one. Existing destination spells take one
stay transition per later step; new first exits enter after that transition and
are not advanced twice. Leaving `d` permanently ends this event, even if the
path later returns. The initial-state entry is zero.

`conditional_uninterrupted_first_destination` divides each entry by the
corresponding `cumulative_destination_mass`. It is null for a destination with
no first exits by that step. Its conditioning population includes all first
exits to that destination *by the current step*, including newly arrived spells.
As this population changes, the conditional proportion need not decrease over
successive steps; it is not a fixed-entry-cohort survival curve. Each mass is
at most the corresponding diagonal of `destination_endpoint_mass`, which also
includes paths that left and returned. For example, in the deterministic path
U → E → N → U → E, the final first-destination E / endpoint E mass is one,
while uninterrupted first-destination E mass is zero.

These are probabilities in the stipulated duration model, not estimates of
observed job tenure, completed spell duration, causal effects, or formal proofs.
They apply to state spells, not necessarily to individual jobs. Exhaustive short
path tests cover all initial states, mixtures of initial ages, age-dependent
stay probabilities, competing exits, and returns. Horizon zero has no entries.

## Fixed-entry first-destination cohorts

`first_destination_spell_cohorts` separates the changing population above by
the step of first exit. At endpoint step `t`, each entry from step 1 through `t`
reports `entry_step`, `spell_age = t - entry_step + 1`, and E/U/N vectors for
`destination_mass`, `uninterrupted_mass`, and `conditional_survival`. Entry
mass is the original probability of the first exit to that destination on that
step. The conditional value divides uninterrupted mass by this fixed entry
mass, and is null when the entry mass is zero. On entry, it is one for a
positive cohort; later it cannot increase. Returning to the destination does
not revive an ended spell. The cohort masses sum to the corresponding aggregate
uninterrupted first-destination mass. Horizon zero produces no history entries.
Because the stipulated transition matrices vary by spell age, not calendar
entry time or prior history, equal-age cohorts in the same destination have
the same conditional survival. The model does not identify cohort heterogeneity.

This is an exact accounting of the stipulated model, not an empirical
survival estimate, a causal finding, or a formal proof. The durations concern
state spells, not necessarily jobs; the model assumes age-specific transition
matrices and does not infer them or the initial age mix from data.

## Competing exits from the first destination spell

The same history reports `first_destination_spell_risk_mass` in E/U/N order.
At step `t` it counts first-destination spells still uninterrupted immediately
before that transition. New first exits on step `t` enter after that transition
and are not at risk of ending until the next step. The 3-by-3
`first_destination_spell_exit_mass` table has rows for first destination and
columns for the next state; its diagonal is zero. A spell contributes only at
its first departure from its first destination, including a return to the initial
state. Later departures or returns cannot create another contribution.

`conditional_first_destination_spell_exit_hazards` divides each row by that
row's pre-transition risk. A zero-risk row is null, rather than a vector of
zeros. These aggregate hazards combine spells of different ages and can change
as the risk-set composition changes. They are not fixed-cohort hazards.
`cumulative_first_destination_spell_exit_mass` sums the exit tables through
the current step. For each first destination, its cumulative exit row sum
plus its uninterrupted mass equals the cumulative first-entry mass. Horizon
zero has no history entries.

These are exact probabilities under the stipulated age-specific matrices and
initial age mix. They are not observed job separations, empirical evidence,
causal effects, or formal proofs. A state spell can differ from a job spell.

## Competing exits by fixed entry cohort

Each `first_destination_spell_cohorts` record also reports the cohort's
`pre_transition_risk_mass` (E/U/N), `exit_mass` and `cumulative_exit_mass`
(tables with first-destination rows and next-state columns), and corresponding
`conditional_exit_hazards` and `conditional_cumulative_exit_incidence`.
New entries have zero pre-transition risk and cannot exit their destination
until the following step. Hazard rows divide the current exits by the
pre-transition risk; zero-risk rows are null. Cumulative-incidence rows
instead divide cumulative exits by the fixed destination entry mass; rows with
zero entrants are null. A nonempty cohort whose spells have all ended therefore
has null hazards but retains its cumulative incidence. The diagonal is zero.
For each cohort and first destination, cumulative competing-exit mass plus
uninterrupted mass equals entry mass. Summing cohort exits recovers the pooled
exit table. Returns never restart a first-destination spell.

This separates cohorts of different spell ages in the pooled hazard. Under this
model cohorts of the same destination and spell age share the same conditional
hazards, because the stipulated transition matrices depend only on state and
age. These values are exact outcomes of those assumptions, not observations,
causal estimates, or formal proofs; state spells are not necessarily job spells.

## Cumulative occupation-count distribution

Expected state-periods alone hide differences in cumulative exposure. The
separate opt-in API
`duration_occupancy_distribution(initial_state, initial_age_weights,
age_matrices, horizon)` in `institutional_lab.duration_occupancy` returns the
**joint distribution of the number of periods in E, U and N**. It uses the same
state, age-mixture, matrix and horizon inputs and bounds as
`prevalent_duration_labor`, with shared validation. The existing APIs, defaults
and outputs are unchanged; they do not run the extra count-state propagation.

For horizon h, counts include observation indices **0 through h-1**, including
the initial period and excluding endpoint h. They sum to h on every path. The
last transition affects `endpoint_shares`, not the counted periods. At horizon
zero, no matrices are needed and the law has unit mass on `(0, 0, 0)`. Initial
spell age can exceed one without adding any pre-observation periods to the
count. Leaving and returning to a state adds more cumulative periods; it does
not restart the count or restore an uninterrupted spell.

The output contains:

- `occupancy_distribution`: positive-mass records, each with `state_periods`
  (integer E/U/N counts) and exact `mass`. Records are sorted lexicographically
  by the count vector and their masses sum to one.
- `expected_state_periods`: the mean count for each state. These agree exactly
  with the existing prevalent-duration API's expected occupancy.
- `state_period_covariance`: the E/U/N-by-E/U/N covariance matrix of those
  counts. Diagonal entries are variances. Every row sums to zero because the
  total number of counted periods is fixed at h; off-diagonal entries can be
  negative. This is not a matrix of parameter-estimation errors.
- `probability_at_least_state_periods`: E/U/N rows, each of length h+1. Entry k
  is `P(count >= k)`, including probability one at k=0. Marginal tails are not
  independent events. The full joint law supports joint exposure questions.
- `endpoint_shares`: E/U/N state probabilities at index h. These match the
  existing model but do not identify the cumulative counts or their law.

Fractions are serialized as exact strings, as in the existing duration APIs.
Internally the recurrence retains current state, consecutive spell age and all
three cumulative counts. Each step counts the source state, then advances the
state and spell age. Equal internal states are merged, avoiding enumeration of
every complete path. The 12-transition and 12-initial-age bounds remain; inputs
retain their 128-bit fraction bound and propagated results a 12,000-bit guard.
Admissible input fractions can still produce a result above that guard,
especially for covariance, which involves products of means. In that case
the API raises `ValueError` rather than rounding or returning a partial law;
it does not guarantee a result for every combination of bounded inputs.

### Same mean, different exposure

This constructed example starts in U at age one and counts three periods.
In model A, the first transition has a one-half chance of U staying U and a
one-half chance of moving to absorbing E. U stays with certainty from age two
onward. The counted paths are `U,U,U` and `U,E,E`, each with probability one-half.
Model B instead alternates deterministically `U,E,U`. Both have expected E/U/N
counts `(1, 2, 0)`, but model A's U-count variance is 1 and its probability of
three U periods is one-half. Model B's variance and probability of three U
periods are zero. Their endpoint shares need not match.

```python
from fractions import Fraction as F
from institutional_lab.duration_occupancy import duration_occupancy_distribution

identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
first = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
result = duration_occupancy_distribution('U', (1,), (first, identity, identity), 3)
assert result['expected_state_periods'] == ['1', '2', '0']
assert result['state_period_covariance'][1][1] == '1'
assert result['probability_at_least_state_periods'][1][3] == '1/2'
```

The law also includes variation from the stipulated initial-age mixture. A
weighted average of separate age groups' variances generally omits variation
between their means and gives the wrong pooled variance. The implementation
mixes path masses first and then computes moments from the resulting law.

Independent complete-path tests check all three origins, varying spell-age
transitions, returns, initial-age mixtures, short horizons, every joint count,
moments and tails. Additional tests cover zero horizon, absorbing states,
deterministic cycles, trailing-zero ages, state relabelling, input guards and
the maximum twelve positive age weights over twelve transitions. Means and
endpoint shares are checked against the preceding duration model.

```sh
python -m unittest discover -s tests -p test_duration_occupancy.py -v
```

These are exact **single-person model probabilities**, not measured durations,
observed population count variability, sampling error, confidence intervals,
uncertainty in estimated parameters, causal estimates or formal proofs. The
law includes returns and is not a completed-spell duration distribution, a
number-of-separations distribution or a censoring correction. State periods
need not be job periods. No independence across people or calendar-time effects
are inferred, and neither the initial ages nor age-specific matrices are
identified by the aggregate CPS source. Existing empirical findings and their
unfavorable benchmarks remain unchanged.

## Occupation counts conditioned on endpoint state

The opt-in function `duration_endpoint_occupancy_distribution(initial_state,
initial_age_weights, age_matrices, horizon)` in
`institutional_lab.duration_occupancy` retains the **joint law of cumulative
E/U/N occupation counts and the state at endpoint h**. Separate count and
endpoint marginals do not identify this dependence. The original occupancy API
and its output schema remain unchanged. Both functions use the same bounded
inputs, exact path propagation and moment calculations.

This answers a model question such as: among paths ending in E, how many U
periods occurred in the preceding observation window? Counts still cover
indices **0 through h-1**, not endpoint h. Thus the last transition can change
the conditioning group without adding a counted period. A path can end in its
initial state after leaving and returning; the endpoint is not an uninterrupted
spell indicator or a first-exit destination.

The new output has schema `institutional-lab/duration-endpoint-occupancy/v1`:

- `joint_distribution`: positive-mass rows with `state_periods`,
  `endpoint_state` and `mass`. Rows sort by the E/U/N count vector, then by
  endpoint in E/U/N order. Their masses sum to one. Summing over endpoints
  recovers the original `occupancy_distribution`; summing over counts gives
  `endpoint_shares`.
- `endpoint_shares`: E/U/N endpoint probabilities, unchanged from the original
  occupancy and prevalent-duration models.
- `by_endpoint`: exactly three rows in E/U/N order, with `endpoint_state` and
  `endpoint_mass`. Each positive-mass row has
  `conditional_occupancy_distribution`, `conditional_expected_state_periods`,
  `conditional_state_period_covariance` and
  `conditional_probability_at_least_state_periods`, using the original count
  API's shapes and ordering. Conditional masses divide joint probabilities by
  that endpoint's probability and sum to one.

All four conditional fields are **null for a zero-probability endpoint**. A
zero vector would incorrectly imply a defined distribution. A positive endpoint
probability is retained exactly, however small. At horizon zero only the initial
state is possible, its count law is unit mass on `(0, 0, 0)`, and no matrices are
required. Fractions remain exact strings in JSON output.

Endpoint-weighted conditional laws, means and tails recover the unconditional
ones. For covariance, the weighted within-endpoint covariances must be combined
with covariance between the endpoint-specific means. Omitting that second term
can erase all exposure variability. The initial-age mixture is also reweighted
by endpoint conditioning: separate age-conditioned outputs cannot simply be
averaged using their original age weights.

### Same marginals, different endpoint-specific exposure

Consider two constructed models starting in U at age one over two transitions.
Both assign one-half probability to counted path `U,U` and one-half to `U,E`.
Both also have endpoint shares `(1/2, 1/2, 0)`. In model A, `U,U` ends in U and
`U,E` ends in E. In model B those endpoints are reversed. All outputs of the
original count API are identical, yet among paths ending in E, the U count is
one with certainty in model A and two with certainty in model B.

```python
from fractions import Fraction as F
from institutional_lab.duration_occupancy import (
    duration_endpoint_occupancy_distribution, duration_occupancy_distribution,
)

identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
stay = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
reverse = ((0, 1, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
args_a = ('U', (1,), (stay, identity), 2)
args_b = ('U', (1,), (reverse, exit_u), 2)
assert duration_occupancy_distribution(*args_a) == duration_occupancy_distribution(*args_b)
a = duration_endpoint_occupancy_distribution(*args_a)
b = duration_endpoint_occupancy_distribution(*args_b)
assert a['by_endpoint'][0]['conditional_expected_state_periods'] == ['1', '1', '0']
assert b['by_endpoint'][0]['conditional_expected_state_periods'] == ['0', '2', '0']
assert a['by_endpoint'][2]['conditional_occupancy_distribution'] is None
```

The implementation retains endpoint labels until after merging spell ages and
count states. Conditional probabilities and moments have the same 12,000-bit
guard as the original result. Normalization and second moments can exceed the
guard even with individually valid bounded inputs; a `ValueError` is raised
instead of rounding or returning partial conditional laws.

Tests compare every joint mass and conditional moment/tail with independent
complete-path enumeration, check recomposition including total covariance,
and cover all initial states, initial-age mixtures, returns, impossible and rare
endpoints, zero horizon, state relabelling, input/result guards and the maximum
twelve initial ages and twelve transitions.

```sh
python -m unittest discover -s tests -p 'test_duration*occupancy.py' -v
```

These are exact **stipulated single-person model probabilities**, not empirical
validation, population variability, sampling errors, parameter uncertainty or
formal proofs. Conditioning selects paths within the model; it does not establish
causal effects, infer observed age mixtures, or correct observational selection.
The transition matrices and initial spell ages remain assumed, state spells
need not be job spells, and all historical data and unfavorable empirical
benchmarks are unchanged.

## First passage to a cumulative occupation threshold

`duration_occupancy_first_passage(initial_state, initial_age_weights,
age_matrices, horizon, *, target_state, threshold)` in
`institutional_lab.duration_occupancy_first_passage` is a separate opt-in API
for **when** cumulative exposure first reaches a chosen number of periods.
It leaves the preceding APIs and their schemas unchanged. A fixed-horizon
occupation law, even jointly with endpoint membership, does not identify the
time at which a threshold is first reached.

For a target state S, define C(t) as the number of S periods at indices
**0 through t-1**, and T as the first observed-period count t at which
C(t) reaches the threshold. Thus T=1 can occur in the initial observed period,
not after one transition. The endpoint at index h is excluded. The initial
spell age affects transition probabilities, but its pre-observation periods
do not count toward the threshold. Departures and returns do not reset the
cumulative count. This is not a first-exit time or an uninterrupted spell length.

Inputs have the same exact-rational and size bounds as the prevalent model:
up to 12 initial age weights, horizon 0..12, and at most 23 age matrices.
`target_state` is E, U or N; `threshold` is an integer from 1 through 12
(not a Boolean or a float). A threshold above the horizon is allowed and
cannot be reached within that window. The shared matrix-validation contract
still requires `max_positive_initial_age + horizon - 1` matrices at a positive
horizon, and validates even matrices not used by surviving paths. Only h-1
transitions affect this API's counted periods; no transition after the final
observation is performed. At horizon zero no matrices are required.

The schema is `institutional-lab/duration-occupancy-first-passage/v1`:

- `first_passage_history` has one row for each `observed_periods` t=1..h.
  `at_risk_mass` is P(T>=t), before counting index t-1;
  `first_hit_mass` is P(T=t); `cumulative_hit_mass` is P(T<=t);
  and `not_yet_hit_mass` is P(T>t). Hit paths leave the risk set permanently.
- `conditional_hit_hazard` in each row is `first_hit_mass / at_risk_mass`.
  It is null if the risk set is empty, not zero. Initial-age groups must be
  pooled by their surviving masses; averaging their hazards with the original
  age weights generally gives the wrong hazard.
- `hit_by_horizon_mass` is P(T<=h), and `right_censored_mass` is P(T>h).
  They sum to one. The latter means **not reached within this window**, not
  never reached. No outcome beyond the finite supplied horizon is inferred.
- `restricted_expected_observed_periods` is E[min(T,h)], the sum of the h
  at-risk masses. Equivalently it is the sum of t times P(T=t) over t=1..h,
  plus h times the right-censored mass. It is not the unrestricted mean T.
- `conditional_expected_hit_periods` is E[T | T<=h], the mean only among
  paths reaching the threshold inside the window. It is null if no path hits.
  It generally differs from the restricted mean and cannot stand in for it.

At horizon zero the history is empty, hit mass and restricted mean are zero,
censored mass is one, and the conditional mean is null. All probabilities and
means serialize as exact fraction strings, including rare positive masses.
The implementation propagates only not-yet-hit `(state, spell age, count)`
masses and absorbs first hits, rather than enumerating all paths or allowing
repeat hits. Propagated values, hazards and means use the same 12,000-bit
result guard; oversized exact results raise `ValueError` without rounding.

### Same final exposure, different timing

Two constructed deterministic models start in U at spell age two and count
four observed periods. Model A follows `U,U,E,U`, then ends in E. Model B
follows `U,E,U,U`, then also ends in E. Both have the same joint occupation
and endpoint law: three U periods, one E period, endpoint E. But the second U
period is accumulated at observed-period count two in A and three in B.

```python
from institutional_lab.duration_occupancy_first_passage import duration_occupancy_first_passage

# U and E alternate, so cumulative U exposure crosses two periods on return.
swap = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
result = duration_occupancy_first_passage(
    'U', (1,), (swap,) * 4, 4, target_state='U', threshold=2)
assert [r['first_hit_mass'] for r in result['first_passage_history']] == ['0', '0', '1', '0']
assert result['restricted_expected_observed_periods'] == '3'
assert result['right_censored_mass'] == '0'
assert result['first_passage_history'][-1]['conditional_hit_hazard'] is None
```

For each threshold k<=h, the hit-by-horizon probability equals the original
occupation API's marginal tail P(C(h)>=k). Prefix histories are unchanged when
the horizon is extended with sufficient matrices. Independent complete-path
tests check first-hit timing, hazards, censoring and both means across all
states, age mixtures and short horizons. Regression coverage also includes
returns, final-transition invariance, empty risk sets, rare positive hits,
input guards, state relabelling, input immutability and the maximum age/horizon
bounds. Existing outputs and historical data are preserved.

```sh
python -m unittest tests.test_duration_occupancy_first_passage -v
```

These are exact **stipulated single-person model outcomes**, not measured
exposure durations, observed population variability, sampling errors, parameter
uncertainty, empirical validation or a formal proof. Finite-window censoring
here is bookkeeping, not a correction for censoring in individual data.
Neither the age mix nor age-dependent hazards are identified by aggregate CPS
flows. No causal policy effect or extrapolated long-run waiting time is claimed.

## First-passage times conditioned on endpoint state

`duration_endpoint_occupancy_first_passage(initial_state, initial_age_weights,
age_matrices, horizon, *, target_state, threshold)` in
`institutional_lab.duration_endpoint_occupancy_first_passage` adds a separate
opt-in **joint first-hit time and endpoint law**. Its schema is
`institutional-lab/duration-endpoint-occupancy-first-passage/v1`. Existing APIs,
schemas, historical data and default models are unchanged.

The first-hit convention is the same as above: T=t means the target threshold
is first reached by counting indices **0 through t-1**. The conditioning event
is X_h=s, the state **at index horizon**, which is not a counted period. Even
when T=1, the path takes all h transitions. First-hit labels remain fixed through
later departures, returns and additional target-state periods. Absorbing hit
paths at their hit state would give the wrong endpoint law.

Inputs retain the existing bounds: horizon 0..12, threshold 1..12, up to twelve
initial age weights and twenty-three age-indexed matrices, exact integer or
Fraction entries with the shared 128-bit input guard. For positive horizon,
`max_positive_initial_age + horizon - 1` matrices are required; unlike the
unconditioned first-passage implementation, all h transitions can matter here.
Same-state transitions increment spell age and state changes reset it to one.
Elapsed pre-observation age never contributes to the occupation threshold.

### Output and conditioning contract

- `joint_distribution` contains positive-mass rows with `first_hit_periods`,
  `endpoint_state` and `mass`. An integer t labels P(T=t, X_h=s). A null
  `first_hit_periods` labels P(T>h, X_h=s), **not** a never-hit probability.
  Rows are ordered by t, then E/U/N, with right-censored rows last. Zero-mass
  rows are omitted. All joint masses sum to one.
- `endpoint_shares` is in E/U/N order. Summing joint masses over the hit-time
  labels, including the right-censored label, recovers each endpoint share.
- The five pooled fields `first_passage_history`, `hit_by_horizon_mass`,
  `right_censored_mass`, `restricted_expected_observed_periods`, and
  `conditional_expected_hit_periods` exactly recover the existing
  unconditioned first-passage API's corresponding outputs.
- `by_endpoint` always has three rows in E/U/N order, with `endpoint_state`
  and `endpoint_mass`. Each conditional law divides by **all** P(X_h=s),
  including paths that did not hit within the window. It is not conditioned
  on hits alone.
- `conditional_first_passage_history` uses the same row fields as the pooled
  history, but its masses are conditional probabilities given X_h=s. At t,
  `at_risk_mass` is P(T>=t | X_h=s), `first_hit_mass` is P(T=t | X_h=s),
  `cumulative_hit_mass` is P(T<=t | X_h=s), and `not_yet_hit_mass` is
  P(T>t | X_h=s). Its `conditional_hit_hazard` is
  P(T=t | T>=t, X_h=s), with null for an empty conditional risk set.
- `conditional_hit_by_horizon_mass` and `conditional_right_censored_mass`
  sum to one for a possible endpoint. `conditional_restricted_expected_observed_periods`
  is E[min(T,h) | X_h=s]. `conditional_expected_hit_periods` further conditions
  on T<=h, giving E[T | X_h=s, T<=h], and is null if there are no such hits.

For a zero-probability endpoint, **all five conditional fields are null**.
For a positive endpoint with no hits, the history remains defined, hit mass is
zero, right-censored mass is one, the restricted mean is h, and only the mean
among hits is null. At horizon zero, the initial state is the sole possible
endpoint, its conditional history is empty, censoring is one, restricted mean
is zero, and its mean among hits is null. No matrices are needed at h=0.

Endpoint-conditioned hazards use future information. They are not prospective
transition hazards and do not describe an intervention that sets the endpoint.
Unlike pooled first-passage histories, these conditional histories generally
are **not prefix-consistent when h changes**, because X_h=s is then a different
conditioning event. For example, let E be absorbing and U stay or enter E with
equal probability at every age. Starting U, threshold one E period, the
conditional probability of T=2 among E endpoints is 2/3 at h=2 but 4/7 at h=3.
The pooled T=2 probability is 1/2 at both horizons.

### Same first-passage and endpoint marginals, opposite association

Consider the two-transition models below. Both start in U and have probability
one-half of hitting one E period at T=2 and one-half of being right-censored.
Both end in E or U with probability one-half each. In model A, every hit path
ends E and every censored path ends U. In model B the association is reversed.
The separate first-passage and endpoint marginals cannot recover this difference.

```python
from fractions import Fraction as F
from institutional_lab.duration_endpoint_occupancy_first_passage import (
    duration_endpoint_occupancy_first_passage,
)

identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
stay = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
reverse = ((0, 1, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
a = duration_endpoint_occupancy_first_passage(
    'U', (1,), (stay, identity), 2, target_state='E', threshold=1)
b = duration_endpoint_occupancy_first_passage(
    'U', (1,), (reverse, exit_u), 2, target_state='E', threshold=1)
assert a['first_passage_history'] == b['first_passage_history']
assert a['endpoint_shares'] == b['endpoint_shares'] == ['1/2', '1/2', '0']
assert a['by_endpoint'][0]['conditional_hit_by_horizon_mass'] == '1'
assert b['by_endpoint'][0]['conditional_hit_by_horizon_mass'] == '0'
assert b['by_endpoint'][0]['conditional_right_censored_mass'] == '1'
assert b['by_endpoint'][2]['conditional_first_passage_history'] is None
```

The implementation propagates bounded `(state, spell age, capped count,
first-hit label)` mass, retaining transitions after hits instead of enumerating
all paths. The hit label becomes immutable when the threshold is reached;
counts then cap at the threshold because later counts cannot affect either
the recorded first hit or state/age transitions. Joint, conditional, hazard and
moment arithmetic uses the 12,000-bit result guard. Oversized exact results
raise `ValueError` rather than rounding or returning partial laws.

Independent complete-path tests check every joint mass, conditional history,
hazard, censoring probability and mean across all states, initial-age mixtures
and short horizons. Crosschecks recover the unconditioned first-passage and
prevalent-model endpoint marginals. For each possible endpoint, hit probability
also equals the endpoint-conditioned occupation tail P(C(h)>=k | X_h=s).
Additional tests cover post-hit transitions, returns, the last transition,
horizon zero, impossible and rare endpoints, positive endpoints without hits,
maximum ages/horizon/thresholds, state relabelling, and input validation and
immutability. Mixture joint masses are linear in initial-age weights, but
conditional laws reweight those ages by endpoint probability. Endpoint-weighted
restricted means recover the pooled restricted mean; means among hits instead
require weights proportional to the joint endpoint-and-hit mass.

```sh
python -m unittest tests.test_duration_endpoint_occupancy_first_passage -v
```

These are exact **stipulated single-person model laws**, not empirical duration
estimates, population count distributions, sampling errors, parameter
uncertainty, causal effects, empirical validation or formal proofs. Neither
initial-age mixtures nor age-specific hazards are estimated from aggregate
CPS flows. Right-censoring denotes only the finite model observation window;
it does not identify who will never hit, justify extrapolation beyond the
window, or correct observational censoring or selection. State spells need not
be job spells. Existing unfavorable empirical benchmarks remain unchanged.

## Joint first-passage times for two cumulative exposures

`duration_joint_occupancy_first_passage(initial_state, initial_age_weights,
age_matrices, horizon, *, target_states, thresholds)` in
`institutional_lab.duration_joint_occupancy_first_passage` is a separate opt-in
API. It gives the joint first-hit times of **two distinct states on the same
path**, rather than independent draws from the earlier marginal laws. Existing
APIs, schemas, empirical outputs, historical data and defaults are unchanged.
The new schema is `institutional-lab/duration-joint-occupancy-first-passage/v1`.

### Inputs, observation window and resource bounds

- `target_states` is a list or tuple of two distinct E/U/N strings. Its order
  specifies both coordinates in every paired output. `thresholds` is a list
  or tuple of two corresponding integers in 1..12. Booleans, floats and
  integer-valued Fractions are rejected as thresholds; a threshold above the
  horizon is valid and cannot be hit in that window.
- Each T_i=t first reaches its threshold in indices **0 through t-1**. The
  initial period counts, but the endpoint X_h and elapsed pre-observation age
  do not. Cumulative counts include returns and do not reset on state changes.
  Spell age still increments on stays and resets to one on moves.
- Horizon is an integer 0..12. The shared input contract accepts up to twelve
  initial age weights and twenty-three age matrices, with exact integer or
  Fraction entries and a 128-bit numerator/denominator input guard. At positive
  horizon it requires `max_positive_initial_age + horizon - 1` matrices and
  validates every supplied matrix, including ones not needed for counted paths.
  Only h-1 transitions affect these h observations; the last transition is not
  performed. At h=0 no matrices are required and both thresholds are censored.
- The implementation propagates `(state, spell age, capped counts, first-hit
  labels)` masses. After a threshold is hit its count caps and its hit label
  stays immutable, while state and age continue to evolve. The other threshold
  can then be reached, including on a return. Even after both hits, later
  observations cannot overwrite either first-hit label.
- For each target after t observations, there are at most t+1 reachable
  `(capped count, first-hit label)` combinations: a count below threshold with
  no hit, or the threshold count with one first-hit time. At the largest input
  bounds there are at most `3 * 23 * 13^2 = 11,661` propagation keys, before
  tighter path restrictions, and at most `(h+1)^2` joint output cells. This is
  bounded dynamic programming, not enumeration of the exponentially many paths.
- Propagated and aggregated masses, conditional probabilities, moments and
  association arithmetic use the 12,000-bit result guard. An oversized result
  raises `ValueError`; it is not rounded and no partial law is returned. Exact
  arithmetic does not imply all input-valid cases fit the result budget.

### Joint law, marginals and conditioning

- `joint_distribution` has positive-mass rows with `first_hit_periods=[T_1,T_2]`
  and exact `mass`. An integer t is a first-hit observed-period count, and a
  null entry means that coordinate has T_i>h. The two coordinates censor
  separately. `[null,null]` means neither threshold is hit **within this
  window**, not that neither can ever be hit. Joint masses sum to one.
  Rows sort lexicographically by the first then second coordinate, with null
  after integer hits. Distinct target states cannot first hit simultaneously
  in one counted period, so positive integer diagonal cells are impossible.
- `marginals`, in input target order, has `target_state`, `threshold` and the
  five summary fields of the single-threshold first-passage API. These fields
  exactly recover that API's output: history, hit and right-censored masses,
  restricted mean E[min(T_i,h)], and mean among hits E[T_i | T_i<=h].
  Histories condition only their hazard on having not hit earlier:
  P(T_i=t | T_i>=t). A zero risk set gives a null hazard; no hits give a null
  mean among hits. The marginal first-hit history is prefix-consistent as the
  horizon grows, and collapsing later joint hit labels to null recovers the
  earlier joint law.
- Each marginal also reports `conditional_hit_by_horizon_given_other_hit`:
  P(T_i<=h | T_j<=h). The denominator includes **all** paths on which the other
  threshold hits, even paths where this threshold does not. It is null if the
  other-hit event has zero probability, and zero when that event is possible
  but no path hits both. Conditioning on the other complete-window event is
  model-path selection, not a causal effect or prospective transition hazard.
- `hit_status_distribution` contains all four `[False,False]`, `[False,True]`,
  `[True,False]`, `[True,True]` rows with `hit_by_horizon` and `mass`, including
  zero-mass rows. `both_hit_by_horizon_mass` is the last cell. Each status
  probability also equals the corresponding joint occupation-count tail event.
- `both_hit_frechet_bounds` is `[max(0,p1+p2-1), min(p1,p2)]`, where p1 and p2
  are the marginal hit-by-horizon probabilities. It is the generic probability
  bound from the two marginals, not a claim that both extremes are attainable
  under the particular duration model. `hit_indicator_covariance` is the
  both-hit mass minus p1*p2. It is **not covariance of the two hit times** and
  zero does not imply their independence. For example, when both thresholds
  certainly hit, their indicator covariance is zero even if their times are
  perfectly dependent.

All probabilities, bounds and means are exact fraction strings. At h=0 the
joint law is `[null,null]` with mass one, histories are empty, hit probabilities
and restricted means are zero, both marginal censored probabilities are one,
and conditional fields with impossible conditioning events are null. There is
no unrestricted waiting-time mean, extrapolation or never-hit inference.

### Equal marginal timing and endpoint laws, opposite associations

Both constructed models below start in N with equal mass at initial ages one
and two, use h=3 and thresholds E1/U1, and end in E with certainty. In model A,
the counted paths are `N,E,U` and `N,N,N`, equally likely. In model B they are
`N,E,E` and `N,N,U`, equally likely. Thus both models have the same marginal E
hit time (2 or censored, equally likely) and U hit time (3 or censored, equally
likely), even after conditioning either marginal on the endpoint. But A hits
both thresholds with probability 1/2, while B never hits both in the window.
The marginal laws, including their endpoint extensions, cannot identify this
joint exposure association.

```python
from fractions import Fraction as F
from institutional_lab.duration_joint_occupancy_first_passage import (
    duration_joint_occupancy_first_passage,
)

identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
a1 = ((0, 1, 0), (1, 0, 0), (1, 0, 0))
b1 = ((1, 0, 0), (1, 0, 0), (1, 0, 0))
ne = ((1, 0, 0), (0, 1, 0), (1, 0, 0))
nu = ((1, 0, 0), (0, 1, 0), (0, 1, 0))
kwargs = dict(target_states=('E', 'U'), thresholds=(1, 1))
a = duration_joint_occupancy_first_passage(
    'N', (F(1, 2), F(1, 2)), (a1, identity, identity, ne), 3, **kwargs)
b = duration_joint_occupancy_first_passage(
    'N', (F(1, 2), F(1, 2)), (b1, identity, nu, ne), 3, **kwargs)
assert a['joint_distribution'] == [
    {'first_hit_periods': [2, 3], 'mass': '1/2'},
    {'first_hit_periods': [None, None], 'mass': '1/2'}]
assert b['joint_distribution'] == [
    {'first_hit_periods': [2, None], 'mass': '1/2'},
    {'first_hit_periods': [None, 3], 'mass': '1/2'}]
assert a['both_hit_by_horizon_mass'] == '1/2'
assert b['both_hit_by_horizon_mass'] == '0'
assert a['hit_indicator_covariance'] == '1/4'
assert b['hit_indicator_covariance'] == '-1/4'
```

Independent complete-path tests multiply all transition probabilities and
calculate both first hits from completed prefixes, rather than reusing the
production recurrence. They cover all starting states, target orders, age
mixtures and short horizons; all marginal history fields; the four joint
occupation-tail identities; returns and frozen first hits; h=0; unreachable
thresholds; final-transition invariance; rare exact conditional probabilities;
maximum bounds; input validation and immutability; target swapping and state
relabelling; and result-guard rejection under normal and optimized Python.

```sh
python -m unittest tests.test_duration_joint_occupancy_first_passage -v
python -O -m unittest tests.test_duration_joint_occupancy_first_passage -v
```

These are exact **stipulated single-person model probabilities**, not measured
joint waiting times, observed population variability, sampling errors,
parameter uncertainty, empirical validation or a formal proof. Aggregate CPS
flows do not identify the initial-age mixture or these age-specific transition
hazards. State spells need not be job spells. Conditional comparisons and
associations do not identify causal effects. Censoring only records the finite
model observation window and is not a correction for observational censoring
or selection. Existing unfavorable empirical benchmarks remain unchanged.
