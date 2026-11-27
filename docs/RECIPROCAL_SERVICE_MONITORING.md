# A credible cutoff requires a monitor that distinguishes refusal from compliance

The [grace-period comparison](RECIPROCAL_SERVICE_GRACE.md) treats an initial
refusal as perfectly observed. This assay asks how errors change that comparison.
It holds costs, benefits and role draws fixed and gives no governance type a
different monitor by assumption.

## Model and result

Two hosts trade the donor and recipient roles using independent fair role draws
each period, with exactly one donor. The focal host is today's donor. Honoring
costs 3,800 resource units, and receiving yields 19,000 units in avoided overload.
There is no cash. While the pact is active, a flag occurs with probability
`f` after the donor honors and `s` after a refusal. A flag starts `T` **future**
periods with both service rights and duties still in force, then ends the
relationship. No further flag changes a countdown. In both paths all future
donors perform whenever service is due. This is a comparison of one initial
choice, not a repeated-game equilibrium claim.

Let `d` be the discount and `μ = (19000 − 3800)/2 = 7600` the per-host mean
payoff on a fresh role draw. Let `G = μ ∑[j=1..T] dʲ` be grace value measured
from the flag date. Future active value `V` solves
`V = μ + (1−f)dV + fG`; the `fG` term and reduced continuation both account
for false flags even when future donors comply. A flag forfeits
`dV − G = μ d^(T+1)/(1−d(1−f))`. Today's honor-minus-refusal gain is
`−3800 + (s−f)(dV−G)`.

At discount 1/2, immediate cutoff and a 20% false-flag rate:

| Refusal flag probability | Gain from honor (resource units) |
| --- | ---: |
| 79% | −190/3 |
| 80% | 0 |
| 81% | +190/3 |

Even perfect refusal detection cannot make honor strictly preferable when the
false-flag rate is at least 1/3. A one-period grace does not allow strict gain
at this discount and can tie only with a perfect monitor. Two or more periods
give strict loss. Perfect monitoring recovers the previous fair-reset result.
None of this extends directly to persistent or alternating roles, whose payoff
depends on the date at which service ends.

## Formal verification and evidence boundary

For exact probabilities `f=F/D`, `s=S/D` with `D>0`, the half-discount payoff
is `3800 × [2(S−F) − 2^T(D+F)] / [2^T(D+F)]`. Lean proves the denominator is
positive on the domain, and proves the immediate threshold, ceiling, and
grace classifications for the integer score. It does not formalize the
stochastic transition model or fit the rate parameters. Exact Python tests
check the algebraic bridge across a finite grid and separately propagate
probability mass and payoffs through 36 dates, bounding all omitted payoffs.

The [prior local agreement example](RECIPROCAL_SERVICE_GRACE.md) documents a
proposed withdrawal/notice clause, not a noisy sanction process. There is
no estimate here of real false flags, detection sensitivity, the horizon or
discount, or any effect of actual political institutions. Measuring `f` and
`s` would require a record that independently adjudicates both compliance
and refusal, including unflagged opportunities; a log of sanctions alone
cannot estimate them. This is a sensitivity test for the enforcement mechanism,
not evidence for or against neomonarchy as a regime.

The [corroboration follow-up](RECIPROCAL_CORROBORATION.md) shows what two
monitors’ individual accuracy rates can and cannot identify about a joint cutoff.
