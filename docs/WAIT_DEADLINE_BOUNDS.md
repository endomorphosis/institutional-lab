# Sharp bounds on timely exit when only wait-time moments are known

The [Cambridge waitlist replay](CAMBRIDGE_WAITLIST_BENCHMARK.md) gave two
wait distributions with the same mean and standard deviation but different
completion by year three. This follow-up gives the entire range allowed
by those moments under an **assumed** maximum wait. It then checks whether
that range is enough to sign a fixed, synthetic exit incentive.

## Moment bounds

Let `X` be a nonnegative wait conditional on eventually receiving a
placement; let `m` be its mean, `v` its raw second moment, `D` an
inclusive deadline, and `U` a ceiling in the same time units.
This branch assumes `0 < m < D` and `D*m < v < U*m`. Its exact
range for `q = Pr(X <= D)` is

```text
1 - ((U+D)*m-v)/(U*D)  <  q  <=  1 - (v-D*m)/(U*(U-D)).
```

Write `late = 1{X > D}`. The two inequalities behind the bounds are
`X*(X-D) <= U*(U-D)*late` and
`X^2 + U*D*late <= (U+D)*X`. The second follows by comparing
`X*(X-D)` with `U*(X-D)` above the deadline; below it,
`X^2 <= (U+D)*X`. Integrate the pointwise inequalities and replace the
moments by `m,v`. Lean checks the pointwise certificates on integer
times; scaling transfers them to rational inputs. The factorizations
in this paragraph also hold over real times.

The maximum is reached on `{0,D,U}`. Replace `D` in that three-point
support by `a > D` just above the deadline to approach the lower
endpoint. The probabilities at `a,U` are respectively
`(U*m-v)/(a*(U-a))` and `(v-a*m)/(U*(U-a))`, with the rest at zero.
They are positive at `a=D` and remain feasible for sufficiently small
increases. The lower endpoint is not attained: equality in the second
certificate, with a strict late indicator, requires support only at
zero and `U`, which would force `v=U*m`. Mixtures of the matching laws
realize all interior probabilities. Exact deadline mass is on time;
changing this convention changes endpoint attainment.

## Can those moments sign deterrence?

Treat the rounded Jackson Gardens moments, mean 2.39 and SD 1.47 years,
as exact illustration inputs. They imply `v=7.873` and are not a fit
to all applicants. The ceiling is a hypothetical restriction on
eventual waits, **not** the study's administrative censoring date.

| Assumed maximum wait | Range of timely probability, rounded | Can exit strictly deter in the stylized case? |
| --- | --- | --- |
| 4 years | (26.19%, 82.425%] | No, for every feasible law |
| 4.5 years | (25.54%, 89.59%] | Either result is feasible |
| 5 years | (25.02%, 92.97%] | Either result is feasible |
| 10 years | (22.68%, 99.00%] | Either result is feasible |

For this illustration keep the [audit policy](INFORMATIVE_AUDIT_SILENCE.md),
beliefs and two eventual moves fixed. Given silence, count the transfer
from each move only if it occurs by the ruler's three-year decision
horizon. Use the same eventual wait law for each move and under both
ruler actions; independence between the moves is not needed for their
expected receipt loss. Then lawful loss is `(48/31)*q`,
split-minus-lawful loss is `(28/31)*q`, and strict deterrence needs
`q > 31/35` (88.57%). Nothing else pays before the horizon. This
isolates the timing lever: it is not a model of evolving vacancies,
informative censoring, non-placement, strategic delay or residence
decisions under time-varying preferences. Neither Cambridge nor the
proof establishes a particular maximum wait, the timely-exit
probability, or the split payoff for a real jurisdiction.

The replay retains exact rational endpoint witnesses, near-infimum
laws and payoff ranges. Lean also checks the exact five-year extremal
law's moments and the four- versus five-year comparison with the
stylized cutoff.

```sh
python -m validation.wait_deadline_bounds.assay
python -m unittest empirical.tests.test_wait_deadline_bounds -v
bash lean/check.sh
```

The [NSW receiving-side replay](NSW_HOUSING_REGISTER_BENCHMARK.md) shows why active registers, administrative removal, offer records and realized placement waits need distinct denominators.

The [joint placement and timing sensitivity](WAIT_PLACEMENT_SENSITIVITY.md)
relaxes this assay's assumption that both moves eventually place and gives
strict thresholds on the eventual placement rate.
