# Common priority with heterogeneous bounded owner values

`empirical_exit_priority.evaluate_priority_values` is a separate conditional
partial-identification assay. Existing homogeneous/nested-demand assays, frozen
suites, sources and defaults are unchanged. There is no new CLI or Lean theorem.

It retains nested stipulated demand margins `0 <= l <= h <= 1`, transported
common affordability interval `[aL,aU]`, positive normalized adult-equivalent mass,
common nonnegative cost and admission slots, and nonnegative extraction gain.
Instead of uniform owner PV, supply `owner_value_lower <= owner_value_upper`,
both nonnegative. Each individual has one **fixed action-invariant** net owner PV
inside this interval and a **common action-invariant strict priority rank**.
Association among values, priority, affordability and demand is unknown. No owner
values, willingness or priority ranks are empirically estimated.

Use requires `assume_emergency_capacity_transfers=True`. Capacity is fixed under
both actions, and affordable willing departures are permitted, without additional
legal, information or practical friction constraints. Admission is work-conserving
and takes the first eligible people in the same priority order up to the same cap.
These assumptions do not identify actual relocation transport or causal effects.
Mass is normalized, not a sample size; cost is nominal USD; values and payoffs use
a common stipulated currency PV. Utilities are not inputs: demand margins are
supplied directly. Source/profile hashes provide traceability, not authenticity.

## Counterfactual selection and exact signed losses

Let x be affordable low-demand share and d affordable incremental-demand share.
The same feasible polygon as the nested-demand assay applies:

```
0 <= x <= l; 0 <= d <= h-l
max(0,aL-(1-h)) <= x+d <= min(h,aU)
s=slots/mass; a=min(s,x); b=min(s,x+d)
```

Among low-demand applicants, high-action selection is a subset of low-action
selection under a common priority. If z is their overlap, feasible overlap obeys
`max(0,b-d) <= z <= a`. High-only selected share is `b-z`, low-only selected share
is `a-z`. These are **counterfactual** selections of the same population, not
observed movements or people returning after a move.

Owner loss is departed net value under high action minus departed net value under
low action. Counts may be nondecreasing while this signed value difference is
negative. With bounds vL,vU, both extrema at a given x,d use minimum overlap
`z=max(0,b-d)`:

```
loss_lower / mass = vL*b-vU*a+(vU-vL)*z
loss_upper / mass = vU*b-vL*a-(vU-vL)*z
```

These are continuous piecewise affine over the polygon. Exact rational vertices
of the partition by `x=s`, `x+d=s`, **and `d=s`** suffice. Both endpoints, payoff
interval `gain-[upper_loss,lower_loss]` and classification are returned. For signed
losses classification translates loss bounds and gain by the same nonnegative
constant before calling the unchanged classifier; inequalities and ties are
preserved. No clipping of negative losses occurs.

## Constructive witnesses

Each endpoint includes the affordable/not-affordable by low/incremental/outside
high 2×3 margin table, capped admission a,b, overlap z, high-only and low-only
shares, and fixed value assignments. The common strict priority is constructed
by placing blocks in this order:

1. Overlap low-demand applicants (z).
2. High-only incremental applicants (b-z).
3. Low-only displaced low-demand applicants (a-z).
4. Unselected low-demand applicants (x-a).
5. Unselected incremental applicants (d-(b-z)).

Arbitrary strict ordering within nonempty blocks realizes the aggregate counts.
At low action block 2 is ineligible; at high action it can fill capacity before
block 3. If capacity is not filled all eligible applicants are selected and
unselected blocks are empty. The remaining people do not apply affordably under
either action and may appear anywhere without affecting selection.

For the lower-loss witness high-only people get vL and low-only get vU; reverse
those assignments for the upper-loss witness. Overlap and all other people get
vL. Each assignment is fixed across the two counterfactuals. Endpoint witnesses
may represent different feasible worlds, not one estimated joint distribution.
No replacement benefits or gross-receipt double counting is added.

## Synthetic contrast

```python
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_priority import evaluate_priority_values
result = evaluate_priority_values(load_capacity_profile(),
    low_demand_share=.5, high_demand_share=1,
    adult_equivalent_mass=1000, moving_cost_usd=0, slots=500,
    owner_value_lower=1, owner_value_upper=3, extraction_gain_pv=0,
    assume_emergency_capacity_transfers=True)
```

At zero cost affordability is one. Both actions admit 500, giving **zero
incremental departed count**, but the exact owner loss interval is **[-1000,1000]**.
Incremental-demand applicants can replace selected low-demand applicants, and
those two groups may have different fixed owner values. Thus gain zero has an
indeterminate payoff classification rather than a uniform-value tie.

Uniform vL=vU reduces exactly to the previous nested-demand owner-loss envelope.
No slots or no incremental demand gives zero loss. Unlimited slots prevent
crowding out, so nonnegative individual values give nonnegative loss. Tests
independently enumerate finite cohorts' affordability, common priority permutations
and fixed endpoint-value assignments, alongside witness and invalid-input checks.

```sh
python -m unittest tests.test_empirical_exit_priority -v
```

These are mathematical bounds conditional on explicit assumptions, not identified
actual owner incentives, observed migration rates, empirical priority/value data,
causal institutional effects, ESS or whole-society validation. No survey confidence
interval, finite-person refinement theorem or new Lean proof is claimed.
