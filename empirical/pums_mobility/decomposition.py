"""Exact descriptive age-composition/rate decomposition, not causal attribution."""
from fractions import Fraction as F
import json
from pathlib import Path
from . import transfer, pilot, age_profile

AGES = transfer.AGES


def number(value):
    return {'exact': str(value), 'value': float(value)}


def full_profile(groups):
    if set(groups) != set(AGES):
        raise ValueError('Require the same 15 age bins')
    masses, counts = {}, {}
    for a in AGES:
        n, d = groups[a]['numerator'][0], groups[a]['denominator'][0]
        if type(n) is not int or type(d) is not int or not 0 <= n <= d or d <= 0:
            raise ValueError('Require integer full counts and positive denominator')
        masses[a], counts[a] = d, n
    total = sum(masses.values())
    return ({a: F(masses[a], total) for a in AGES},
            {a: F(counts[a], masses[a]) for a in AGES},
            F(sum(counts.values()), total))


def decompose(prior, target):
    """Symmetric split of each exact change w1*r1-w0*r0; full estimates only."""
    w0, r0, pooled0 = full_profile(prior)
    w1, r1, pooled1 = full_profile(target)
    cells = {}
    composition = within = F(0)
    for a in AGES:
        c = (w1[a]-w0[a])*(r1[a]+r0[a])/2
        v = (r1[a]-r0[a])*(w1[a]+w0[a])/2
        delta = w1[a]*r1[a]-w0[a]*r0[a]
        if c+v != delta:
            raise ArithmeticError('Cell decomposition identity failed')
        cells[a] = {key: number(value) for key, value in (
            ('prior_weight', w0[a]), ('target_weight', w1[a]),
            ('prior_rate', r0[a]), ('target_rate', r1[a]),
            ('composition', c), ('within_age_rate', v), ('total_contribution', delta))}
        composition += c
        within += v
    change = pooled1-pooled0
    if composition+within != change:
        raise ArithmeticError('Pooled decomposition identity failed')
    return {'age_order': list(AGES), 'by_age': cells,
            'summary': {key: number(value) for key, value in (
                ('prior_pooled_share', pooled0), ('target_pooled_share', pooled1),
                ('pooled_change', change), ('composition', composition),
                ('within_age_rate', within), ('identity_residual', composition+within-change))}}


def evaluate(prior_root=transfer.PRIOR, target_root=pilot.ROOT):
    prior, checks, manifest = transfer.load_prior(prior_root)
    target_report = age_profile.evaluate(target_root)
    target_root = Path(target_root)
    tm = json.loads((target_root/'age_manifest.json').read_text())
    target = json.loads(pilot.verified((target_root/'age_aggregates.json').read_bytes(),
                                      tm['normalized']['age_aggregates.json']))['groups']
    return {'schema': 'institutional-lab/pums-dc-age-decomposition/v1',
            'prior_year': 2023, 'target_year': 2024, 'evaluation': decompose(prior, target),
            'prior_verification': checks,
            'prior_source_sha256': {k: v['sha256'] for k, v in manifest['sources'].items()},
            'prior_aggregate_sha256': {k: v['sha256'] for k, v in manifest['normalized'].items()},
            'target_archive_sha256': target_report['source_archive_sha256'],
            'target_aggregate_sha256': target_report['age_aggregate_sha256'],
            'scope': 'Exact symmetric arithmetic decomposition of 2023-to-2024 DC PUMS '
                     'full-estimate changed-residence shares among current residents age 1+. '
                     'Composition and within-age-rate terms are descriptive, not causal attribution '
                     'or tracked individual transitions. Full estimates only; no cross-year '
                     'replicate pairing, standard error, confidence interval or significance claim. '
                     'No untouched forecast validation, B07001 equivalence, institutional conclusion, '
                     'simulator calibration/default change or new Lean proof.'}


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
