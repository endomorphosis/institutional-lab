# Joint duration identification from a finite survival curve

The [pointwise bounds](DURATION_IDENTIFICATION.md) describe each horizon
separately. Values inside all those intervals can still fail to be the survival
curve of any single stationary renewal model. This opt-in extension checks
**joint compatibility**, identifies the implied short-duration probabilities,
constructs a complete compatible spell law, and bounds survival one step beyond
the supplied prefix.

Everything here is conditional on stipulated exact inputs. The retained
examples are synthetic, with no empirical input. This is not estimated CPS
duration data, a confidence interval, causal identification or new validation.
No existing forecast, source snapshot, default or Lean theorem changes.

## API and convention

```python
from fractions import Fraction as F
from institutional_lab.duration_curve_identification import (
    identify_duration_from_prevalent_survival,
)

prefix = [1, F(1, 2), F(1, 4), F(1, 8)]
unrestricted = identify_duration_from_prevalent_survival(F(1, 2), prefix)
capped = identify_duration_from_prevalent_survival(
    F(1, 2), prefix, maximum_duration=7,
)
```

The survival list or tuple contains `R(0),...,R(h)` for `h=1..12`, including
`R(0)=1`. The exit rate `e` is in `(0,1]`. Rates and survival values must be
exact `int` or `Fraction` inputs with at most 128 bits in numerator and
denominator. Booleans, floats, strings and nonfinite values are rejected. An
optional `maximum_duration=M` is a positive integer with the same bit limit.
Invalid or incompatible inputs raise `ValueError`, rather than being clipped,
renormalized or silently fitted. Outputs serialize rationals as strings.

`L` is a positive-integer new-spell length with finite mean `mu=1/e`. Its first
occupied period counts toward its length. The starting position is sampled
from a **prevalent spell at renewal equilibrium**. `R(t)` is the probability
of no first exit during the next `t` transitions. It is neither newly entered
spell survival nor endpoint retention after paths may exit and return.

`M` is a hard restriction on all new-spell lengths, not a finite observation
window, administrative censoring or a sample maximum. A supplied curve is an
assumption here, not evidence that actual stocks are stationary. Exact-equality
checks are not a procedure for fitting noisy survival estimates.

## Necessary and sufficient compatibility conditions

For a stationary renewal model,

`R(t) = e E[(L-t)+]`.

Define successive drops `d_t = R(t-1)-R(t)`, for `t=1,...,h`. Then

`d_t = e Pr(L >= t)`.

Without a cap, the entire finite prefix is compatible if and only if:

1. All supplied probabilities lie in `[0,1]`, with `R(0)=1` and `d_1=e`.
2. `d_1 >= d_2 >= ... >= d_h >= 0`, expressing nonincreasing, discretely
   convex survival.
3. If `d_h=0`, then `R(h)=0`.

The third condition matters: a positive flat terminal segment cannot have a
proper continuation of finite mean. A zero drop means there are no new spells
of length at least `h`, so positive residual survival is impossible.

The implied probabilities of short new spells are identified exactly:

`Pr(L=l) = (d_l-d_(l+1))/e`, for `l=1,...,h-1`.

The remaining tail has mass `a = Pr(L>=h) = d_h/e`. If `a>0`, its conditional
mean is also identified:

`E[L | L>=h] = h + R(h)/d_h`.

If `a=0`, this conditional mean is undefined and reported as `null`. The
identified probability list retains zero masses explicitly. The output also
reports `Pr(L>=t)=d_t/e` for each supplied positive horizon.

These conditions are sufficient constructively. Keep all identified masses
below `h`, then put the remaining mass on the two integers surrounding its
conditional mean. The resulting finite-support law has total mass one, mean
`1/e`, and reproduces the **entire** supplied curve. This is an existence
witness, not a selected estimate. If `R(h)=0`, the whole law is identified:
all remaining mass, if any, is at `h`.

For a cap, all identified positive masses must be at lengths `<=M`, and any
positive remaining tail must have conditional mean `<=M`. These are also
necessary and sufficient, since the adjacent-integer witness then respects
the cap. In particular, if `R(h)>0`, feasibility requires `M>h` and
`R(h)<=d_h*(M-h)`. When the remaining tail vanishes, the already identified
early masses must still respect the cap; checking only the tail is insufficient.

## Sharp next-step interval

Write `r=R(h)` and `d=d_h`. Conditional on the complete prefix,

`R(h+1) = r - e Pr(L>=h+1)`.

The sharp lower bound is `max(0,r-d)`, attained by the adjacent-integer
witness above. If `r=0`, both bounds are zero and attained.

If `r>0` and there is no cap, the upper supremum is `r`, **unattained**.
Some positive mass must extend past `h`, so the next survival must decrease.
To approach the supremum, keep the identified early masses, put tail mass
`r/[e*(K-h)]` at length `K`, and the remainder at `h`, for any integer
`K>=ceil(E[L|L>=h])`, `K>h`. Its next survival is

`r - r/(K-h)`, approaching `r` as `K` tends to infinity.

The returned `upper_approach_example` uses one finite `K` at least `h+2` and
at least the ceiling of the conditional mean. It is not an upper optimizer.

With feasible cap `M` and `r>0`, the sharp upper bound is

`r * (M-h-1)/(M-h)`.

It is attained by that same two-tail-atom construction with `K=M`, supplied
as `upper_attaining_witness`. Both endpoint witnesses keep every identified
early mass and reproduce the complete prefix. Mixing compatible equal-mean
laws fills every intermediate next-step value, including the capped upper
endpoint and excluding the positive uncapped upper supremum.

This is one additional horizon conditional on the supplied history. It is not
permission to choose several future values independently. The API includes
runtime witness checks under ordinary and optimized Python, but those checks
and this algebra are not a machine-checked formal proof.

## Synthetic examples and why the distinction matters

The [retained report](../validation/duration_curve_identification/examples.json)
uses `e=1/2` and the geometric-looking prefix `[1,1/2,1/4,1/8]` through `h=3`.
It identifies `Pr(L=1)=1/2`, `Pr(L=2)=1/4`, and remaining mass `1/4` at
lengths `>=3` with conditional mean four. It does **not** identify geometric
continuation:

- A compatible law with masses `1/2,1/4,1/4` at lengths `1,2,4` gives
  `R(4)=0`.
- Continuing a constant hazard gives `R(4)=1/16`.
- With the arbitrary hard cap seven, a compatible law with masses
  `1/2,1/4,3/16,1/16` at lengths `1,2,3,7` gives `R(4)=3/32`, the upper bound.
- Without a cap, the sharp interval is `[0,1/8)`, with no law attaining `1/8`.

All examples agree on the supplied survival prefix and mean spell length two.
The geometric reference is a stipulated model, not a fitted or preferred law.
Its infinite support would violate any finite cap, even when its next-step
value lies inside a capped interval attained by other laws.

Three additional examples lie inside every applicable **pointwise** bound
yet fail joint compatibility:

- `[1,1/2,2/5,1/10]`: survival drops increase from `1/10` to `3/10`.
- `[1,1/2,1/4,1/4]`: a positive flat terminal segment.
- `[1,1/2,1/5,3/20]` under cap four: a valid uncapped prefix, but its residual
  tail at lengths `>=3` has conditional mean six, contradicting the cap.

These counterexamples prevent a pointwise identification region from being
misused as an unrestricted set of jointly possible curves.

## Reproduction and scope

```sh
python3 -m validation.duration_curve_identification.run_checks --output runs/duration-curve.json
python3 -m unittest discover -s tests -p 'test_duration_curve*.py' -v
```

The report CLI rejects existing outputs and resolved paths in empirical or
historical input trees. It downloads nothing and uses no empirical source.
The small sparse witnesses do not allocate arrays over the largest duration.
Tests independently sum occupied positions, cover joint cap violations and
finite-spell exhaustion, recover known short-duration masses, and verify the
one-horizon special case against the earlier pointwise API.

Finite curves supply conditional identifying information only if they concern
the specified prevalent first-exit population and the renewal assumptions
hold. No sampling uncertainty, measurement process, empirical duration law,
stationarity, demographic fairness or whole-society validity is established.
