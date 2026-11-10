"""Exact public-alarm policy plans with action-independent public forgiveness."""
from fractions import Fraction

from .bilateral_policy_competition import evaluate_bilateral_competition
from .empirical_exit_game import _hash, _jsonable
from .policy_repeated_game import PROFILES, _alternative, _bounded, _common, _domain

SCHEMA = 'institutional-lab/forgiving-signal-policy-plans/v1'


def _spell(exit_probability):
    return dict(exit_probability_each_episode=exit_probability,
        expected_episodes_including_entry=None if exit_probability == 0 else _bounded(1/exit_probability),
        expectation_is_infinite=exit_probability == 0,
        eventual_exit_probability=Fraction(int(exit_probability > 0)))


def solve_forgiving_signal_policy_game(payoffs, *, alarm_probabilities,
                                      recovery_probability):
    """Enumerate pure targets/pure Nash punishments with public recovery.

    In target, an action-dependent public alarm switches next episode to
    punishment. In punishment, an independent public coin switches next episode
    to target with fixed recovery_probability, regardless of actual actions.
    Every plan starts in target. No signal, recovery rate or plan is selected.
    """
    if type(payoffs) is not dict or set(payoffs) != set(PROFILES):
        raise ValueError('exact RR, RX, XR, XX payoff mapping required')
    if type(alarm_probabilities) is not dict or set(alarm_probabilities) != set(PROFILES):
        raise ValueError('exact RR, RX, XR, XX alarm probability mapping required')
    recovery = _bounded(recovery_probability)
    if not 0 <= recovery <= 1:
        raise ValueError('recovery probability must lie in [0,1]')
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
        q = alarms[target]
        exit_sum = _bounded(q + recovery)
        persistence = _bounded(1 - exit_sum)
        # Initial target matters when both states are absorbing. These are
        # Cesaro/time-average shares, including the periodic q=recovery=1 case.
        target_share = Fraction(1) if exit_sum == 0 else _bounded(recovery / exit_sum)
        punishment_share = _bounded(1 - target_share)
        for punishment in pure:
            constraints = []
            for i in (0, 1):
                alternative = _alternative(target, i)
                c, d, p = values[target][i], values[alternative][i], values[punishment][i]
                r = alarms[alternative]
                intercept = _bounded(c - d)
                gap = _bounded(c - p)
                change = _bounded(r - q)
                persistence_term = _bounded(-persistence * intercept)
                detection_term = _bounded(change * gap)
                slope = _bounded(persistence_term + detection_term)
                constraints.append(dict(owner=i, deviation_profile=alternative,
                    target_stage_payoff=c, deviation_stage_payoff=d,
                    punishment_stage_payoff=p, deviation_alarm_probability=r,
                    deviation_minus_target_alarm_probability=change,
                    scaled_slack_at_zero=intercept, scaled_slack_slope=slope,
                    discount_interval=_domain(intercept, slope)))
            domains = [c['discount_interval'] for c in constraints]
            common = _common(domains)
            plans.append(dict(target=target, punishment=punishment,
                target_alarm_probability=q,
                owner_incentive_constraints=constraints,
                sustainable_for_some_discount_pair=all(d is not None for d in domains),
                common_discount_interval=common,
                sustainable_for_some_common_discount=common is not None,
                state_accounting_under_obedience=dict(
                    initial_state='target',
                    target_spell=_spell(q),
                    punishment_spell_conditional_on_entry=_spell(recovery),
                    transition_matrix=((1-q, q), (recovery, 1-recovery)),
                    matrix_state_order=('target', 'punishment'),
                    second_eigenvalue=persistence,
                    long_run_episode_shares_from_initial_target=dict(
                        target=target_share, punishment=punishment_share),
                    unique_stationary_distribution=exit_sum > 0,
                    episode_distribution_converges_from_initial_target=not (q == recovery == 1),
                    both_states_recur_almost_surely=q > 0 and recovery > 0)))
    return _jsonable(dict(schema=SCHEMA, payoffs=values, alarm_probabilities=alarms,
        recovery_probability=recovery,
        input_sha256=_hash(dict(payoffs=values, alarm_probabilities=alarms,
                               recovery_probability=recovery)),
        pure_nash_punishment_profiles=pure, plans=plans,
        plan_family='Pure target until public alarm, then pure stage Nash punishment until action-independent public recovery; repeat indefinitely.',
        incentive_inequality='scaled_slack_at_zero + discount * scaled_slack_slope >= 0, with 0 <= discount < 1.',
        scaling_denominator='1 - discount * (1 - target_alarm_probability - recovery_probability), strictly positive on [0,1).',
        assumptions=[
            'The same two owners, fixed bounded cardinal episode payoffs and fixed geometric discounts in [0,1) recur forever. The initial public state is target.',
            'In target, a single public alarm has a fixed probability depending only on actual actions. In punishment, a separate public recovery coin has fixed probability independent of actions. Draws are conditionally independent of history and carry no direct payoff cost.',
            'Only the public state and these signals determine the next state. Recovery is mechanical, not a strategic forgiveness choice. There is no private payoff-relevant state or monitoring manipulation.',
            'Punishment must be pure stage Nash because neither owner can change its recovery probability through its action. Recovery occurs after the punishment episode, not before its payoff.',
            'The bilateral bridge resets resident cohorts, origins, resources, quotas and all inputs exogenously each episode. Future net PV is a stipulated cardinal episode score, not repeated receipts from the same assets.'],
        limitations=[
            'The exact one-shot incentives characterize perfect public equilibria only within this specified two-state public-strategy family. This is not every repeated equilibrium or a new Lean proof.',
            'No pure stage Nash means this family is empty, not that the repeated game has no equilibrium. Deterministic finite punishments, strategic pardons, renegotiation and mixed punishments are not solved.',
            'Spells and long-run shares assume obedience even for infeasible plans. They count public states, not necessarily distinct actions or observed institutional regimes.',
            'Long-run shares are almost-sure episode time averages and limits of expected Cesaro averages from the initial target. They need not be limits of the episode-by-episode distribution: q=recovery=1 alternates deterministically.',
            'A positive recovery probability gives a finite expected punishment spell conditional on entry, but no deterministic upper bound unless it equals one. If both rates are zero, initial target persists and stationary distributions are nonunique.',
            'No patience, plan, monitoring quality or recovery rate is selected or estimated. No empirical evidence, causal institutional ranking, persistent resident dynamics or whole-society validation is supplied.'],
        equilibrium_selected=False, monitoring_estimated=False,
        recovery_estimated=False, empirical_data_used=False, whole_society_validated=False))


def evaluate_bilateral_forgiving_signal_competition(residents, *, admission_slots,
        extraction_gains, alarm_probabilities, recovery_probability,
        exposures=(1, 1), policy_biases=(0, 0)):
    """Attach forgiving public plans and separate per-resident episode accounts."""
    continuation = evaluate_bilateral_competition(residents,
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases)
    outcomes = continuation['outcomes']
    payoffs = {p: tuple(Fraction(x) for x in outcomes[p]['owner_payoffs']) for p in PROFILES}
    game = solve_forgiving_signal_policy_game(payoffs,
        alarm_probabilities=alarm_probabilities, recovery_probability=recovery_probability)
    if game['pure_nash_punishment_profiles'] != continuation['pure_nash_profiles']:
        raise RuntimeError('forgiving-signal and continuation pure equilibrium sets disagree')
    accounts = []
    for plan in game['plans']:
        target = outcomes[plan['target']]['resident_net_utilities']
        punishment = outcomes[plan['punishment']]['resident_net_utilities']
        shares = plan['state_accounting_under_obedience']['long_run_episode_shares_from_initial_target']
        wt, wp = Fraction(shares['target']), Fraction(shares['punishment'])
        differences, averages = {}, {}
        for label, value in target.items():
            t, p = Fraction(value), Fraction(punishment[label])
            differences[label] = _bounded(t-p)
            averages[label] = _bounded(_bounded(wt*t) + _bounded(wp*p))
        accounts.append(dict(target=plan['target'], punishment=plan['punishment'],
            target_minus_punishment_stage_utilities=differences,
            long_run_mean_episode_utilities_under_obedience=averages))
    return _jsonable(dict(schema='institutional-lab/bilateral-forgiving-signal-competition/v1',
        continuation=continuation, forgiving_signal_game=game,
        plan_resident_accounts=accounts,
        resident_comparison_scope='Each fixed resident separately: episode utility difference and long-run episode average under obedience, even for infeasible plans. Not discounted lifetime utility, interpersonal welfare, or a persistent person trajectory.',
        resident_state_resets_each_period=True, monitoring_estimated=False,
        recovery_estimated=False, empirical_data_used=False,
        preferences_estimated=False, whole_society_validated=False))
