# Individual cumulative utility risk under strategic admission

`institutional_lab.bilateral_joint_utility.analyze_bilateral_joint_utility`
solves the existing [two-resident admission game](BILATERAL_JOINT_RESIDENTS.md)
and retains the exact joint distribution of both residents' realized discounted
utilities and terminal physical state. The prior [terminal-state audit](BILATERAL_JOINT_DISTRIBUTION.md)
does not retain cumulative utility. Two histories can reach the same locations
and moving funds while having experienced different policies and payoffs.

This is an opt-in descriptive risk audit of **one selected equilibrium**. It
does not change strategies, utilities, equilibrium selectors, model defaults or
any empirical source. It does not impose interpersonal welfare weights, select
a fair institution, or estimate human well-being. Conditional payoff risk is
distinct from uncertainty about the model's unidentified parameters.

## API and exact probability contract

```python
from fractions import Fraction
from institutional_lab.bilateral_joint_utility import analyze_bilateral_joint_utility

report = analyze_bilateral_joint_utility(
    residents,
    horizon=2,
    admission_slots=(1, 1),
    extraction_gains=(1, 1),
    tail_mass=Fraction(1, 10),
)
```

The game inputs and horizon 0–4 follow the existing solver. The new `tail_mass`
argument defaults to 1/10 and must be an exact integer or `Fraction` in (0,1],
within the existing 128-bit input limit. Floats, booleans and strings fail. The
8,192-bit derived-arithmetic limit remains in force, including probabilities,
accumulated utilities, moments and tail averages. A failure raises rather than
returning a partially checked report. Input records and global RNG state are
unchanged. The public API solves from inputs, not a supplied saved report.

For resident i, a realized objective is the sum over elapsed t of
`resident_discount**t * current_resident_net_utility[i]`. The exponent starts at
zero: a zero discount still includes the first period and excludes subsequent
utility. Admitted moves incur their cost once in that period's utility, as in the
original solver. Rejections incur no moving cost. Negative utility is retained.

At each period, the forward distribution is keyed by both physical state and
the pair of accumulated objectives. Only identical keys merge. Each edge uses
the current mass times the owner-profile probability times the resident-profile
probability **conditional on that owner profile**. It does not multiply residents'
unconditional marginals. At most 16 action pairs per period give a conservative
upper bound of 65,536 distinct history leaves at horizon four; aggregation often
reduces the support greatly. This deliberately bounded audit is not a scalable
multi-household simulator.

## Outputs and lower-tail conventions

- `joint_terminal_utility_distribution`: positive-mass atoms with terminal state,
  both discounted utilities, locations and remaining funds. Different utility
  pairs at the same terminal state remain separate.
- `accumulated_utility_support_sizes`: number of positive-mass augmented states
  at each elapsed period, including the initial point. These are support sizes,
  not empirical sample counts.
- `terminal_state_probabilities`: collapse the utility atoms back onto physical
  states. Regression tests reconcile the entire law to the previous audit.
- `resident_utility_summaries`: in ASCII resident-ID order, an ascending finite
  marginal law with inclusive cumulative probabilities, mean, variance, minimum,
  maximum, lower quantile and lower-tail mean. The complete law stays visible
  rather than reporting only a chosen tail statistic.
- `resident_utility_covariance`: covariance of the two stipulated discounted
  objectives, with each resident's own scale preserved. It is not a welfare index.
- `reconciliation`: exact mass conservation and agreement of individual means,
  terminal expected funds and terminal location marginals with backward induction.
  Any discrepancy raises.

For tail mass a, the lower quantile is the **smallest** utility q whose cumulative
probability is at least a. The lower-tail mean averages **exactly a** probability:
take all utility below q and just enough of the mass at q to reach a. It is not
the average conditional on `utility <= q`, which can include too much probability
in a discrete law. At a=1, the tail mean equals the ordinary mean and the quantile
equals the maximum. For a point mass, all quantiles and tail means coincide.

For example, the synthetic law Pr(U=−2)=1/4, Pr(U=2)=3/4 has mean 1. At a=1/2,
q=2 and the lower-tail mean is 0, whereas averaging the whole event U<=2 gives 1.
The constant law U=1 has the same mean but different downside. This arithmetic
example is not an equilibrium fixture or measured risk distribution.

The analyst chooses a for description. It is not a confidence level, a fitted
risk-aversion parameter or an objective used by the players. Players still
maximize expected discounted utility in the original game. Utilities need not
be comparable between residents, and their zero points are not substantive
deprivation thresholds. No cross-person utility sum or automatic ranking is
introduced. The input hash identifies normalized game inputs, not authentication,
code provenance or prospective commitment; `tail_mass` is separately reported.

## Retained constructed witness

In the existing `mixed_owners_scarce` case, both residents end at jurisdiction 1
with funds (2,3) under three distinct utility pairs:

- (1,1), probability 1/28.
- (3,2), probability 1/4.
- (3,5), probability 5/8.

The remaining outcome has utilities (0,1), locations (0,0), funds (3,3), and
probability 5/56. Thus the same terminal population and liquidity can conceal
different cumulative experiences. Resident a's mean is 149/56, but the 10%
lower-tail mean is 3/28 and its lower quantile is 1. Resident b's mean is 15/4
and its 10% lower-tail mean is 1. The utility covariance is 209/224. These are
exact probabilities from stipulated payoffs and equilibrium mixing, not measured
population risk or evidence that either institution is fair.

## Reproduce and verify

```sh
python3 -m validation.bilateral_joint_utility.run_checks --output runs/joint-utility.json
python3 -m unittest tests.test_bilateral_joint_utility -v
```

The runner retains the same 19 previously constructed scenarios, all with the
disclosed default tail mass 1/10. It refuses existing files, output symlinks and
resolved paths inside empirical or historical trees. These safeguards do not
protect against hostile concurrent filesystem changes. No source refresh,
scientific trial, new sample or retrospective refitting occurs.

Tests independently enumerate unmerged paths, reconstruct admission and utility
from primitive inputs, and compare all joint atoms, moments, tails and physical
terminal laws. They cover three tail levels on the 19 fixtures, 75 additional
seeded scenarios, discounting, negative utilities, boundary-atom splitting,
zero horizons, input order/immutability, overflow and guarded CLI writes.
Independent review adds a separate primitive-based path oracle on 19 fixtures
and 120 random cases, each at three tail levels. These are numerical software
checks. No new Lean theorem, empirical calibration, causal welfare comparison,
complete equilibrium correspondence or whole-society validation is claimed.
