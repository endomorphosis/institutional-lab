# Paired errors on common reference bins

The [forecast-probability diagnostic](BLEND_RELIABILITY_BINS.md) bins each model
separately. Its bin means therefore describe different months. This companion
instead assigns each month to a fixed bin using its frozen **lagged** forecast
for a given origin/destination cell. Every method is evaluated on that same
membership. Bounds describe the reference forecast, not each model's forecast.

For all nine transition cells, ten bins [0,.1), ..., [.9,1] retain their endpoint
identities, count, model residual means and mean squared residuals. All three
blend-minus-baseline comparisons retain lower-loss, tied and higher-loss month
counts. Negative paired squared-residual differences favor the blend. Empty
bins have null means, zero counts and zero full-sample contributions.

A bin's full-sample contribution is the sum of its paired squared-residual
differences divided by the full endpoint count, not its own count. Summing these
contributions exactly reproduces the unbinned comparison. Count-weighted model
losses also reconcile with the validated destination-residual diagnostic.
Arithmetic is exact rational arithmetic; validation remains active under -O.

This is a retrospective reference-conditioned error comparison, not each
model's reliability diagram. Reference and bin choices follow prior inspection
of the same development sample. Cell partitions differ: a bin number does not
define a common origin-wide subset. Sparse bins are unstable. No forecasts are
refitted or selected, and no upstream reports or source snapshots are changed.

The observations are revised, rounded, seasonally adjusted aggregate survey
flows; outside-universe movements are excluded. Monthly endpoints and reused
training histories are dependent. These descriptions establish no independent
holdout, individual calibration, demographic fairness, confidence interval,
significance, causal institutional effect, whole-society validity or Lean proof.
Local source hashes do not authenticate the observations externally.

## Reproduce

Run from the repository root with a new output path outside the empirical tree:

```sh
python -m empirical.v24.blend_reference_bins --output /tmp/blend-reference-bins.json
python -m unittest tests.test_blend_reference_bins -v
python -O -m unittest tests.test_blend_reference_bins -v
```

The CLI verifies local source hashes, refuses overwrites and includes hashes of
both frozen input reports and their validated residual summary. A large
regenerable report is deliberately not retained in the repository. Tests
reconstruct memberships and losses, exercise method/reference disagreement,
ties, empties, cancellation, malformed inputs, nonmutation and CLI protections.
