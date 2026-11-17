# Descriptive age-composition and within-age-rate decomposition

The DC PUMS pooled changed-residence share among current residents aged one or
older fell from **20.97868% in 2023 to 19.97371% in 2024**, a full-estimate change
of **−1.00497 percentage points**. This audit separates the arithmetic change
into age-composition and within-age-rate terms. It uses the same 15 age bins
and hash-verified sources as the [transfer audit](PUMS_MOBILITY_TRANSFER.md).

| Symmetric component | Percentage-point contribution |
|---|---:|
| Age composition | +0.00828 |
| Within-age changed-residence rates | −1.01325 |
| Pooled change | −1.00497 |

Thus the age-composition term slightly offsets the negative within-age-rate
term in this particular descriptive split. This is not causal attribution.

## Exact calculation

For each age bin a, let w0 and w1 denote its shares of the age-one-plus
population in 2023 and 2024, and let r0 and r1 denote its changed-residence
shares. Compute

- Composition: `(w1-w0)*(r1+r0)/2`.
- Within-age rate: `(r1-r0)*(w1+w0)/2`.

Their sum is exactly `w1*r1-w0*r0`. Summing all 15 bins gives the difference
between the two pooled changed-residence shares. The symmetric midpoint split
shares the interaction between the two terms, rather than privileging one year
as the fixed-weight reference. Other decompositions can allocate the interaction
differently. Swapping the years reverses both terms.

The report retains all bin weights, rates and contributions, plus both pooled
estimates, as exact rational strings and display floats. Arithmetic uses
`Fraction`; the identity residual is exactly zero, not merely small after
rounding. Values are proportions; multiply by 100 for percentage points.
No replicate columns are used in the decomposition.

## Reproduce

```sh
python3 -m empirical.pums_mobility.decomposition
python3 -m unittest empirical.tests.test_pums_decomposition -v
```

The report is `validation/pums_mobility_decomposition/report.json`. The loader
preserves source hashes, checks aggregate partitions and the existing official
PUMS verification checks. This adds no person rows or new external source.

## Boundaries

These are repeated cross-sectional endpoint estimates for current DC residents,
not a panel tracking the same people. The within-age term can reflect changes
in who occupies each bin and many other differences; it does not isolate an
individual behavioral change, departure hazard, policy response or mechanism.
MIG 2 and 3 are combined, as in the pilot; this is not B07001's estimator.

The decomposition supplies no standard errors, confidence intervals, statistical
significance or all-error bounds. It neither pairs replicate indices across
years nor assumes the surveys are independent. The observed change is not a
causal effect. This retrospective, one-state comparison is not untouched
forecast validation, institutional evidence, or calibration of a society model.
No simulator default, earlier report or Lean theorem changes. The exact Python
identity checks are executable tests, not a new formal proof.

## Reference-order sensitivity

A separate exact audit tests the two endpoint-reference arithmetic paths. First
change weights holding 2023 rates fixed, then rates at 2024 weights; alternatively
change rates at 2023 weights, then weights at 2024 rates. Neither describes an
observed temporal sequence or intervention.

| Allocation | Composition (percentage points) | Within-age rate (percentage points) |
|---|---:|---:|
| Composition first | +0.02405 | −1.02902 |
| Rates first | −0.00750 | −0.99748 |
| Symmetric midpoint | +0.00828 | −1.01325 |

Both paths total −1.00497 percentage points. **Even the sign of the small
composition contribution depends on the reference order**; the negative
within-age-rate term persists under these two endpoint allocations. Thus the
positive symmetric composition term above must not be presented as a
reference-independent finding.

For each bin the interaction is `(w1-w0)*(r1-r0)`. Its pooled value is
−0.03155 percentage points. Allocating that interaction to composition rather
than rates moves between the two paths. The symmetric split gives each term
half the interaction and is exactly their midpoint. The audit retains per-bin
and pooled exact rationals and checks both paths and midpoint identities.
The range between paths is allocation sensitivity, not a statistical interval
or bounds on possible causal effects. All existing reports remain unchanged.

```sh
python3 -m empirical.pums_mobility.decomposition_order
python3 -m unittest empirical.tests.test_pums_decomposition_order -v
```

Output: `validation/pums_mobility_decomposition_order/report.json`. This reuses
one validated decomposition evaluation and its provenance without rereading
inputs. All scope and uncertainty limitations above continue to apply.

[Seven Lean integer identities](DECOMPOSITION_ORDER_FORMAL_BRIDGE.md) now verify
the denominator-cleared path, interaction and midpoint algebra. Executable
bridge tests compare the polynomials with every retained cell, without claiming
formal refinement of Python or validation of the survey data.
