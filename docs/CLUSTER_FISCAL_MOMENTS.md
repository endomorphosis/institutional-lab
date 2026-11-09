# Conditional owner-receipt covariance across independent labor clusters

`cluster_fiscal_moments(cluster_counts, matrix, rewards, discount)` gives exact
one-transition net receipt means and covariance for two owners. Each cluster
supplies a 2-by-3 table of current owner/E/U/N counts. At most 100 residents are
supported; empty clusters are omitted and an empty cohort is allowed. Probabilities,
nonnegative net rewards and discount in [0,1) use the existing exact 32-bit guards.

Within each cluster, every common-quantile interval yields a two-owner receipt
vector. Weight its centered outer product by the exact interval width. Independent
clusters contribute additive means and covariance matrices. Cross-owner covariance
therefore arises from shared clusters, not merely sharing a transition matrix.
For comparison, the independent-resident covariance has zero off-diagonal terms
because the two owners have disjoint resident sets. The aggregate receipt variance
is C00 + C11 + 2*C01, not just the sum of owner variances.

Receipts equal discount times post-transition **net rewards**. They exclude
extraction, terminal PV, destination benefits and resident welfare. The roster is
fixed before this single transition: no policy choice, admission or exit selection
is modeled. Do not use these values as unconditional moments of the evolving
exit simulator. Reordering cluster tables changes only display order, not moments.

## Source-linked fixed-roster diagnostic

```
python -m empirical.v24.cluster_fiscal_moments --output /tmp/fiscal-moments.json
python -m unittest discover -s tests -p test_cluster_fiscal_moments.py -v
```

The same balanced 100-person source-margin roster, pooled 2022–2023 transition rows,
net rewards 6/1/2 and discount 19/20 are used in all cases. Priority-contiguous cluster
sizes 1,5,20,100 are retained alongside owner-sorted size 5 groups. All preserve total
owner/state counts and marginal expected receipts. Owner-sorted groups also change
within-cluster labor composition, so this is not a pure ownership intervention.

Cross-owner receipt covariance is 0 for singleton clusters, about 50.67 for
priority-contiguous size 5, and 861.17 for one whole-cohort cluster. Owner-separated
size 5 clusters have zero cross-owner covariance by construction. Aggregate receipt
variance is approximately 215.48 for priority size 5 versus 207.89 for owner-sorted
size 5, despite identical marginal means. These are stipulated reward-units-squared,
not currency-denominated empirical volatility estimates or a welfare ranking.

CPS marginal transitions identify neither cluster structure nor fiscal rewards.
Source stocks are revised-vintage; parameter/survey uncertainty is excluded. Prior
long-horizon forecast limitations remain, and no institutional validity follows.
Exact arithmetic with independent oracle checks is not a Lean proof. Clustering
need not always increase every fiscal variance or imply positive covariance under
arbitrary reward/state compositions.

Tests enumerate independent quantile grids for two clusters across all 81 four-person
initial-state configurations, check means/covariance/aggregate variance, owner-separated
zero covariance, empty/100-person/deterministic boundaries, invalid inputs, retained
source-report invariants and CLI protections.
