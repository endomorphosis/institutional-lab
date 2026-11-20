"""Exact higher-order diagnostics for a frozen stable-propensity benchmark."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from .conditional_ratio import encoded
from .count_benchmark import independent_distribution, moments

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    'sipp_count_benchmark': 'da7449d062594389334b14dfb57f5056a83a9d53f8dadcc4d47f8ab78461f662',
    'sipp_lag_pairs': 'b1ebd6e49e1f3a553d5bb4de4a28e47b2e987517bd62eb5cfc75df6cc51410df',
}


def fit(rates, pair_sum):
    """Return only the frozen first/second-order fit, independent of count targets."""
    if len(rates) != 11 or any(type(q) not in (int, F) or not 0 <= q <= 1 for q in rates):
        raise ValueError('eleven exact monthly probabilities required')
    if type(pair_sum) not in (int, F) or pair_sum < 0:
        raise ValueError('nonnegative exact pair sum required')
    independent_pairs = sum((a*b for a, b in combinations(rates, 2)), F())
    if not independent_pairs:
        raise ValueError('no positive pair opportunities: multiplier unidentified')
    multiplier = pair_sum / independent_pairs
    if multiplier < 1 or multiplier * max(rates) > 1:
        raise ValueError('infeasible two-point propensity construction')
    active = independent_distribution([multiplier*q for q in rates])
    pmf = [p/multiplier for p in active]
    pmf[0] += 1 - 1/multiplier
    minimum_third = 6 * multiplier**2 * sum((a*b*c for a, b, c in combinations(rates, 3)), F())
    return multiplier, pmf, minimum_third


def stats(pmf):
    if sum(pmf, F()) != 1 or any(p < 0 for p in pmf):
        raise ValueError('invalid probability mass')
    return dict(total_probability=sum(pmf, F()), **moments(pmf),
                factorial_third=sum((k*(k-1)*(k-2)*p for k,p in enumerate(pmf)), F()))


def summarize(rates, pair_sum, observed):
    multiplier, stable, minimum = fit(rates, pair_sum)
    if len(observed) != 12 or any(type(p) not in (int, F) for p in observed):
        raise ValueError('twelve exact observed probabilities required')
    distributions = {'observed': observed, 'month_specific_independent': independent_distribution(rates),
                     'stable_two_point': stable}
    values = {key: stats(pmf) for key,pmf in distributions.items()}
    target = values['observed']
    fitted = values['stable_two_point']
    if target['mean'] != fitted['mean'] or target['factorial_second'] != 2*pair_sum:
        raise ValueError('observed first or second factorial moment disagrees with fit inputs')
    if fitted['mean'] != sum(rates, F()) or fitted['factorial_second'] != 2*pair_sum or fitted['factorial_third'] != minimum:
        raise AssertionError('benchmark moment identity failed')
    return dict(
        fit=dict(monthly_rates=[encoded(q) for q in rates], pooled_joint_pair_sum=encoded(pair_sum),
                 active_multiplier=encoded(multiplier), active_probability=encoded(1/multiplier)),
        comparisons={
            key: dict(distribution=[encoded(p) for p in pmf], moments={k:encoded(v) for k,v in values[key].items()},
                      observed_minus_predicted={k:encoded(target[k]-v) for k,v in values[key].items()})
            for key,pmf in distributions.items()
        },
        stable_class_third_factorial_lower_bound=encoded(minimum),
        observed_below_stable_class_plugin_bound=target['factorial_third'] < minimum,
        observed_minus_stable_class_bound=encoded(target['factorial_third']-minimum),
        design_based_p_value=None,
        scope='selected weighted 2022 edited-month plug-in moment comparison; no population rejection or causal inference',
    )


def _decode(x):
    return F(x['numerator']) / F(x['denominator'])


def evaluate(root=ROOT):
    receipts = {}
    for name, digest in SOURCES.items():
        raw = (root/'validation'/name/'report.json').read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f'frozen receipt changed: {name}')
        receipts[name] = json.loads(raw)
    counts = receipts['sipp_count_benchmark']
    pairs = receipts['sipp_lag_pairs']
    q = pairs['result']
    c = counts['result']
    if (pairs['prior_receipt_sha256'] != SOURCES['sipp_count_benchmark']
        or counts['domain_people'] != q['domain_people']
        or counts['count_weight_mass'] != q['count_weight_mass']
        or counts['month_weight_mass'] != q['month_weight_mass']
        or not q['stable_propensity']['feasible']):
        raise ValueError('frozen receipts disagree about domain or construction')
    total = _decode(q['domain_weight'])
    observed = [_decode(x)/total for x in q['count_weight_mass']]
    rates = [_decode(x)/total for x in q['month_weight_mass']]
    if observed != list(map(_decode,c['distribution'])) or rates != list(map(_decode,c['monthly_flag_rates'])):
        raise ValueError('aggregate mass and probability receipts disagree')
    out = summarize(rates, _decode(q['joint_pair_sum']), observed)
    if (out['fit']['active_multiplier'] != q['global_multiplier']
        or out['comparisons']['month_specific_independent']['distribution'] != c['benchmarks']['month_specific']['distribution']):
        raise ValueError('frozen fitted benchmark parity failure')
    return dict(source_sha256=SOURCES, domain_people=q['domain_people'], result=out)


if __name__ == '__main__':
    print(json.dumps(evaluate(), sort_keys=True, indent=2))
