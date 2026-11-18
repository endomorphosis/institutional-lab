"""Clone a shared developed state before an exit intervention, with fixed follow-up."""
from copy import deepcopy
from collections import Counter
from dataclasses import replace
from itertools import permutations
import json
from .integrated_society import IntegratedConfig,IntegratedSocietyWorld
from .paired_exit_assay import cohort_summary,_digest,_rng_states
from .exit_placement_assay import SETTINGS
from .multilevel import REGIMES


def run_delayed(*,seed=0,onset=5,followup=8,config_overrides=None,regimes=REGIMES,enabled_arms=(False,True)):
    if type(seed) is not int or seed<0 or type(onset) is not int or not 1<=onset<=24 or type(followup) is not int or not 1<=followup<=24:
        raise ValueError('Require nonnegative seed and onset/followup integers in1..24')
    if not isinstance(enabled_arms,(list,tuple)) or len(enabled_arms)!=2 or any(type(x) is not bool for x in enabled_arms):raise ValueError('Two boolean arms required')
    settings={} if config_overrides is None else deepcopy(config_overrides)
    if not isinstance(settings,dict) or {'exit_enabled','horizon'} & set(settings):raise ValueError('Settings must not assign intervention or horizon')
    base=IntegratedSocietyWorld(seed=seed,config=IntegratedConfig(**settings,horizon=onset-1+followup,exit_enabled=False),regimes=regimes)
    initial=set(p.pid for p in base.living())
    for _ in range(onset-1):base.step();base.check()
    cohort=tuple(sorted(p.pid for p in base.living()))
    prefix_hash=_digest(base.report());prefix_rng=_rng_states(base)
    worlds=[deepcopy(base,{id(base.technology):base.technology}) for _ in range(2)]
    for world in worlds:
        if _digest(world.report())!=prefix_hash or _rng_states(world)!=prefix_rng:
            raise ArithmeticError('Clones must share full reported prehistory and all RNG states')
        if any(getattr(world,name) is getattr(base,name) for name in prefix_rng):raise ArithmeticError('RNG clones must be independent')
    arms=[]
    for world,enabled in zip(worlds,enabled_arms):
        world.config=replace(world.config,exit_enabled=enabled);world.mechanism_config=world.config
        start=len(world.observations);event_start=len(world.mechanism_events);migration_start=world.outflows['migration']
        for _ in range(followup):world.step();world.check()
        raw=world.observations[start:]
        observations=[dict(row,tick=row['tick']-(onset-1)) for row in raw]
        summary=cohort_summary(cohort,observations,{p.pid for p in world.living()},followup) if cohort else None
        moves=[e for e in world.mechanism_events[event_start:] if e['event']=='migration_committed']
        arms.append({'exit_enabled':enabled,'intervention_cohort':summary,
                     'closing_population':len(world.living()),'committed_person_moves':sum(len(e['household']) for e in moves),
                     'migration_food_cost':world.outflows['migration']-migration_start,
                     'migration_rejection_counts':dict(sorted(Counter(e['reason'] for e in world.mechanism_events[event_start:] if e['event']=='migration_rejected').items())),
                     'migration_no_application_counts':dict(sorted(Counter(e['reason'] for e in world.mechanism_events[event_start:] if e['event']=='migration_no_application').items())),
                     'followup_observation_sha256':_digest(raw),'closing_rng_sha256':_digest(_rng_states(world))})
    contrast=None if not cohort else {key:arms[1]['intervention_cohort'][key]-arms[0]['intervention_cohort'][key]
        for key in ('surviving_initial_people','initial_cohort_meals','observed_initial_person_ticks')}
    return {'schema':'institutional-lab/delayed-exit-pair/v1','seed':seed,'onset_tick':onset,'followup_ticks':followup,
            'initial_regimes':list(regimes),'common_prefix_report_sha256':prefix_hash,
            'common_prefix_rng_sha256':_digest(prefix_rng),'rng_streams':list(prefix_rng),
            'intervention_cohort_ids_sha256':_digest(cohort),'intervention_cohort_size':len(cohort),
            'original_founders_at_intervention':len(set(cohort)&initial),
            'pre_intervention_entrants':len(set(cohort)-initial),'arms':arms,'right_minus_left':contrast,
            'scope':'One no-exit prehistory cloned at a completed tick boundary, before intervention. '
                    'Intervention cohort is everyone alive then, including pre-intervention births; later entrants remain separate. '
                    'Continuous streams share initial boundary state but later draw alignment is not guaranteed. '
                    'Cross-onset cohorts/world states differ, so contrasts across onsets are not randomized timing effects. '
                    'Empty intervention cohort has null cohort contrast, not an invented denominator or observed zero effect.'}


def evaluate():
    cases=[{'environment':environment,**run_delayed(seed=seed,onset=onset,followup=8,
                config_overrides=dict(SETTINGS,environment=environment),regimes=placement)}
           for environment in ('abundant','constrained') for seed in (0,1)
           for placement in permutations(REGIMES) for onset in (1,5,9)]
    return {'schema':'institutional-lab/delayed-exit-development/v1','settings':json.loads(json.dumps(SETTINGS)),
            'onsets':[1,5,9],'followup_ticks':8,'cases':cases,
            'scope':'72 paired cases,144 followup worlds, balanced placements and fixed seeds0/1. '
                    'Prefix off-policy, no anticipation, onset cohort selected before each within-pair intervention. '
                    'Equal followup duration, not equal calendar end or identical cross-onset population. '
                    'No empirical institutional causality, welfare ranking, uncertainty interval or evolutionary stability claim.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
