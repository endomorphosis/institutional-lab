"""Frozen-policy validation on a deterministic, outcome-independent fresh seed panel."""
import hashlib
import json
from fractions import Fraction
from .budgeted_migration_policy import run_pair as readiness_pair
from .budget_allocation_comparator import run_pair as allocation_pair
from .paired_exit_assay import _digest

DOMAIN = 'institutional-lab/budget-validation/v1'
SEEDS = tuple(int(hashlib.sha256(f'{DOMAIN}:{i}'.encode()).hexdigest()[:8], 16) for i in range(8))
METRICS = ('person_moves', 'household_moves', 'transport_food', 'total_meals', 'final_living',
           'initial_cohort_meals', 'surviving_initial_people')
COMPARISONS = ((1, 0), (2, 0), (2, 1))
LABELS = ('no_grant', 'readiness', 'lowest_private_stock')


def compact(arm, history):
    result = {k: arm[k] if k in arm else arm['cohort'][k] for k in METRICS}
    result.update(released=arm['released'], unused_escrow=arm['unused_escrow'],
                  release_schedule=[r['released'] for r in history],
                  cohort=arm['cohort'], observation_sha256=arm['observation_sha256'],
                  final_rng_sha256=arm['final_rng_sha256'], journal_sha256=arm['journal_sha256'])
    return result


def run_case(seed, environment):
    baseline = readiness_pair(seed, environment)
    alternative = allocation_pair(seed, environment)
    a = compact(baseline['arms'][1], baseline['arms'][1]['budget_history'])
    b = compact(alternative['arms'][0], alternative['arms'][0]['grant_history'])
    if a != b or baseline['common_initial_rng_sha256'] != alternative['common_initial_rng_sha256']:
        raise ArithmeticError('Frozen readiness replay mismatch')
    arms = [compact(baseline['arms'][0], baseline['arms'][0]['budget_history']), a,
            compact(alternative['arms'][1], alternative['arms'][1]['grant_history'])]
    return dict(seed=seed, environment=environment, arms=dict(zip(LABELS, arms)),
                common_initial_rng_sha256=baseline['common_initial_rng_sha256'],
                full_readiness_pair_sha256=_digest(baseline), full_allocation_pair_sha256=_digest(alternative),
                matched_active_release_schedule=arms[1]['release_schedule'] == arms[2]['release_schedule'],
                deltas={LABELS[i]+'_minus_'+LABELS[j]: {k: arms[i][k]-arms[j][k] for k in METRICS}
                        for i, j in COMPARISONS})


def summarize(cases):
    if not cases:
        raise ValueError('Nonempty panel required')
    summaries = {}
    for i, j in COMPARISONS:
        name = LABELS[i]+'_minus_'+LABELS[j]
        summaries[name] = {}
        for metric in METRICS:
            values = [c['deltas'][name][metric] for c in cases]
            mean = Fraction(sum(values), len(values))
            summaries[name][metric] = dict(negative=sum(v<0 for v in values), zero=sum(v==0 for v in values),
                positive=sum(v>0 for v in values), total=sum(values), minimum=min(values), maximum=max(values),
                mean=dict(numerator=mean.numerator, denominator=mean.denominator))
    return summaries


def evaluate():
    cases = [run_case(s, e) for e in ('abundant', 'constrained') for s in SEEDS]
    return dict(schema='institutional-lab/budget-seed-validation/v1', domain=DOMAIN, seeds=list(SEEDS),
        seed_rule='SHA256 UTF-8 domain + colon + decimal index 0..7; first 8 hex digits unsigned.',
        ticks=12, budget=120, release_limit=20, policies=list(LABELS), cases=cases,
        summaries={e: summarize([c for c in cases if c['environment']==e]) for e in ('abundant','constrained')},
        scope='Seed panel frozen before outcomes, after inspecting development seeds 0 and 1. '
              'Deterministic seed coverage, not random sampling or real-world inference. '
              'Frozen allocation rules and endogenous paths; founder outcomes include all initial people, not selected movers. '
              'No natural mediation, welfare, optimal allocation or common future individual shock claim.')

if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
