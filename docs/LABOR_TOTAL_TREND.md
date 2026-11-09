# Pre-origin total-population trend closure

This optional forecasting layer addresses closed-core population totals without
using future observed totals. It is deliberately an algebraic closure, not an
inferred migration, birth/death, aging, or state-specific arrival/departure process.
Existing forecasts, source files and defaults are unchanged.

## Estimator and information set

At each origin, use thirteen contiguous observed E/U/N stock totals spanning
**twelve monthly increments**. The fixed slope is
`b = (T_origin − T_origin−12)/12`; predict `T_h = T_origin + h*b`.
This simple endpoint secant is runner-defined after source inspection, not
preregistered, optimized or chosen from future outcome scores. All intervening
stocks are validated and retained in fit provenance; only endpoint totals enter
this slope. Abrupt population-control adjustments can distort extrapolation.

Freeze each existing adaptive, expanding-pooled, lagged and identity-persistence
core matrix at the origin. Normalize its closed-path endpoint stocks to shares,
then multiply those shares by **predicted** T_h. Neither observed target totals
nor future flow rows enter prediction. The persistence+trend comparator freezes
composition but extrapolates total. There is no extra seasonal adjustment.

`fit_total_trend(history)` requires exactly thirteen contiguous YYYY-MM records,
positive finite E+U+N totals and nonnegative finite stocks.
`apply_total_trend(closed_stocks, initial_total=..., monthly_increment=...,
horizon=...)` supports integer horizons 0..12. It computes shares before scaling,
rejects nonpositive extrapolated totals and numerical overflow, and does not clip
or silently invent a balancing entry flow. Inputs are not mutated.

## Evaluation and unfavorable results

Rolling origins and frozen core fits are exactly those in the earlier development
assessment. Eligible counts at horizons 1/3/6/12 are 24/22/19/13; each horizon also
reports the same thirteen-origin common subset. Each closed method is paired
with its trend-closed counterpart. No heterogeneous-horizon headline is pooled.

Scalar total MAE improves at all four horizons (thousands of people):

| Horizon | Constant total | Trend total |
|---:|---:|---:|
|1|237.250|120.365|
|3|550.318|293.966|
|6|985.211|577.842|
|12|1746.154|1269.769|

But adaptive **state-stock** MAE worsens from 244.183→249.141,
404.495→435.381, 602.357→635.340 and 934.163→1086.553. Persistence+trend
also worsens at horizons 6 and 12. All losses are retained. Correcting totals
alone cannot repair composition and can remove cancellation between signed
composition and total errors. Better scalar totals do not imply better E/U/N
stocks or justify a transition model over persistence.

The report preserves signed raw/composition/total-component vectors and maximum
reconciliation residual. Composition diagnostic mass-matches to observed target
total **only after forecasting**; it is not a forecast and does not isolate causal
transition error. Signed vectors add; component MAEs do not. Total error is
analytically shared across core methods within each closure type, apart from
numerical drift; no floating-noise total-method winners are declared.

## Reproducibility and scope

```
python -m empirical.v22.total_trend_evaluate --output /tmp/trend.json
python -m unittest discover -s tests -p test_empirical_labor_total_trend.py
```

The runner verifies retained sources, rejects overwrite/input-tree output, and
links unchanged baseline fits by canonical report hash. Retained output:
`validation/empirical_labor_total_trend/development.json`. Tests cover analytical
slope/scaling, exact origin counts, reference total scores, composition preservation,
signed reconciliation, no mutation, bad inputs/overflow, CLI reproduction, and
perturbing every post-origin stock/flow at three cutoffs without changing any
earlier-origin fit or forecast.

These are already-inspected revised-vintage, seasonally adjusted observations.
Overlapping forecast windows are dependent; the exercise is not a new holdout,
historical real-time forecast, IID confidence interval, causal mechanism claim,
prospective validation or whole-society calibration.
