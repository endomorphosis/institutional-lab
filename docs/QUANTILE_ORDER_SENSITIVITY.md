# Nominal category ordering is a dependence assumption

The common-uniform labor shock uses an E/U/N cumulative category order. Those
labels are nominal, not ranks. Reordering them preserves every person's
conditional transition probabilities but can change the joint count law.
`quantile_order_sensitivity(counts, matrix)` enumerates all six common
destination orders and maps outcomes back to the original E/U/N labels.
Origin labels/counts are never permuted. The prior EUN case is unchanged.

The bounded exact diagnostic accepts the same 0..100 survivor counts and exact
transition rows as `survivor_count_moments`. It reports conditional expected
counts, invariant independent covariance, each shared-quantile count law and
covariance, and coordinate variance minima/maxima with **all** tied orders.
No random samples, fitted dependence parameters or simulation defaults change.

## Source-linked example

```
python -m empirical.v24.quantile_order_sensitivity --output /tmp/order-report.json
python -m unittest discover -s tests -p test_quantile_order_sensitivity.py -v
```

The retained report uses December 2023 apportioned counts 60/2/38 and the
existing pooled 2022–2023 transition matrix. It conditions on this roster
without admission or policy selection. Across six category orders, next-step
unemployment **count variance** ranges from approximately 55.95 to 104.42,
while the expected count is identical. E variance ranges 211.32–218.48 and N
167.97–208.13. These are people-squared units, not percentage-point errors or
uncertainty in the published population stock. They are not variance estimates
from observed paired residents and not a causal, welfare or institutional test.

Only these six quantile constructions are enumerated: the ranges are **not**
sharp bounds over every coupling consistent with the marginals. Reversed orders
can produce identical count laws; tied scenarios are retained rather than
presented as independent evidence. A single starting-state cohort has identical
covariance across orders, and an empty roster remains a point mass at zero.

CPS marginal rows do not identify the category order or cross-person dependence.
The starting roster is synthetic and source stocks are revised-vintage. Earlier
inspected forecast benchmarks lose to persistence at longer horizons. This
sensitivity calculation does not validate the transition model. Exact Python
arithmetic and oracle tests are not Lean proofs.

Tests enumerate rational quantile tickets independently for all six orders,
verify mapped laws/covariance and baseline parity, guard invalid inputs, and
reproduce the retained report including no-overwrite/input-tree CLI protection.
