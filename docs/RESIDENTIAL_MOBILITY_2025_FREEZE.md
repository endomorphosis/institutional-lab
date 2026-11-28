# Frozen temporal transfer protocol for ACS 2025 mobility endpoints

This commit freezes **predictions and scoring, not a result**. It reuses the
published state weight of 0.8910513350292882 from the [2022→2023 calibration
transition](RESIDENTIAL_MOBILITY_SHRINKAGE.md). The three predeclared candidates
are 2024 state-age persistence, 2024 US national-age persistence, and their
fixed blend. No 2025 outcome weights, estimates, or margins of error are used
to build the packet or tune a method. No additional model is selected here.

The [frozen packet][packet] pins the source digests, exact ordered probability
matrix digest, schema, model order and evaluation protocol. The exact matrix is
regenerated from the retained 2024 B07001 summary and independently reconstructed
from the 2024 delimited source. It contains 765 cells (all 50 states and DC,
15 age bins each), five exhaustive categories and three methods. Rational
weights and source ratios are used through cell calculations; scores are
displayed as binary64 after state accumulation. Ties are determined exactly
within state, not from rounded display scores.

## Scoring commitments before retrieving outcomes

- **Primary:** 2025 population-weighted mean within-state-age excess Brier,
  the mean of per-cell sums of squared prediction minus observed-share gaps.
- **Secondary:** equal weight for the 51 state/DC populations with target
  age weights within each state; national error after pooling with target
  state-age composition; full per-state scores and exact winners with ties.
  National pooling may conceal offsetting local errors.
- Require the planned official sources, archive source digests, retain
  the 90% estimate MOEs, check universe, category labels and any methodology
  changes, and require all 51 state/DC rows plus national reconciliation.
  Record an incompatibility as blocked rather than silently dropping rows,
  changing the method set or modifying the target.
- The target composition is used for scoring only. No candidate forecasts
  the population totals. No geographic holdout, MOE covariance, sampling
  significance or independence is assumed.

The [Census release schedule][release] lists October 29, 2026. The target was
already public when this packet was made, so it is **not** a prospective
forecast timestamped before public release. No outcome values were retrieved
to create this freeze. Later evaluation should separately identify the
verified freeze commit and the actual retrieval provenance. The score
function currently takes already validated aggregate rows; it is not a
downloader or independent verifier of target vintage.

This is an age-and-geography current-resident endpoint benchmark, not a
departure hazard, transition history, causal institutional ranking,
measurement of exit discipline, or calibration of the society engine.
Blending national shares can assign positive mass to local structural zeros
(e.g. different county, same state in DC); this is the unchanged descriptive
benchmark. Lean checks a two-category integer mass identity and shared-zero
support, not the source values, Python implementation, or predictive skill.

```sh
python -m validation.acs_mobility_2025.freeze
python -m validation.acs_mobility_2025.independent_review
```

[packet]: ../validation/acs_mobility_2025/packet.json
[release]: https://www.census.gov/programs-surveys/acs/news/data-releases/2025/release-schedule.html

The [later outcome report](RESIDENTIAL_MOBILITY_2025_RESULTS.md) evaluates
this unchanged packet on the separately retrieved 2025 release.
