# Noisy policy monitoring with public forgiveness

The opt-in `institutional_lab.policy_forgiving_signal` module removes permanent
punishment from the [public-alarm model](POLICY_PUBLIC_SIGNAL.md) by adding an
explicit action-independent recovery coin. It retains every pure target paired
with every pure stage-Nash punishment, exact owner-specific discount domains,
their common-discount intersection, and conditional public-state accounting.
It selects no plan, patience, monitoring quality or recovery rate.

This is a mathematical analysis of a stipulated repeated **reset episode** game,
not empirical institutional evidence, a new Lean theorem, or persistent resident
or fiscal dynamics. The original bilateral, repeated and absorbing-alarm modules
remain unchanged.

## Timing and credibility

The same two owners have bounded, fixed cardinal episode payoffs and geometric
discounts in `[0,1)`. The initial public state is target. Each episode:

1. Both owners choose actions simultaneously and receive that episode's payoffs.
2. In target, a shared public alarm is drawn with fixed probability `q(profile)`
   conditional on actual actions. An alarm changes the **next** episode to
   punishment. Otherwise the next state remains target.
3. In punishment, a separate shared public coin changes the next episode to
   target with probability `kappa`. The coin is independent of actual actions;
   all other signals in punishment are ignored.

This repeats after every recovery. The signal map and kappa stay fixed across
all plans; they are not retuned for each target. Draws are conditionally
independent of past history, with no private payoff-relevant state, signal cost
or strategic monitoring manipulation. The public recovery coin is assumed, not
an endogenous pardoning decision or an implemented institutional mechanism.

Because deviating in punishment cannot change its recovery probability, its
prescribed action profile must still be pure stage Nash. Calling a punishment
short does not make an otherwise noncredible punishment credible. At kappa=1,
exactly one punishment episode occurs before return, including its payoff.
At kappa=0 this is precisely the existing absorbing-alarm strategy family.

Owners/public history persist. In the bilateral bridge, residents' origins,
resources, admission slots and all other inputs reset exogenously every episode.
Existing future net PV is a stipulated cardinal episode score, not repeated
receipts or revaluation of the same continuing assets. Residents retain the
original within-episode movement rule and observe policies; only public signals
switch the inter-episode state. They are not new strategic repeated-game players.

## Exact incentive domains

For one owner, write c for target payoff, d for its unilateral-deviation payoff
against the other's target action, and p for punishment payoff. Let q be the
alarm probability at target and r the alarm probability after its deviation.
The two Bellman equations are

`V_T = c + delta * ((1-q)*V_T + q*V_P)`

`V_P = p + delta * (kappa*V_T + (1-kappa)*V_P)`.

Subtracting gives

`V_T - V_P = (c-p) / (1 - delta*(1-q-kappa))`.

Since q and kappa are in `[0,1]`, `1-q-kappa` is in `[-1,1]` and the denominator
is strictly positive for all allowed discounts. The target one-shot incentive
is `c-d + delta*(r-q)*(V_T-V_P) >= 0`, equivalently

`(c-d) + delta * (-(1-q-kappa)*(c-d) + (r-q)*(c-p)) >= 0`.

The exact affine inequality is solved over `[0,1)`. Weak equality is allowed,
discount one is excluded. Empty sets, full sets, lower bounds, upper bounds and
singleton zero are retained. Individual domains can be nonempty while their
common-discount intersection is empty. With an uninformative target alarm
(`r=q` for both owners), only stage-Nash targets can be supported.

Together with pure stage-Nash punishment, these conditions are necessary and
sufficient for sequential optimality within this public-strategy family, by
the one-shot deviation principle for bounded discounted games. They characterize
**perfect public equilibria within this family**, not all repeated equilibria.
No pure stage Nash leaves this family empty, not the whole repeated equilibrium
set. Deterministic multi-episode punishments, mixed punishments, strategic pardons
and renegotiation-proofness are not solved. The derivation is not a Lean proof.

Greater recovery does not have a universal directional effect. For c>d its
contribution to the slope is positive; for c<d it is negative. In the latter
case the target requires discipline against an immediate temptation, and quicker
recovery weakens that discipline. Payoff meanings and resident outcomes must be
inspected before describing a target as desirable.

## Public-state spells and long-run shares

Under prescribed obedience the transition matrix in target, punishment order is

`[[1-q, q], [kappa, 1-kappa]]`.

A target spell, counting its entry episode and the alarm-emitting episode, has
mean `1/q` if q>0, otherwise infinity. A punishment spell **conditional on entry**
has mean `1/kappa` if kappa>0, otherwise infinity. Spell exit eventually occurs
with probability one for a positive exit rate. Positive recovery gives a finite
expected punishment length, not a deterministic upper bound unless kappa=1.
These conditional spell values are retained even when that state is unreachable
from the initial target or the plan's incentives are infeasible.

If q+kappa>0, the unique stationary shares are

`target = kappa / (q+kappa)` and `punishment = q / (q+kappa)`.

They are also the almost-sure long-run episode time averages and limits of
expected Cesaro averages starting in target. If q=kappa=0, both states are
absorbing, stationary distributions are nonunique, and starting in target gives
shares `(1,0)`. If q=kappa=1, states alternate deterministically: time averages
are `(1/2,1/2)`, but the episode-by-episode distribution does **not** converge.
The report distinguishes this periodic corner. When both rates are positive,
both states recur almost surely under obedience.

These are public-state shares, not always distinct policy spells: target and
punishment can prescribe identical actions. They are conditional accounting,
not predictions that an infeasible plan is obeyed, empirical regime durations,
or resident population trajectories.

## Constructed institutional competition result

The unchanged valuable-incoming-residents example has unique one-period
restraint RR. Target extraction XX pays each ruler 7; unilateral restraint pays
8; RR punishment pays 4. Each resident separately gets episode utility 0 at XX
and 4 at RR. With target false alarm q=1/10 and deviation alarm r=4/5,

`-1 + delta * (3-kappa) >= 0`.

- Absorbing punishment (kappa=0) requires discount at least 1/3. False alarms
  eventually end target extraction; its long-run share is zero under obedience.
- Mean five-episode punishment (kappa=1/5) raises the threshold to 5/14. Target
  spells average 10 episodes, punishment spells average 5, and the long-run
  target share is 2/3. Each resident's own average episode utility is 4/3.
- One-episode punishment (kappa=1) raises the threshold to 1/2. The target share
  is 10/11 and each resident's average episode utility is 4/11.

Thus recovery can make collusive extraction harder to sustain while increasing
its long-run frequency **conditional on a sufficiently patient pair obeying**.
It is not automatically a resident improvement. These separate resident
quantities are not an interpersonal welfare sum or discounted lifetime utility.
They are illustrative conditional possibilities, not calibrated rates,
prevalence estimates, political recommendations or causal rankings.

For the conventional payoff game RR=(3,3), RX=(0,5), XR=(5,0), XX=(1,1), perfect
monitoring of target RR yields thresholds 1/2 at kappa=0 and 3/5 at kappa=1/3;
kappa=1 cannot support RR at any discount below one. The feasible direction
therefore depends on the stipulated payoff gap and signal technology.

## API and reproducibility

`solve_forgiving_signal_policy_game(payoffs, *, alarm_probabilities, recovery_probability)`
requires exact RR, RX, XR, XX dictionaries, two owner payoffs per profile,
probabilities in `[0,1]`, and signed Python integers or `Fraction` values.
Floats, booleans and numeric strings are rejected. Inputs, intermediate
arithmetic, state shares and interval boundaries have an 8,192-bit numerator
and denominator budget; excess fails closed with `ValueError`. Normalized input
order is irrelevant and caller inputs are not mutated.

The report includes all normalized inputs and their digest, every pure-Nash
punishment and target/punishment plan, exact constraints, owner/common discount
domains, and `state_accounting_under_obedience`. The digest identifies input
content, not authentication, executable identity or prospective registration.

`evaluate_bilateral_forgiving_signal_competition(...)` accepts the existing
bilateral arguments plus the alarm map and recovery probability. It preserves
the original `continuation` exactly and attaches `forgiving_signal_game` and
`plan_resident_accounts`. Each labeled resident retains its own target-minus-
punishment utility and long-run mean episode utility under obedience. There is
no interpersonal aggregation, resident discounting, persistent person identity
across episodes, new empirical source, default change or evidence refresh.

Reproduce the three retained example scenarios into a fresh path:

```sh
python3 -m validation.policy_forgiving_signal.run_checks --output runs/forgiving-policy.json
python3 -m unittest discover -s tests -p 'test_policy_forgiving_signal*.py' -v
```

The runner refuses existing output files and resolved paths under empirical or
historical input trees, including symlink aliases. The report labels the
examples synthetic; all four target/pure-Nash punishment plans are retained in
each scenario. Repository regression checks, independent exact Bellman checks
and existing Lean checks verify software/formal scope, not empirical truth of
the institutional mechanism.
