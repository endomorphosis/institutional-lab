# Duration variance and expected remaining wait after a finite survival history

Matching a finite first-exit survival curve does not generally identify how
unequally new-spell lengths vary, or how long a currently observed spell will
last on average. This opt-in extension of the
[finite-curve compatibility API](DURATION_CURVE_IDENTIFICATION.md) gives sharp
bounds on those moments, conditional on exactly the same renewal assumptions.
It distinguishes the mean length of **new** spells from expected remaining
wait in **prevalent**, length-biased spells.

The retained examples are entirely synthetic. No measured duration data,
empirical calibration, sampling uncertainty, demographic fairness finding,
causal effect or new Lean theorem is supplied. Defaults, frozen sources,
forecast implementation and existing empirical assessments are unchanged.

## API and outputs

```python
from fractions import Fraction as F
from institutional_lab.duration_moment_identification import duration_moment_bounds

curve = [1, F(1,2), F(1,4), F(1,8)]
unrestricted = duration_moment_bounds(F(1,2), curve)
capped = duration_moment_bounds(F(1,2), curve, maximum_duration=7)
```

The input validation and joint-compatibility conditions are inherited from
`identify_duration_from_prevalent_survival`. The supplied sequence is
`R(0),...,R(h)` with `h=1..12`; exact `int` and `Fraction` inputs have a
128-bit numerator/denominator budget. Booleans, floats and incompatible
curves are rejected. An optional positive integer `maximum_duration=M`
is a **hard support restriction on all spell lengths**, not administrative
censoring, follow-up length, or a sample maximum. Witnesses remain sparse,
even for a very large duration cap.

Let `L` be a positive-integer new-spell length, with finite mean `mu=1/e`.
At renewal equilibrium, sample a currently occupied period. Let `T>=1`
count future transitions until its first exit. Then

`R(t) = Pr(T>t) = E[(L-t)+]/mu`.

This excludes every first exit, even if a person later returns to the same
state. `T` is not the completed duration `L`, nor endpoint retention.

The `bounds` object contains four marginal ranges:

- `new_spell_second_moment`: `E[L^2]`.
- `new_spell_variance`: `E[L^2]-mu^2`.
- `prevalent_mean_transitions_until_first_exit`: `E[T]`.
- `conditional_mean_additional_transitions`: `E[T-h | T>h]`.

When `R(h)=0`, the last range is `null`: there are no surviving paths to
condition on. Otherwise every lower bound is finite and attained. With a
compatible hard cap every upper bound is finite and attained. With positive
`R(h)` and no cap, all four upper bounds are **unbounded**: `upper=null`,
`upper_kind="unbounded"`, and `upper_attained=null`. This means no finite
upper bound, not zero, missing data or an optimizer at infinity.

Finite mean does not imply finite second moment. These ranges are sharp
already among compatible laws with finite second moments. The broader
finite-mean model does not exclude infinite variance or infinite expected
prevalent waits. The supplied unbounded-family examples have finite support;
they are not purported infinite-moment witnesses.

## Derivation and sharpness

Write `r=R(h)`, `d=R(h-1)-R(h)`, and `a=d/e`. The supplied curve identifies
all masses `p_l=Pr(L=l)` for `l<h`, plus remaining mass `a=Pr(L>=h)` and,
if `a>0`, its conditional mean `m=h+r/d`.

The lower second moment holds the identified early masses fixed and puts
all remaining mass on the two integers surrounding `m`. For `k=floor(m)`,
that tail contributes

`a * [k^2*(k+1-m) + (k+1)^2*(m-k)]`.

For integer lengths, `(L-k)*(L-k-1)>=0` proves this is a lower bound at
fixed mean, with equality for that adjacent-integer law. This is the same
compatible witness that attains the earlier one-step survival lower bound.
If the tail mass vanishes, the already identified early masses are the
complete law. If `r=0` with positive tail mass, all remaining mass is at `h`.
Either case identifies every unconditional moment exactly.

When `r>0`, put `b=mu*r=E[(L-h)+]>0`. A compatible two-tail-atom family
keeps all early masses and places

- mass `b/(K-h)` at `L=K`,
- mass `a-b/(K-h)` at `L=h`,

for any integer `K>=ceil(m)`, `K>h`. It has

`E[L^2] = sum_(l<h) l^2*p_l + a*h^2 + b*(K+h)`.

Its positive slope `b` proves unbounded second moments as `K` increases,
while preserving the **entire** supplied survival prefix and mean `mu`.
The report includes the exact slope/intercept, minimum admissible support,
and two checked finite examples. No dense array up to `K` is allocated.

With a compatible finite cap `M`, the same family at `K=M` attains the
upper second moment. On the remaining tail, `(L-h)*(M-L)>=0` implies

`L^2 <= (M+h)*L-h*M`.

Taking expectations gives exactly that upper bound. All identified early
masses remain fixed. Mixing the lower and upper laws preserves the prefix,
mean and cap, and fills every intermediate second moment. In the uncapped
case, choose a sufficiently large finite `K` and mix to attain any specified
finite second moment at or above the lower endpoint.

The other moments follow from exact affine identities:

`Var(L) = E[L^2]-mu^2`,

`E[T] = (E[L^2]+mu)/(2*mu)`.

The second identity follows by summing the residual waits `1,...,L` over
each occupied position, weighted by its new-spell mass divided by `mu`.
It is a length-biased sampling identity, not a claim that new and prevalent
spells have the same mean.

For `r>0`, let `Y=(L-h)+`. Then

`E[T-h | T>h] = [E[Y^2]+E[Y]]/[2*E[Y]]`,

and equivalently

`E[T] = sum_(t=0)^(h-1) R(t) + r * E[T-h | T>h]`.

Thus the same witnesses simultaneously attain all finite bounds. These
moment intervals are **not** a box of independently selectable values.
The runtime checks verify prefix reproduction and the tail-sum identity
under ordinary and optimized Python; they are not a formal proof certificate.

## What the synthetic example shows

At exit rate `e=1/2`, the prefix `[1,1/2,1/4,1/8]` fixes mean new-spell
length at two. Yet:

- Under an arbitrary hard cap of seven, new-spell variance ranges from
  `3/2` to `9/4`, prevalent expected first-exit wait from `15/8` to `33/16`,
  and expected additional wait after surviving three transitions from
  `1` to `5/2`.
- Under an arbitrary hard cap of 1,000, the same prefix permits expected
  prevalent first-exit wait up to `513/8 = 64.125` transitions, although
  mean new-spell length is still exactly two. Surviving paths after three
  transitions can have expected additional wait up to `499`.
- With no cap, all these upper bounds are unbounded. An apparently short
  mean new-spell length and several matching survival points do not rule
  out severe persistence in the selected prevalent population.
- If the next observed survival were stipulated as `R(4)=0`, the complete
  law would instead be identified, with masses `1/2,1/4,1/4` at lengths
  `1,2,4`, and prevalent mean wait `15/8`.

The geometric reference has mean new-spell length two, variance two, and
both prevalent and conditional additional mean waits two. It matches the
prefix but is only one model, not an identified continuation. Its infinite
support violates every finite hard cap, even when its moments fit a capped
range attained by other laws.

The large-cap scenario is a sensitivity example, not a plausible duration
estimate. The conditional group consists of paths surviving to a stipulated
horizon, not a demographic group. No fairness verdict follows from these
numbers. They expose a measurement gap that matters before an aggregate
labor model is used to describe persistence or unequal exposure.

## Reproduction

```sh
python3 -m validation.duration_moment_identification.run_checks --output runs/duration-moments.json
python3 -m unittest discover -s tests -p 'test_duration_moment*.py' -v
```

The [retained report](../validation/duration_moment_identification/examples.json)
uses no empirical input and downloads nothing. The CLI refuses existing
outputs and resolved empirical/historical input paths. Tests independently
sum occupied positions, check refinement and degenerate cases, and cover
invalid joint prefixes, maximal-bit sparse supports and report preservation.
