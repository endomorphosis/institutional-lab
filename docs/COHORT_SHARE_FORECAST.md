# Stock-share forecast validation: rounding versus dynamics discrepancy

This exact development evaluation connects the source-margin cohorts back to
observed labor composition, rather than assessing only their downstream
institutional scenarios. It freezes the pooled January 2022–December 2023
CPS core matrix P at the December 2023 origin. Source stock shares p and
Hamilton cohort initial shares q for n=20/40/100 are propagated without future
stock resets or observed-total closure.

Targets are normalized E/U/N **stock columns** at January, March, June and
December 2024, horizons 1/3/6/12. Their bounded decimal tokens are parsed exactly
and divided by each target's observed stock total. This normalization is only
for scoring, not an input to forecasts or the fitted matrix. The source and
target dates, stock rows and hashes are retained. Revised-vintage 2024 data
have already been inspected; this is not a new holdout or prospective test.

## Exact signed decomposition

`institutional_lab.cohort_share_forecast.evaluate_share_forecasts` retains:

* source-share dynamics pP^h;
* rounded-cohort dynamics qP^h for every declared n;
* source-share persistence p;
* target observed shares o_h.

For each rounded cohort and state:

```
qP^h - o_h = (q - p)P^h + (pP^h - o_h)
              rounding       dynamics discrepancy
```

The first component transports deterministic initial rounding through the
same matrix. The second contains **all** model/observation/universe differences;
it is not an identified causal transition error. Exact arithmetic gives zero
signed reconciliation residual. Absolute errors, TV and percentage-point MAE
are **not additive** across these components: cancellation can make a rounded
forecast appear closer by accident.

TV is half the sum of absolute share errors (dimensionless share units,
range 0..1). L1 is that sum; mean absolute percentage-point error is 100/3
times L1 across E/U/N. A TV of 0.005 is not a 0.005 percentage-point MAE.
Every forecast remains nonnegative and sums exactly to one. No horizon, size
or matrix is selected using these outcomes.

## Results and limitations

Source-share versus persistence TV:

| Horizon | Source-share dynamics | Persistence |
|---:|---:|---:|
| 1 | 0.0005561 | 0.0012912 |
| 3 | 0.0015635 | 0.0024697 |
| 6 | 0.0034171 | 0.0020169 |
| 12 | 0.0057854 | 0.0020475 |

Thus the dynamics forecast improves this share metric at 1/3 months but loses
at 6/12. These are endpoint **share** errors, not the stock-level/year-average
metrics in earlier reports. The prior fixed-origin report is linked by hash
with that distinction explicitly stated.

At twelve months, transported rounding TV is approximately 0.0043322,
0.0000836 and 0.0009333 for n=20/40/100. More residents do not guarantee a
monotone rounding improvement under Hamilton allocation: the n=40 shares
happen to approximate the source more closely in this case. All rounded
forecast errors remain in the report rather than selecting the most favorable
size or treating accidental cancellation as model skill.

The closed E/U/N core omits outside-universe scope flows and evolving observed
totals. Composition normalization does not infer entrants, migration or deaths,
nor repair those missing mechanisms. An improvement in normalized composition
is not evidence of an accurate level forecast or a validated institutional
simulation. Stock margins, eligibility, ownership, fiscal rewards and policy
cadence remain distinct identification questions.

## Reproduction and tests

```
python -m empirical.v24.cohort_share_forecast --output /tmp/share-forecast.json
python -m unittest discover -s tests -p test_cohort_share_forecast.py -q
```

The runner verifies retained sources, refuses source-tree writes and existing
output, and retains a compact exact report. No prior defaults, source files or
reports change. Tests independently enumerate short Markov paths and check
analytic triangular powers, mass conservation, signed decomposition, metric
units, strict types/chronology/token guards and CLI reproduction. Perturbing
valid 2024 observations changes target scores and discrepancy components while
leaving all forecasts, rounding components and fitted parameters unchanged.
