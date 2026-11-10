# Repeated policy plans with noisy public monitoring

The opt-in `institutional_lab.policy_public_signal` module replaces perfect
triggering with a stipulated public binary alarm. It reports exact patience
ranges for every pure target and every absorbing pure stage-Nash punishment.
False alarms can trigger reversion even when both rulers obey; a deviation can
fail to trigger it. This is a separate restricted public-strategy analysis,
not a change to the [perfect-monitoring solver](POLICY_REPEATED_GAME.md).

The [bilateral continuation](BILATERAL_POLICY_COMPETITION.md) is unchanged. Owners
and public history persist, but resident cohorts, locations, resources, quotas
and financial inputs reset exogenously before each episode. The owner's existing
future net PV is treated as a stipulated cardinal episode score, not repeated
cash receipts from the same continuing assets. Inter-episode patience is distinct
from discounting already included in that score. This is **not a persistent
resident-stock or fiscal model**, empirical calibration or a new Lean proof.

## Signal and strategy assumptions

The same two owners choose R or X simultaneously each episode and maximize
expected geometrically discounted bounded utilities, with possibly different
fixed discounts `0 <= delta_i < 1`. After actions, everyone receives the same
public binary alarm. A fixed map gives `q(profile)`, the probability of an alarm
conditional on the actual action profile. The draws are conditionally independent
of prior history. There is no persistent hidden state, private payoff shock,
signal cost or strategic control of the monitoring process.

A plan begins in the target state and plays its target profile until the first
alarm. That alarm switches the **next** episode to punishment. Punishment is
absorbing and ignores later alarms and deviations. The prescribed punishment
must be a pure stage Nash profile, so neither ruler can gain by deviating there.
The rule is fixed across all candidate plans; what counts as a false alarm
therefore depends on the target being examined. Signal probabilities are not
silently retuned for each plan.

Only the common alarm changes the prescribed state. Actions need not be public;
when bilateral resident movement reveals policies or outcomes, the rule still
ignores that information for switching. Residents keep the original within-episode
continuation, including observing policies. They are not new strategic players in
the repeated game. No agreement process, independent enforcer, monitoring
technology, equilibrium selection or renegotiation-proofness is established.

## Bellman values and exact discount domains

For an owner, let c be target payoff, d its unilateral-deviation payoff against
the other's target action, and p its punishment payoff. Let q be the target's
alarm probability and r the unilateral deviation's alarm probability. Starting
in punishment and target respectively, the continuation values obey

`V_P = p / (1 - delta)`

`V_T = c + delta * ((1 - q) * V_T + q * V_P)`.

Therefore

`V_T - V_P = (c - p) / (1 - delta + delta * q)`.

A one-episode deviation followed by the prescribed strategy has value

`d + delta * ((1 - r) * V_T + r * V_P)`.

The target incentive is

`(c - d) + delta * (r - q) * (V_T - V_P) >= 0`.

The denominator `1 - delta + delta * q` is strictly positive for every permitted
discount, including q=0. Multiplying through gives a linear inequality:

`(c - d) + delta * (-(1 - q) * (c - d) + (r - q) * (c - p)) >= 0`.

The code solves this exactly on `[0,1)`, retaining lower bounds, upper bounds,
full domains, singleton zero and empty cases. Equality is permitted, discount one
is excluded. Both owner-specific domains and their common-discount intersection
are returned; heterogeneous feasibility need not imply common-discount feasibility.

For the specified bounded discounted reset game, pure stage-Nash punishment plus
these target-state one-shot incentives are necessary and sufficient for this
public strategy profile to be sequentially optimal after every public history.
The one-shot deviation principle gives the corresponding **perfect public
equilibrium within this family**. This mathematical derivation is not a Lean
proof. It does not enumerate every perfect public equilibrium, private strategy,
mixed punishment or repeated-game equilibrium. If no pure stage Nash exists,
this family is empty, not the entire equilibrium set.

For a given target, setting its q to zero and its unilateral deviations' alarm
probabilities to one recovers the existing perfect-trigger incentive domains.
A single fixed signal map generally cannot perfectly flag deviations from every
possible target at once. If the signal is uninformative (`r = q` for every action),
only stage-Nash targets can be supported, regardless of patience or punishment.
Owner-specific positive payoff rescaling and translation preserve the domains.

## Obedient target-state duration is not permanent target play

Under prescribed obedience, the probability of remaining in the target state
after n completed episodes is `(1 - q) ** n`. If q>0, an alarm eventually occurs
with probability one, and the expected number of target-state episodes, including
the initial episode and the episode that emits the alarm, is `1/q`. If q=0,
that expectation is infinite and the eventual alarm probability is zero.

The report includes this law and exact mean for **every** plan, including plans
whose incentives are infeasible. It is conditional strategy accounting, not a
prediction that an infeasible plan will be obeyed. It counts public-state episodes,
not necessarily distinct policy spells: target and punishment can prescribe the
same actions. Sustainable incentives with q>0 do not imply the target actions
persist forever on realized paths.

## Conditional competition example

In the unchanged **valuable incoming residents** example, restraint RR is the
unique pure stage Nash profile. Joint extraction XX gives each owner 7, a
unilateral switch to restraint gives 8, and punishment RR gives 4. Each resident's
own episode utility is 0 under XX versus 4 under RR.

For target XX with RR punishment, let f be the alarm probability under XX and
r the alarm probability when either ruler deviates. Its incentive becomes

`-1 + delta * (1 + 3*r - 4*f) >= 0`.

- With f=0 and r=1, each owner's threshold is 1/4, matching perfect monitoring.
- With f=1/10 and r=4/5, it rises to 1/3. Obedient target-state duration averages
  10 episodes before almost-sure reversion to restraint.
- With f=3/10 and r=2/5, no discount below one works, even though a deviation is
  more likely to produce an alarm than obedience.
- An uninformative alarm cannot support this extraction target.

Thus the earlier conditional collusion result depends on the quality and false
alarm rate of monitoring. Even an informative signal need not support collusion.
These rates are deliberately stipulated examples, not estimates, prevalence
claims, welfare rankings or causal evidence about political institutions. The
report retains every target/punishment pair rather than selecting extraction.

## API and reproducibility

`solve_public_signal_policy_game(payoffs, *, alarm_probabilities)` requires two
exact dictionaries with RR, RX, XR, XX keys. Each payoff is a two-element tuple
or list; each alarm probability is in `[0,1]`. All numeric inputs must be signed
Python integers or `Fraction` values. Floats, booleans and numeric strings are
rejected. Inputs, intermediate arithmetic and interval boundaries use an
8,192-bit numerator/denominator budget and fail closed with `ValueError` if it is
exceeded. Input ordering does not matter and inputs are not mutated.

The report retains normalized inputs, a joint input digest, every pure Nash
punishment and every plan. Each owner's constraint includes its unilateral
alternative, payoff values, deviation alarm probability, signal-probability change,
scaled slack intercept/slope and exact `discount_interval` (null if empty).
Intervals use exact strings and explicit closed/open endpoint flags. The input
digest identifies normalized content, not authentication, code identity or
prospective registration. No patience value or plan is selected.

`evaluate_bilateral_public_signal_competition(residents, *, admission_slots,
extraction_gains, alarm_probabilities, exposures=(1,1), policy_biases=(0,0))` returns
the unchanged `continuation`, new `public_signal_game`, and a list aligned with
its plans of each resident's own target-minus-punishment episode utility.
The utility differences are descriptive even for infeasible plans. They are not
resident lifetime discounted values or interpersonal welfare aggregates. The
limitations inside `continuation` describe the original one-period report.

```sh
python3 -m validation.policy_public_signal.run_checks --output runs/public-signal.json
python3 -m unittest tests.test_policy_public_signal tests.test_policy_public_signal_examples -v
```

The runner retains all six original bilateral examples under four clearly
stipulated monitoring maps, with the same map used for every plan in each case.
It refuses overwrites and empirical/historical output paths, including resolved
symlink aliases. No dependency, integrated-engine default, historical evidence,
source snapshot or forecast-packet implementation is changed.
