# Wisconsin school funding: separate the public ledger from the ruler’s incentive

**Question.** Does an exit discipline an incumbent if it changes the provider
households use but the incumbent captures only part of the transfer? A
positive or negative combined funding balance need not be the same object
as the ruler’s continuation payoff. This is a bounded test of the
exit-discipline mechanism in the neomonarchy thesis, not a comparison of
government forms or a test of hereditary succession.

## Published accounting and a sensitivity analysis

Reuse the [2022–23 Wisconsin DPI audit](WI_OPEN_ENROLLMENT.md), with unchanged
source files and definitions. For each of 421 districts, split the June aid
reconciliation into signed Fund 10 and Fund 27 net amounts: revenue less
expense (adjusted expense for Fund 10). Tuition waivers are excluded. Both
funds individually balance statewide. No suppressed transfer count is used
or filled in.

Compute F10 + λ·F27 for a **common assumed** weight 0 ≤ λ ≤ 1. This is a
weighted public-accounting diagnostic: λ=0 excludes the special-education
line, λ=1 counts it like the general line. Normalizing the Fund 10 weight to
1 requires positive Fund 10 exposure in any attempted payoff interpretation;
Wisconsin does not measure that exposure, the Fund 27 weight, or whether
either line passes through to a private decision maker. The range is a
scenario restriction, not a legal rule or statistical interval.

| Common weight | Negative | Zero | Positive |
| --- | ---: | ---: | ---: |
| 0 through (excluding) 5555/13744 | 230 | 1 | 190 |
| Exactly 5555/13744 | 229 | 2 | 190 |
| Above 5555/13744 through 1 | 229 | 1 | 191 |

Only **Mosinee** crosses sign: F10 −$5,555 plus F27 +$13,744 means −$5,555
at λ=0, zero at **5555/13744 ≈ 40.4%**, and +$8,189 at λ=1. The other
420 districts keep their signs over this range, including one fixed zero.
This is exact arithmetic on the two published account columns, not
evidence that a pupil’s switching caused either balance or that Wisconsin
received spendable bank funds on these dates. The common-weight histogram
uses the same λ for every district and retains tie points separately.

## Separate, synthetic three-jurisdiction offer comparison

Replay the [expiring-offer engine](EXPIRING_EXIT_OFFER.md). A resident can
switch provider in B for utility 4, or wait for C (utility 10, chance 1/2).
They stay under restraint. On extraction they strictly prefer waiting under
both deadlines, yielding expected utility 5 if B expires and 7 if it stays
live. Exit conditional on extraction changes from 1/2 to 1 without changing
with λ. This is a modeled provider choice, not a residential relocation.

For a **hypothetical** paid exposure on route B, borrow the two Mosinee
numbers only as a transparent scale. Model the net owner receipt on B as
−5555 + 13744λ; the loss entered in the engine is its negative. Neither
amount is an observed incremental effect of a resident leaving. Stipulate
a $10,000 loss on C and $6,000 gain from extraction (all synthetic payoff
units on a dollar scale). The short deadline gives extraction minus
restraint of +$1,000. The live deadline adds half the B net receipt, so its
margin is (−3555 + 13744λ)/2.

| Weight | Short margin | Live margin | With the live fallback |
| --- | ---: | ---: | --- |
| 0 | +$1,000 | −$1,777.50 | Restrain |
| 1/4 | +$1,000 | −$59.50 | Restrain |
| 3555/13744 | +$1,000 | $0 | Tie |
| 5555/13744 | +$1,000 | +$1,000 | Extract |
| 1 | +$1,000 | +$5,094.50 | Extract |

The incentive threshold (**about 25.9%**) is not the accounting threshold
(**about 40.4%**). Keeping the offer live disciplines the synthetic ruler at
some weights but not others, despite identical resident choices across
weights. In a separate control where neither destination changes private
payoff, the live offer still doubles conditional departure but the owner
margin is +$6,000 in both arms. This is a stronger check than assuming a
retained positive private stake. The gain, exposures, risk-neutral choice,
offer probability and terms, and stay-under-restraint baseline are assumed.
No destination payoff response, fiscal feedback, extra policy option, or
welfare measure is added.

## What was checked

- **Lean 4** verifies interpolation and weak sign preservation between
  endpoint balances, when live and short margins are equal, and exact
  scaled thresholds and ties for the illustrative account and payoff.
  Eight named statements and four regression examples are registered in
  the repository audit. No proof of simulator refinement or empirical
  truth is claimed.
- **Model:** the finite offer replays hold all resident inputs and the
  success draw fixed across λ, retain both owner choices and the tie, and
  recover exact rational margins. The integrated engine’s defaults do not
  change.
- **Empirical:** the pinned district accounting is used only for the
  sensitivity and numerical illustration, not to estimate the private
  conversion or causal marginal loss. The next measurement would pair
  billable route-level events with actual clearing, the governing terms for
  allocating the funds, and a comparable no-switch outcome.

Reproduce the tracked [report](../empirical/wi_open_enrollment/exposure_report.json):

```sh
python3 -m empirical.wi_open_enrollment.exposure
python3 -m unittest -v empirical.tests.test_wi_fund_exposure
```

Set `WI_OPEN_ENROLLMENT_SOURCE_DIR` to the three pinned originals from
the [earlier audit](WI_OPEN_ENROLLMENT.md#replay) to repeat the independent
input-path check against the raw files. The CLI itself uses the frozen
byte-pinned projection; a missing raw-source directory does not turn the
optional raw test into a passing source check.
