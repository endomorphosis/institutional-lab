"""Within-path horizon sensitivity, not independent horizon experiments."""
from fractions import Fraction as F
import json
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import run_pair

HORIZONS=(2,4,8,12,18,24)
PROTOCOLS=('continuous','tick_stream_keyed')


def summarize_path(trajectory, initial_people, horizons):
    """Discrete founder survival and meal accounting at declared path prefixes.

    Opening-alive exposure includes a person's death tick. Closing-alive time
    excludes it. Neither is a continuous-time or empirically fitted survival model.
    """
    horizons=tuple(horizons)
    if (type(initial_people) is not int or initial_people<=0 or not horizons
            or any(type(h) is not int or h<1 for h in horizons)
            or tuple(sorted(set(horizons)))!=horizons or horizons[-1]>len(trajectory)):
        raise ValueError('Require positive cohort and increasing unique in-path horizons')
    previous_alive=initial_people;previous_meals=0;opening_time=0;closing_time=0;out=[]
    for tick,row in enumerate(trajectory,1):
        alive=row['surviving_initial_people'];meals=row['initial_cohort_meals']
        if (type(row['tick']) is not int or row['tick']!=tick or type(alive) is not int
                or not 0<=alive<=previous_alive or type(meals) is not int
                or not 0<=meals-previous_meals<=2*previous_alive):
            raise ValueError('Require consecutive ticks, nonincreasing founders and valid cumulative meals')
        opening_time+=previous_alive;closing_time+=alive
        if tick in horizons:
            out.append({'horizon':tick,'surviving_initial_people':alive,
                        'initial_cohort_meals':meals,'opening_alive_person_ticks':opening_time,
                        'closing_alive_person_ticks':closing_time,
                        'opening_alive_ticks_per_initial_person_exact':str(F(opening_time,initial_people)),
                        'closing_alive_ticks_per_initial_person_exact':str(F(closing_time,initial_people)),
                        'meals_per_initial_person_tick_exact':str(F(meals,initial_people*tick)),
                        'meals_per_opening_alive_person_tick_exact':str(F(meals,opening_time))})
        previous_alive=alive;previous_meals=meals
    return out


def summarize_pair(pair,horizons):
    if [a['exit_enabled'] for a in pair['arms']]!=[False,True]:
        raise ValueError('Require exit-disabled then exit-enabled arms')
    sizes=[a['cohort']['initial_people'] for a in pair['arms']]
    if sizes[0]!=sizes[1]:raise ValueError('Require a common initial cohort size')
    summaries=[summarize_path(a['trajectory'],sizes[i],horizons) for i,a in enumerate(pair['arms'])]
    metrics=('surviving_initial_people','initial_cohort_meals','opening_alive_person_ticks','closing_alive_person_ticks')
    rows=[]
    for left,right in zip(*summaries):
        rows.append({'horizon':left['horizon'],'arms':[left,right],
                     'enabled_minus_disabled':{k:right[k]-left[k] for k in metrics}})
    return {'horizons':rows,'strict_sign_reversal_across_declared_horizons':{
        k:any(r['enabled_minus_disabled'][k]<0 for r in rows) and any(r['enabled_minus_disabled'][k]>0 for r in rows)
        for k in metrics}}


def evaluate():
    cases=[]
    for environment in ('abundant','constrained'):
        for seed in range(4):
            for protocol in PROTOCOLS:
                pair=run_pair(seed=seed,ticks=max(HORIZONS),config_overrides=dict(SETTINGS,environment=environment),randomization=protocol)
                summaries=summarize_pair(pair,HORIZONS)
                # Independent engine-derived exposure must agree with the lagged survival identity.
                for arm,row in zip(pair['arms'],summaries['horizons'][-1]['arms']):
                    if row['opening_alive_person_ticks']!=arm['cohort']['observed_initial_person_ticks']:
                        raise ArithmeticError('Opening exposure does not match recorded founder observations')
                cases.append({'environment':environment,'seed':seed,'protocol':protocol,
                              'initial_people':pair['arms'][0]['cohort']['initial_people'],
                              'initial_state_sha256':pair['common_pre_intervention_initial_state_sha256'],
                              'initial_rng_sha256':pair['common_initial_rng_sha256'],
                              'arms':[{'exit_enabled':a['exit_enabled'],'trajectory':a['trajectory'],
                                       'observation_sha256':a['observation_sha256']} for a in pair['arms']],
                              **summaries})
    return {'schema':'institutional-lab/exit-horizon-sensitivity/v1','settings':json.loads(json.dumps(SETTINGS)),
            'horizons':list(HORIZONS),'cases':cases,
            'scope':'Six declared prefixes of each single 24-tick path, not six independent experiments. '
                    'Eight fixed initialization scenarios under two distinct RNG protocols. Initial founders only; '
                    'entrants excluded. Opening exposure includes death ticks; closing survival-time excludes them. '
                    'Survival-time is discrete area under the founder survivor count, not continuous lifetime. '
                    'After-death meals are zero under a fixed initial-person denominator, not a utility judgment. '
                    'No confidence intervals, empirical survival calibration, welfare scalar or institutional ranking.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
