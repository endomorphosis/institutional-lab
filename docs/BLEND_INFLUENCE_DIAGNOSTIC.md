# How much does one evaluation month matter?

This companion to the [matched Brier evaluation](ONLINE_BLEND_BRIER.md) asks
whether its mean blend-versus-baseline comparisons depend on a single endpoint.
For each of the same 24 origin/target pairs, it removes that pair from the
summary and recomputes each paired mean across the remaining 23. The blend and
all baseline matrices, training data and predictions remain frozen. This is
**evaluation-sample sensitivity**, not leave-one-out retraining or
cross-validation. Later predictions may already have used a subsequently omitted
month in their original training histories.

The diagnostic retains all 24 omission results for each baseline and each
weighting: three equal-month row-weighted scores and the pooled realized-core
score. For the latter, removing an endpoint removes its target core mass from
both numerator and denominator. Negative paired differences favor the blend;
positive differences favor the baseline. Ranges and direction counts include
exact ties. No new model or evaluation subset is selected for a preferred result.

## Observed development sample

For blend minus lagged excess Brier, the full-sample equal-row difference is
+0.0000017673. Removing one month produces differences ranging from
−0.0000202713 to +0.0000168931: 9 omissions favor the blend and 15 favor lagged.
The smallest remaining difference follows omitting target March 2023; the
largest follows omitting target January 2023. This exposes how little the
full-sample equal-row ordering says about this particular set of months.

For origin-stock, equal-month realized-core, and pooled realized-core weightings,
the blend has lower scores under all 24 single-month omissions. Their respective
remaining ranges are −0.0000043103 to −0.0000011315, −0.0000043096 to
−0.0000011312, and −0.0000042834 to −0.0000011130. This is a finite-sample
sensitivity finding, not proof that those rankings generalize. The outcome-based
realized-core weights remain retrospective, and pooled and equal-month scores
answer different questions.

The data are revised, rounded and seasonally adjusted aggregate survey
estimates. The endpoints and training histories are dependent, the development
sample was already inspected, and omission ranges are **not confidence
intervals, significance tests or new holdout results**. No individual calibration,
causal institutional conclusion, whole-society validation or Lean proof follows.

## Reproduce

```sh
python -m empirical.v24.blend_influence_diagnostic --output /tmp/blend-influence.json
python -m unittest tests.test_blend_influence_diagnostic -v
```

The [retained report](../validation/blend_influence/development.json) stores
all omissions, exact rational values and a hash of the matched report. The CLI
verifies the retained source bundle, refuses overwrites and protects the
empirical input tree. Tests independently recompute retained means directly,
check ties and malformed inputs, preserve upstream data, and reproduce the
report. Source checks verify retained files locally, not external authenticity.
