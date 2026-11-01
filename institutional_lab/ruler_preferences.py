"""Exact conditional two-action ruler preferences, not measured behavioral weights.

Delta = alpha * (enterprise_gain - enterprise_net_loss) + private + kin +
        favored_group + competition + exit_preference - sanction.
All increments compare extraction with restraint, on one common utility scale.
Components must be disjoint; enterprise losses already net of replacement and
avoided costs must not be counted again as exit preferences or sanctions.
"""
from fractions import Fraction
from .owner_incentives import rational, probability

SCHEMA = 'institutional-lab/ruler-preference-frontier/v1'
COMPONENTS = ('private', 'kin', 'favored_group', 'competition', 'exit_preference')


def interval(value):
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise TypeError('two exact ordered endpoints required')
    lo, hi = map(rational, value)
    if lo > hi:
        raise ValueError('interval endpoints out of order')
    return lo, hi


def classify_delta(lower, upper):
    """Robust classification on a closed enclosing interval; ties not strict."""
    lo, hi = interval((lower, upper))
    if hi < 0: return 'strict_restraint'
    if lo > 0: return 'strict_extraction'
    if lo == hi == 0: return 'tie'
    if hi == 0: return 'weak_restraint'
    if lo == 0: return 'weak_extraction'
    return 'indeterminate'


def evaluate_frontier(*, gain, loss, alpha=1, private=(0, 0), kin=(0, 0),
                      favored_group=(0, 0), competition=(0, 0),
                      exit_preference=(0, 0), sanction=(0, 0), product_domain=False):
    """Closed exact box envelope with fixed gain/exposure and signed loss.

    If product_domain=False endpoints are outer bounds only: indeterminate does
    not establish realizable preference reversals. True stipulates Cartesian
    joint attainability. No source data identifies that assumption.
    Thresholds hold the other increments fixed; no monotone-exit claim follows
    when preferences, sanctions or replacement effects co-vary with departures.
    """
    gain, alpha = rational(gain), probability(alpha)
    loss, sanction = interval(loss), interval(sanction)
    if sanction[0] < 0: raise ValueError('sanction cost must be nonnegative')
    if type(product_domain) is not bool: raise TypeError('product_domain must be boolean')
    parts = dict(zip(COMPONENTS, map(interval,
        (private, kin, favored_group, competition, exit_preference))))
    benefits = tuple(sum((v[i] for v in parts.values()), Fraction(0)) for i in (0, 1))
    net = (benefits[0]-sanction[1], benefits[1]-sanction[0])
    delta = (alpha*(gain-loss[1])+net[0], alpha*(gain-loss[0])+net[1])
    # Pointwise strict extraction iff extra bias exceeds the crossing value.
    crossing = (-delta[1], -delta[0])
    return dict(schema=SCHEMA, gain=gain, loss=loss, alpha=alpha,
        components=parts, sanction=sanction, combined_benefit=benefits,
        delta=delta, classification=classify_delta(*delta),
        restraint_weakly_optimal_certified_by_envelope=delta[1] <= 0,
        restraint_strictly_optimal_certified_by_envelope=delta[1] < 0,
        extraction_weakly_optimal_certified_by_envelope=delta[0] >= 0,
        extraction_strictly_optimal_certified_by_envelope=delta[0] > 0,
        endpoints_jointly_attainable_assumed=product_domain,
        robust_boolean_semantics=('Exact for the stipulated Cartesian domain' if product_domain else
            'True certifies all admissible values; false is inconclusive for an unknown correlated subset'),
        loss_threshold=None if alpha == 0 else
            (gain+net[0]/alpha, gain+net[1]/alpha),
        exit_irrelevant_at_fixed_preferences=alpha == 0,
        extra_bias_tie_threshold=crossing,
        extra_nonnegative_bias_strict_extraction=dict(
            possible_on_product_domain_infimum=max(Fraction(0), crossing[0]) if product_domain else None,
            possible_infimum_attained=delta[1] > 0 if product_domain else None,
            possibility_requires_product_domain=True,
            guaranteed_infimum=max(Fraction(0), crossing[1]),
            guaranteed_infimum_attained=delta[0] > 0),
        scope='Conditional two-action comparison; not welfare, Nash/ESS, measured preferences, or a universal institutional verdict.')


def finite_cap_witness(*, gain, loss_cap, alpha=1, benefit=0, sanction=0, epsilon=1):
    """Witness for unbounded additional nonnegative bias with finite exit cap.

    For every L <= loss_cap, selected extra_bias gives Delta >= epsilon > 0.
    Fixed finite sanction and exposure are essential. The result is not an
    impossibility if preference bias is bounded or sanctions grow with it.
    """
    gain, loss_cap, benefit, sanction, epsilon = map(rational,
        (gain, loss_cap, benefit, sanction, epsilon))
    alpha = probability(alpha)
    if sanction < 0 or epsilon <= 0: raise ValueError('nonnegative sanction and positive epsilon required')
    bias = max(Fraction(0), alpha*(loss_cap-gain)-benefit+sanction)+epsilon
    return dict(extra_bias=bias, loss_cap=loss_cap,
                minimum_delta=alpha*(gain-loss_cap)+benefit+bias-sanction,
                epsilon=epsilon, domain='All signed L <= loss_cap; fixed gain, alpha, benefit, sanction; unbounded admissible additional nonnegative bias')


def evaluate_exit_scenario(profile, config, **preferences):
    """Transport ONLY existing conditional enterprise-loss envelope, unchanged.

    The upstream v23 field says owner PV: here it is the full residual claim
    before applying alpha, not an already alpha-scaled CEO payment. It remains
    nonnegative and source assumptions remain attached. No preference weights
    are inferred from savings capacity or demographic identities.
    """
    from .empirical_exit_game import evaluate_scenario
    if 'gain' in preferences or 'loss' in preferences:
        raise ValueError('gain and loss supplied exclusively by exit scenario')
    row = evaluate_scenario(profile, config)
    frontier = evaluate_frontier(gain=rational(config['extraction_gain_pv']),
        loss=tuple(Fraction(x) for x in row['net_owner_loss_pv']), **preferences)
    return dict(exit_scenario=row, preference_frontier=frontier,
        scope='Conditional adapter, not empirical preference measurement; original SHED capacity and v23 scenario are unchanged.')


def evaluate_exit_feedback(*, gain, net_value_per_exit, benefit_per_exit,
                           mass, alpha=1, private=0, sanction=0):
    """Explicit linear preference feedback, not a fixed-B monotonicity claim.

    Delta(m)=alpha*gain+private-sanction+(benefit_per_exit-alpha*net_value_per_exit)*m.
    Stipulated benefit_per_exit is utility, NOT a measured genetic/group weight.
    Negative benefit is allowed; enterprise net value and exit mass are >=0.
    """
    gain, value, benefit, private, sanction = map(rational,
        (gain, net_value_per_exit, benefit_per_exit, private, sanction))
    alpha, mass = probability(alpha), interval(mass)
    if value < 0 or sanction < 0 or mass[0] < 0:
        raise ValueError('nonnegative net value, sanction and mass required')
    base = alpha*gain+private-sanction
    slope = benefit-alpha*value
    endpoints = (base+slope*mass[0],base+slope*mass[1])
    delta = (min(endpoints),max(endpoints))
    return dict(base=base,slope=slope,delta=delta,
        classification=classify_delta(*delta),
        more_exit_increases_extraction_incentive=slope > 0,
        no_nonnegative_exit_mass_disciplines=base > 0 and slope >= 0,
        weak_restraint_mass_condition=(
            dict(relation='at_least',threshold=base/(-slope)) if slope < 0 else
            dict(relation='at_most',threshold=-base/slope) if slope > 0 else
            dict(relation='all' if base <= 0 else 'none',threshold=None)),
        scope='Threshold intersected with nonnegative mass domain; fixed linear structural utility assumptions, not measured preferences.')
