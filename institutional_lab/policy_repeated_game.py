"""Exact discount domains for pure Nash-reversion policy plans.

This is a reset stage game with fixed owners and public action monitoring, not
an evolving resident-stock simulation or enumeration of all repeated equilibria.
"""
from fractions import Fraction

from .bilateral_policy_competition import evaluate_bilateral_competition, _exact, RESULT_BITS
from .empirical_exit_game import _hash, _jsonable

SCHEMA = 'institutional-lab/repeated-policy-plans/v1'
PROFILES = ('RR', 'RX', 'XR', 'XX')


def _bounded(value):
    return _exact(value, 'payoff or discount arithmetic', RESULT_BITS)


def _alternative(profile, owner):
    letters = list(profile)
    letters[owner] = 'X' if letters[owner] == 'R' else 'R'
    return ''.join(letters)


def _domain(intercept, slope):
    """Solve intercept + slope * delta >= 0 on the half-open unit interval."""
    lower, upper, upper_closed = Fraction(0), Fraction(1), False
    if slope == 0:
        if intercept < 0:
            return None
    else:
        boundary = _bounded(-intercept / slope)
        if slope > 0:
            lower = max(lower, boundary)
        elif boundary < upper:
            upper, upper_closed = boundary, True
    if lower > upper or (lower == upper and not upper_closed):
        return None
    return dict(lower=lower, upper=upper, lower_closed=True, upper_closed=upper_closed)


def _common(domains):
    if any(d is None for d in domains):
        return None
    lower = max(d['lower'] for d in domains)
    upper = min(d['upper'] for d in domains)
    upper_closed = all(d['upper'] != upper or d['upper_closed'] for d in domains)
    if lower > upper or (lower == upper and not upper_closed):
        return None
    return dict(lower=lower, upper=upper, lower_closed=True, upper_closed=upper_closed)


def solve_repeated_policy_game(payoffs):
    """Enumerate every target and credible pure stationary punishment pair.

    Payoffs map exactly RR, RX, XR, XX to two signed int/Fraction cardinal
    utilities. A plan plays target until any publicly observed deviation, then
    punishment forever. Punishment must itself be a pure stage-game Nash
    equilibrium. Exact heterogeneous discount domains and their common-discount
    intersection are returned, without selecting a plan or discount factor.
    """
    if type(payoffs) is not dict or set(payoffs) != set(PROFILES):
        raise ValueError('exact RR, RX, XR, XX payoff mapping required')
    values = {}
    for profile in PROFILES:
        row = payoffs[profile]
        if type(row) not in (list, tuple) or len(row) != 2:
            raise ValueError('each profile requires two owner payoffs')
        values[profile] = tuple(_bounded(x) for x in row)
    gains = {p: tuple(_bounded(values[_alternative(p, i)][i] - values[p][i])
                      for i in (0, 1)) for p in PROFILES}
    pure = [p for p in PROFILES if all(g <= 0 for g in gains[p])]
    plans = []
    for target in PROFILES:
        for punishment in pure:
            constraints = []
            for i in (0, 1):
                alternative = _alternative(target, i)
                c, d, p = values[target][i], values[alternative][i], values[punishment][i]
                intercept, slope = _bounded(c-d), _bounded(d-p)
                constraints.append(dict(owner=i, deviation_profile=alternative,
                    target_stage_payoff=c, deviation_stage_payoff=d,
                    punishment_stage_payoff=p, slack_at_zero=intercept,
                    slack_slope=slope, discount_interval=_domain(intercept, slope)))
            domains = [x['discount_interval'] for x in constraints]
            common = _common(domains)
            plans.append(dict(target=target, punishment=punishment,
                owner_incentive_constraints=constraints,
                sustainable_for_some_discount_pair=all(d is not None for d in domains),
                common_discount_interval=common,
                sustainable_for_some_common_discount=common is not None))
    return _jsonable(dict(schema=SCHEMA, payoffs=values, payoff_sha256=_hash(values),
        pure_nash_punishment_profiles=pure, plans=plans,
        plan_family='Pure constant targets followed forever by a pure stage Nash punishment after any deviation.',
        incentive_inequality='slack_at_zero + discount * slack_slope >= 0, with 0 <= discount < 1.',
        assumptions=[
            'The same two owners and bounded cardinal stage payoffs recur forever; each owner has a fixed geometric discount in [0,1).',
            'Both actions are perfectly and publicly observed after simultaneous choice; any off-target profile switches the public state permanently to punishment.',
            'The punishment state is absorbing even after further deviations. Its prescribed profile is a pure stage Nash equilibrium at every history.',
            'When supplied by the bilateral bridge, the identical resident cohort, origin, resources, quotas and continuation reset exogenously each period; movement does not carry into the next period.',
            'Bilateral owner payoff scores, including future net PV, are stipulated cardinal episode utilities, not repeated cash receipts or a valuation of the same continuing assets. Inter-episode patience is separate from discounting already inside net PV.'],
        limitations=[
            'These are exact incentive conditions within the specified grim-trigger family, not all subgame-perfect equilibria. No mixed punishment, finite punishment, renegotiation-proofness or coalition-proofness is solved.',
            'No pure stage Nash means this family is empty, not that the repeated game has no equilibrium. Empty common-discount domains can coexist with feasible heterogeneous discount pairs.',
            'More patience need not help: a punishment that rewards deviation can impose an upper bound. Discount one is excluded, and weak boundary indifference is permitted.',
            'No plan, discount factor, monitoring technology, enforcement mechanism or equilibrium-selection rule is estimated or implemented in the integrated engine.',
            'Exact arithmetic and a one-shot-deviation argument are not a new Lean theorem, empirical evidence, causal institutional ranking or whole-society validation.'],
        equilibrium_selected=False, empirical_data_used=False, whole_society_validated=False))


def evaluate_bilateral_repeated_competition(residents, *, admission_slots,
                                            extraction_gains, exposures=(1, 1),
                                            policy_biases=(0, 0)):
    """Attach repeated reset-game incentives to the unchanged one-period model."""
    continuation = evaluate_bilateral_competition(residents,
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases)
    outcomes = continuation['outcomes']
    payoffs = {p: tuple(Fraction(x) for x in outcomes[p]['owner_payoffs']) for p in PROFILES}
    repeated = solve_repeated_policy_game(payoffs)
    if repeated['pure_nash_punishment_profiles'] != continuation['pure_nash_profiles']:
        raise RuntimeError('repeated and continuation pure equilibrium sets disagree')
    changes = []
    for plan in repeated['plans']:
        target = outcomes[plan['target']]['resident_net_utilities']
        punishment = outcomes[plan['punishment']]['resident_net_utilities']
        changes.append({label: _bounded(Fraction(value)-Fraction(punishment[label]))
                        for label, value in target.items()})
    return _jsonable(dict(schema='institutional-lab/bilateral-repeated-policy-competition/v1',
        continuation=continuation, repeated_game=repeated,
        plan_resident_target_minus_punishment_stage_utilities=changes,
        resident_comparison_scope='Per-period target minus punishment utility for each fixed resident separately; no interpersonal aggregation or resident discounting.',
        resident_state_resets_each_period=True, empirical_data_used=False,
        preferences_estimated=False, whole_society_validated=False))
