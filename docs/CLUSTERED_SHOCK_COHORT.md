# Fixed-cluster common labor shocks in evolving exit trajectories

`simulate_clustered_shock_cohort` is an opt-in wrapper around the existing
bounded cohort engine. Supply `labor_clusters`, a complete resident-ID to bounded
ASCII cluster-label mapping, and the usual public priority-cohort configuration.
`clustered_shock_ensemble` uses the existing run-level summary/work guards.
No public default or prior retained trajectory changes.

After actual admission, each nonempty survivor cluster receives a fresh common
E/U/N quantile, independently across clusters and opportunities. Membership
stays fixed when people depart; survivors are never regrouped to refill a
cluster. Current marginal transition rows, rolling values, myopic policy
choices, fiscal timing, occupied slots and immutable baseline traits remain
unchanged. Clusters can cross owners, but this supplies no empirically estimated
household, employer, sector or geography structure.

Draw clusters in order of their first **surviving** global-priority member and
members in priority order. Cluster labels only identify membership; renaming
them does not alter draws. Singleton or fully deterministic clusters use the
legacy per-resident draw convention. Empty clusters consume no labor draw.
Thus all singleton clusters reproduce independent trajectories seed-for-seed,
and one whole-roster cluster reproduces the previous common-shock trajectories,
including departures. Input permutation and horizon prefixes are reproducible.
Other clusterings change draw consumption, so shared seeds are not matched
causal contrasts. Policy and labor use successive draws of the same local RNG;
there is no reused latent shock or separate persistent resident random stream.

The new schema records the mapping in the hashed inputs. The old independent
opportunity auditor rejects this schema rather than claiming it replays the
new law. The wrapper does not expose combinations with lottery/state gates.
Limits remain 100 residents, 12 opportunities and the existing ensemble budget.

## Retained source-linked scenarios

```
python -m empirical.v24.clustered_shock_cohort --output /tmp/clustered.json
python -m unittest discover -s tests -p test_clustered_shock_cohort.py -v
```

The balanced source-margin 100-person roster uses consecutive-priority clusters
of sizes 1, 5, 20, 100, eight declared seeds 0..7, six opportunities and 25 exit slots.
All sizes and seeds are retained without result selection. Aggregate fiscal
sample means are approximately 14589.75, 13910.88, 14291.76, 15431.34 respectively.
They are not monotone in cluster size in these samples, and do not establish a
population ordering, effect size, causal contrast or welfare ranking. Size 1
and 100 reproduce previous run outcomes exactly (schema hashes intentionally
change). Sample MCSE remains conditional on stipulated simulation assumptions.

CPS supplies only marginal transition inputs. Cluster assignment and size,
ownership, priority and fiscal rewards remain synthetic. Source model forecast
limitations and revised-vintage inputs remain. This integration is not a
calibrated social dependence model or a Lean proof. Fixed-cohort analytical
covariance modules cannot be substituted for this evolving exit process.

Tests replay intermediate-cluster quantile tickets independently, compare both
extreme couplings with legacy paths including exits, check labels/order/prefix,
input and global-RNG immutability, invalid mappings, old-auditor rejection,
retained report parity and output protections.
