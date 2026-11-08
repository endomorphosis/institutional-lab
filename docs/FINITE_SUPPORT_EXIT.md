# Preserving the complete labor-derived owner-value law

`empirical_exit_finite_support.evaluate_finite_support_exit` sharpens the previous
range+mean relaxation by retaining exactly three labeled state values and their
fixed shares. It is a separate assay; old modules, source snapshots, defaults and
reports are unchanged. Sharpness means **divisible normalized mass under explicit
assumptions**, not finite physical people, an identified empirical joint or a new
Lean theorem.

All previous structural assumptions remain: nested stipulated demand, fixed common
affordability/cost, permitted departures without other frictions, the same strict
admission priority/cap under both actions, and fixed nonnegative owner PVs. Unknown
association between state/value, affordability, demand and priority remains free.
Emergency-savings transport requires explicit acknowledgment. Exact input shares
sum to one; tied values and zero-share states retain their labels. There are only
three support states. Shares/scenario inputs have 32-bit numerator/denominator
limits; supported PV inputs have 2048-bit limits, matching the preceding bounded
labor DP. No arbitrary-size transport LP or factorial search is used.

## Tail-integral optimization

Sort the fixed value law. Let L(t) integrate its lowest t mass and U(t) its highest
t mass, retaining fractional atoms where necessary. For feasible affordable
low-demand mass x and incremental-demand mass d, define
`a=min(s,x)`, `b=min(s,x+d)`, `z=max(0,b-d)`, `p=b-z`, `q=a-z`.
Then the attainable signed owner-loss interval at that x,d is:

```
mass * [L(p)-U(q), U(p)-L(q)]
```

Because p+q≤1, top-positive and bottom-negative tails are disjoint. Rearrangement
attains each endpoint; the remaining mass is neutral. Minimum overlap z suffices:
reducing overlap adds equal positive/negative mass, and while p+q≤1 the top-tail
cutoff is at least the bottom-tail cutoff. Therefore the maximum cannot decrease
and minimum cannot increase. Ties do not disturb this argument.

L and U are piecewise linear, with breakpoints at sorted-support cumulative shares
and their complements. The p/q branches are d,s,0,x,x+d−s. In addition to feasible
polygon boundaries and admission lines x=s,d=s,x+d=s, all objective kinks are
covered by x=t,d=t,x+d=s+t for those tail breakpoints t. Exact rational pairwise
line intersections produce the global extrema; no numerical optimization tolerance
or survey confidence interval is involved.

## Constructive actual-value witnesses

Each endpoint allocates actual state mass to the positive and negative tails,
then greedily splits remaining neutral state mass among:

1. Overlap low-demand applicants.
2. High-only incremental applicants.
3. Low-only displaced applicants.
4. Unselected low-demand applicants.
5. Unselected incremental applicants.
6. Affordable outside-high-demand people.
7. Unaffordable low, incremental and outside-high groups.

The first five blocks give the same strict-priority realization as the preceding
assay. Each block records its three state masses, actual value contribution and
selection under both counterfactuals. The full **state×affordability×demand** table
preserves the exact fixed state shares, demand margins and source-compatible
affordability. No artificial intermediate owner value is invented. Fractional
state splitting is an aggregate construction, not a claim of divisible persons
or observed individual identities. High-only/low-only selection is counterfactual,
not actual return migration.

The old mean-only outer interval and its hash remain explicit comparators. New
bounds must lie inside that interval, but need not improve a payoff classification.
Where a three-state support is known only by assumption, these sharper results
remain conditional on that assumption.

## Matched empirical labor bridge

```sh
python -m empirical.v24.finite_support_bridge --output runs/finite-support-exit.json
python -m unittest tests.test_empirical_exit_finite_support -v
```

The runner reuses the previous verified CPS/SHED source checks and exact labor DP,
with **the same 1,000 normalized mass, rewards, shares, discount, horizon, demand,
cost and admission scenarios**. No integer-lattice tightening or favorable new
scenario is slipped into the comparison. The retained result is
`validation/empirical_exit_finite_support/stress_assessment.json`.

| Matched scenario | Previous outer bounds | Complete-support bounds |
|---|---:|---:|
| Identity, 100 slots | [−4366.579,4541.242] | [−3929.921,4279.248] |
| Identity, 1,000 slots | [698.653,20959.580] | [960.647,20959.580] |

Fitted-core and blocked scenarios are unchanged. **All six payoff classifications
remain unchanged**: the identity ample-slot lower bound still lies below gain 1,000.
The sharper distribution removes some looseness, not every inconclusive result.
No winner is selected and no causal institutional or regime ranking is claimed.

Tests independently enumerate all three-person affordability subsets, common
priority permutations and value assignments under integer-compatible margins,
using a valid synthetic open-tail profile with affordability interval [0,1]. A
separate rational-grid check exercises tail/admission partition kinks. Original
SHED cases verify exact rational witness margins and priority/value accounting.
Ties, zero shares, permission/slot zeros, state permutations, outer containment,
source verification and report reproduction are also tested.

CPS-derived values remain risk-neutral expected future receipts under stipulated
net fiscal rewards, not realized fiscal paths or measured tax values. No observed
cross-source joint, causal effect, confidence interval, finite-person theorem,
ESS or whole-society validity is established.
