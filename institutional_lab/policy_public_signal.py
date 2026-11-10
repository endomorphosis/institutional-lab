"""Exact public-alarm incentives for a restricted repeated reset policy game."""
from fractions import Fraction

from .bilateral_policy_competition import evaluate_bilateral_competition
from .empirical_exit_game import _hash, _jsonable
from .policy_repeated_game import PROFILES, _alternative, _bounded, _common, _domain

SCHEMA = 'institutional-lab/public-signal-policy-plans/v1'


def solve_public_signal_policy_game(payoffs, *, alarm_probabilities):
    """Enumerate pure targets with absorbing pure-Nash reversion on public alarm.

    alarm_probabilities maps each actual action profile to an exact probability.
    The signal is memoryless conditional on the actual profile, and is the only
    public information used for switching. An alarm after a target episode can
    be a false alarm; a deviation can escape detection. No monitoring rule,
    discount, plan or equilibrium-selection rule is estimated or selected.
    """
    if type(payoffs) is not dict or set(payoffs) != set(PROFILES):
        raise ValueError('exact RR, RX, XR, XX payoff mapping required')
    if type(alarm_probabilities) is not dict or set(alarm_probabilities) != set(PROFILES):
        raise ValueError('exact RR, RX, XR, XX alarm probability mapping required')
    values, alarms = {}, {}
    for profile in PROFILES:
        row = payoffs[profile]
        if type(row) not in (list, tuple) or len(row) != 2:
            raise ValueError('each profile requires two owner payoffs')
        values[profile] = tuple(_bounded(x) for x in row)
        alarms[profile] = _bounded(alarm_probabilities[profile])
        if not 0 <= alarms[profile] <= 1:
            raise ValueError('alarm probabilities must lie in [0,1]')
    gains = {p: tuple(_bounded(values[_alternative(p, i)][i] - values[p][i])
                      for i in (0, 1)) for p in PROFILES}
    pure = [p for p in PROFILES if all(g <= 0 for g in gains[p])]
    plans = []
    for target in PROFILES:
        qt = alarms[target]
        for punishment in pure:
            constraints = []
            for i in (0, 1):
                alternative = _alternative(target, i)
                c, d, p = values[target][i], values[alternative][i], values[punishment][i]
                qd = alarms[alternative]
                intercept = _bounded(c - d)
                # Multiply the Bellman deviation slack by positive
                # 1 - delta + delta * qt. Every operation has an exact bit cap.
                continuation_gap = _bounded(c - p)
                signal_change = _bounded(qd - qt)
                persistence_term = _bounded(-(1 - qt) * intercept)
                detection_term = _bounded(signal_change * continuation_gap)
                slope = _bounded(persistence_term + detection_term)
                constraints.append(dict(owner=i, deviation_profile=alternative,
                    target_stage_payoff=c, deviation_stage_payoff=d,
                    punishment_stage_payoff=p, deviation_alarm_probability=qd,
                    deviation_minus_target_alarm_probability=signal_change,
                    scaled_slack_at_zero=intercept, scaled_slack_slope=slope,
                    discount_interval=_domain(intercept, slope)))
            domains = [x['discount_interval'] for x in constraints]
            common = _common(domains)
            plans.append(dict(target=target, punishment=punishment,
                target_alarm_probability=qt,
                target_state_duration_under_obedience=dict(
                    survival_after_n_episodes='(1 - target_alarm_probability) ** n, for integer n >= 0',
                    expected_episodes_including_initial=None if qt == 0 else _bounded(1/qt),
                    expectation_is_infinite=qt == 0,
                    eventual_alarm_probability=Fraction(int(qt > 0))),
                owner_incentive_constraints=constraints,
                sustainable_for_some_discount_pair=all(d is not None for d in domains),
                common_discount_interval=common,
                sustainable_for_some_common_discount=common is not None))
    return _jsonable(dict(schema=SCHEMA, payoffs=values, alarm_probabilities=alarms,
        input_sha256=_hash(dict(payoffs=values, alarm_probabilities=alarms)),
        pure_nash_punishment_profiles=pure, plans=plans,
        plan_family='Pure target while no alarm has occurred; pure stage Nash punishment forever after the first public alarm.',
        incentive_inequality='scaled_slack_at_zero + discount * scaled_slack_slope >= 0, with 0 <= discount < 1.',
        scaling_denominator='1 - discount + discount * target_alarm_probability, strictly positive on [0,1).',
        assumptions=[
            'The same two owners, fixed bounded cardinal episode payoffs and fixed geometric discounts in [0,1) recur forever.',
            'A single common public binary signal is drawn after simultaneous actions. Its fixed probability depends only on the actual action profile, conditionally independently of prior history. Signals carry no direct payoff cost.',
            'Actions need not be publicly observed. Public strategies use only the common alarm history; the first alarm causes permanent reversion, and all signals in punishment are ignored.',
            'The punishment profile is pure stage Nash. No private payoff-relevant state, persistent hidden shock, extra information, strategic signal manipulation or monitoring choice is modeled.',
            'In the bilateral bridge resident cohorts, origins, resources, quotas and all other inputs reset exogenously every episode. Net future PV is a stipulated cardinal episode score, not repeated receipts from the same continuing assets.'],
        limitations=[
            'These are necessary and sufficient one-shot incentives within this fixed public-strategy family, not all perfect public equilibria or all repeated equilibria.',
            'No pure stage Nash means this family is empty, not that the repeated game has no equilibrium. Mixed punishments, private strategies, finite punishments and renegotiation-proofness are not solved.',
            'Any positive target alarm probability eventually triggers punishment with probability one under obedience. Sustainable incentives do not mean the target action persists forever on realized paths.',
            'Target-state duration is conditional on prescribed obedience even for an infeasible plan. It is not a policy-duration estimate; target and punishment can prescribe the same actions.',
            'Both individual discount domains and their common-discount intersection are retained, including empty sets and upper bounds. No patience level or plan is selected.',
            'Monitoring probabilities and payoffs are assumptions, not calibrated data. No empirical evidence, new Lean theorem, causal institutional ranking, resident-stock dynamics or whole-society validation is supplied.'],
        equilibrium_selected=False, monitoring_estimated=False, empirical_data_used=False,
        whole_society_validated=False))


def evaluate_bilateral_public_signal_competition(residents, *, admission_slots,
        extraction_gains, alarm_probabilities, exposures=(1, 1), policy_biases=(0, 0)):
    """Preserve bilateral episode outcomes and attach public-alarm incentives."""
    continuation = evaluate_bilateral_competition(residents,
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases)
    outcomes = continuation['outcomes']
    payoffs = {p: tuple(Fraction(x) for x in outcomes[p]['owner_payoffs']) for p in PROFILES}
    public = solve_public_signal_policy_game(payoffs, alarm_probabilities=alarm_probabilities)
    if public['pure_nash_punishment_profiles'] != continuation['pure_nash_profiles']:
        raise RuntimeError('public-signal and continuation pure equilibrium sets disagree')
    changes = []
    for plan in public['plans']:
        target = outcomes[plan['target']]['resident_net_utilities']
        punishment = outcomes[plan['punishment']]['resident_net_utilities']
        changes.append({label: _bounded(Fraction(value) - Fraction(punishment[label]))
                        for label, value in target.items()})
    return _jsonable(dict(schema='institutional-lab/bilateral-public-signal-competition/v1',
        continuation=continuation, public_signal_game=public,
        plan_resident_target_minus_punishment_stage_utilities=changes,
        resident_comparison_scope='Each fixed resident separately: target minus punishment episode utility, not discounted lifetime utility or interpersonal welfare.',
        resident_state_resets_each_period=True, monitoring_estimated=False,
        empirical_data_used=False, preferences_estimated=False, whole_society_validated=False))
