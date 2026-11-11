"""Selected finite-horizon owner equilibria with persistent myopic residents.

Exact backward induction is conditional on stipulated receipts, resident rules,
full public information and an explicit equilibrium-selection convention.
"""
from fractions import Fraction

from .bilateral_policy_competition import _exact, _sum, RESULT_BITS
from .bilateral_resident_dynamics import simulate_bilateral_residents
from .empirical_exit_game import _hash, _jsonable
from .policy_mixed_equilibria import PROFILES, solve_two_policy_game

SCHEMA = 'institutional-lab/bilateral-dynamic-policy/v1'
MAX_HORIZON = 6


def _bounded(value):
    return _exact(value, 'dynamic policy arithmetic', RESULT_BITS)


def _weighted(weights, values):
    return _sum(_bounded(w*v) for w, v in zip(weights, values))


def solve_bilateral_dynamic_policy(residents, *, horizon, admission_slots,
                                   extraction_gains, exposures=(1, 1),
                                   policy_biases=(0, 0), owner_discounts=(1, 1),
                                   equilibrium_order=PROFILES):
    """Select one finite-horizon Markov equilibrium of the two-owner game.

    At every reachable state, use the first pure Nash profile in the supplied
    order if one exists, otherwise the unique fully mixed 2x2 equilibrium.
    Residents follow the persistent simulator's myopic movement rule; they are
    not strategic players in this equilibrium claim. The horizon is 0..6.
    """
    if type(horizon) is not int or not 0 <= horizon <= MAX_HORIZON:
        raise ValueError('integer horizon in [0,6] required')
    if (type(equilibrium_order) not in (list, tuple) or len(equilibrium_order) != 4
            or any(type(p) is not str for p in equilibrium_order)
            or set(equilibrium_order) != set(PROFILES)):
        raise ValueError('equilibrium order must be a permutation of RR, RX, XR, XX')
    # Reuse the existing strict input contract, without sending derived balances
    # back through its narrower fresh-input (128-bit) gate on every step.
    validated = simulate_bilateral_residents(residents, policies=(),
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases, owner_discounts=owner_discounts)['inputs']
    people = []
    for row in validated['residents']:
        people.append(dict(row, utility=tuple(tuple(Fraction(x) for x in r) for r in row['utility']),
            owner_net_receipts=tuple(Fraction(x) for x in row['owner_net_receipts']),
            moving_cost=Fraction(row['moving_cost']), liquid_resources=Fraction(row['liquid_resources'])))
    gains, alpha, biases, discounts = (tuple(Fraction(x) for x in validated[k]) for k in
        ('extraction_gains', 'exposures', 'policy_biases', 'owner_discounts'))
    labels = tuple(r['id'] for r in people)
    indices = range(len(people))
    cache, nodes = {}, []

    def visit(remaining, locations, balances):
        key = remaining, locations, balances
        if key in cache:
            return cache[key]
        node = dict(id='s'+str(len(nodes)), remaining_periods=remaining,
                    locations=dict(zip(labels, locations)), liquid_resources=dict(zip(labels, balances)))
        cache[key] = node
        nodes.append(node)
        if remaining == 0:
            node.update(expected_owner_payoffs=(Fraction(0), Fraction(0)),
                expected_resident_net_utilities={label: Fraction(0) for label in labels},
                expected_resident_moving_costs={label: Fraction(0) for label in labels},
                terminal_jurisdiction_one_probabilities=dict(zip(labels, map(Fraction, locations))),
                expected_terminal_population=tuple(Fraction(locations.count(i)) for i in (0, 1)))
            return node
        outcomes, successors = {}, {}
        for profile in PROFILES:
            columns = tuple(int(x == 'X') for x in profile)
            eligible = ([], [])
            for j, row in enumerate(people):
                origin, destination = locations[j], 1-locations[j]
                wants = _bounded(row['utility'][destination][columns[destination]]-row['moving_cost']) > row['utility'][origin][columns[origin]]
                if (wants and balances[j] >= row['moving_cost'] and row['departure_allowed']
                        and row['admissible']):
                    eligible[destination].append(j)
            admitted = tuple(eligible[i][:admission_slots[i]] for i in (0, 1))
            movers = set(admitted[0]+admitted[1])
            after = tuple(1-locations[j] if j in movers else locations[j] for j in indices)
            costs = tuple(people[j]['moving_cost'] if j in movers else Fraction(0) for j in indices)
            funds = tuple(_bounded(balances[j]-costs[j]) for j in indices)
            receipts = tuple(_sum(people[j]['owner_net_receipts'][i] for j in indices if after[j] == i) for i in (0, 1))
            payoffs = tuple(_bounded(alpha[i]*_bounded(receipts[i]+(gains[i] if columns[i] else 0))
                                     +(biases[i] if columns[i] else 0)) for i in (0, 1))
            utilities = tuple(_bounded(people[j]['utility'][after[j]][columns[after[j]]]-costs[j]) for j in indices)
            successor = visit(remaining-1, after, funds)
            successors[profile] = successor
            outcomes[profile] = dict(successor=successor['id'],
                admitted_to=tuple([labels[j] for j in admitted[i]] for i in (0, 1)),
                resident_moving_costs=dict(zip(labels, costs)), resident_net_utilities=dict(zip(labels, utilities)),
                immediate_owner_payoffs=payoffs,
                continuation_owner_payoffs=successor['expected_owner_payoffs'],
                augmented_owner_payoffs=tuple(_bounded(payoffs[i]+_bounded(discounts[i]*successor['expected_owner_payoffs'][i])) for i in (0, 1)))
        matrix = {p: outcomes[p]['augmented_owner_payoffs'] for p in PROFILES}
        nash = solve_two_policy_game(matrix)
        pure = next((p for p in equilibrium_order if p in nash['pure_nash_profiles']), None)
        if pure is not None:
            probabilities = tuple(Fraction(int(a == 'X')) for a in pure)
        else:
            cells = nash['equilibrium_cells']
            if len(cells) != 1 or cells[0]['dimension'] != 0 or 'point_outcome' not in cells[0]:
                raise RuntimeError('a no-pure 2x2 game must have one interior mixed equilibrium')
            probabilities = tuple(Fraction(x) for x in cells[0]['point_outcome']['extraction_probabilities'])
            if any(not 0 < p < 1 for p in probabilities):
                raise RuntimeError('no-pure mixed probabilities must be interior')
        p, q = probabilities
        weights = tuple(_bounded(w) for w in ((1-p)*(1-q), (1-p)*q, p*(1-q), p*q))
        expected = tuple(_weighted(weights, (matrix[a][i] for a in PROFILES)) for i in (0, 1))
        action_values = (
            (_weighted((1-q, q), (matrix['RR'][0], matrix['RX'][0])),
             _weighted((1-q, q), (matrix['XR'][0], matrix['XX'][0]))),
            (_weighted((1-p, p), (matrix['RR'][1], matrix['XR'][1])),
             _weighted((1-p, p), (matrix['RX'][1], matrix['XX'][1]))))
        deviations = tuple(tuple(_bounded(v-expected[i]) for v in action_values[i]) for i in (0, 1))
        if any(gain > 0 for row in deviations for gain in row):
            raise RuntimeError('selected policy admits a profitable one-step owner deviation')
        terminal = {label: _weighted(weights, (successors[a]['terminal_jurisdiction_one_probabilities'][label] for a in PROFILES)) for label in labels}
        one = _sum(terminal.values())
        node.update(outcomes=outcomes, pure_nash_profiles=nash['pure_nash_profiles'],
            equilibrium_cells=nash['equilibrium_cells'], has_continuum=nash['has_continuum'],
            selected_pure_profile=pure, selection_kind='ordered_pure' if pure else 'unique_interior_mixed',
            extraction_probabilities=probabilities, profile_probabilities=dict(zip(PROFILES, weights)),
            expected_owner_payoffs=expected, pure_action_owner_values=action_values,
            one_step_deviation_gains=deviations,
            expected_resident_net_utilities={label: _weighted(weights, (_bounded(outcomes[a]['resident_net_utilities'][label]+successors[a]['expected_resident_net_utilities'][label]) for a in PROFILES)) for label in labels},
            expected_resident_moving_costs={label: _weighted(weights, (_bounded(outcomes[a]['resident_moving_costs'][label]+successors[a]['expected_resident_moving_costs'][label]) for a in PROFILES)) for label in labels},
            terminal_jurisdiction_one_probabilities=terminal,
            expected_terminal_population=(_bounded(len(people)-one), one))
        return node

    root = visit(horizon, tuple(r['origin'] for r in people), tuple(r['liquid_resources'] for r in people))
    inputs = {k: v for k, v in validated.items() if k != 'policies'}
    inputs.update(horizon=horizon, equilibrium_order=list(equilibrium_order))
    return _jsonable(dict(schema=SCHEMA, inputs=inputs, input_sha256=_hash(inputs),
        root=root['id'], nodes=nodes, state_count=len(nodes),
        decision_state_count=sum(n['remaining_periods'] > 0 for n in nodes),
        root_expected_owner_payoffs=root['expected_owner_payoffs'],
        root_expected_terminal_population=root['expected_terminal_population'],
        solution_concept='One selected finite-horizon Markov-perfect equilibrium of the two-owner game with mechanical myopic residents.',
        assumptions=[
            'Both owners observe the public location/liquidity state and remaining horizon, choose simultaneous policies, then residents follow the persistent strict-improvement and priority rule.',
            'All reachable states, including unilateral-deviation and zero-probability continuations, are solved. Identical remaining-horizon states share one selected continuation.',
            'Each owner maximizes its own expected discounted sum of per-period net receipts, exposure-scaled extraction and unscaled private bias. Terminal owner value is zero.',
            'Pure equilibria are selected in the explicit supplied order, even when mixed alternatives exist; otherwise the unique interior mixed equilibrium is selected. Randomization is independent.',
            'Owner utilities are cardinal and intertemporally comparable. Resident utility expectations remain separate, undiscounted, same-person accounts; residents do not optimize them.',
            'The fixed population, gross inbound quotas, repeated moving costs, no-income liquidity and empty-jurisdiction enterprise gains retain the persistent simulator assumptions.'],
        limitations=[
            'The selector is stipulated, not an equilibrium-selection prediction or an enumeration of all dynamic equilibria; changing it can change earlier incentives and outcomes.',
            'Owners are forward-looking only within the stated finite horizon. There is no infinite-horizon, stationary, commitment, correlated-policy or evolutionary-stability result.',
            'Residents remain myopic mechanisms, not forward-looking household players. This is not a full owner-resident or whole-society equilibrium.',
            'Expected endpoint populations and mixing probabilities are conditional model quantities, not empirical frequencies, migration estimates, forecasts or uncertainty intervals.',
            'No data calibration, causal institutional ranking, new Lean theorem, integrated-engine change, or validation of actual human behavior.'],
        selected_owner_equilibrium_solved=True, complete_dynamic_equilibrium_set=False,
        forward_looking_residents=False, empirical_data_used=False,
        calendar_time_calibrated=False, whole_society_validated=False))
