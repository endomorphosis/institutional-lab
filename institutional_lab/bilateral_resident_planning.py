"""Exact resident migration planning under an exogenous known policy schedule.

Admission is closed or provably nonbinding, so residents' problems separate.
This is not a joint owner-resident equilibrium or estimated human behavior.
"""
from fractions import Fraction

from .bilateral_policy_competition import _exact, _sum, RESULT_BITS
from .bilateral_resident_dynamics import simulate_bilateral_residents
from .empirical_exit_game import _hash, _jsonable

SCHEMA = 'institutional-lab/bilateral-resident-planning/v1'


def _bounded(value):
    return _exact(value, 'resident planning arithmetic', RESULT_BITS)


def plan_bilateral_residents(residents, *, policies, admission_slots,
                             extraction_gains, exposures=(1, 1),
                             policy_biases=(0, 0), owner_discounts=(1, 1),
                             resident_discounts=None, tie_break='stay'):
    """Solve each resident's finite-horizon migration problem and audit myopia.

    Inputs follow the persistent simulator's schema. Each inbound quota must
    be zero or at least the total population, ruling out admission competition
    on every counterfactual path. All feasible stay/move continuations are kept.
    Tied Bellman optima are disclosed; tie_break selects the reported trajectory.
    """
    baseline = simulate_bilateral_residents(residents, policies=policies,
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases, owner_discounts=owner_discounts)
    validated = baseline['inputs']
    count = len(validated['residents'])
    if any(0 < q < count for q in admission_slots):
        raise ValueError('each admission quota must be zero or at least total population; rationing is unsupported')
    if type(tie_break) is not str or tie_break not in ('stay', 'move'):
        raise ValueError('tie_break must be stay or move')
    labels = [r['id'] for r in validated['residents']]
    if resident_discounts is None:
        resident_discounts = {label: 1 for label in labels}
    if type(resident_discounts) is not dict or set(resident_discounts) != set(labels):
        raise ValueError('resident discounts require exactly every resident id')
    discounts = {label: _exact(resident_discounts[label], 'resident discount') for label in labels}
    if any(not 0 <= d <= 1 for d in discounts.values()):
        raise ValueError('resident discounts must lie in [0,1]')
    people = [dict(row,
        utility=tuple(tuple(Fraction(x) for x in line) for line in row['utility']),
        owner_net_receipts=tuple(Fraction(x) for x in row['owner_net_receipts']),
        moving_cost=Fraction(row['moving_cost']), liquid_resources=Fraction(row['liquid_resources']))
        for row in validated['residents']]
    gains, alpha, biases, owner_delta = (tuple(Fraction(x) for x in validated[k]) for k in
        ('extraction_gains', 'exposures', 'policy_biases', 'owner_discounts'))
    plans, by_id = {}, {}
    for row in people:
        label, delta = row['id'], discounts[row['id']]
        cache, nodes = {}, []

        def visit(period, location, funds):
            key = period, location, funds
            if key in cache:
                return cache[key]
            node = dict(id='s'+str(len(nodes)), period=period,
                        jurisdiction=location, liquid_resources=funds)
            nodes.append(node)
            cache[key] = node
            if period == len(policies):
                node.update(optimal_value=Fraction(0), myopic_value=Fraction(0))
                return node
            columns = tuple(int(a == 'X') for a in policies[period])
            destination = 1-location
            feasible = (row['departure_allowed'] and row['admissible']
                        and admission_slots[destination] > 0 and funds >= row['moving_cost'])
            actions = {}
            for action in ('stay', 'move') if feasible else ('stay',):
                cost = row['moving_cost'] if action == 'move' else Fraction(0)
                after = destination if action == 'move' else location
                successor = visit(period+1, after, _bounded(funds-cost))
                current = _bounded(row['utility'][after][columns[after]]-cost)
                actions[action] = dict(successor=successor['id'], moving_cost=cost,
                    current_net_utility=current, continuation_value=successor['optimal_value'],
                    value=_bounded(current+_bounded(delta*successor['optimal_value'])))
            best = max(a['value'] for a in actions.values())
            optimal = [a for a in actions if actions[a]['value'] == best]
            selected = tie_break if tie_break in optimal else optimal[0]
            myopic = ('move' if feasible and actions['move']['current_net_utility'] >
                      actions['stay']['current_net_utility'] else 'stay')
            next_myopic = nodes[int(actions[myopic]['successor'][1:])]
            myopic_value = _bounded(actions[myopic]['current_net_utility']+
                                    _bounded(delta*next_myopic['myopic_value']))
            node.update(actions=actions, optimal_actions=optimal, selected_action=selected,
                myopic_action=myopic, optimal_value=best, myopic_value=myopic_value,
                myopic_action_loss=_bounded(best-actions[myopic]['value']))
            return node

        root = visit(0, row['origin'], row['liquid_resources'])
        regret = _bounded(root['optimal_value']-root['myopic_value'])
        if regret < 0:
            raise RuntimeError('a feasible myopic policy cannot outperform the optimum')
        plans[label] = dict(root=root['id'], nodes=nodes, state_count=len(nodes),
            optimal_value=root['optimal_value'], myopic_value=root['myopic_value'],
            myopic_regret=regret)
        by_id[label] = {n['id']: n for n in nodes}

    def trajectory(kind):
        current = {label: by_id[label][plans[label]['root']] for label in labels}
        utility = {label: Fraction(0) for label in labels}
        discounted_utility, spent = dict(utility), dict(utility)
        factors = {label: Fraction(1) for label in labels}
        owner_factors, totals, discounted_totals = ([Fraction(1), Fraction(1)],
                                                   [Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)])
        loss, history = dict(utility), []
        for period, profile in enumerate(policies):
            actions, costs, immediate, gaps = {}, {}, {}, {}
            for label in labels:
                node = current[label]
                action = node['selected_action'] if kind == 'optimal' else node['myopic_action']
                edge = node['actions'][action]
                actions[label], costs[label], immediate[label] = action, edge['moving_cost'], edge['current_net_utility']
                gaps[label] = _bounded(node['optimal_value']-edge['value'])
                loss[label] = _bounded(loss[label]+_bounded(factors[label]*gaps[label]))
                spent[label] = _bounded(spent[label]+edge['moving_cost'])
                utility[label] = _bounded(utility[label]+edge['current_net_utility'])
                discounted_utility[label] = _bounded(discounted_utility[label]+_bounded(factors[label]*edge['current_net_utility']))
                current[label] = by_id[label][edge['successor']]
            locations = {label: current[label]['jurisdiction'] for label in labels}
            funds = {label: current[label]['liquid_resources'] for label in labels}
            for row in people:
                if funds[row['id']] < 0 or funds[row['id']]+spent[row['id']] != row['liquid_resources']:
                    raise RuntimeError('resident funds conservation failed')
            receipts = tuple(_sum(r['owner_net_receipts'][i] for r in people if locations[r['id']] == i) for i in (0, 1))
            payoffs = tuple(_bounded(alpha[i]*_bounded(receipts[i]+(gains[i] if profile[i] == 'X' else 0))+
                                     (biases[i] if profile[i] == 'X' else 0)) for i in (0, 1))
            for i in (0, 1):
                totals[i] = _bounded(totals[i]+payoffs[i])
                discounted_totals[i] = _bounded(discounted_totals[i]+_bounded(owner_factors[i]*payoffs[i]))
            history.append(dict(period=period+1, policy=profile, actions=actions,
                final_jurisdiction=locations, remaining_liquid_resources=funds,
                resident_moving_costs=costs, resident_net_utilities=immediate,
                bellman_action_losses=gaps, resident_discount_factors=dict(factors),
                owner_net_receipts=receipts, owner_payoffs=payoffs,
                owner_discount_factors=tuple(owner_factors)))
            if period+1 < len(policies):
                factors = {label: _bounded(factors[label]*discounts[label]) for label in labels}
                owner_factors = [_bounded(owner_factors[i]*owner_delta[i]) for i in (0, 1)]
        locations = {label: current[label]['jurisdiction'] for label in labels}
        for label in labels:
            expected = plans[label]['optimal_value' if kind == 'optimal' else 'myopic_value']
            if discounted_utility[label] != expected or loss[label] != plans[label]['optimal_value']-expected:
                raise RuntimeError('Bellman value or regret decomposition failed')
        return dict(history=history, final_jurisdiction=locations,
            final_population=tuple(sum(x == i for x in locations.values()) for i in (0, 1)),
            remaining_liquid_resources={label: current[label]['liquid_resources'] for label in labels},
            cumulative_moving_costs=spent, cumulative_resident_net_utilities=utility,
            discounted_resident_net_utilities=discounted_utility,
            discounted_bellman_losses=loss, cumulative_owner_payoffs=totals,
            cumulative_discounted_owner_payoffs=discounted_totals)

    optimal, myopic = trajectory('optimal'), trajectory('myopic')
    # Agreement with the existing simulator is a runtime check, including at
    # zero resident discount, where local decisions still use strict improvement.
    for key in ('final_jurisdiction', 'final_population', 'remaining_liquid_resources',
                'cumulative_moving_costs', 'cumulative_resident_net_utilities',
                'cumulative_owner_payoffs', 'cumulative_discounted_owner_payoffs'):
        if _jsonable(myopic[key]) != baseline[key]:
            raise RuntimeError('myopic baseline mismatch: '+key)
    inputs = dict(validated, resident_discounts=discounts, tie_break=tie_break)
    return _jsonable(dict(schema=SCHEMA, inputs=inputs, input_sha256=_hash(inputs),
        resident_plans=plans, optimal=optimal, myopic=myopic,
        solution_concept='Independent finite-horizon Bellman-optimal resident migration plans under a known exogenous policy schedule.',
        assumptions=[
            'The entire deterministic policy schedule and horizon are known. Owner policies do not react to migration; no credible commitment mechanism is modeled.',
            'Each destination is closed or its inbound quota is at least total population. Hence admission never rations feasible applicants on any path, and individual problems separate.',
            'Each resident maximizes their own discounted net utility. Period utility and moving cost are stipulated in comparable units; no interpersonal sum is used.',
            'Locations and funds persist, each move including a return pays the same cost, and terminal utility and terminal value of unused liquidity are zero.',
            'Fixed identities and preferences, no income, borrowing, replenishment, household formation, birth or death. Owners receive stipulated per-period receipts.',
            'All feasible continuation states and actions are evaluated, including moves that reduce current utility. Tied optimal actions are retained; the explicit tie rule selects one trajectory.'],
        limitations=[
            'This is not a joint strategic owner-resident equilibrium, rationed application game, endogenous saving/income model or infinite-horizon solution.',
            'At zero discount the selected policy remains Bellman-optimal at every state; later decisions need not be unique among root-optimal full paths.',
            'Regret is a same-person conditional model comparison, not measured mistakes, interpersonal welfare, empirical uncertainty or a policy recommendation.',
            'No empirical data, preference estimation, calendar calibration, new Lean theorem, integrated-engine change or whole-society validation.'],
        forward_looking_residents=True, joint_owner_resident_equilibrium_solved=False,
        admission_competition_modeled=False, empirical_data_used=False,
        calendar_time_calibrated=False, whole_society_validated=False))
