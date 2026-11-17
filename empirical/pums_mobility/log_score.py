"""Retrospective log-score sensitivity with fixed prior-year predictions."""
from decimal import Context, Decimal, localcontext
from fractions import Fraction as F
import json
from . import transfer, pilot, age_profile

AGES = transfer.AGES
PRECISION = 50


def decimal(value):
    value = F(value)
    return Decimal(value.numerator)/Decimal(value.denominator)


def log_terms(models):
    if set(models) != {'prior_age', 'prior_pooled'}:
        raise ValueError('Require both prior models')
    result = {}
    for name, predictions in models.items():
        if set(predictions) != set(AGES):
            raise ValueError('Require all 15 prediction bins')
        result[name] = {}
        for a, p in predictions.items():
            if type(p) not in (F, int) or not 0 < p < 1:
                raise ValueError('Log score requires exact predictions strictly inside (0,1); no smoothing')
            result[name][a] = (decimal(p).ln(), decimal(1-p).ln())
    return result


def sdr(values):
    if len(values) != 81:
        raise ValueError('Require full plus 80 replicate scores')
    variance = Decimal(4)/80 * sum((v-values[0])**2 for v in values[1:])
    return {'estimate': str(values[0]), 'variance': str(variance),
            'standard_error': str(variance.sqrt())}


def score(models, groups):
    # Decimal precision is scoped and does not depend on the caller's context.
    with localcontext(Context(prec=PRECISION)):
        terms = log_terms(models)
        if set(groups) != set(AGES):
            raise ValueError('Require all 15 target bins')
        for g in groups.values():
            if any(len(g[key]) != 81 or any(type(v) is not int for v in g[key])
                   for key in ('numerator', 'denominator')):
                raise ValueError('Require 81 integer target counts')
            if any(v <= 0 for v in g['denominator']):
                raise ValueError('Require positive target denominators')
            if not 0 <= g['numerator'][0] <= g['denominator'][0]:
                raise ValueError('Full target share outside [0,1]')
        vectors = {label: {name: [] for name in models} for label in ('target_population','equal_age')}
        outside = 0
        by_age = {}
        for k in range(81):
            masses = {a: groups[a]['denominator'][k] for a in AGES}
            total = sum(masses.values())
            outcomes = {a: F(groups[a]['numerator'][k], masses[a]) for a in AGES}
            outside += sum(not 0 <= q <= 1 for q in outcomes.values())
            losses = {name: {a: -decimal(outcomes[a])*lp-(1-decimal(outcomes[a]))*lq
                             for a, (lp,lq) in params.items()} for name, params in terms.items()}
            if k == 0:
                by_age = {a: {name: str(losses[name][a]) for name in models} for a in AGES}
            for label in vectors:
                weights = {a: F(masses[a], total) if label == 'target_population' else F(1,len(AGES)) for a in AGES}
                for name in models:
                    vectors[label][name].append(sum(decimal(weights[a])*losses[name][a] for a in AGES))
        summaries = {}
        for label, methods in vectors.items():
            differences = [a-b for a,b in zip(methods['prior_age'],methods['prior_pooled'])]
            summaries[label] = {'full_scores': {name: str(v[0]) for name,v in methods.items()},
                                'age_minus_pooled': sdr(differences),
                                'full_and_target_replicate_differences': [str(v) for v in differences]}
        return {'by_age_full_scores': by_age, 'summaries': summaries,
                'target_full_and_replicate_shares_outside_unit_interval': outside}


def evaluate(prior_root=transfer.PRIOR, target_root=pilot.ROOT):
    prior, checks, manifest = transfer.load_prior(prior_root)
    models = transfer.fit(prior)  # Fit before reading any target inputs.
    target_inputs = age_profile.load_inputs(target_root)
    target, _, _ = target_inputs
    target_report = age_profile.report_from_inputs(target_inputs)
    return {'schema': 'institutional-lab/pums-dc-log-score/v1', 'fit_year': 2023, 'target_year': 2024,
            'log_base': 'e', 'score_units': 'nats per person', 'decimal_precision': PRECISION,
            'predictions': {m: {a: str(p) for a,p in values.items()} for m,values in models.items()},
            'evaluation': score(models, target), 'prior_verification': checks,
            'prior_source_sha256': {k:v['sha256'] for k,v in manifest['sources'].items()},
            'prior_aggregate_sha256': {k:v['sha256'] for k,v in manifest['normalized'].items()},
            'target_archive_sha256': target_report['source_archive_sha256'],
            'target_aggregate_sha256': target_report['age_aggregate_sha256'],
            'scope': 'Retrospective scoring-rule sensitivity on the already inspected 2024 DC PUMS '
                     'target. Natural-log expected loss uses fixed 2023 predictions strictly inside '
                     '(0,1), without clipping, smoothing or refitting. Target-only SDR varies rates '
                     'and population weights; signed replicate outcomes are not clipped and are '
                     'estimator replicates, not probability distributions. Decimal values are '
                     '50-significant-digit calculations, not exact rationals or certified error bounds. '
                     'No training uncertainty, cross-year covariance, total uncertainty, significance '
                     'test, untouched validation, causal/institutional conclusion or simulator change.'}


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
