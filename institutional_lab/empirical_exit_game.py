"""Exact conditional exit-discipline envelopes; not observed institutional effects.

This standalone assay does not alter the integrated society or native mining
world. Normalized adult-equivalent masses are not sample counts or confidence
intervals. Dollars, stipulated dollar-equivalent utility, and owner PV have
separate declared roles; none are converted into synthetic food.
"""
from fractions import Fraction
import hashlib
import json

from .empirical_exit_capacity import load_capacity_profile, capacity_bounds
from .owner_incentives import rational, exit_feasible

SCHEMA = 'institutional-lab/conditional-exit-game/v1'
ASSUMPTIONS = [
    'SHED emergency-expense savings capacity is transported to relocation affordability at the same nominal-dollar threshold; this is not identified by SHED.',
    'The normalized adult-equivalent cohort has the transported capacity distribution; it is neither an observed household population nor a statistical sample.',
    'All affordable adults strictly preferring an outside option demand exit, have sufficient information, and face no other constraints when departure is allowed.',
    'B and C admit all eligible applicants up to explicit non-overlapping slots; work-conserving allocation fills B then C, with identical common cost and utility.',
    'The same adults, capacity, admission allocation and affordability apply under both A actions; only A utility and the stipulated extraction gain change.',
    'Each incremental departing adult-equivalent removes the stated nonnegative discounted NET owner contribution, with no double-counted gross receipts or automatic replacement.',
]


def scenario(name, *, cost=500, slots_b=500, slots_c=500, allowed=True,
             net_contribution=2, gain=1000):
    return dict(name=name, adult_equivalent_mass=1000, moving_cost_usd=cost,
                origin_low_utility=1200, origin_high_utility=800,
                outside_b_utility=1500, outside_c_utility=1500,
                slots_b=slots_b, slots_c=slots_c, departure_allowed=allowed,
                net_owner_pv_per_adult=net_contribution, extraction_gain_pv=gain)


# Fixed before any execution; these are constructed witnesses, not prevalence.
FROZEN_CASES = (
    scenario('ample_feasible_exit'),
    scenario('departure_blocked', allowed=False),
    scenario('capacity_limited', slots_b=50, slots_c=50),
    scenario('positive_exit_low_foregone_value', net_contribution=Fraction(1, 2)),
)
FROZEN_COSTS = (100, 500, 1000, 2000, 3000)
FROZEN_CAPACITIES = (0, 100, 500, 1000)
FROZEN_CONTRIBUTIONS = (Fraction(1, 2), 1, 2, 4)


def _jsonable(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_jsonable(v) for v in value]
    return value


def _hash(value):
    return hashlib.sha256(json.dumps(_jsonable(value), sort_keys=True,
                                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def classify(gain, lower_loss, upper_loss):
    gain, lower_loss, upper_loss = map(rational, (gain, lower_loss, upper_loss))
    if not 0 <= lower_loss <= upper_loss or gain < 0:
        raise ValueError('nonnegative ordered losses and gain required')
    if lower_loss > gain:
        return 'strict_restraint'
    if upper_loss < gain:
        return 'strict_extraction'
    if lower_loss == upper_loss == gain:
        return 'tie'
    if lower_loss == gain:
        return 'weak_restraint'
    if upper_loss == gain:
        return 'weak_extraction'
    return 'indeterminate'


def evaluate_scenario(profile, config):
    if not isinstance(config, dict) or set(config) != set(FROZEN_CASES[0]):
        raise ValueError('complete scenario with no unknown fields required')
    if not isinstance(config['name'], str) or not config['name']:
        raise ValueError('scenario name required')
    if type(config['departure_allowed']) is not bool:
        raise TypeError('departure_allowed must be boolean')
    numbers = {k: rational(v) for k, v in config.items()
               if k not in ('name', 'departure_allowed')}
    for k in ('adult_equivalent_mass', 'moving_cost_usd', 'slots_b', 'slots_c',
              'net_owner_pv_per_adult', 'extraction_gain_pv'):
        if numbers[k] < 0:
            raise ValueError(k + ' must be nonnegative')
    if numbers['adult_equivalent_mass'] <= 0:
        raise ValueError('positive normalized mass required')
    if numbers['origin_high_utility'] > numbers['origin_low_utility']:
        raise ValueError('high extraction cannot improve stipulated origin utility')
    if numbers['outside_b_utility'] != numbers['outside_c_utility']:
        raise ValueError('this aggregate envelope requires equal outside utilities')
    cost = numbers['moving_cost_usd']
    # The capacity component accepts exact finite numeric thresholds; avoid float.
    capacity = capacity_bounds(profile, cost)
    eligible = tuple(numbers['adult_equivalent_mass'] * Fraction(capacity[k])
                     for k in ('lower_share_fraction', 'upper_share_fraction'))
    slots = numbers['slots_b'] + numbers['slots_c']
    feasible_mass = tuple(min(slots, x) for x in eligible)
    demand = {}
    for action in ('low', 'high'):
        demand[action] = exit_feasible(numbers['origin_' + action + '_utility'],
            numbers['outside_b_utility'], cost, cost, True, slots > 0,
            config['departure_allowed'])
    departures = {action: feasible_mass if wants else (Fraction(0), Fraction(0))
                  for action, wants in demand.items()}
    allocation = {action: {
        'b': tuple(min(numbers['slots_b'], m) for m in masses),
        'c': tuple(min(numbers['slots_c'], max(Fraction(0), m-numbers['slots_b'])) for m in masses)}
        for action, masses in departures.items()}
    # Joint action comparison: do NOT subtract independent endpoint intervals.
    # If both actions induce exit, identical eligible adults/slots leave in both.
    incremental = feasible_mass if demand['high'] and not demand['low'] else (Fraction(0), Fraction(0))
    contribution = numbers['net_owner_pv_per_adult']
    losses = tuple(x * contribution for x in incremental)
    gain = numbers['extraction_gain_pv']
    unknown_upper = feasible_mass[1] if demand['high'] else Fraction(0)
    return _jsonable(dict(schema=SCHEMA, scenario=config, scenario_sha256=_hash(config),
        scope='Conditional structural scenario; not empirical movers, ruler behavior, RL, whole-society validation, or ESS.',
        units=dict(mass='normalized adult-equivalent mass, not a sample size',
                   cost='nominal USD', utility='stipulated dollar-equivalent utility',
                   owner_payoff='common stipulated currency PV'),
        assumptions=ASSUMPTIONS, affordability_capacity=capacity,
        low_action_demands_exit=demand['low'], high_action_demands_exit=demand['high'],
        low_departure_mass=departures['low'], high_departure_mass=departures['high'],
        joint_destination_allocation_mass=allocation,
        incremental_departure_mass=incremental, net_owner_loss_pv=losses,
        high_minus_low_payoff_pv=(gain-losses[1], gain-losses[0]),
        classification=classify(gain, *losses),
        exact_witnesses=[dict(incremental_mass=m, net_contribution=contribution,
            loss=m*contribution, gain=gain, high_minus_low=gain-m*contribution,
            identity='high_minus_low = gain - incremental_mass * net_contribution')
            for m in incremental],
        missing_joint_constraints_comparator=dict(
            scope='Retains transported affordability, structural payoff/utility and monotone response to extraction; drops universal demand/admission and action-invariant realized selection. Lower zero and upper high-action feasible mass. Not assumption-free evidence about actual sovereign exit.',
            incremental_departure_mass=(Fraction(0), unknown_upper),
            net_owner_loss_pv=(Fraction(0), unknown_upper*contribution),
            classification=classify(gain, Fraction(0), unknown_upper*contribution)),
        formal_scope='Exact aggregate arithmetic mirrors conditional gain-minus-loss theorem; no executable refinement or finite-person realization is asserted.'))


def run_frozen_suite(profile=None):
    if profile is None:
        # Trusted project module, never executable code from a supplied data path.
        from empirical.v23.ingest import verify
        verification = verify()
        profile = load_capacity_profile()
        provenance = dict(mode='verified_retained_source', local_manifest_verification=verification,
                          external_source_authentication=False)
    else:
        provenance = dict(mode='supplied_profile_hypothetical_unverified',
                          local_manifest_verification=None,
                          external_source_authentication=False,
                          scope='Schema-checked custom scenario input; not verified retained SHED evidence.')
    grid = [scenario('sensitivity_cost_%s_slots_%s_net_%s' % (c, s, v),
                     cost=c, slots_b=s//2, slots_c=s-s//2, net_contribution=v)
            for c in FROZEN_COSTS for s in FROZEN_CAPACITIES for v in FROZEN_CONTRIBUTIONS]
    frozen = dict(cases=FROZEN_CASES, sensitivity=grid)
    return dict(schema=SCHEMA, profile_sha256=_hash(profile), source_provenance=provenance,
                frozen_design_sha256=_hash(frozen), frozen_design=_jsonable(frozen),
                protocol='Deterministic exact envelopes; grid fixed before outcomes, no selection or training.',
                cases=[evaluate_scenario(profile, x) for x in FROZEN_CASES],
                sensitivity=[evaluate_scenario(profile, x) for x in grid])
