# Matching average follow-up can still reverse a deterrence result

The [diversion prefix audit](DIVERSION_PREFIX_CLOCK.md) shows that the
same frozen cash paths favor different actions at different cutoffs.
This check asks whether the problem goes away if two evaluation designs
have identical **mean and variance** of follow-up. It reuses the seven
published prefixes, not additional simulation trajectories.

Use discount 0.9 per tick and zero terminal value. Draw an integer
cutoff H from 1 to 7 using the same hypothetical law for both arms;
it is not chosen in response to either arm's outcome or policy.
Evaluate the expected request-minus-no-request value under that law.
This is reweighting a known pair of synthetic receipt paths, not an
expectation over model worlds. The illustrative constraints are mean
4 and variance 1, equivalent to second raw moment 17. They are not
fitted. Outside the audited exit-on context all seven increments are
+1, so the same law cannot change those comparisons.

| Moment-matched cutoff law | Nonzero probabilities | Expected incremental cash |
| --- | --- | ---: |
| Worst for requesting | H=3: 1/3, H=4: 1/2, H=6: 1/6 | −0.213065 |
| Best for requesting | H=1: 1/12, H=4: 2/3, H=5: 1/4 | +0.264775 |

Both laws have the stated moments and the opposite preference.
Evaluating everyone at the average cutoff H=4 instead gives +0.019;
that is a different law with zero variance.

## Why the endpoints are sharp

Multiply every prefix score by 200,000. On the seven support points
the quadratic with coefficients (−1136356, 470691, −46413), in ascending
order, lies below those scores; (462020, −311175, 49155) lies above.
Any law with the fixed moments has the same expected value of a given
quadratic: its constant plus four times its linear coefficient plus
17 times its quadratic coefficient. The witnesses put all probability
on points where their respective inequalities are equalities. Thus the
bounds apply to any real probability law meeting the constraints and
both endpoints are attained.

[Lean 4](../lean/DiversionCutoffMoments.lean) checks the seven comparisons,
the exact inequality over nonnegative integer-scaled masses, and the
witness scores. Python reconstructs the prefix scores from the pinned
receipt and verifies both moment certificates. No behavioral preferences,
observation laws, or post-cutoff receipts were estimated. In a regime
comparison, align the actual follow-up distribution or report sensitivity
to it, rather than relying on matched summary moments. These bounds are
not an empirical result, an equilibrium prediction, or a verdict about
neomonarchy. No model defaults or simulations changed.

Reproduce: `python3 -m validation.diversion_cutoff_moments.assay`.
[Exact report](../validation/diversion_cutoff_moments/report.json).
