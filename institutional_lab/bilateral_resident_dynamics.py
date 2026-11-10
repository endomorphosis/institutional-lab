"""Persistent bilateral resident paths under explicitly stipulated policies.

This is a myopic movement simulation, not a dynamic policy equilibrium. Owner
inputs are per-period net receipts, never the one-shot game's future net PV.
"""
from fractions import Fraction

from .bilateral_policy_competition import _exact, _pair, _sum, MAX_RESIDENTS, RESULT_BITS
from .empirical_exit_game import _hash, _jsonable

SCHEMA = 'institutional-lab/bilateral-resident-dynamics/v1'
MAX_PERIODS = 64


def _bounded(value):
    return _exact(value, 'dynamic account', RESULT_BITS)


def simulate_bilateral_residents(residents, *, policies, admission_slots,
                                 extraction_gains, exposures=(1, 1),
                                 policy_biases=(0, 0), owner_discounts=(1, 1)):
    """Carry locations and moving funds through 0..64 supplied policy pairs.

    One simultaneous movement round precedes each period's utility and receipts.
    Each admitted mover pays once, including on returns. Rejected applicants
    pay nothing. Gross inbound quotas renew each period; they are not occupancy
    caps. No revenue is credited to resident liquidity. Empty jurisdictions are
    allowed and do not end the supplied policy schedule.
    """
    if type(residents) not in (list, tuple) or not 1 <= len(residents) <= MAX_RESIDENTS:
        raise ValueError('requires 1..16 residents')
    if (type(policies) not in (list, tuple) or len(policies) > MAX_PERIODS
            or any(type(p) is not str or p not in ('RR', 'RX', 'XR', 'XX') for p in policies)):
        raise ValueError('explicit sequence of at most 64 joint policies required')
    if (type(admission_slots) not in (list, tuple) or len(admission_slots) != 2
            or any(type(x) is not int or not 0 <= x <= MAX_RESIDENTS for x in admission_slots)):
        raise ValueError('two integer admission slots in [0,16] required')
    gains = _pair(extraction_gains, 'extraction gains')
    alpha = _pair(exposures, 'exposures')
    biases = _pair(policy_biases, 'policy biases')
    discounts = _pair(owner_discounts, 'owner discounts')
    if min(gains) < 0 or any(not 0 <= x <= 1 for x in alpha + discounts):
        raise ValueError('nonnegative gains and exposures/discounts in [0,1] required')
    fields = {'id', 'origin', 'utility', 'owner_net_receipts', 'moving_cost',
              'liquid_resources', 'departure_allowed', 'admissible', 'priority'}
    records, ids, priorities = [], set(), set()
    for row in residents:
        if type(row) is not dict or set(row) != fields:
            raise ValueError('exact dynamic resident schema required; use receipts, not PV')
        label = row['id']
        if (type(label) is not str or not 1 <= len(label) <= 64 or not label.isascii()
                or not all(c.isalnum() or c in '_-' for c in label) or label in ids):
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
        receipts = _pair(row['owner_net_receipts'], 'owner net receipts')
        cost, liquidity = (_exact(row[k], k) for k in ('moving_cost', 'liquid_resources'))
        if min(cost, liquidity) < 0:
            raise ValueError('nonnegative moving cost and liquidity required')
        records.append(dict(row, utility=utility, owner_net_receipts=receipts,
                            moving_cost=cost, liquid_resources=liquidity))
    records.sort(key=lambda r: r['priority'])
    locations = {r['id']: r['origin'] for r in records}
    balances = {r['id']: r['liquid_resources'] for r in records}
    spent = {r['id']: Fraction(0) for r in records}
    utility_totals = dict(spent)
    move_counts = {r['id']: 0 for r in records}
    owner_totals, discounted_totals = [Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]
    factors = [Fraction(1), Fraction(1)]
    history = []
    for period, profile in enumerate(policies, 1):
        before, balances_before = dict(locations), dict(balances)
        columns = tuple(0 if p == 'R' else 1 for p in profile)
        wants, eligible, unaffordable = ([], []), ([], []), ([], [])
        departure_blocked, admission_blocked = ([], []), ([], [])
        for row in records:
            label = row['id']
            origin, destination = before[label], 1-before[label]
            stay = row['utility'][origin][columns[origin]]
            move = _bounded(row['utility'][destination][columns[destination]]-row['moving_cost'])
            if move > stay:
                wants[destination].append(label)
                if balances[label] < row['moving_cost']:
                    unaffordable[destination].append(label)
                if not row['departure_allowed']:
                    departure_blocked[destination].append(label)
                if not row['admissible']:
                    admission_blocked[destination].append(label)
                if (balances[label] >= row['moving_cost'] and row['departure_allowed']
                        and row['admissible']):
                    eligible[destination].append(label)
        admitted = tuple(eligible[i][:admission_slots[i]] for i in (0, 1))
        movers = set(admitted[0]+admitted[1])
        costs, utilities = {}, {}
        for row in records:
            label = row['id']
            cost = row['moving_cost'] if label in movers else Fraction(0)
            costs[label] = cost
            if label in movers:
                locations[label] = 1-before[label]
                move_counts[label] += 1
            balances[label] = _bounded(balances[label]-cost)
            spent[label] = _bounded(spent[label]+cost)
            utilities[label] = _bounded(row['utility'][locations[label]][columns[locations[label]]]-cost)
            utility_totals[label] = _bounded(utility_totals[label]+utilities[label])
            if balances[label] < 0 or balances[label]+spent[label] != row['liquid_resources']:
                raise ValueError('resident funds conservation failed')
        receipts = tuple(_sum(r['owner_net_receipts'][i] for r in records if locations[r['id']] == i)
                         for i in (0, 1))
        extraction = tuple(gains[i] if profile[i] == 'X' else Fraction(0) for i in (0, 1))
        private = tuple(biases[i] if profile[i] == 'X' else Fraction(0) for i in (0, 1))
        payoffs = tuple(_bounded(alpha[i]*_bounded(receipts[i]+extraction[i])+private[i]) for i in (0, 1))
        discounted = tuple(_bounded(factors[i]*payoffs[i]) for i in (0, 1))
        for i in (0, 1):
            owner_totals[i] = _bounded(owner_totals[i]+payoffs[i])
            discounted_totals[i] = _bounded(discounted_totals[i]+discounted[i])
        history.append(dict(period=period, policy=profile, locations_before=before,
            liquid_resources_before=balances_before, wants_to_move_to=wants,
            unaffordable_to=unaffordable, departure_blocked_to=departure_blocked,
            admission_blocked_to=admission_blocked, eligible_to_move_to=eligible,
            admitted_to=admitted,
            rejected_eligible_to=tuple(eligible[i][admission_slots[i]:] for i in (0, 1)),
            unused_admission_slots=tuple(admission_slots[i]-len(admitted[i]) for i in (0, 1)),
            final_jurisdiction=dict(locations),
            final_population=tuple(sum(x == i for x in locations.values()) for i in (0, 1)),
            resident_moving_costs=costs, remaining_liquid_resources=dict(balances),
            cumulative_moving_costs=dict(spent), cumulative_move_counts=dict(move_counts),
            resident_net_utilities=utilities, cumulative_resident_net_utilities=dict(utility_totals),
            owner_net_receipts=receipts, immediate_extraction_gains=extraction,
            private_policy_increments=private, owner_payoffs=payoffs,
            owner_discount_factors=tuple(factors), discounted_owner_payoffs=discounted,
            cumulative_owner_payoffs=tuple(owner_totals),
            cumulative_discounted_owner_payoffs=tuple(discounted_totals)))
        if period < len(policies):
            factors = [_bounded(factors[i]*discounts[i]) for i in (0, 1)]
    inputs = dict(residents=records, policies=list(policies), admission_slots=tuple(admission_slots),
                  extraction_gains=gains, exposures=alpha, policy_biases=biases, owner_discounts=discounts)
    return _jsonable(dict(schema=SCHEMA, inputs=inputs, input_sha256=_hash(inputs), history=history,
        final_jurisdiction=locations,
        final_population=tuple(sum(x == i for x in locations.values()) for i in (0, 1)),
        remaining_liquid_resources=balances, cumulative_moving_costs=spent,
        cumulative_move_counts=move_counts, cumulative_resident_net_utilities=utility_totals,
        cumulative_owner_payoffs=owner_totals, cumulative_discounted_owner_payoffs=discounted_totals,
        assumptions=[
            'Fixed identified residents; locations and liquid funds persist. No birth, death, arrival, replacement, income, borrowing or replenishment.',
            'Each period observes a supplied policy pair, then myopic strict utility improvement, eligibility and fixed priority determine simultaneous moves. Ties stay.',
            'Moving cost is paid only on admission, on every move including returns, in both the declared utility and liquidity units. These conversions are stipulated.',
            'Gross inbound quotas renew each period, independent of departures. They are not occupancy caps; jurisdictions can become empty.',
            'Eligibility flags concern each current origin and alternative destination in every period, including returns, rather than only the initial departure.',
            'Owner net receipts are per-period destination-specific amounts after movement, not capital values or future PV. Gains from X are separate per-period enterprise increments even in an empty jurisdiction.',
            'Exposure scales receipts and extraction; private bias is unscaled. Discounted sums use delta^(period-1), including an undiscounted first period at delta=0.',
            'Resident utility sums use that same resident\'s stipulated intertemporally comparable period scale; no interpersonal sum or discount is imposed.'],
        limitations=[
            'Policy paths and recurring payoffs are supplied, not solved dynamic Nash behavior, commitment, optimal migration or equilibrium selection.',
            'Resident myopia ignores future policy, depleted funds and future options; no optimizing household budget model is established.',
            'Moving spending leaves the modeled resident balance; no recipient, economy-wide conservation, tax incidence, resident wage or fiscal balance is modeled.',
            'No empirical data, measured preferences, calendar calibration, causal institutional ranking, new Lean theorem or integrated-engine refinement.'],
        dynamic_equilibrium_solved=False, empirical_data_used=False,
        calendar_time_calibrated=False, whole_society_validated=False))
