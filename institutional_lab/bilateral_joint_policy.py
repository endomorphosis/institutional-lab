"""Selected finite-horizon equilibrium of two owners and one mobile resident.

Owners choose simultaneously, then the resident chooses migration after seeing
both policies. All three anticipate state-contingent continuation behavior.
"""
from fractions import Fraction

from .bilateral_policy_competition import _exact, _sum, RESULT_BITS
from .bilateral_resident_dynamics import simulate_bilateral_residents
from .empirical_exit_game import _hash, _jsonable
from .policy_mixed_equilibria import PROFILES, solve_two_policy_game

SCHEMA = 'institutional-lab/bilateral-joint-policy/v1'
MAX_HORIZON = 8


def _bounded(value):
    return _exact(value, 'joint policy arithmetic', RESULT_BITS)


def _weighted(weights, values):
    return _sum(_bounded(w*v) for w, v in zip(weights, values))


def solve_bilateral_joint_policy(residents, *, horizon, admission_slots,
                                 extraction_gains, exposures=(1, 1),
                                 policy_biases=(0, 0), owner_discounts=(1, 1),
                                 resident_discount=1, tie_break='stay',
                                 equilibrium_order=PROFILES):
    """Solve one selected Markov-perfect equilibrium with exactly one resident.

    At every profile the resident selects a Bellman optimum, including moves
    with current losses. Owners anticipate that response and future equilibrium
    play. Pure owner equilibria follow equilibrium_order; absent pure equilibria,
    select the unique interior independent mix. All feasible off-path states and
    resident ties are retained, not the full joint equilibrium correspondence.
    """
    if type(horizon) is not int or not 0 <= horizon <= MAX_HORIZON:
        raise ValueError('integer horizon in [0,8] required')
    if type(residents) not in (list, tuple) or len(residents) != 1:
        raise ValueError('joint policy solver requires exactly one resident')
    if (type(equilibrium_order) not in (list, tuple) or len(equilibrium_order) != 4
            or any(type(p) is not str for p in equilibrium_order)
            or set(equilibrium_order) != set(PROFILES)):
        raise ValueError('equilibrium order must be a permutation of RR, RX, XR, XX')
    if type(tie_break) is not str or tie_break not in ('stay', 'move'):
        raise ValueError('tie_break must be stay or move')
    delta = _exact(resident_discount, 'resident discount')
    if not 0 <= delta <= 1:
        raise ValueError('resident discount must lie in [0,1]')
    validated = simulate_bilateral_residents(residents, policies=(),
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases,
        owner_discounts=owner_discounts)['inputs']
    raw = validated['residents'][0]
    person = dict(raw, utility=tuple(tuple(Fraction(x) for x in r) for r in raw['utility']),
        owner_net_receipts=tuple(Fraction(x) for x in raw['owner_net_receipts']),
        moving_cost=Fraction(raw['moving_cost']), liquid_resources=Fraction(raw['liquid_resources']))
    gains, alpha, biases, discounts = (tuple(Fraction(x) for x in validated[k]) for k in
        ('extraction_gains', 'exposures', 'policy_biases', 'owner_discounts'))
    cache, nodes = {}, []

    def visit(remaining, location, funds):
        key = remaining, location, funds
        if key in cache:
            return cache[key]
        node = dict(id='s'+str(len(nodes)), remaining_periods=remaining,
                    jurisdiction=location, liquid_resources=funds)
        cache[key] = node
        nodes.append(node)
        if remaining == 0:
            node.update(expected_owner_payoffs=(Fraction(0), Fraction(0)),
                expected_resident_value=Fraction(0), expected_resident_net_utility=Fraction(0),
                expected_moving_cost=Fraction(0), expected_remaining_liquid_resources=funds,
                terminal_jurisdiction_one_probability=Fraction(location))
            return node
        feasible = (person['departure_allowed'] and person['admissible']
                    and admission_slots[1-location] > 0 and funds >= person['moving_cost'])
        outcomes, selected_successors = {}, {}
        for profile in PROFILES:
            columns = tuple(int(x == 'X') for x in profile)
            actions, successors = {}, {}
            for action in ('stay', 'move') if feasible else ('stay',):
                after = 1-location if action == 'move' else location
                cost = person['moving_cost'] if action == 'move' else Fraction(0)
                balance = _bounded(funds-cost)
                successor = visit(remaining-1, after, balance)
                successors[action] = successor
                utility = _bounded(person['utility'][after][columns[after]]-cost)
                receipts = tuple(person['owner_net_receipts'][i] if after == i else Fraction(0) for i in (0, 1))
                payoffs = tuple(_bounded(alpha[i]*_bounded(receipts[i]+(gains[i] if columns[i] else 0))
                                         +(biases[i] if columns[i] else 0)) for i in (0, 1))
                actions[action] = dict(successor=successor['id'], moving_cost=cost,
                    current_resident_net_utility=utility, continuation_resident_value=successor['expected_resident_value'],
                    resident_action_value=_bounded(utility+_bounded(delta*successor['expected_resident_value'])),
                    owner_net_receipts=receipts, immediate_owner_payoffs=payoffs,
                    continuation_owner_payoffs=successor['expected_owner_payoffs'],
                    augmented_owner_payoffs=tuple(_bounded(payoffs[i]+_bounded(discounts[i]*successor['expected_owner_payoffs'][i])) for i in (0, 1)))
            best = max(edge['resident_action_value'] for edge in actions.values())
            optimal = [a for a in actions if actions[a]['resident_action_value'] == best]
            selected = tie_break if tie_break in optimal else optimal[0]
            myopic = ('move' if feasible and actions['move']['current_resident_net_utility'] >
                      actions['stay']['current_resident_net_utility'] else 'stay')
            deviations = {a: _bounded(edge['resident_action_value']-best) for a, edge in actions.items()}
            if any(gain > 0 for gain in deviations.values()) or deviations[selected] != 0:
                raise RuntimeError('selected resident action admits a profitable one-step deviation')
            selected_successors[profile] = successors[selected]
            outcomes[profile] = dict(actions=actions, optimal_resident_actions=optimal,
                selected_resident_action=selected, current_utility_myopic_action=myopic,
                resident_one_step_deviation_gains=deviations,
                resident_value=best, augmented_owner_payoffs=actions[selected]['augmented_owner_payoffs'])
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
        selected_edges = {a: outcomes[a]['actions'][outcomes[a]['selected_resident_action']] for a in PROFILES}
        spent = _weighted(weights, (_bounded(selected_edges[a]['moving_cost']+selected_successors[a]['expected_moving_cost']) for a in PROFILES))
        final_funds = _weighted(weights, (selected_successors[a]['expected_remaining_liquid_resources'] for a in PROFILES))
        terminal = _weighted(weights, (selected_successors[a]['terminal_jurisdiction_one_probability'] for a in PROFILES))
        if spent+final_funds != funds or not 0 <= terminal <= 1:
            raise RuntimeError('population probability or expected funds conservation failed')
        node.update(outcomes=outcomes, pure_nash_profiles=nash['pure_nash_profiles'],
            equilibrium_cells=nash['equilibrium_cells'], has_continuum=nash['has_continuum'],
            selected_pure_profile=pure, selection_kind='ordered_pure' if pure else 'unique_interior_mixed',
            extraction_probabilities=probabilities, profile_probabilities=dict(zip(PROFILES, weights)),
            expected_owner_payoffs=expected, pure_action_owner_values=action_values,
            owner_one_step_deviation_gains=deviations,
            expected_resident_value=_weighted(weights, (outcomes[a]['resident_value'] for a in PROFILES)),
            expected_resident_net_utility=_weighted(weights, (_bounded(selected_edges[a]['current_resident_net_utility']+
                selected_successors[a]['expected_resident_net_utility']) for a in PROFILES)),
            expected_moving_cost=spent, expected_remaining_liquid_resources=final_funds,
            terminal_jurisdiction_one_probability=terminal)
        return node

    root = visit(horizon, person['origin'], person['liquid_resources'])
    inputs = {k: v for k, v in validated.items() if k != 'policies'}
    inputs.update(horizon=horizon, resident_discount=delta, tie_break=tie_break,
                  equilibrium_order=list(equilibrium_order))
    return _jsonable(dict(schema=SCHEMA, inputs=inputs, input_sha256=_hash(inputs),
        root=root['id'], nodes=nodes, state_count=len(nodes),
        decision_state_count=sum(n['remaining_periods'] > 0 for n in nodes),
        root_expected_owner_payoffs=root['expected_owner_payoffs'],
        root_expected_resident_value=root['expected_resident_value'],
        root_expected_terminal_population=(_bounded(1-root['terminal_jurisdiction_one_probability']), root['terminal_jurisdiction_one_probability']),
        solution_concept='One selected finite-horizon Markov-perfect equilibrium of two simultaneous policy owners and one subsequent optimizing mobile resident.',
        assumptions=[
            'Full public information: remaining time, resident location and liquid funds are observed. Owners choose simultaneous policies; the resident observes both before choosing migration.',
            'Each player maximizes its own expected discounted payoff. Future owners re-optimize at the realized state; no policy schedule is promised or held fixed under migration deviations.',
            'Exactly one resident eliminates admission competition. Every feasible stay/move continuation, including current utility losses and zero-probability paths, is solved.',
            'Resident ties use the explicit stay/move selector. Owner pure equilibria use the explicit profile order; otherwise the unique interior independent mix is selected.',
            'Moving cost subtracts the same stipulated amount from resident utility and funds on every move. Terminal values are zero, with no replenishment, borrowing, income, births or deaths.',
            'Signed owner receipts are per-period flows. Exposure scales receipts and extraction gains; private biases are unscaled. Extraction gains can exist in an empty jurisdiction.'],
        limitations=[
            'Only one resident, two owners and a bounded finite horizon are modeled. This is not a multi-household equilibrium, infinite-horizon result or whole-society validation.',
            'The report selects one equilibrium, not the full dynamic correspondence, all resident tie mixtures, history-dependent equilibria, or an empirically identified selection rule.',
            'The current-utility myopic action is a local diagnostic under the joint continuation; it does not evaluate or establish a myopic-owner equilibrium comparison.',
            'Discounted resident objective, undiscounted utility and undiscounted moving expenses are separate quantities. No interpersonal welfare sum or causal policy ranking is inferred.',
            'Exact backward induction and numerical checks are not new Lean proofs, empirical evidence, estimated preferences, calendar calibration, forecasts or evolutionary stability.'],
        selected_joint_equilibrium_solved=True, single_resident_only=True,
        forward_looking_residents=True, complete_dynamic_equilibrium_set=False,
        empirical_data_used=False, calendar_time_calibrated=False, whole_society_validated=False))
