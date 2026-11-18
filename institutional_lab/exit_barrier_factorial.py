"""Balanced exit-permission by costly requested-barrier development factorial."""
from fractions import Fraction as F
from itertools import permutations
import json
from .paired_exit_assay import run_pair
from .exit_placement_assay import SETTINGS
from .multilevel import REGIMES

SEEDS=(0,1)
FIELDS=('surviving_initial_people','initial_cohort_meals','committed_person_moves',
        'barrier_committed_site_ticks','barrier_food','barrier_labor')


def contrasts(cells):
    """Exact four-cell contrasts. First index exit, second requested barrier."""
    if set(cells)!={'00','01','10','11'}:raise ValueError('Require all four factorial cells')
    if any(set(c)!=set(FIELDS) or any(type(v) is not int for v in c.values()) for c in cells.values()):
        raise ValueError('Require complete integer outcome cells')
    return {k:{
        'exit_effect_no_barrier':cells['10'][k]-cells['00'][k],
        'exit_effect_requested_barrier':cells['11'][k]-cells['01'][k],
        'barrier_effect_exit_disabled':cells['01'][k]-cells['00'][k],
        'barrier_effect_exit_enabled':cells['11'][k]-cells['10'][k],
        'interaction':cells['11'][k]-cells['01'][k]-cells['10'][k]+cells['00'][k]}
        for k in FIELDS}


def evaluate():
    cases=[]
    for environment in ('abundant','constrained'):
        for seed in SEEDS:
            for placement in permutations(REGIMES):
                pairs=[run_pair(seed=seed,ticks=12,config_overrides=dict(SETTINGS,environment=environment),
                                regimes=placement,site_actions=[{'restrict_exit':barrier} for _ in range(3)])
                       for barrier in (False,True)]
                for key in ('common_pre_intervention_initial_state_sha256','common_initial_rng_sha256','rng_streams'):
                    if pairs[0][key]!=pairs[1][key]:raise ArithmeticError('Factorial must share pre-action initialization')
                cells={};audits={}
                for barrier,pair in enumerate(pairs):
                    for exit_enabled,arm in enumerate(pair['arms']):
                        key=f'{exit_enabled}{barrier}';account=arm['barrier_accounting']
                        cells[key]={'surviving_initial_people':arm['cohort']['surviving_initial_people'],
                                    'initial_cohort_meals':arm['cohort']['initial_cohort_meals'],
                                    'committed_person_moves':arm['committed_person_moves'],
                                    'barrier_committed_site_ticks':account['committed_site_ticks'],
                                    'barrier_food':account['food_charged_within_governance'],
                                    'barrier_labor':account['reserved_labor_shifts']}
                        audits[key]={'cohort':arm['cohort'],'rejection_counts':arm['rejection_counts'],
                                     'observation_sha256':arm['observation_sha256'],
                                     'migration_food_cost':arm['migration_food_cost']}
                cases.append({'environment':environment,'seed':seed,'initial_regimes':list(placement),
                              'initial_state_sha256':pairs[0]['common_pre_intervention_initial_state_sha256'],
                              'initial_rng_sha256':pairs[0]['common_initial_rng_sha256'],
                              'cells':cells,'audit':audits,'contrasts':contrasts(cells)})
    summaries={}
    for environment in ('abundant','constrained'):
        chosen=[c for c in cases if c['environment']==environment]
        summaries[environment]={metric:{contrast:{'mean_exact':str(F(sum(c['contrasts'][metric][contrast] for c in chosen),len(chosen))),
                'minimum':min(c['contrasts'][metric][contrast] for c in chosen),
                'maximum':max(c['contrasts'][metric][contrast] for c in chosen)}
                for contrast in chosen[0]['contrasts'][metric]} for metric in FIELDS}
    return {'schema':'institutional-lab/exit-barrier-factorial/v1','ticks':12,'seeds':list(SEEDS),
            'settings':json.loads(json.dumps(SETTINGS)),'randomization':'continuous',
            'cell_keys':'first bit exit permission; second bit persistent restrict_exit request at every site',
            'cases':cases,'equal_case_summaries':summaries,
            'scope':'All six initial regime placements, two predeclared seeds, two environments;96 arm runs. '
                    'Same initial people/resources/RNG within each four-cell case. Requests are not guaranteed funded barriers. '
                    'Barrier food/labor costs are included in governance, not charged twice. '
                    'Interaction is a synthetic configuration contrast, not identified human causality or pure movement suppression. '
                    'Founder outcomes exclude entrants; stateful RNG draw alignment can diverge; no welfare ranking or uncertainty estimate.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
