# Finite-cohort resolution sensitivity

This separate assessment repeats the source-margin cohort experiment at
n=20, 40 and 100. It preserves the December 2023 stock shares, pre-origin
pooled transition fit, ownership constructions, priority rules, eight seeds
0..7 and six physical opportunities. Each owner initially has n/2 residents;
destination capacity is exactly n/4 (5, 10, 25). No simulator default changes
and no resolution is selected using its outcomes.

## Integer representation changes

Hamilton apportionment produces E/U/N counts 12/0/8, 24/1/15 and 60/2/38.
The n=20 cohort loses the initially unemployed state entirely despite a
strictly positive source stock share. Each case retains exact integer shares,
signed share errors and absent-state labels. U can subsequently appear through
labor transitions, but that does not restore the missing initial composition.

Balanced and E-first assortative ownership both preserve each resolution's
aggregate margins and equal owner sizes. Their integer joint distributions and
state-dependent round-robin priority associations can change with rounding.
These are synthetic joint assignments, not source-identified ownership data.
All n=100 constructions and four raw ensemble hashes exactly reproduce the
preceding source-margin assessment.

## Initial-population denominators

`institutional_lab.cohort_resolution.normalize_runs(vectors, n=...)` accepts
whole-run exact outcomes in the existing six-component order:

| Outcome | Denominator |
|---|---:|
| Owner 0 discounted fiscal total | Initial owner 0 population n/2 |
| Owner 1 discounted fiscal total | Initial owner 1 population n/2 |
| Destination occupancy | Initial total population n |
| Owner 0 departures | Initial owner 0 population n/2 |
| Owner 1 departures | Initial owner 1 population n/2 |
| Aggregate discounted fiscal total | Initial total population n |

These denominators remain fixed after departures. Normalized owner fiscal
outcomes average to aggregate per-resident fiscal outcome; normalized owner
departure rates average to the occupied fraction. The API checks raw population
and fiscal identities, then scales each exact run vector and recomputes exact
sample statistics. With diagonal scaling D, means equal D times raw means and
covariance equals D times raw covariance times D. MCSE is scaled correspondingly,
with the existing finite/display-underflow guards. Covariance entries carry the
product of their two outcome units; fiscal units are stipulated discounted
currency, not observed dollars of government revenue.

## Interpretation and reproduction

```
python -m empirical.v24.cohort_resolution --output /tmp/cohort-resolution.json
python -m unittest discover -s tests -p test_cohort_resolution.py -q
```

The runner retains normalized run vectors, exact summaries, raw ensemble and
trajectory hashes, stock construction and verified source provenance rather
than duplicate histories. Construction and fitting are unaffected by valid
2024 data changes. Whole-file provenance can still record such changes.

For example, balanced-priority sample aggregate fiscal flow per initial
resident is approximately 160.76, 138.17 and 145.90 at the three resolutions.
This nonmonotone sample sequence is not a continuum-convergence test or an
accuracy ranking. Normalization removes arithmetic scale, not stochastic,
behavioral or compositional differences. Two common owner policies affect all
residents at every n, so increasing n does not turn them into independent
observations or guarantee improved MC precision. Shared seeds also do not
establish matched causal contrasts because draw counts differ with population
and departures. No additional confidence interval or empirical parameter
uncertainty is claimed.

Source margins and transition inputs do not identify fiscal rewards,
affordability, ownership, priorities or policy cadence. The CPS core previously
lost to persistence in inspected development forecasts. These bounded,
runner-defined scenarios neither validate a whole society nor recommend a
population resolution or institution.

Tests verify exact diagonal covariance scaling, MCSE scaling, normalized linear
identities, zero variance and guards, missing initial U at n=20, n=100 exact
baseline parity, future-data invariance, report reproduction and CLI safety.
