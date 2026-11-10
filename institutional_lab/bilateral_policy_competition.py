"""Exact one-period policy competition with two active receiving jurisdictions.

Resident movement is a deterministic continuation under fixed gross admission
quotas and priorities. Pure Nash here refers only to the two rulers' policy game.
Nothing in this module estimates preferences, migration or institutional effects.
"""
from fractions import Fraction
from itertools import product

from .empirical_exit_game import _hash, _jsonable

SCHEMA = 'institutional-lab/bilateral-policy-competition/v1'
POLICIES = ('R', 'X')
MAX_RESIDENTS = 16
INPUT_BITS = 128
RESULT_BITS = 8192


def _exact(value, name, bits=INPUT_BITS):
    if type(value) not in (int, Fraction):
        raise ValueError(name + ' requires an exact integer or Fraction')
    value = Fraction(value)
    if max(abs(value.numerator).bit_length(), value.denominator.bit_length()) > bits:
        raise ValueError(name + ' exceeds exact bit budget')
    return value


def _pair(value, name):
    if type(value) not in (list, tuple) or len(value) != 2:
        raise ValueError(name + ' requires two entries')
    return tuple(_exact(x, name) for x in value)


def _sum(values):
    total = Fraction(0)
    for value in values:
        total = _exact(total + value, 'aggregate', RESULT_BITS)
    return total


def evaluate_bilateral_competition(residents, *, admission_slots,
                                   extraction_gains, exposures=(1, 1),
                                   policy_biases=(0, 0)):
    """Enumerate all four policy profiles and all pure ruler Nash profiles.

    Residents start in jurisdiction 0 or 1, choose after both policies are
    observed, and move only for strict utility improvement net of moving cost.
    Rejected applicants stay. Each destination independently admits by fixed
    ascending priority up to its gross inbound quota; outbound moves do not
    create extra slots. A ruler receives exposure times (settled residents'
    future net PV plus immediate extraction gain), plus its X-policy bias.
    """
    if type(residents) not in (list, tuple) or not 2 <= len(residents) <= MAX_RESIDENTS:
        raise ValueError('requires 2..16 residents with both initial jurisdictions')
    if (type(admission_slots) not in (list, tuple) or len(admission_slots) != 2
            or any(type(x) is not int or not 0 <= x <= MAX_RESIDENTS for x in admission_slots)):
        raise ValueError('two integer admission slots in [0,16] required')
    gains = _pair(extraction_gains, 'extraction gains')
    alpha = _pair(exposures, 'exposures')
    biases = _pair(policy_biases, 'policy biases')
    if min(gains) < 0 or any(not 0 <= x <= 1 for x in alpha):
        raise ValueError('nonnegative gains and exposures in [0,1] required')
    fields = {'id', 'origin', 'utility', 'owner_net_pv', 'moving_cost',
              'liquid_resources', 'departure_allowed', 'admissible', 'priority'}
    records = []
    ids, priorities = set(), set()
    for row in residents:
        if type(row) is not dict or set(row) != fields:
            raise ValueError('exact resident schema required')
        label = row['id']
        if (type(label) is not str or not 1 <= len(label) <= 64
                or not label.isascii() or not all(c.isalnum() or c in '_-' for c in label)
                or label in ids):
            raise ValueError('unique bounded ASCII resident id required')
        ids.add(label)
        origin, priority = row['origin'], row['priority']
        if type(origin) is not int or origin not in (0, 1):
            raise ValueError('initial jurisdiction must be integer 0 or 1')
        if type(priority) is not int or not 0 <= priority <= 1000000 or priority in priorities:
            raise ValueError('unique bounded nonnegative integer priorities required')
        priorities.add(priority)
        if any(type(row[k]) is not bool for k in ('departure_allowed', 'admissible')):
            raise ValueError('departure and admission flags must be boolean')
        if type(row['utility']) not in (list, tuple) or len(row['utility']) != 2:
            raise ValueError('utility requires two jurisdiction rows')
        utility = tuple(_pair(v, 'utility row') for v in row['utility'])
        if any(v[1] > v[0] for v in utility):
            raise ValueError('extraction cannot improve stipulated resident utility')
        pv = _pair(row['owner_net_pv'], 'owner net PV')
        cost, liquidity = (_exact(row[k], k) for k in ('moving_cost', 'liquid_resources'))
        if min(cost, liquidity) < 0:
            raise ValueError('nonnegative moving cost and liquidity required')
        records.append(dict(row, utility=utility, owner_net_pv=pv,
                            moving_cost=cost, liquid_resources=liquidity))
    if {r['origin'] for r in records} != {0, 1}:
        raise ValueError('both initial jurisdictions must be represented')
    records.sort(key=lambda r: r['priority'])
    baseline = tuple(_sum(r['owner_net_pv'][i] for r in records if r['origin'] == i)
                     for i in (0, 1))
    outcomes = {}
    for actions in product(POLICIES, repeat=2):
        columns = tuple(POLICIES.index(a) for a in actions)
        wants, eligible = ([], []), ([], [])
        for row in records:
            origin, destination = row['origin'], 1 - row['origin']
            stay = row['utility'][origin][columns[origin]]
            move = row['utility'][destination][columns[destination]] - row['moving_cost']
            if move > stay:
                wants[destination].append(row['id'])
                if (row['departure_allowed'] and row['admissible']
                        and row['liquid_resources'] >= row['moving_cost']):
                    eligible[destination].append(row['id'])
        admitted = tuple(eligible[i][:admission_slots[i]] for i in (0, 1))
        movers = set(admitted[0] + admitted[1])
        locations = {r['id']: 1-r['origin'] if r['id'] in movers else r['origin'] for r in records}
        retained, incoming, lost = [], [], []
        for i in (0, 1):
            retained.append(_sum(r['owner_net_pv'][i] for r in records
                                 if r['origin'] == i and locations[r['id']] == i))
            incoming.append(_sum(r['owner_net_pv'][i] for r in records
                                 if r['origin'] != i and locations[r['id']] == i))
            lost.append(_sum(r['owner_net_pv'][i] for r in records
                             if r['origin'] == i and locations[r['id']] != i))
        future = tuple(_sum((retained[i], incoming[i])) for i in (0, 1))
        immediate = tuple(gains[i] if actions[i] == 'X' else Fraction(0) for i in (0, 1))
        private = tuple(biases[i] if actions[i] == 'X' else Fraction(0) for i in (0, 1))
        payoffs = tuple(_exact(alpha[i] * (future[i] + immediate[i]) + private[i],
                               'owner payoff', RESULT_BITS) for i in (0, 1))
        outcomes[''.join(actions)] = dict(
            wants_to_move_to=wants, eligible_to_move_to=eligible, admitted_to=admitted,
            rejected_eligible_to=tuple(eligible[i][admission_slots[i]:] for i in (0, 1)),
            unused_admission_slots=tuple(admission_slots[i]-len(admitted[i]) for i in (0, 1)),
            final_jurisdiction=locations,
            final_population=tuple(sum(x == i for x in locations.values()) for i in (0, 1)),
            resident_net_utilities={r['id']: r['utility'][locations[r['id']]][columns[locations[r['id']]]]
                                    - (r['moving_cost'] if r['id'] in movers else 0) for r in records},
            retained_owner_pv=retained, incoming_owner_pv=incoming, lost_owner_pv=lost,
            future_owner_pv=future, immediate_extraction_gains=immediate,
            private_policy_increments=private, owner_payoffs=payoffs)
    for profile, outcome in outcomes.items():
        deviations = []
        for i in (0, 1):
            alternative = list(profile)
            alternative[i] = 'X' if profile[i] == 'R' else 'R'
            alternative = ''.join(alternative)
            other = outcomes[alternative]
            parts = dict(
                retained_pv_change=other['retained_owner_pv'][i]-outcome['retained_owner_pv'][i],
                incoming_pv_change=other['incoming_owner_pv'][i]-outcome['incoming_owner_pv'][i],
                extraction_gain_change=other['immediate_extraction_gains'][i]-outcome['immediate_extraction_gains'][i],
                private_bias_change=other['private_policy_increments'][i]-outcome['private_policy_increments'][i])
            difference = _exact(other['owner_payoffs'][i]-outcome['owner_payoffs'][i],
                                'unilateral gain', RESULT_BITS)
            deviations.append(dict(alternative=alternative, payoff_gain=difference, **parts))
        outcome['unilateral_deviations'] = deviations
        outcome['is_pure_nash'] = all(x['payoff_gain'] <= 0 for x in deviations)
        outcome['is_strict_pure_nash'] = all(x['payoff_gain'] < 0 for x in deviations)
    inputs = dict(residents=records, admission_slots=tuple(admission_slots), extraction_gains=gains,
                  exposures=alpha, policy_biases=biases)
    return _jsonable(dict(schema=SCHEMA, inputs=inputs, input_sha256=_hash(inputs),
        baseline_owner_pv=baseline, outcomes=outcomes,
        pure_nash_profiles=[p for p, x in outcomes.items() if x['is_pure_nash']],
        strict_pure_nash_profiles=[p for p, x in outcomes.items() if x['is_strict_pure_nash']],
        assumptions=[
            'Two simultaneous publicly observed policies R (restraint) or X (extraction), followed by one deterministic movement round.',
            'Strict utility improvement, no congestion utility, truthful costless applications, fixed unique priority and gross inbound admission quotas; ties and rejections stay.',
            'Moving costs are paid once by movers only, with a separate exact liquidity condition; willingness, legal departure and admissibility are distinct.',
            'Net future PV can be signed, is destination-specific and already discounted and net of service costs; immediate extraction and private policy bias are separate nonoverlapping increments.',
            'Exposure scales both enterprise PV and immediate enterprise gain; private bias is not exposure-scaled. No endogenous receipt, quota or enforcement choice.'],
        limitations=[
            'Constructed one-period game, not estimated migration, measured preferences, empirical calibration or a causal institutional comparison.',
            'All pure ruler Nash profiles are retained without selection. Mixed equilibria, dynamic commitment, resident strategic application, coordination and ESS are not solved.',
            'No pure Nash profile means this solver leaves the policy outcome unresolved, not that the finite game has no mixed equilibrium.',
            'Individual utility scales are not added into a welfare ranking. No integrated-engine behavior or empirical source is changed.'],
        whole_society_validated=False))
