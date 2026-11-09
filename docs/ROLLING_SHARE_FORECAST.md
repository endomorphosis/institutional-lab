# Rolling-origin stock-share evaluation, not new holdout evidence

`empirical.v24.rolling_share_forecast` freezes three models at each origin:
expanding pooled transition rows, last-origin-month rows, and persistence.
Training begins January 2022, with at least twelve complete months. Initial
E/U/N stock shares and each transition matrix are fixed separately at that
origin; subsequent targets never reset its forecast. Predictions and scores
use exact rational arithmetic from bounded source decimal masses.

Origins run December 2022 through November 2024. Horizons 1, 3, 6 and 12 months
have 24, 22, 19 and 13 eligible origins respectively. Each horizon receives its
own equal-origin mean total-variation score, plus descriptive wins/ties/losses
against persistence. A separate common-origin panel uses the same thirteen
December 2022–December 2023 origins at every horizon. No horizons are pooled
into one headline score and no model/window is selected using these results.

## Retained development results

| Horizon | Origins | Pooled mean TV | Lagged mean TV | Persistence mean TV |
| --- | ---: | ---: | ---: | ---: |
| 1 | 24 | 0.001408 | 0.001642 | 0.001195 |
| 3 | 22 | 0.002424 | 0.003565 | 0.001647 |
| 6 | 19 | 0.003296 | 0.005506 | 0.002081 |
| 12 | 13 | 0.005507 | 0.009876 | 0.002847 |

Persistence has lower mean TV than both transition models at every horizon
using all eligible origins. Pooled forecasts win against persistence at 11/24,
5/22, 4/19 and 0/13 origins respectively. On the common-origin subset, pooled
one-month mean TV is 0.001181 versus persistence 0.001310, reversing that
one-month ranking; pooled still loses at the longer horizons. This shows why
origin-set composition must be exposed, not hidden in a pooled headline.

TV here is half the sum of absolute differences between normalized E/U/N
shares, not thousands of people, fiscal outcomes, or the stock-level MAE of the
older rolling-origin report. The December 2023 pooled-origin forecasts exactly
match the earlier fixed-origin share report. The old float stock paths, when
normalized, also agree to numerical tolerance. The new report does not replace
or conceal either earlier metric.

## Limits

Every period has already been inspected. This is revised-vintage development
evaluation, not a pristine holdout, real-time forecast, recession/pandemic test
or independent replication. Seasonal adjustment and revisions can use later
information even when the runner excludes future rows from each fit. Overlapping
windows and reused observations are dependent; win counts are not independent
trials, significance tests or empirical confidence intervals.

Normalization removes total-level differences but does not repair omitted
outside-universe inflows/outflows that change composition. Errors do not identify
causal mechanisms. Exact arithmetic prevents numerical residuals, not structural
error. None of these scores validate the society simulator or neomonarchy thesis.
No new source snapshot, fitted adaptive window or executing CI workflow is added.

```
python -m empirical.v24.rolling_share_forecast --output /tmp/rolling-shares.json
python -m unittest discover -s tests -p test_rolling_share_forecast.py -v
```

Tests cover exact score/summary arithmetic, independent old-model parity,
fixed-origin parity, source calendar rejection, future-stock/flow changes that
cannot rewrite earlier-origin fits or predictions, retained report reproduction,
and no-overwrite/input-tree CLI protections. Future targets may change scores;
later origins legitimately incorporate newly available rows.
