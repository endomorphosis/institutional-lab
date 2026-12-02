# A shorter receipt window can give the opposite verdict on deterrence

The [discounted diversion replay](DISCOUNTED_DIVERSION.md) computes cash to the
same onset executive from an inspected, frozen synthetic restart. A cutoff
after three ticks sometimes ranks no diversion request above requesting it;
the full seven ticks give the reverse ranking at the same discount. This
follow-up classifies **all** retained cutoffs, not just a few discount samples.
It does not change the simulator or generate any additional trajectories.

## Exact model result

Let `x` be the discount per tick in [0,1], with the onset payment counted at
exponent zero. Compare request minus no-request **actual receipts** at fixed
audit and exit settings, assigning zero terminal value at each cutoff.
The three contexts without both audit and exit have the same increment:
positive one at every cutoff, for every discount. With both audit and exit
the per-tick differences are `[1, -1, -1, 1, 1, -1, 0]`. Later nonzero
differences reflect stipend receipts, not an assumed fine schedule.

| Cutoff after tick | Increment | Preference for 0 ≤ x < 1 | Increment at x = 1 |
| --- | --- | --- | ---: |
| 1 | 1 | Request | 1 |
| 2 | 1 − x | Request | 0 |
| 3 | 1 − x − x² | Request below the root; tie at it; no request above it | −1 |
| 4 | (1 − x)²(1 + x) | Request | 0 |
| 5 | Increment at 4 plus x⁴ | Request | 1 |
| 6 and 7 | (1 − x)(1 − x² + x⁴) | Request | 0 |

The third-prefix root is `(sqrt(5) − 1)/2`, strictly between 0.618033 and
0.618034. The third-prefix score strictly decreases on [0,1], because the
drop from a to b > a is `(b − a)(1 + b + a)`. The fourth and final factors
are positive for x < 1, and the fifth adds a nonnegative payment. Thus
**only the tick-3 cutoff** can give a negative increment below full patience. At x = 0.9,
the three-tick and seven-tick increments are −71/100 and +8461/100000.
The sign change is an effect of the cutoff on the same observed cash
stream. It is not a change in what the actor knew or chose, nor evidence
that the actor optimized this objective.

## Verification and scope

The exact rational report derives the coefficients and source digest from the
retained timelines and checks both factorizations. Lean 4 proves strict
decrease of the integer-scaled third numerator for a common denominator,
positivity of the fourth and final scaled polynomials, and preservation
under a nonnegative increment. Arithmetic regression checks bracket the
third-prefix root and verify opposite signs at 0.9. The real-root expression
is elementary algebra, not a formal claim about measured discount rates.

For a comparable test of regime incentives, specify a common follow-up
window before judging deterrence, retain prefix reversals, and separate
truncation from an economic assumption about what happens after observation.
The [tail sensitivity check](DIVERSION_TAIL_BOUNDS.md) concerns that latter
question and remains applicable. This is one realized synthetic restart;
no out-of-sample expectation, welfare claim, empirical estimate or verdict
on neomonarchy follows.

`python -m validation.diversion_prefix_clock.assay` reproduces the report.

The [cutoff-moment sensitivity](DIVERSION_CUTOFF_MOMENTS.md) shows that
matching mean and variance of follow-up still need not fix the sign.
