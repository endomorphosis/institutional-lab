# Does the comparison depend on a sustained evaluation period?

The [single-month influence diagnostic](BLEND_INFLUENCE_DIAGNOSTIC.md) finds
that the blend's stock- and core-weighted advantage over the lagged matrix
survives every individual-month omission. That does not establish robustness
to omitting a sustained period. This companion removes each contiguous block
of 1, 3, 6 and 12 **target months** from scoring the same 24 endpoints,
January 2023 through December 2024. These block lengths were chosen after
inspection of the development sample, not preregistered as inferential tests.

Every eligible block is retained: 24 single-month, 22 three-month, 19 six-month
and 13 twelve-month omissions. Each is evaluated against all three baselines
and under all four existing weightings, giving 936 paired block comparisons.
The full endpoint list and every omitted origin/target pair identify the
retained sample exactly as their complement. Calendar gaps, duplicate months
and targets not immediately following their origins are rejected; sorting
input records never compresses missing months into a contiguous period.

## Fixed predictions, changed evaluation support

Let `d_t` be the frozen blend-minus-baseline excess-Brier difference and `w_t`
the endpoint's evaluation weight. For omitted block `B`, the reported mean is

`D_remaining = sum(t outside B, w_t d_t) / sum(t outside B, w_t)`.

The equal-row, origin-stock and realized-core-origin summaries weight months
equally. Only the pooled realized-core summary weights months by their target
core-flow mass. A block therefore removes its weight from both numerator and
denominator. The output retains omitted and remaining counts, weights, means,
directions, and contributions to the full-sample difference. The two
contributions use the **full** denominator and add exactly to the full mean.
Full comparisons reconcile with the matched report, and one-month results
reproduce the existing influence diagnostic using exact rational arithmetic.

No matrix, learned weight, baseline or training history is refitted. Later
predictions may have used an omitted month in their original training data.
This is evaluation-support sensitivity, not blocked retraining or a
cross-validation estimate. Blocks overlap; their counts are not counts of
independent experiments.

## What the inspected sample shows

The table reports the number of omissions after which the **blend has lower
loss than lagged**, with the number of eligible blocks as denominator. There
are no ties in these comparisons. Negative paired differences favor the blend.

| Evaluation weighting | 1 month | 3 months | 6 months | 12 months |
| --- | ---: | ---: | ---: | ---: |
| Equal row, equal month | 9/24 | 11/22 | 13/19 | 5/13 |
| Origin stock, equal month | 24/24 | 22/22 | 17/19 | 8/13 |
| Realized core origin, equal month | 24/24 | 22/22 | 17/19 | 8/13 |
| Pooled realized core | 24/24 | 22/22 | 17/19 | 8/13 |

Thus all three stock/core-weighted full-sample advantages over lagged reverse
under 2 of 19 six-month omissions and 5 of 13 twelve-month omissions. For
origin-stock weighting, the full difference is −0.0000030355228034. Omitting
August 2023 through January 2024 gives +0.0000003873272568; omitting June 2023
through May 2024 gives +0.0000030247176635. Single-month stability does not
extend to all longer blocks in this sample.

All four weightings still favor the blend over expanding pooled and identity
transition baselines after **every** reported omission. Those comparisons
remain in the output alongside the less stable lagged comparison. Identity
transition scoring is a different target from stock persistence, so this does
not overturn the retained unfavorable stock-forecast benchmarks.

These results describe sensitivity to changing which months are evaluated,
not why a period differs, a prospective regime change or a calibrated sampling
distribution. Ranges and sign counts are not a block bootstrap, confidence
interval, significance test or new holdout. The observations are revised,
rounded, seasonally adjusted survey aggregates with dependent endpoints and
reused training histories; outside-universe movements are excluded. No
individual calibration, demographic fairness, causal institutional conclusion,
whole-society validity or Lean proof follows.

## Reproduce

Run from the repository root with a new output path outside the empirical tree:

```sh
python -m empirical.v24.blend_block_influence --output /tmp/blend-block-influence.json
python -m unittest tests.test_blend_block_influence -v
python -O -m unittest tests.test_blend_block_influence -v
```

The CLI verifies retained local source hashes, refuses overwrites and protects
the empirical input tree, including paths through symlinks. It hashes the
matched input report and records the source CSV hash. These checks establish
local consistency, not external source authentication. The large, regenerable
report is deliberately not committed. The API also accepts explicit distinct
positive block lengths shorter than the sample, reporting all such blocks;
that is scenario analysis, not a data-driven optimal-length selector.

Tests independently sum each retained sample directly, reconstruct all
omitted memberships and exact full-sample contributions, reconcile one-month
results, exercise ties and unequal weights, reject invalid chronology and
numeric inputs, and check nonmutation, provenance and CLI protections.
