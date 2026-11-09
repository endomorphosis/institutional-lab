# Future-transition diagnostic, explicitly not a forecast

The rolling-origin transition forecasts underperformed persistence. This
read-only diagnostic asks what changes if a closed share path is supplied the
**future outcome-month** E/U/N transition rows observed in the retained source.
Those rows were unavailable at the origin. This is a hindsight diagnostic,
not a fair competing forecast, an operational model improvement or validation.
The report explicitly sets `forecast_valid=false`.

Each path starts at the same observed origin shares as the frozen pooled model.
It then applies one realized monthly row-normalized core matrix per step,
without resetting stocks to later observations. Raw future-row hashes and month
lists record exactly which hindsight information each path consumed. Probability
inputs retain the exact 32-bit guard; propagated shares have a 12,000-bit budget.
All 1/3/6/12-month horizons and eligible origins are retained, with a separate
common-origin panel. No source snapshots or earlier results are replaced.

For each category, the exact signed identity is:

```
frozen - observed = (frozen - hindsight) + (hindsight - observed)
```

This is arithmetic, not a causal decomposition into stationarity, population
scope, measurement or policy effects. Total-variation/absolute errors are not
additive: signed components may cancel. The residual after hindsight includes
all remaining differences between closed core dynamics and observed stocks;
it does not identify any one omitted mechanism.

## Retained inspected-development results

| Horizon | Frozen pooled mean TV | Hindsight mean TV | Persistence mean TV |
| --- | ---: | ---: | ---: |
| 1 | 0.001408 | 0.000298 | 0.001195 |
| 3 | 0.002424 | 0.000843 | 0.001647 |
| 6 | 0.003296 | 0.001564 | 0.002081 |
| 12 | 0.005507 | 0.002425 | 0.002847 |

Future-row information reduces average discrepancy here, but does not perfectly
reconstruct observed composition. At twelve months it beats persistence at only
6 of 13 origins despite lower mean error. Neither observation establishes
predictive skill: the diagnostic uses future survey information. The valid
frozen-forecast losses reported earlier remain unchanged.

Monthly core rows condition on represented-universe origin exposures, which are
not necessarily the preceding stock counts. Revised survey flows are not exact
individual transitions. Closed paths omit external-universe changes; normalizing
stocks does not repair this mismatch. Data have already been inspected, windows
overlap, and seasonal adjustment/revisions can use later information. These are
not independent trials, a new holdout, causal evidence or society validation.

```
python -m empirical.v24.hindsight_share_diagnostic --output /tmp/hindsight.json
python -m unittest discover -s tests -p test_hindsight_share_diagnostic.py -v
```

Tests compare all paths with an independent existing float transition engine,
verify exact signed identities and score arithmetic, and alter future core rows
to show that hindsight changes while earlier frozen forecasts do not. Report
reproduction and no-overwrite/input-tree output guards are also checked.
