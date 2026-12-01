# What could receipts after the cutoff do to diversion incentives?

The [discounted diversion replay](DISCOUNTED_DIVERSION.md) compares actual
cash to the same onset executive in eight previously frozen arms. In the
audited, exit-enabled arm pair, the diversion request gains one unit
up front. Different later stipends leave a small, positive seven-tick
increment at a discount of 0.9, even though the undiscounted totals tie.
That replay assigned zero to all future cash. This sensitivity check asks
when the sign survives relaxing that assumption. It neither reruns the
arms nor assumes the executive commits to or optimizes the objective.

## Sharp bounds under a declared cash budget

Let `P` be the retained request-minus-no-request present value with tick 1
at exponent 0. The first omitted tick is tick 8, exponent `H=7`. Let
`x[j]` be omitted incremental cash, where `j=0` is that first omitted
tick. For the finite-budget case assume both `|x[j]| ≤ c` for each tick
and `sum |x[j]| ≤ B`. Evaluate the same symmetric constraints for all
four audit/exit pairs, with the illustrative `c=1` and `B=0,1,3,7`.
The bound is on cash **differences**, not a cap on gross public pay,
dividend rights or total institutional wealth. It is a sensitivity input,
not a property established by the observed first seven ticks.

Write `B = q*c + r`, `0 ≤ r < c`. For `0 ≤ δ ≤ 1` the radius is

```
R = δ^H (c * sum(δ^j for j in 0..q-1) + r * δ^q).
```

The sharp lower and upper values are `P-R` and `P+R`. Only the extrema
are asserted attainable: integer cash does not fill the whole interval.
To attain them, put the budget at the earliest possible ticks, all with
the same sign, then zero. To see why they are bounds, signed cumulative
cash in any first `k` ticks is at most `min(B,k*c)`, attained by that
positive witness. This holds also for negated cash. Summation by parts
with nonnegative drops in the discount weights preserves this prefix
ordering. Apply the argument to longer prefixes, padding the witness
with zeros; absolute summability under the budget lets the bounds pass
to the limit. With no total budget but the same per-tick cap and
`δ<1`, the radius is `c*δ^H/(1-δ)`, attained by the constant positive
or negative continuation. At `δ=1` a per-tick cap alone does not ensure
an undiscounted sum.

## Results on the retained paths

| Discount | Observed audited exit-on increment | Worst value after one omitted unit of loss | Worst value in the other three contexts |
|---|---:|---:|---:|
| 0.5 | +0.406250 | +0.398438 | +0.992188 |
| 0.9 | +0.084610 | −0.393687 | +0.521703 |
| 0.99 | +0.009805 | −0.922260 | +0.067935 |
| 1 | 0 | −1 | 0 |

At 0.5 the request stays strictly ahead in all four contexts even if the
per-tick cap can be used forever. At 0.9 and 0.99, one omitted unit
**can** reverse the ranking with both auditing and exit; the other
three contexts still favor the request under this one-unit total
budget. At 0.9 the audited exit-on break-even magnitude on just tick 8 is
about 0.177 units, versus 2.091 in the other contexts. These are algebraic
thresholds, not claims fractional cash or those histories are feasible
in the engine. At `B=3` the interval already permits both strict signs
in all four contexts at 0.9 and 0.99. The undiscounted audited exit-on
pair can favor either action with one omitted unit; the other three
pairs can only tie or favor the request under that budget.

## Evidence boundary and replay

[Lean 4](../lean/DiversionTailBounds.lean) proves the finite, integer-scaled
summation-by-parts identity, preservation of prefix ordering, and the
pointwise cumulative cap. The infinite limit argument and construction
above are mathematical arguments outside Lean; the formal results do not
verify the simulator, cap premise, or realized continuations.

The source is the existing constructed restart and uses one fixed
recipient, one explicit relocation and no later migration on the
retained paths. Tail witnesses are admissible only under the stated
cash constraints, not claimed reachable from the simulated state.
No modeled cash is double-counted as a sale price; no asset price,
dynastic payoff, welfare or empirical cash series is imputed. This is
conditional accounting on realized simulated paths, not an ex ante
expected incentive, an empirical estimate or a conclusion about a
governance regime. A longer run that aims to test deterrence needs
either coverage of the later payment stream or an independently
justified continuation-value bound, under both competing actions.

```sh
python -m validation.diversion_tail_bounds.assay
python -m unittest discover -s tests -p 'test_diversion_tail_bounds.py' -v
```
