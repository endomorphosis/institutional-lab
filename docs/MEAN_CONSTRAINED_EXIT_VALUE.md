# Cohort-mean-constrained counterfactual owner values

`empirical_exit_mean_value.evaluate_mean_priority_values` adds an explicit
**whole-cohort mean** owner PV to the common-priority bounded-value assay. It is
separate: previous API outputs, frozen suites, sources and defaults are unchanged.
No new CLI or Lean proof is provided.

All previous constraints apply: nested stipulated demand, common action-invariant
affordability, permitted departure without extra legal/information/friction
barriers, common work-conserving admission priority and slots, and fixed individual
nonnegative net owner values in `[vL,vU]`. The new input `owner_value_mean=µ` must
lie inside that interval. This is a **scenario assumption, not an empirical
estimate**, and covers everyone in the normalized cohort, including unaffordable
adults and nonapplicants. It is not the mean among selected departures. Emergency
capacity-to-relocation transfer must still be explicitly acknowledged.

## Fixed-group value budget

For affordable low-demand x and incremental-demand d, define
`a=min(s,x)`, `b=min(s,x+d)` and overlap `z`, where `s=slots/mass`.
Positive-coefficient people are high-only departures, `p=b-z`; negative-coefficient
people are low-only departures, `q=a-z`; everyone else is neutral, `r=1-p-q`.
Let `D=vU-vL` and `E=µ-vL`. Each group has extra-value capacity equal to group share
times D, and the total extra-value budget is exactly E. Then signed loss per
cohort mass has bounds:

```
lower = vL*(p-q) + max(0,E-(1-p)*D) - min(E,q*D)
upper = vL*(p-q) + min(E,p*D) - max(0,E-(1-q)*D)
```

The lower endpoint spends extra value on negative, then neutral, then positive
people; the upper reverses positive and negative. Thus budget feasibility and
attainment are constructive. Each group receives one fixed value
`vL + allocated_extra/group_share` (vL when its mass is zero). Neutral value is
assigned consistently to overlap, unselected applicants and all other people.
Those values and the priority ordering are fixed across the two counterfactual
actions. These are not actual return migrations.

## Overlap and global sharpness

Both global endpoints may use minimum overlap `z=max(0,b-d)`. Reducing overlap
replaces equal amounts of neutral mass by positive- and negative-coefficient
mass. Splitting those neutral values equally across the two new groups preserves
the mean and contributes zero extra signed loss, so every previously achievable
loss remains achievable. Equivalently this is a mean-preserving spread of the
coefficient distribution; its achievable minimum cannot increase and maximum
cannot decrease. This argument uses divisible normalized masses, not an asserted
finite-person realization for arbitrary rational margins.

When D is positive set `t=E/D`. At minimum overlap, p and q are piecewise among
`d`, `s`, `0`, `x+d-s` and `x`. The budget hinges occur at p or q equal to t or
1-t. Therefore it suffices to partition the existing feasible x,d polygon by:

- Admission lines `x=s`, `d=s`, `x+d=s`.
- Budget lines `x=t,1-t`, `d=t,1-t`, `x+d=s+t,s+1-t`.

The objective is continuous affine inside each resulting cell. Exact rational
pairwise line intersections cover its extrema, including degenerate polygons.
For D=0 the budget is zero and values are uniform; the implementation uses the
same exact arithmetic without division by D and redundant partition lines do
not alter the result. At µ=vL or µ=vU every cohort member must have that endpoint
value, also reducing to the uniform model.

Endpoint witnesses retain complete demand/affordability margin tables, common
priority blocks, admission and overlap shares, value-budget allocation, fixed
group values, the exact achieved mean and signed payoff identity. The no-mean
bounds remain visible as a comparator. Canonical input/profile hashes retain
traceability without implying source authentication. Signed losses use the
previous comparison-preserving shift before classification; negatives are not
clipped.

## Synthetic example

```python
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_mean_value import evaluate_mean_priority_values
result = evaluate_mean_priority_values(load_capacity_profile(),
    low_demand_share=.5, high_demand_share=1,
    adult_equivalent_mass=1000, moving_cost_usd=0, slots=500,
    owner_value_lower=1, owner_value_upper=3, owner_value_mean=1.5,
    extraction_gain_pv=0, assume_emergency_capacity_transfers=True)
```

Both actions admit 500. With values merely bounded in [1,3], signed owner loss
can range **[-1000,1000]**. Requiring cohort mean 1.5 narrows the exact interval to
**[-500,500]**, still indeterminate at gain zero despite zero incremental departed
count. The narrower range follows from the extra assumed value budget, not new
evidence about political incentives.

Tests independently enumerate all common-priority permutations and values
{1,2,3} for a three-person fully affordable cohort, grouped by exact mean, across
all nested demand counts and slot counts. Separate arbitrary-rational three-group
budget vertex enumeration checks the formulas. Witness mean accounting,
containment in no-mean bounds, endpoint reductions and invalid input checks are
also covered. This is exact conditional aggregate optimization, not an empirical
value estimate, causal institutional effect, confidence interval, ESS, new Lean
theorem or validated whole-society model.

```sh
python -m unittest tests.test_empirical_exit_mean_value -v
```
