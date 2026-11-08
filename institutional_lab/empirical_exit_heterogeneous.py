"""Exact nested-demand exit envelopes with unknown affordability association.

Separate structural assay; no inferred willingness, transport validity or new
formal proof. Existing homogeneous assays and simulation defaults are unchanged.
"""
from fractions import Fraction
from itertools import combinations

from .empirical_exit_capacity import _rational, capacity_bounds
from .empirical_exit_game import _jsonable, _hash, classify


def _vertices(low, high, affordability_low, affordability_high, slot_share):
    """Vertices of feasible polygon subdivided at the two cap kink lines."""
    lower = max(Fraction(0), affordability_low-(1-high))
    upper = min(high, affordability_high)
    # A*x+B*d=C. Include cap boundaries even if outside the polygon.
    lines = [(1,0,v) for v in (Fraction(0),low,slot_share)]
    lines += [(0,1,v) for v in (Fraction(0),high-low)]
    lines += [(1,1,v) for v in (lower,upper,slot_share)]
    points = set()
    for (a,b,c),(e,f,g) in combinations(lines,2):
        determinant = a*f-b*e
        if not determinant: continue
        x,d = (c*f-b*g)/determinant,(a*g-c*e)/determinant
        if 0 <= x <= low and 0 <= d <= high-low and lower <= x+d <= upper:
            points.add((x,d))
    return sorted(points)


def evaluate_nested_demand(profile, *, low_demand_share, high_demand_share,
                           adult_equivalent_mass, moving_cost_usd, slots,
                           net_owner_pv_per_adult, extraction_gain_pv,
                           assume_emergency_capacity_transfers=False):
    """Sharp aggregate bounds conditional on explicit nested demand margins.

    Low-demand adults are a subset of high-demand adults. Affordability is fixed
    across actions, but its association with these groups is unconstrained.
    Work-conserving admission caps each action's affordable demand at slots.
    """
    if assume_emergency_capacity_transfers is not True:
        raise ValueError('explicit emergency-to-relocation transfer assumption required')
    low = _rational(low_demand_share,'low_demand_share')
    high = _rational(high_demand_share,'high_demand_share')
    if not low <= high <= 1:
        raise ValueError('nested demand requires 0 <= low <= high <= 1')
    mass = _rational(adult_equivalent_mass,'adult_equivalent_mass')
    if not mass: raise ValueError('positive normalized adult-equivalent mass required')
    cost = _rational(moving_cost_usd,'moving_cost_usd')
    slots = _rational(slots,'slots')
    contribution = _rational(net_owner_pv_per_adult,'net_owner_pv_per_adult')
    gain = _rational(extraction_gain_pv,'extraction_gain_pv')
    capacity = capacity_bounds(profile,cost)
    a_low,a_high = (Fraction(capacity[k]) for k in ('lower_share_fraction','upper_share_fraction'))
    cap = slots/mass
    points = _vertices(low,high,a_low,a_high,cap)
    # Every admissible set of margins is feasible, including degenerate polygons.
    if not points: raise ValueError('no feasible joint demand-affordability table')
    def value(point):
        x,d=point
        return min(cap,x+d)-min(cap,x)
    lower_point=min(points,key=value)
    upper_point=max(points,key=value)
    bounds=(value(lower_point)*mass,value(upper_point)*mass)
    losses=tuple(v*contribution for v in bounds)
    def witness(point):
        x,d=point
        a=max(a_low,x+d)
        y=a-x-d
        low_departure=min(cap,x)*mass
        high_departure=min(cap,x+d)*mass
        return dict(affordability_share=a,
            table_shares=((x,d,y),(low-x,high-low-d,1-high-y)),
            low_departure_mass=low_departure,high_departure_mass=high_departure,
            incremental_departure_mass=high_departure-low_departure,
            net_owner_loss_pv=(high_departure-low_departure)*contribution,
            high_minus_low_payoff_pv=gain-(high_departure-low_departure)*contribution)
    inputs=dict(low_demand_share=low,high_demand_share=high,adult_equivalent_mass=mass,
                moving_cost_usd=cost,slots=slots,net_owner_pv_per_adult=contribution,
                extraction_gain_pv=gain)
    return _jsonable(dict(schema='institutional-lab/nested-demand-exit-envelope/v1',
        inputs=inputs, input_sha256=_hash(inputs), profile_sha256=_hash(profile),
        profile_status='schema_checked_supplied_profile_not_source_authenticated',
        affordability_capacity=capacity,
        capacity_transfer_assumed=True,
        units=dict(mass='normalized adult-equivalent mass, not a statistical sample size',
                   cost='nominal USD', utility='not an input; demand shares are stipulated directly',
                   owner_payoff='common stipulated currency PV'),
        incremental_departure_mass=bounds,net_owner_loss_pv=losses,
        high_minus_low_payoff_pv=(gain-losses[1],gain-losses[0]),
        classification=classify(gain,*losses),
        witnesses=dict(lower=witness(lower_point),upper=witness(upper_point)),
        witness_axes=dict(rows=('affordable','not_affordable'),
                          columns=('low_demand','incremental_demand','outside_high_demand')),
        optimizer=dict(method='exact rational pairwise line intersections, feasible polygon split at x=s and x+d=s',
                       candidate_vertex_count=len(points)),
        assumptions=[
            'Explicit emergency-savings-to-relocation capacity transfer; not identified by source evidence.',
            'Low-demand adults are a subset of high-demand adults, with supplied normalized margins rather than estimated willingness.',
            'Same population, cost and affordability under both actions; only demand expands.',
            'Unknown association between affordability and demand; no independence assumption.',
            'Same nonnegative slots under both actions; work-conserving admission admits min(slots, affordable demand).',
            'Affordable willing departures are permitted; additional legal, information and practical friction constraints are absent by assumption.',
            'Uniform nonnegative net owner PV per incremental departure, without replacement or double-counted receipts.',
        ],limitations=[
            'Bounds are conditional on demand margins, transported affordability and admission assumptions, not actual migration rates or causal institutional effects.',
            'Finite slots can crowd out incremental departures when low-action demand already fills capacity.',
            'Witness tables establish aggregate margin feasibility, not individual willingness, identities or a calibrated joint distribution.',
            'Capacity source is schema-checked here, not independently authenticated; rounding/grouping bounds are not survey confidence intervals.',
            'No new Lean proof, executable refinement, ESS or whole-society validation is claimed.',
        ]))
