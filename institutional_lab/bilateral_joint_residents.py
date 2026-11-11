"""Selected finite-horizon policy and admission equilibrium with two residents.

Two owners choose policies, then two residents simultaneously choose applications.
All four anticipate future state-dependent equilibrium behavior. Quotas and
admission priorities are stipulated; rejection is free and does not move anyone.
"""
from fractions import Fraction

from .bilateral_policy_competition import _exact, _sum, RESULT_BITS
from .bilateral_resident_dynamics import simulate_bilateral_residents
from .empirical_exit_game import _hash, _jsonable
from .policy_mixed_equilibria import PROFILES, solve_two_policy_game

SCHEMA = 'institutional-lab/bilateral-joint-residents/v1'
APPLICATIONS = ('SS', 'SA', 'AS', 'AA')
MAX_HORIZON = 4


def _bounded(value):
    return _exact(value, 'joint resident arithmetic', RESULT_BITS)


def _weighted(weights, values):
    return _sum(_bounded(w*v) for w, v in zip(weights, values))


def _order(value, profiles, name):
    if (type(value) not in (list, tuple) or len(value) != 4
            or any(type(p) is not str for p in value) or set(value) != set(profiles)):
        raise ValueError(name+' must be a permutation of '+', '.join(profiles))
    return tuple(value)


def _select(matrix, profiles, order):
    """Select a Nash equilibrium of a 1x1, 1x2, 2x1 or 2x2 exact game.

    matrix is a nonempty Cartesian subset of profiles. The caller removes
    unavailable actions, rather than assigning them artificial low payoffs.
    """
    actions = tuple(tuple(dict.fromkeys(p[i] for p in matrix)) for i in (0, 1))
    pure = [p for p in matrix if all(matrix[p][i] >= matrix[p[:i]+a+p[i+1:]][i]
                                    for i in (0, 1) for a in actions[i])]
    selected = next((p for p in order if p in pure), None)
    if selected is not None:
        probabilities = tuple(Fraction(int(selected[i] == profiles[-1][i])) for i in (0, 1))
    else:
        if set(matrix) != set(profiles):
            raise RuntimeError('a game with one forced player must have a pure equilibrium')
        nash = solve_two_policy_game(dict(zip(PROFILES, (matrix[p] for p in profiles))))
        cells = nash['equilibrium_cells']
        if nash['pure_nash_profiles'] or len(cells) != 1 or cells[0]['dimension'] != 0:
            raise RuntimeError('no-pure binary game must have a unique interior equilibrium')
        probabilities = tuple(Fraction(x) for x in cells[0]['point_outcome']['extraction_probabilities'])
        if any(not 0 < x < 1 for x in probabilities):
            raise RuntimeError('no-pure mixing must be interior')
    p, q = probabilities
    all_weights = dict(zip(profiles, map(_bounded, ((1-p)*(1-q), (1-p)*q, p*(1-q), p*q))))
    weights = {p: all_weights[p] for p in matrix}
    if _sum(weights.values()) != 1:
        raise RuntimeError('selected equilibrium uses an unavailable action')
    expected = tuple(_weighted(weights.values(), (matrix[p][i] for p in matrix)) for i in (0, 1))
    values, deviations = [], []
    for i in (0, 1):
        opponent = 1-i
        other_prob = probabilities[opponent]
        row = {}
        for action in actions[i]:
            row[action] = _sum(_bounded((other_prob if b == profiles[-1][opponent] else 1-other_prob)
                *matrix[action+b if i == 0 else b+action][i]) for b in actions[opponent])
        gains = {a: _bounded(v-expected[i]) for a, v in row.items()}
        if any(g > 0 for g in gains.values()):
            raise RuntimeError('profitable one-step deviation in selected equilibrium')
        values.append(row)
        deviations.append(gains)
    return dict(pure_nash_profiles=pure, selected_pure_profile=selected,
        selection_kind='ordered_pure' if selected is not None else 'unique_interior_mixed',
        second_action_probabilities=probabilities, profile_probabilities=weights,
        expected_payoffs=expected, pure_action_values=values, one_step_deviation_gains=deviations)


def solve_bilateral_joint_residents(residents, *, horizon, admission_slots,
                                    extraction_gains, exposures=(1, 1),
                                    policy_biases=(0, 0), owner_discounts=(1, 1),
                                    resident_discount=1, application_order=APPLICATIONS,
                                    equilibrium_order=PROFILES):
    """Solve one selected four-player Markov-perfect equilibrium, horizon 0..4.

    Residents are indexed by ASCII ID order, independently of admission priority.
    S stays and A applies; admitted applicants move and pay, rejected applicants
    stay without paying. Both residents optimize their own discounted utility.
    Resident and owner pure-equilibrium selectors apply at every off-path state.
    """
    if type(horizon) is not int or not 0 <= horizon <= MAX_HORIZON:
        raise ValueError('integer horizon in [0,4] required')
    if type(residents) not in (list, tuple) or len(residents) != 2:
        raise ValueError('joint resident solver requires exactly two residents')
    application_order = _order(application_order, APPLICATIONS, 'application order')
    equilibrium_order = _order(equilibrium_order, PROFILES, 'equilibrium order')
    delta = _exact(resident_discount, 'resident discount')
    if not 0 <= delta <= 1:
        raise ValueError('resident discount must lie in [0,1]')
    validated = simulate_bilateral_residents(residents, policies=(),
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases,
        owner_discounts=owner_discounts)['inputs']
    people = [dict(r, utility=tuple(tuple(Fraction(x) for x in row) for row in r['utility']),
        owner_net_receipts=tuple(Fraction(x) for x in r['owner_net_receipts']),
        moving_cost=Fraction(r['moving_cost']), liquid_resources=Fraction(r['liquid_resources']))
        for r in sorted(validated['residents'], key=lambda r: r['id'])]
    gains, alpha, biases, discounts = (tuple(Fraction(x) for x in validated[k]) for k in
        ('extraction_gains', 'exposures', 'policy_biases', 'owner_discounts'))
    slots = tuple(validated['admission_slots'])
    cache, nodes = {}, []
    zero = (Fraction(0), Fraction(0))

    def visit(remaining, locations, funds):
        key = remaining, locations, funds
        if key in cache:
            return cache[key]
        node = dict(id='s'+str(len(nodes)), remaining_periods=remaining,
                    jurisdictions=locations, liquid_resources=funds)
        cache[key] = node
        nodes.append(node)
        if remaining == 0:
            node.update(expected_owner_payoffs=zero, expected_resident_values=zero,
                expected_resident_net_utilities=zero, expected_moving_costs=zero,
                expected_remaining_liquid_resources=funds,
                terminal_jurisdiction_one_probabilities=tuple(Fraction(x) for x in locations))
            return node
        feasible = tuple(r['departure_allowed'] and r['admissible'] and
            slots[1-locations[i]] > 0 and funds[i] >= r['moving_cost'] for i, r in enumerate(people))
        applications = [a for a in APPLICATIONS if all(a[i] == 'S' or feasible[i] for i in (0, 1))]
        outcomes = {}
        for profile in PROFILES:
            columns = tuple(int(x == 'X') for x in profile)
            edges, successors = {}, {}
            for application in applications:
                queues = tuple(sorted((i for i in (0, 1) if application[i] == 'A' and 1-locations[i] == d),
                    key=lambda i: people[i]['priority']) for d in (0, 1))
                admitted = tuple(queue[:slots[d]] for d, queue in enumerate(queues))
                rejected = tuple(queue[slots[d]:] for d, queue in enumerate(queues))
                movers = set(admitted[0]+admitted[1])
                after = tuple(1-locations[i] if i in movers else locations[i] for i in (0, 1))
                costs = tuple(people[i]['moving_cost'] if i in movers else Fraction(0) for i in (0, 1))
                balance = tuple(_bounded(funds[i]-costs[i]) for i in (0, 1))
                successor = visit(remaining-1, after, balance)
                successors[application] = successor
                utilities = tuple(_bounded(people[i]['utility'][after[i]][columns[after[i]]]-costs[i]) for i in (0, 1))
                receipts = tuple(_sum(people[j]['owner_net_receipts'][i] for j in (0, 1) if after[j] == i) for i in (0, 1))
                payoffs = tuple(_bounded(alpha[i]*_bounded(receipts[i]+(gains[i] if columns[i] else 0))
                    +(biases[i] if columns[i] else 0)) for i in (0, 1))
                edges[application] = dict(successor=successor['id'], admitted_to=admitted,
                    rejected_to=rejected, moving_costs=costs, current_resident_net_utilities=utilities,
                    continuation_resident_values=successor['expected_resident_values'],
                    resident_action_values=tuple(_bounded(utilities[i]+_bounded(delta*successor['expected_resident_values'][i])) for i in (0, 1)),
                    owner_net_receipts=receipts, immediate_owner_payoffs=payoffs,
                    continuation_owner_payoffs=successor['expected_owner_payoffs'],
                    augmented_owner_payoffs=tuple(_bounded(payoffs[i]+_bounded(discounts[i]*successor['expected_owner_payoffs'][i])) for i in (0, 1)))
            equilibrium = _select({a:e['resident_action_values'] for a,e in edges.items()}, APPLICATIONS, application_order)
            weights = equilibrium['profile_probabilities']
            def average(values):
                return _weighted(weights.values(), values)
            outcomes[profile] = dict(application_profiles=edges, resident_equilibrium=equilibrium,
                expected_resident_values=equilibrium['expected_payoffs'],
                augmented_owner_payoffs=tuple(average(edges[a]['augmented_owner_payoffs'][i] for a in edges) for i in (0, 1)),
                expected_resident_net_utilities=tuple(average(_bounded(edges[a]['current_resident_net_utilities'][i]+
                    successors[a]['expected_resident_net_utilities'][i]) for a in edges) for i in (0, 1)),
                expected_moving_costs=tuple(average(_bounded(edges[a]['moving_costs'][i]+
                    successors[a]['expected_moving_costs'][i]) for a in edges) for i in (0, 1)),
                expected_remaining_liquid_resources=tuple(average(successors[a]['expected_remaining_liquid_resources'][i] for a in edges) for i in (0, 1)),
                terminal_jurisdiction_one_probabilities=tuple(average(successors[a]['terminal_jurisdiction_one_probabilities'][i] for a in edges) for i in (0, 1)))
        owner_equilibrium = _select({p:outcomes[p]['augmented_owner_payoffs'] for p in PROFILES}, PROFILES, equilibrium_order)
        weights = owner_equilibrium['profile_probabilities']
        node.update(outcomes=outcomes, can_apply=feasible, owner_equilibrium=owner_equilibrium,
            expected_owner_payoffs=owner_equilibrium['expected_payoffs'])
        for field in ('expected_resident_values', 'expected_resident_net_utilities',
                      'expected_moving_costs', 'expected_remaining_liquid_resources',
                      'terminal_jurisdiction_one_probabilities'):
            node[field] = tuple(_weighted(weights.values(), (outcomes[p][field][i] for p in PROFILES)) for i in (0, 1))
        if any(node['expected_moving_costs'][i]+node['expected_remaining_liquid_resources'][i] != funds[i]
               or not 0 <= node['terminal_jurisdiction_one_probabilities'][i] <= 1 for i in (0, 1)):
            raise RuntimeError('per-person expected funds or terminal probability conservation failed')
        return node

    root = visit(horizon, tuple(r['origin'] for r in people), tuple(r['liquid_resources'] for r in people))
    inputs = {k: v for k, v in validated.items() if k != 'policies'}
    inputs.update(horizon=horizon, resident_discount=delta,
                  application_order=application_order, equilibrium_order=equilibrium_order)
    population_one = _sum(root['terminal_jurisdiction_one_probabilities'])
    return _jsonable(dict(schema=SCHEMA, inputs=inputs, input_sha256=_hash(inputs),
        resident_order=[r['id'] for r in people], root=root['id'], nodes=nodes,
        state_count=len(nodes), decision_state_count=sum(n['remaining_periods'] > 0 for n in nodes),
        root_expected_owner_payoffs=root['expected_owner_payoffs'],
        root_expected_resident_values=root['expected_resident_values'],
        root_expected_terminal_population=(_bounded(2-population_one), population_one),
        solution_concept='One selected finite-horizon Markov-perfect equilibrium of two simultaneous policy owners followed by two simultaneous resident applicants.',
        assumptions=[
            'Public information: remaining time, both locations and moving funds, preferences, admission quotas and priorities. Residents observe realized policies before simultaneous applications.',
            'All four players maximize their own expected discounted payoffs, anticipating state-dependent future equilibrium. There is no commitment to a policy or migration path.',
            'Application characters and all resident arrays use ascending ASCII resident ID; allocation separately uses ascending unique priority. S stays; A applies only when permitted, affordable and destination open. Admission uses fixed priority within each gross inbound quota.',
            'Rejected applicants stay and pay nothing. Admitted applicants move and pay in utility and funds, including returns. Quotas renew each period and departures do not create extra slots.',
            'Each stage selects the first pure Nash profile in its declared order, otherwise the unique interior independent mix. Resident mixing is conditional on the observed owner profile.',
            'Terminal values are zero. No replenishment, borrowing, income, births, deaths or endogenous quotas. Owner receipts are flows; exposure scales receipts and extraction, with private biases unscaled.'],
        limitations=[
            'Exactly two residents, two jurisdictions and at most four periods. Fixed priorities are not strategically chosen admissions, auctions or an empirically estimated allocation rule.',
            'One selected equilibrium is computed, not the full dynamic correspondence, every tied resident mixture, correlated play, private-information or history-dependent equilibria.',
            'Resident discounted objectives and undiscounted accounts remain separate by person. No interpersonal welfare aggregation or general institutional superiority follows.',
            'Exact backward induction and runtime deviation checks are not new Lean proofs, empirical evidence, calibrated preferences, calendar forecasts or whole-society validation.'],
        selected_joint_equilibrium_solved=True, strategic_admission_applications=True,
        resident_count=2, complete_dynamic_equilibrium_set=False, empirical_data_used=False,
        calendar_time_calibrated=False, whole_society_validated=False))
