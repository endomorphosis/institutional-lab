"""Prior-only nonlinear refit SDR diagnostic with target estimates held fixed."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
import json
import math
from pathlib import Path
from . import transfer, pilot, age_profile

AGES = transfer.AGES


def refit(groups, k):
    """Refit both rules from one prior weight column; never clip signed ratios."""
    if type(k) is not int or not 0 <= k <= 80:
        raise ValueError('Require full or replicate index 0..80')
    masses = {a: groups[a]['denominator'][k] for a in AGES}
    if any(n <= 0 for n in masses.values()):
        raise ValueError('Nonpositive prior denominator')
    local = {a: F(groups[a]['numerator'][k], masses[a]) for a in AGES}
    pooled = F(sum(groups[a]['numerator'][k] for a in AGES), sum(masses.values()))
    return {'prior_age': local, 'prior_pooled': {a: pooled for a in AGES}}


def sdr(values):
    if len(values) != 81 or any(type(x) not in (int, F) for x in values):
        raise ValueError('Require full plus 80 exact estimates')
    variance = F(4, 80) * sum((x - values[0])**2 for x in values[1:])
    with localcontext() as ctx:
        ctx.prec = 50
        decimal = str(Decimal(variance.numerator) / Decimal(variance.denominator))
    return {'estimate': float(values[0]), 'variance_decimal_50': decimal,
            'standard_error': math.sqrt(float(variance))}


def score(prior, target):
    # Only column zero is read from target. No cross-year replicate pairing.
    masses = {a: target[a]['denominator'][0] for a in AGES}
    if any(n <= 0 for n in masses.values()):
        raise ValueError('Nonpositive target denominator')
    outcomes = {a: F(target[a]['numerator'][0], masses[a]) for a in AGES}
    weights = {'target_population': {a: F(masses[a], sum(masses.values())) for a in AGES},
               'equal_age': {a: F(1, len(AGES)) for a in AGES}}
    vectors = {label: [] for label in weights}
    full_scores = {}
    outside = 0
    for k in range(81):
        models = refit(prior, k)
        outside += sum(not 0 <= p <= 1 for model in models.values() for p in model.values())
        for label, w in weights.items():
            scores = {m: sum(w[a]*transfer.brier(p[a], outcomes[a]) for a in AGES)
                      for m, p in models.items()}
            if k == 0:
                full_scores[label] = {m: float(v) for m, v in scores.items()}
            vectors[label].append(scores['prior_age'] - scores['prior_pooled'])
    return {'summaries': {label: {'full_scores': full_scores[label],
                                 'age_minus_pooled': sdr(values),
                                 'full_and_prior_replicate_differences': [str(x) for x in values]}
                         for label, values in vectors.items()},
            'refitted_age_and_repeated_pooled_values_outside_unit_interval': outside}


def evaluate(prior_root=transfer.PRIOR, target_root=pilot.ROOT):
    prior, checks, manifest = transfer.load_prior(prior_root)
    target_report = age_profile.evaluate(target_root)
    target_root = Path(target_root)
    tm = json.loads((target_root/'age_manifest.json').read_text())
    target = json.loads(pilot.verified((target_root/'age_aggregates.json').read_bytes(),
                                      tm['normalized']['age_aggregates.json']))['groups']
    return {'schema': 'institutional-lab/pums-dc-training-variability/v1',
            'fit_year': 2023, 'target_year': 2024, 'evaluation': score(prior, target),
            'prior_verification': checks,
            'prior_source_sha256': {k: v['sha256'] for k, v in manifest['sources'].items()},
            'prior_aggregate_sha256': {k: v['sha256'] for k, v in manifest['normalized'].items()},
            'target_archive_sha256': target_report['source_archive_sha256'],
            'target_aggregate_sha256': target_report['age_aggregate_sha256'],
            'scope': 'Retrospective prior-only refit SDR diagnostic. Both 2023 rules are refit '
                     'per prior replicate; 2024 full outcomes and composition weights stay fixed. '
                     'Nonlinear plug-in score variability, not total forecast uncertainty or a '
                     'conditional coverage claim. No year-replicate pairing, cross-year independence '
                     'assumption, sum of marginal variances, confidence interval or significance test. '
                     'Signed replicate ratios are not clipped. No untouched validation, B07001 '
                     'covariance, nonsampling-error bound, causal or institutional conclusion, '
                     'simulator calibration/default change, or new Lean result.'}


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
