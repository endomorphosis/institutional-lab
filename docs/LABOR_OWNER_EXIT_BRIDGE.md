# Empirical labor dynamics → stipulated owner value → exit stress

`empirical_labor_exit_bridge` connects an empirical transition component to the
existing comparative-incentive assays. It is a separate conditional bridge, not
another fitted institutional regime. Old source snapshots, defaults and exit
assays remain unchanged; there is no new Lean proof.

The bridge transports a fixed CPS E/U/N transition mechanism to a stipulated
synthetic adult cohort, computes finite-horizon expected owner contributions and
passes their supported range and cohort mean to the existing common-priority
mean-value exit assay. Both transport assumptions require explicit literal True:
`assume_cps_transitions_transfer` and `assume_emergency_capacity_transfers`.
CPS employment and SHED affordability have different universes; no observed joint
population, household link or affordability/employment association is inferred.

## Exact finite-horizon value calculation

For exact stochastic matrix P, nonnegative state-specific **net** owner receipts r,
discount δ in [0,1], and horizon H:

```
v_i = sum(t=1..H) δ^t (P^t r)_i
v(H) = δ P (r + v(H-1)), v(0)=0
```

Exit occurs before next-period receipts, so there is no t=0 reward. Values are
risk-neutral **expected** discounted contributions conditional on initial labor
state, not realized lifetime fiscal paths. Core transitions and receipts are
held action-invariant: extraction changes stipulated demand, not P or rewards.
Immediate extraction gain is separate. Receipts must already be net of relevant
costs; replacement value, gross revenue and a second discount factor are not added.

Rewards, discount, horizon, demand, admission priority and initial E/U/N shares
are explicit scenario inputs, **not empirical fiscal estimates**. There is no
ACS income-to-wage/tax conversion. Initial shares sum exactly to one. Values for
all three states are computed because zero-initial-share states may be visited
later, but only positive-initial-share values enter the starting value support
and its mean. Exact integer/Fraction inputs are bounded to 32-bit numerators and
denominators; H is a nonboolean integer 0–12; derived PV/mean fractions are bounded
to 2048 bits. Excess precision/work is rejected rather than sent to unbounded
rational operations. Floats are not accepted by the exact public API. Discount 1 is allowed because
the sum is finite; it is not an infinite-horizon valuation.

The runner normalizes **published rounded decimal flow masses exactly**, pooling
January 2022–December 2023 by origin. It never converts binary fitted floats into
Fractions. The CSV exact parser accepts only bounded plain decimal tokens
(up to 10 integer and 6 fractional digits), rejecting scientific exponents before
Fraction construction. Exact normalization of published survey values is not a claim that
underlying human transition probabilities are exactly known.

## Why the result is an outer envelope

The actual conditional values form a three-point support with stipulated state
shares. The existing mean-value assay keeps only its supported minimum, maximum
and mean, dropping the discrete support restriction and preserving unknown
association with affordability/demand/priority. Hence its signed owner-loss and
payoff intervals are conservative **OUTER bounds**, not sharp attainable bounds
for the labor-state distribution.

A whole outer interval on one side of gain implies a conditional payoff sign
under all retained assumptions. `indeterminate` may instead be caused by relaxation
looseness; it does not establish two actually attainable labor-state outcomes.
Relaxed continuous-value witnesses are deliberately omitted. Their assay hash,
actual state values/shares, exact DP trace, support, mean and input/profile hashes
remain available for audit. No priority/value-state association is estimated.

## Runner-defined stress demonstration

```sh
python -m empirical.v24.labor_exit_bridge --output runs/labor-exit-stress.json
python -m unittest tests.test_empirical_labor_exit_bridge -v
```

The runner verifies both retained CPS and SHED source artifacts, records both
verification results and hashes, and refuses overwrites or empirical input-tree
output. Sources are hash-verified locally, not externally authenticated. The
retained report is `validation/empirical_labor_exit_bridge/stress_assessment.json`.

All scenarios use normalized mass 1,000; initial E/U/N shares (.60,.05,.35); net
per-period receipts (6,1,2) in a common stipulated currency; δ=.95, H=12; demand
shares l=.4,h=.8; nominal moving cost $500; immediate extraction gain 1,000.
Compare fitted core dynamics to identity persistence, holding those inputs fixed.
Across exit environments only permission and admission slots change. These are
not named political regimes or estimates of actual sovereign behavior.

| Labor dynamics | Exit environment | Signed owner-loss outer envelope | Conditional envelope classification |
|---|---|---:|---|
| Fitted CPS core | Blocked | [0,0] | Strict extraction |
| Identity | Blocked | [0,0] | Strict extraction |
| Fitted CPS core | 100 slots | [−2125.253,2632.651] | Indeterminate |
| Identity | 100 slots | [−4366.579,4541.242] | Indeterminate |
| Fitted CPS core | 1,000 slots | [2029.593,18648.977] | Strict restraint |
| Identity | 1,000 slots | [698.653,20959.580] | Indeterminate |

Fitted-core PVs are approximately (46.622,34.169,25.370), mean 38.561. Identity gives
(52.399,8.733,17.466), mean 37.989. Labor turnover changes conditional future value
and the resulting sufficient exit-discipline condition under the same fiscal
assumptions. It does not demonstrate a causal institutional ranking or validate
those fiscal inputs. Signed losses can be negative with finite slots because
counterfactual admission displaces different-value applicants; these are not
return migrations.

All outcomes and the identity counterfactual are retained, without selection or
probabilistic model averaging. No measured institutional payoff, causal effect,
ESS, survey confidence interval or whole-society validation is claimed. Existing
labor forecasting failures are not erased by this conditional bridge.
