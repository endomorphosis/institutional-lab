"""Balanced phase-correct institutional nutrition labels, not causal effects."""
from itertools import permutations
import json
from .paired_exit_assay import run_pair
from .exit_placement_assay import SETTINGS
from .multilevel import REGIMES


def evaluate():
    cases=[]
    for environment in ('abundant','constrained'):
        for seed in (0,1):
            for placement in permutations(REGIMES):
                pair=run_pair(seed=seed,ticks=12,config_overrides=dict(SETTINGS,environment=environment),regimes=placement,track_meal_phase=True)
                arms=[]
                for arm in pair['arms']:
                    audit=arm['meal_phase_audit'];cohort=arm['cohort']
                    if audit['totals']['realized_meals']!=cohort['initial_cohort_meals']+cohort['entrant_meals']:
                        raise ArithmeticError('Phase meals must reconcile with cohort accounting')
                    arms.append({'exit_enabled':arm['exit_enabled'],'audit':audit,'cohort':cohort,
                                 'observation_sha256':arm['observation_sha256'],'meal_phase_sha256':arm['meal_phase_sha256']})
                cases.append({'environment':environment,'seed':seed,'initial_regimes':list(placement),
                              'initial_state_sha256':pair['common_pre_intervention_initial_state_sha256'],'arms':arms})
    return {'schema':'institutional-lab/exit-meal-phase/v1','ticks':12,'seeds':[0,1],
            'settings':json.loads(json.dumps(SETTINGS)),'randomization':'continuous','cases':cases,
            'scope':'48 observationally instrumented synthetic worlds, balanced initial placements. '
                    'Consumption-phase constitutional labels measured directly, not inferred from closing residence. '
                    'No changes to dynamics/defaults; no empirical institutional validation, causal meal attribution or welfare ranking.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
