"""Exact forward law of one selected two-resident admission equilibrium.

Joint state probabilities preserve dependence created by shared owner policies
and scarce admission. This is a conditional model diagnostic, not calibration.
"""
from fractions import Fraction

from .bilateral_joint_residents import solve_bilateral_joint_residents, _bounded
from .bilateral_policy_competition import _sum
from .empirical_exit_game import _jsonable

SCHEMA = 'institutional-lab/bilateral-joint-distribution/v1'


def _product(*values):
    result = Fraction(1)
    for value in values:
        result = _bounded(result * value)
    return result


def _forward_distribution(solution):
    """Analyze an internally solved report, not an untrusted report validator."""
    nodes = {node['id']: node for node in solution['nodes']}
    root = nodes[solution['root']]
    horizon = solution['inputs']['horizon']
    people = {r['id']: r for r in solution['inputs']['residents']}
    people = [people[label] for label in solution['resident_order']]
    initial_funds = tuple(Fraction(r['liquid_resources']) for r in people)
    costs = tuple(Fraction(r['moving_cost']) for r in people)
    resident_discount = Fraction(solution['inputs']['resident_discount'])
    owner_discounts = tuple(map(Fraction, solution['inputs']['owner_discounts']))
    mass = {key: Fraction(0) for key in nodes}
    mass[solution['root']] = Fraction(1)
    accounts = {name: [Fraction(0), Fraction(0)] for name in (
        'applications', 'admissions', 'rejections', 'moving_costs',
        'resident_net_utilities', 'resident_discounted_values', 'owner_payoffs')}
    periods = []
    for elapsed in range(horizon):
        current = [n for n in nodes.values() if n['remaining_periods'] == horizon-elapsed]
        if _sum(mass[n['id']] for n in current) != 1:
            raise RuntimeError('state probability is not conserved')
        step = {name: [Fraction(0), Fraction(0)] for name in accounts}
        edges = []
        for node in current:
            for policy, policy_weight in node['owner_equilibrium']['profile_probabilities'].items():
                outcome = node['outcomes'][policy]
                for application, application_weight in outcome['resident_equilibrium']['profile_probabilities'].items():
                    probability = _product(mass[node['id']], Fraction(policy_weight), Fraction(application_weight))
                    if not probability:
                        continue
                    edge = outcome['application_profiles'][application]
                    successor = nodes[edge['successor']]
                    if successor['remaining_periods'] != node['remaining_periods']-1:
                        raise RuntimeError('invalid forward time step')
                    mass[successor['id']] = _bounded(mass[successor['id']]+probability)
                    admitted = set(edge['admitted_to'][0]+edge['admitted_to'][1])
                    rejected = set(edge['rejected_to'][0]+edge['rejected_to'][1])
                    edges.append(dict(source=node['id'], policy=policy, application=application,
                                      successor=successor['id'], probability=probability))
                    for i in (0, 1):
                        values = dict(applications=int(application[i]=='A'), admissions=int(i in admitted),
                            rejections=int(i in rejected), moving_costs=Fraction(edge['moving_costs'][i]),
                            resident_net_utilities=Fraction(edge['current_resident_net_utilities'][i]),
                            resident_discounted_values=_product(resident_discount**elapsed,
                                Fraction(edge['current_resident_net_utilities'][i])),
                            owner_payoffs=_product(owner_discounts[i]**elapsed,
                                Fraction(edge['immediate_owner_payoffs'][i])))
                        for name, value in values.items():
                            step[name][i] = _bounded(step[name][i]+_product(probability, value))
        if _sum(e['probability'] for e in edges) != 1:
            raise RuntimeError('edge probability is not conserved')
        for name in accounts:
            for i in (0, 1):
                accounts[name][i] = _bounded(accounts[name][i]+step[name][i])
        periods.append(dict(elapsed_period=elapsed, edges=edges, expected_accounts=step))

    terminal = []
    locations = {key: Fraction(0) for key in ('00', '01', '10', '11')}
    affordability = {key: Fraction(0) for key in ('00', '01', '10', '11')}
    for node in nodes.values():
        probability = mass[node['id']]
        if node['remaining_periods'] or not probability:
            continue
        funds = tuple(map(Fraction, node['liquid_resources']))
        spent = tuple(_bounded(initial_funds[i]-funds[i]) for i in (0, 1))
        can_pay = tuple(funds[i] >= costs[i] for i in (0, 1))
        location_key = ''.join(map(str, node['jurisdictions']))
        affordability_key = ''.join(str(int(x)) for x in can_pay)
        locations[location_key] = _bounded(locations[location_key]+probability)
        affordability[affordability_key] = _bounded(affordability[affordability_key]+probability)
        terminal.append(dict(state=node['id'], probability=probability,
            jurisdictions=node['jurisdictions'], liquid_resources=funds,
            moving_expenditure=spent, can_pay_one_more_move=can_pay))
    if _sum(row['probability'] for row in terminal) != 1:
        raise RuntimeError('terminal probability is not conserved')

    def expected(field, i):
        return _sum(_product(row['probability'], row[field][i]) for row in terminal)

    final_funds = tuple(expected('liquid_resources', i) for i in (0, 1))
    expenditures = tuple(expected('moving_expenditure', i) for i in (0, 1))
    means = tuple(expected('jurisdictions', i) for i in (0, 1))
    location_covariance = _bounded(locations['11']-_product(*means))
    expenditure_second_moments = tuple(_sum(_product(row['probability'], row['moving_expenditure'][i],
        row['moving_expenditure'][i]) for row in terminal) for i in (0, 1))
    expenditure_variances = tuple(_bounded(expenditure_second_moments[i]-_product(expenditures[i], expenditures[i]))
                                 for i in (0, 1))
    expenditure_covariance = _bounded(_sum(_product(row['probability'], *row['moving_expenditure'])
        for row in terminal)-_product(*expenditures))
    checks = dict(
        resident_objectives=accounts['resident_discounted_values'] == list(map(Fraction, root['expected_resident_values'])),
        owner_objectives=accounts['owner_payoffs'] == list(map(Fraction, root['expected_owner_payoffs'])),
        resident_undiscounted_utilities=accounts['resident_net_utilities'] == list(map(Fraction, root['expected_resident_net_utilities'])),
        moving_costs=accounts['moving_costs'] == list(expenditures) == list(map(Fraction, root['expected_moving_costs'])),
        final_funds=final_funds == tuple(map(Fraction, root['expected_remaining_liquid_resources'])),
        location_marginals=means == tuple(map(Fraction, root['terminal_jurisdiction_one_probabilities'])),
        funds_conserved=all(_bounded(final_funds[i]+expenditures[i]) == initial_funds[i] for i in (0, 1)),
        applications_resolved=all(accounts['applications'][i] == accounts['admissions'][i]+accounts['rejections'][i] for i in (0, 1)),
        expenditure_from_admissions=all(expenditures[i] == _product(costs[i], accounts['admissions'][i]) for i in (0, 1)),
    )
    if not all(checks.values()):
        raise RuntimeError('forward law does not reconcile with the selected equilibrium')
    return _jsonable(dict(schema=SCHEMA, inputs=solution['inputs'],
        equilibrium_input_sha256=solution['input_sha256'], resident_order=solution['resident_order'],
        root=solution['root'], horizon=horizon,
        state_probabilities=[dict(state=n['id'], elapsed_period=horizon-n['remaining_periods'],
            probability=mass[n['id']]) for n in nodes.values()],
        reachable_state_count=sum(p > 0 for p in mass.values()),
        solved_state_count=len(nodes), periods=periods, terminal_states=terminal,
        terminal_location_probabilities=locations,
        terminal_affordability_probabilities=affordability,
        terminal_same_jurisdiction_probability=_bounded(locations['00']+locations['11']),
        terminal_jurisdiction_one_marginals=means,
        terminal_jurisdiction_one_covariance=location_covariance,
        expected_terminal_funds=final_funds, expected_accounts=accounts,
        moving_expenditure_variances=expenditure_variances,
        moving_expenditure_covariance=expenditure_covariance,
        reconciliation=checks,
        interpretation='Exact forward probability law conditional on one selected finite-horizon equilibrium. State probabilities are unconditional at their own elapsed period, not a distribution pooled across periods.',
        limitations=[
            'Two residents, two jurisdictions, at most four periods, stipulated priorities and quotas, and the existing ordered-pure/otherwise-mixed equilibrium selectors.',
            'Policy and application probabilities are multiplied conditionally at each public state; terminal resident locations and spending are not presumed independent.',
            'Terminal affordability means funds cover the stipulated cost of one additional move. It ignores permission, quotas and demand, and does not predict a move beyond the terminal horizon.',
            'Applications, admissions and rejections are expected event counts, not probabilities of ever experiencing an event. Returns and repeated rejected applications remain possible.',
            'Location covariance and expenditure risk do not aggregate interpersonal utility or establish fairness, welfare dominance, causality or institutional superiority.',
            'No empirical data, calibrated uncertainty, full equilibrium correspondence, new Lean theorem or whole-society validation.'],
        joint_terminal_distribution=True, empirical_data_used=False,
        complete_dynamic_equilibrium_set=False, whole_society_validated=False))


def analyze_bilateral_joint_distribution(residents, **configuration):
    """Solve and audit joint terminal risk using the existing solver's inputs.

The underlying equilibrium and its validation contract are unchanged. Exact
arithmetic retains its 8,192-bit derived bound. Invalid inputs/overflow fail
rather than returning partial results. No user-supplied report is accepted.
"""
    return _forward_distribution(solve_bilateral_joint_residents(residents, **configuration))
