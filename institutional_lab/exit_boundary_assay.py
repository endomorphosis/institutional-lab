"""Balanced measurement-timing audit for paired exit mechanism tests."""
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
                pair=run_pair(seed=seed,ticks=12,config_overrides=dict(SETTINGS,environment=environment),
                              regimes=placement,track_institutional_boundaries=True)
                arms=[]
                for a in pair['arms']:
                    audit=a['institutional_boundaries'];cohort=a['cohort']
                    if (audit['totals']['founders']['meals']!=cohort['initial_cohort_meals']
                        or audit['totals']['entrants']['meals']!=cohort['entrant_meals']
                        or audit['totals']['founders']['person_ticks']!=cohort['observed_initial_person_ticks']):
                        raise ArithmeticError('Boundary partition must reconcile with independent cohort sums')
                    arms.append({'exit_enabled':a['exit_enabled'],'audit':audit,'cohort':cohort,
                                 'observation_sha256':a['observation_sha256'],'committed_person_moves':a['committed_person_moves']})
                cases.append({'environment':environment,'seed':seed,'initial_regimes':list(placement),
                              'initial_state_sha256':pair['common_pre_intervention_initial_state_sha256'],'arms':arms})
    return {'schema':'institutional-lab/exit-boundary-audit/v1','settings':json.loads(json.dumps(SETTINGS)),
            'ticks':12,'seeds':[0,1],'randomization':'continuous','cases':cases,
            'scope':'24 balanced paired cases,48 worlds. Opening versus closing institutional/residence labels are observed boundaries only. '
                    'Final_after_migration observation scope does not mean group is closing residence: it intentionally retains opening group. '
                    'No within-tick institutional exposure, causal treatment effect, empirical institutional validation or welfare ranking established.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
