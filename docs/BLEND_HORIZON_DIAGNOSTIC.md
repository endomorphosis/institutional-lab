# Does the one-step learned blend transfer to longer horizons?

This diagnostic propagates the existing learned blend at 1, 3, 6 and 12 months.
Each origin freezes its matrix for the whole forecast. It neither substitutes
later learned weights nor resets to intermediate observed stocks. Weights
still learn only from past completed one-month transition pairs; no horizon-
specific loss or future target enters training. Existing forecasts are retained
as comparators, and all horizons plus the common 13-origin panel are reported.

```
python -m empirical.v24.blend_horizon_diagnostic --output /tmp/horizons.json
python -m unittest discover -s tests -p test_blend_horizon_diagnostic.py -v
```

Mean stock-share total variation across each horizon's eligible origins:

| Months | Learned blend | Pooled | Lagged | Persistence |
| --- | ---: | ---: | ---: | ---: |
| 1 | .001376062 | .001407743 | .001641733 | .001195104 |
| 3 | .002691466 | .002424061 | .003565213 | .001646907 |
| 6 | .003333957 | .003296087 | .005506057 | .002080771 |
| 12 | .005566345 | .005506997 | .009876344 | .002847160 |

The blend loses to persistence at every mean horizon and loses to pooled beyond
one month. Its one-month advantage over pooled also disappears on the same
13-origin comparison panel (.001415013 versus .001181372). This is a negative
transfer check, not evidence that one-step transition optimization improves
longer-range stock forecasts. All outcomes remain visible without selecting
a favorable horizon or calendar subset.

`propagate_blend` supports derived normalized fractions up to 128 bits and
horizons 0..12, with a 12,000-bit derived-value guard. It is separate from the
source-matrix forecast helper: the latter's stricter 32-bit source guard is not
weakened to accommodate grid-blended rational probabilities. Tests independently
enumerate short paths and multiply matrix powers, audit one-step reconciliation,
common-panel means, input guards, report reproduction and CLI protections.

The inherited six-pair window and .001 grid were post-inspection arithmetic
choices, not validated optimal hyperparameters. Rounded revised-vintage survey
stocks/flows, differing core populations, closed-core propagation, overlapping
windows and lack of uncertainty estimates remain limitations. No new sources,
holdout, Lean theorem, individual calibration or causal institutional result is
claimed. No default model or society-validation flag changes.
