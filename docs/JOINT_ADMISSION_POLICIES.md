# From feasible allocations to a specified admission rule

The joint-admission certificate bounds what **could** be allocated. It does
not say which allocation a rule will produce. This addition compares two
explicit rules on the same resident/eligibility/capacity inputs: a supplied
fixed priority and a uniform random-priority lottery.

Run `python3 -m institutional_lab.joint_admission_examples` for
`validation/joint_admission_policy/report.json`. Four constructed comparisons
are retained. The certified frontier and all simulator dynamics remain unchanged.

## Rules, preferences and exact probabilities

Every resident applies once and has a strict ranking of all eligible
destinations. In the given resident order, each takes the first ranked
destination with an available slot; otherwise that resident is not admitted.
Earlier assignments are never rerouted. The fixed-priority order is an input,
not optimized for owner loss.

The random-priority rule draws uniformly from **all resident permutations**.
Enumeration is exact for at most8 residents (40,320 orders); no random seed,
sampling error or Monte Carlo estimate is involved. The empty population has
one empty order. This lottery is not uniform over feasible matchings, admitted
subsets or exit counts. Different orders may produce the same outcome.

The output records the joint count/loss distribution, one witnessing priority
and assignment for every such outcome, marginal admission probabilities,
expected count/loss, and probability of falling short of maximum cardinality.
Expected loss exactly reconciles with the sum of each resident's signed loss
times admission probability. Every rule-produced outcome is checked against
the certified extrema at its **own exact count**.

Strict preferences are supplied, not estimated utilities or incentive-compatible
reports. No strategic applications, withdrawal, destination-side ranking or
household complementarities are modeled.

## Feasible discipline can disappear under a rule

Consider a flexible resident with owner loss4, eligible for A or B but ranking
A first, and a resident with loss7 eligible only for A. Each destination has
one slot. Extraction gain is10.

The feasible maximum is two departures with loss11, so every maximum allocation
weakly disciplines the owner under the assumed payoff law. But fixed priority
with the flexible resident first gives A to that resident, strands the
restricted resident, and leaves B unused: count1, loss4. Extraction then gains
6 relative to restraint.

Random priority has two equally probable outcomes:
- flexible first: count1, loss4;
- restricted first: count2, loss11.

Expected count is1.5 and expected loss7.5. The expected extraction advantage is
2.5, despite maximum-count feasibility suggesting restraint. Half the orders
fall short of maximum cardinality. This is not a certificate error: the serial
rule produces a feasible but nonmaximum allocation.

Changing only the flexible resident's ranking to B then A removes that
bottleneck. Both orders now admit both residents, loss11, and restraint is
weakly optimal. Destination preferences therefore affect whether capacity is
realized, not merely how equally sized allocations distribute owner losses.

## Ex ante incentives are not every-draw guarantees

For signed losses+5 and-10 competing for one slot and gain3, fixed priority
favoring the +5 resident yields extraction advantage-2. Uniform priority instead
has expected loss-2.5 and extraction advantage+5.5. Capacity and exit count are
identical; priority changes the incentive conclusion.

For losses2 and10 competing for one slot with gain5, uniform priority has
expected loss6, so a risk-neutral owner prefers restraint **ex ante**.
Nevertheless half the orders produce loss2, for which extraction would be
preferred if the owner could condition on that order.

The expected threshold assumes the owner decides before observing the draw,
the draw is independent of the owner policy except through the stated departure
model, and all other owner payoffs are fixed. If priority is observed first,
conditional incentives apply instead. The report retains both the expected
threshold and probability of weak restraint across orders; they answer
different questions. These probabilities describe the stipulated lottery,
not a human population or statistical confidence.

## Why this is not silently connected to the simulator

The existing `household_migration.py` processes household requests, rotates
priority by tick and rechecks current funding, household membership, utility
advantage and destination admission. Earlier moves can change later feasible
requests. Its budgets, households and dynamic destination quotes are not
equivalent to fixed unit-demand edges and slots.

The existing two-resident `exit_admission.py` also has its own priority and
uniform-subset lottery semantics. Neither interface is changed or relabeled as
this random-order rule. A faithful simulator bridge would need time-specific
joint household constraints and incremental owner-loss accounting; assigning
static edges or an arbitrary loss number to migration events would overclaim.

This standalone comparison is therefore a clearly specified behavioral layer
over the certified static model, **not** an observation of actual simulator or
human departures. It makes the missing allocation rule explicit before an
empirical adapter is attempted.

## Verification and boundaries

Tests independently recurse over small random-order trees, compare joint
distributions and admission marginals, check priority/preferences and
information-timing counterexamples, input preservation/order invariance,
all40,320 orders at the supported limit, empty/invalid inputs and full report
reproduction. The underlying allocation certificate tests still pass.

Eligibility, simultaneous slots, signed additive owner losses, all-resident
applications and the policy-relative departure interpretation remain assumptions.
No priority rule is selected as empirically correct or normatively fair.
There is no causal institutional effect, welfare ranking, equilibrium result,
confidence interval or Lean refinement claim.

[Observation timing](ADMISSION_INFORMATION.md) now compares choosing before and
after the same exogenous priority draw, with Lean-checked finite weighted payoff
identities and an executable bridge to these four constructed examples.

[Actual integrated household admission audit](MIGRATION_ADMISSION_AUDIT.md)
now retains real ordered simulator requests and conditional phase-opening/current
quotes. It preserves the distinction between static feasible allocations and
funded, preference-screened household moves rather than asserting an equivalence.

[Bilateral stability](STABLE_EXIT_ADMISSION.md) adds destination-specific
preferences, which can rule out every maximum-count allocation even when
both departures are jointly feasible.
