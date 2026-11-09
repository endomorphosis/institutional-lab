# Origin-only anchored share-trend baseline

`forecast_share_trend(history, horizon)` fits a fixed 13-month ordinary least-
squares slope separately to E/U/N shares, then anchors the projection at the
last observed composition rather than the fitted regression intercept. With
month indices 0..12, the centered slope denominator is 182. Horizons are 0..12;
all inputs are exact normalized share vectors using the existing bit guards.
No target values choose the window, estimator or slope.

The unprojected vector is last_share + horizon*slope. Because linear trends can
leave the probability simplex, Euclidean projection restores nonnegative shares
summing to one. The report retains the raw vector, projected vector, correction
and activation flag. This is a declared numerical closure, not a migration,
labor transition or demographic mechanism. At horizon zero it reproduces the
origin shares. Tests exercise active projections even though none are needed in
the retained source cases.

## Development evaluation

```
python -m empirical.v24.share_trend_forecast --output /tmp/share-trend.json
python -m unittest discover -s tests -p test_share_trend_forecast.py -v
```

The same rolling origins and 1/3/6/12-month targets as the prior exact share
benchmark are used. Each fit consumes thirteen stock observations ending at its
origin; later rows can change later fits, never earlier predictions. All
eligible-origin and common-origin summaries are retained.

| Horizon | Trend mean TV | Persistence mean TV | Pooled-transition mean TV |
| --- | ---: | ---: | ---: |
| 1 | 0.001195150 | 0.001195104 | 0.001407743 |
| 3 | 0.001769882 | 0.001646907 | 0.002424061 |
| 6 | 0.002490280 | 0.002080771 | 0.003296087 |
| 12 | 0.006136273 | 0.002847160 | 0.005506997 |

Trend has higher mean error than persistence at every horizon here; the one-
month difference is extremely small, not evidence of a statistically meaningful
ranking. It beats pooled transitions at 1/3/6 months but loses at twelve. The
long-horizon loss is retained rather than selecting the best horizon or tuning
the window to improve the story. No default society/transition model changes.

This is a runner-declared benchmark introduced after inspecting the source, not
pre-registered new holdout evidence. Revised-vintage stocks and seasonal
adjustment can contain later information; overlapping windows are dependent.
No IID confidence intervals, causal claims or prospective accuracy claims are
made. Normalized-share scores do not evaluate population totals or fiscal
outcomes. Exact arithmetic and simplex validity do not establish empirical
validity, and are not Lean proofs.

Tests independently enumerate simplex active sets, check known slopes and
boundary/constant cases, recompute all source slopes, mutate future stocks to
verify earlier fit/forecast invariance, reproduce score summaries and retained
reports, and protect inputs/existing outputs in the CLI.
