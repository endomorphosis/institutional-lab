# Evaluate labor rates, not just E/U/N composition

Unemployment as a share of the represented population, U/(E+U+N), is not the
unemployment rate U/(E+U). `labor_rates(shares)` derives three exact quantities:

- unemployment rate: U/(E+U), undefined when the labor force is zero;
- labor-force participation: (E+U)/(E+U+N);
- employment-population ratio: E/(E+U+N).

Inputs are normalized nonnegative exact shares. The 12,000-bit derived-value
guard accommodates existing exact multi-step forecast fractions, rather than
incorrectly imposing the smaller source-input guard. Undefined unemployment
rates return null, never zero. Other rates remain defined for an all-N forecast.

The new evaluator transforms the **unchanged** pooled, lagged, persistence and
share-trend predictions. It records per-rate mean absolute and signed errors,
scored and unscored origins, and whether every model has identical scored origin
sets. Unequal coverage is explicitly flagged; model means must not be ranked
as if they used the same targets. The retained source cases have full coverage.
All eligible-origin and common-origin panels are retained separately.

## Inspected-development unemployment-rate error

Mean absolute errors below are in **percentage points**, not relative percent:

| Horizon | Pooled | Lagged | Persistence | Share trend |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0.14446 | 0.11425 | 0.09176 | 0.09041 |
| 3 | 0.23931 | 0.16187 | 0.11691 | 0.12050 |
| 6 | 0.30940 | 0.22436 | 0.19629 | 0.18240 |
| 12 | 0.43246 | 0.38554 | 0.37784 | 0.40431 |

Share trend has lower unemployment-rate MAE than persistence at one and six
months, despite losing on overall share-TV at those horizons. This is metric
sensitivity, not permission to select the most favorable metric. All three
rates, signed biases and all horizons remain in the report. No statistical
significance or general predictive improvement is established.

Targets are ratios of the retained seasonally adjusted stock estimates, **not**
separately retrieved published headline rates. Published rounding or adjustment
can differ. The represented universe is civilian noninstitutional age 16+, not
all people in a simulated society. Ratios, share-TV and stock-level MAE are
noninterchangeable metrics, with no additive decomposition claimed.

No forecast fit, window, source snapshot or default model is changed. Existing
future-data exclusion in each forecast remains. These already inspected revised-
vintage periods and overlapping windows are development evidence, not a new
holdout, independent trials, causal test or whole-society validation. Exact
arithmetic is not a Lean proof.

```
python -m empirical.v24.labor_rate_metrics --output /tmp/labor-rates.json
python -m unittest discover -s tests -p test_labor_rate_metrics.py -v
```

Tests independently recompute ratios and errors from every unchanged forecast,
check alignment/coverage, undefined denominator and derived-fraction boundaries,
reproduce report hashes/results, and protect existing outputs and empirical inputs.
