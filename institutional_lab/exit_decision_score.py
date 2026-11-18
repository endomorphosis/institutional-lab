"""Exact decision-focused scoring for a stipulated one-period exit discipline game."""
from fractions import Fraction as F


def _exact(x):
    if type(x) not in (int,F) or max(F(x).numerator.bit_length(),F(x).denominator.bit_length())>128:
        raise ValueError('Require bounded exact int/Fraction inputs')
    return F(x)


def score(predicted_value, observed_value, gains=(0,1,2,3,4,5,6), *, gain_cap=6):
    """Retain earns next-period value; extract causes certain exit and earns gain.

    Ties select retain. Observed value is a supplied expected outcome comparator,
    not an individual realized payoff or an identified causal counterfactual.
    """
    predicted_value=_exact(predicted_value);observed_value=_exact(observed_value);gain_cap=_exact(gain_cap)
    if gain_cap<=0 or not 0<=predicted_value<=gain_cap or not 0<=observed_value<=gain_cap:
        raise ValueError('Positive gain cap must contain both nonnegative values')
    gains=tuple(_exact(g) for g in gains)
    if not gains or tuple(sorted(set(gains)))!=gains or not 0<=gains[0]<=gains[-1]<=gain_cap:
        raise ValueError('Require unique increasing gains in [0,cap]')
    points=[]
    for gain in gains:
        action='retain' if predicted_value>=gain else 'extract_and_depart'
        oracle='retain' if observed_value>=gain else 'extract_and_depart'
        payoff=observed_value if action=='retain' else gain
        points.append({'gain':gain,'forecast_action':action,'comparator_action':oracle,
                       'evaluated_payoff':payoff,'regret':max(observed_value,gain)-payoff,
                       'always_retain_regret':max(observed_value,gain)-observed_value,
                       'always_extract_regret':max(observed_value,gain)-gain})
    return {'predicted_retention_value':predicted_value,'observed_retention_value':observed_value,
            'gain_cap':gain_cap,'points':points,
            'uniform_gain_mean_regret':(predicted_value-observed_value)**2/(2*gain_cap),
            'always_retain_uniform_gain_mean_regret':(gain_cap-observed_value)**2/(2*gain_cap),
            'always_extract_uniform_gain_mean_regret':observed_value**2/(2*gain_cap),
            'scope':'Regret relative to a supplied expected-value comparator in a stipulated binary game. '
                    'Uniform gain integration is an explicit scenario weighting, not an observed gain distribution.'}
