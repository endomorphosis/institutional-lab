"""Exact individual payoff risk in one selected joint admission equilibrium.

Terminal locations and moving funds do not determine cumulative utility. Keep
accumulated individual objectives in the forward state rather than merging
histories that share only the physical state. No welfare weights are imposed.
"""
from fractions import Fraction

from .bilateral_joint_distribution import _product
from .bilateral_joint_residents import solve_bilateral_joint_residents, _bounded
from .bilateral_policy_competition import _exact, _sum
from .empirical_exit_game import _jsonable

SCHEMA = 'institutional-lab/bilateral-joint-utility/v1'


def _marginal_summary(law, tail_mass):
    """Sorted finite law; split the quantile atom to take exactly tail_mass."""
    mean = _sum(_product(value, probability) for value, probability in law.items())
    variance = _sum(_product(probability, _bounded(value-mean), _bounded(value-mean))
                    for value, probability in law.items())
    cumulative = Fraction(0)
    tail_total = Fraction(0)
    quantile = None
    rows = []
    for value, probability in sorted(law.items()):
        taken = min(probability, max(Fraction(0), _bounded(tail_mass-cumulative)))
        tail_total = _bounded(tail_total+_product(taken, value))
        cumulative = _bounded(cumulative+probability)
        if quantile is None and cumulative >= tail_mass:
            quantile = value
        rows.append(dict(value=value, probability=probability, cumulative_probability=cumulative))
    if cumulative != 1:
        raise RuntimeError('individual utility probability is not conserved')
    return dict(distribution=rows, mean=mean, variance=variance,
                minimum=min(law), maximum=max(law), lower_quantile=quantile,
                lower_tail_mean=_bounded(tail_total/tail_mass))


def _utility_distribution(solution, tail_mass):
    """Analyze an internally solved report, not an untrusted report validator."""
    nodes = {node['id']: node for node in solution['nodes']}
    root = nodes[solution['root']]
    horizon = solution['inputs']['horizon']
    discount = Fraction(solution['inputs']['resident_discount'])
    # Keys distinguish cumulative payoffs even when physical states coalesce.
    mass = {(solution['root'], (Fraction(0), Fraction(0))): Fraction(1)}
    support_sizes = [1]
    for elapsed in range(horizon):
        following = {}
        for (state, utilities), probability in mass.items():
            node = nodes[state]
            if node['remaining_periods'] != horizon-elapsed:
                raise RuntimeError('invalid utility-law time step')
            for policy, policy_weight in node['owner_equilibrium']['profile_probabilities'].items():
                outcome = node['outcomes'][policy]
                for application, application_weight in outcome['resident_equilibrium']['profile_probabilities'].items():
                    weight = _product(probability, Fraction(policy_weight), Fraction(application_weight))
                    if not weight:
                        continue
                    edge = outcome['application_profiles'][application]
                    values = tuple(_bounded(utilities[i]+_product(discount**elapsed,
                        Fraction(edge['current_resident_net_utilities'][i]))) for i in (0, 1))
                    key = edge['successor'], values
                    following[key] = _bounded(following.get(key, Fraction(0))+weight)
        if _sum(following.values()) != 1:
            raise RuntimeError('joint utility probability is not conserved')
        mass = following
        support_sizes.append(len(mass))

    joint = []
    marginals = [{}, {}]
    terminal_mass = {}
    for (state, values), probability in sorted(mass.items()):
        node = nodes[state]
        if node['remaining_periods']:
            raise RuntimeError('utility law has a nonterminal state')
        joint.append(dict(terminal_state=state, probability=probability,
            resident_discounted_utilities=values, jurisdictions=node['jurisdictions'],
            liquid_resources=node['liquid_resources']))
        terminal_mass[state] = _bounded(terminal_mass.get(state, Fraction(0))+probability)
        for i in (0, 1):
            marginals[i][values[i]] = _bounded(marginals[i].get(values[i], Fraction(0))+probability)
    summaries = [_marginal_summary(law, tail_mass) for law in marginals]
    means = tuple(row['mean'] for row in summaries)
    covariance = _bounded(_sum(_product(probability, *values)
        for (_, values), probability in mass.items())-_product(*means))
    checks = dict(probability_conserved=_sum(mass.values()) == 1,
        resident_objectives=means == tuple(map(Fraction, root['expected_resident_values'])),
        terminal_funds=all(_sum(_product(row['probability'], Fraction(row['liquid_resources'][i]))
            for row in joint) == Fraction(root['expected_remaining_liquid_resources'][i]) for i in (0, 1)),
        terminal_locations=all(_sum(_product(row['probability'], row['jurisdictions'][i])
            for row in joint) == Fraction(root['terminal_jurisdiction_one_probabilities'][i]) for i in (0, 1)))
    if not all(checks.values()):
        raise RuntimeError('joint utility law does not reconcile with the selected equilibrium')
    return _jsonable(dict(schema=SCHEMA, inputs=solution['inputs'],
        equilibrium_input_sha256=solution['input_sha256'], resident_order=solution['resident_order'],
        root=solution['root'], horizon=horizon, tail_mass=tail_mass,
        accumulated_utility_support_sizes=support_sizes,
        joint_terminal_utility_distribution=joint,
        terminal_state_probabilities=[dict(state=state, probability=probability)
                                     for state, probability in sorted(terminal_mass.items())],
        resident_utility_summaries=summaries, resident_utility_covariance=covariance,
        reconciliation=checks,
        interpretation='Exact pathwise resident objectives under one selected finite-horizon equilibrium. Larger utility is preferred within each stipulated resident scale; no interpersonal comparison is supplied.',
        limitations=[
            'Exactly two residents, at most four periods, fixed admission quotas and priorities, stipulated payoffs and the existing equilibrium selectors.',
            'Resident discounting starts at exponent zero. Moving costs enter the realized net utility once per admission, as in the unchanged solver.',
            'Lower quantiles use the smallest value whose cumulative probability reaches tail_mass. The lower-tail mean splits any boundary atom to average exactly that much probability.',
            'Tail mass is an analyst-supplied descriptive choice, not an estimated confidence level or a risk preference used by the equilibrium solver.',
            'Utility scales are person-specific. Covariance, means and tails are conditional model quantities, not an interpersonal welfare index or a fairness verdict.',
            'No empirical data, calibrated uncertainty, full equilibrium correspondence, new Lean theorem or whole-society validation.'],
        pathwise_utility_distribution=True, empirical_data_used=False,
        complete_dynamic_equilibrium_set=False, whole_society_validated=False))


def analyze_bilateral_joint_utility(residents, *, tail_mass=Fraction(1, 10), **configuration):
    """Solve the unchanged game and audit exact per-person cumulative utility risk.

    tail_mass must be an exact int/Fraction in (0,1]; booleans, strings and
    floats fail. Other inputs follow solve_bilateral_joint_residents. Arithmetic
    retains the 8,192-bit derived bound and raises instead of returning partial
    results. No report supplied by a caller is accepted as verified evidence.
    """
    tail_mass = _exact(tail_mass, 'tail mass')
    if not 0 < tail_mass <= 1:
        raise ValueError('tail mass must lie in (0,1]')
    return _utility_distribution(solve_bilateral_joint_residents(residents, **configuration), tail_mass)
