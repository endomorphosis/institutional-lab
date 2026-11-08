# Heterogeneous nested-demand exit envelopes

`institutional_lab.empirical_exit_heterogeneous.evaluate_nested_demand` is a
separate exact partial-identification assay. It does not change the existing
homogeneous exit game, frozen suites, native world, integrated society, source
snapshots or defaults. It introduces no new Lean proof or CLI.

Inputs explicitly supply low- and high-action demand shares `0 <= l <= h <= 1`,
positive normalized adult-equivalent mass, common nonnegative moving cost,
nonnegative destination slots, uniform nonnegative **net** owner PV per incremental
departure, and nonnegative extraction gain. Booleans and nonfinite numeric inputs
are rejected. `assume_emergency_capacity_transfers=True` is mandatory: SHED
emergency savings capacity does **not** empirically identify relocation funding.
Demand shares are assumptions, not estimated actual willingness or utility fits.
Mass is normalized adult-equivalent mass, not a statistical sample size; cost is
nominal USD and owner payoffs use a common stipulated currency PV. Utilities
are not inputs to this assay: demand shares are supplied directly.
Low-action demand must be nested inside high-action demand, not disjoint groups.

## Exact feasible region

Let the transported affordability interval from `capacity_bounds` be `[aL,aU]`.
Define x as the affordable low-demand share and d as the affordable share of the
incremental group (high-demand but not low-demand). Then:

```
0 <= x <= l
0 <= d <= h-l
max(0,aL-(1-h)) <= x+d <= min(h,aU)
s = slots / mass
incremental departures / mass = min(s,x+d) - min(s,x)
```

The same capacity, cost and slots apply under both actions. Admission is
work-conserving. Affordable willing departures are permitted; additional legal,
information and practical friction constraints are absent by assumption. Blocked
exit and these unsupported constraints are not covered by these bounds. Each
action therefore admits its affordable
demand up to the cap. Unknown affordability/demand association is **not** replaced
by independence. Finite slots matter: existing low-demand applicants may already
fill capacity, so new demand need not create additional departures. Uniform owner
PV means the payoff depends on incremental totals, not which individuals replace
others under admission.

The objective is continuous piecewise affine. Its extrema occur at vertices of
the feasible polygon subdivided by `x=s` and `x+d=s`. The implementation enumerates
all pairwise intersections of `x=0,l,s`, `d=0,h-l`, and `x+d=lower,upper,s`, using
exact rational arithmetic, and retains feasible points. This includes degenerate
line/point regions. No optimizer tolerance, sampling approximation or confidence
interval is used. Rational outputs serialize as fraction strings.

Each extremum includes a 2×3 contingency-table witness. Rows are affordable/not
affordable; columns are low demand/incremental demand/outside high demand. Set
`a=max(aL,x+d)`, `y=a-x-d`; rows are `[x,d,y]` and
`[l-x,h-l-d,1-h-y]`. Nonnegative cells sum to one, meet stipulated demand margins,
and have affordability total within the source-derived interval. The witness
includes capped low/high departures, incremental departures, owner loss and
high-minus-low payoff. These aggregate feasibility tables do not identify actual
individuals or establish a calibrated joint distribution.

## Synthetic contrast

```python
from fractions import Fraction
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_heterogeneous import evaluate_nested_demand

result = evaluate_nested_demand(
    load_capacity_profile(),
    low_demand_share=Fraction(2,5), high_demand_share=Fraction(4,5),
    adult_equivalent_mass=1000, moving_cost_usd=500, slots=300,
    net_owner_pv_per_adult=2, extraction_gain_pv=300,
    assume_emergency_capacity_transfers=True)
```

With the retained capacity profile this yields incremental departures **[0,220]**,
net owner loss **[0,440]**, and `indeterminate` payoff classification. In contrast,
assuming l=0,h=1 with the same inputs yields 300 incremental departures and
`strict_restraint`. The difference is a consequence of stated structural demand
and association assumptions, not evidence about a ruler's behavior. The caller
must verify retained source provenance separately; the API schema-checks the
profile but does not authenticate it. Reports include canonical SHA256 hashes of
normalized numeric inputs and the complete supplied profile, plus an explicit
`schema_checked_supplied_profile_not_source_authenticated` status. Hashes provide
traceability, not source authenticity.

For l=0,h=1 the bounds reduce to capped affordability mass. At full affordability
(cost zero), the incremental amount is exactly `mass*(min(s,h)-min(s,l))`.
With unlimited slots, the share interval reduces to the Fréchet bounds
`[max(0,aL+h-l-1), min(h-l,aU)]`. Zero slots or equal demand shares give zero
incremental departures.

Owner losses multiply incremental mass by uniform net PV. Existing `classify`
handles strict, weak, tie and indeterminate comparisons against extraction gain;
no gross receipts or replacement benefits are silently added. Results remain
conditional on fixed affordability, nested demand and admission, not causal exit
effects, actual relocation transport validity, ESS or whole-society validation.

```sh
python -m unittest tests.test_empirical_exit_heterogeneous -v
```
