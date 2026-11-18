"""Synthetic paired exit-toggle assay with fixed initial-person accounting.

No default mechanism changes and no empirical or institutional-ranking claim.
"""
from collections import Counter
from copy import deepcopy
from dataclasses import asdict, replace
from fractions import Fraction as F
import hashlib
import json
from random import Random
from .integrated_society import IntegratedConfig, IntegratedSocietyWorld
from .multilevel import REGIMES
from .tick_randomization import prepare_tick
from .entry_cohorts import EntryCohortLedger
from .institutional_boundaries import BoundaryAudit
from .meal_phase_observer import MealPhaseWorld, MealAttributionAudit


def cohort_summary(founders, observations, living, ticks):
    """Summarize realized meals, keeping death and entrant denominators explicit."""
    if type(ticks) is not int or ticks<1 or not founders:
        raise ValueError('Require positive ticks and a nonempty initial cohort')
    if len(founders)!=len(set(founders)):
        raise ValueError('Initial cohort must be unique')
    founders=set(founders);living=set(living)
    totals=Counter();exposure=Counter();seen=set()
    for row in observations:
        key=(row['tick'],row['pid'])
        if (key in seen or type(row['tick']) is not int or not 1<=row['tick']<=ticks
                or type(row['consumption']) is not int or not 0<=row['consumption']<=2):
            raise ValueError('Require unique valid completed person-tick meal observations')
        seen.add(key);totals[row['pid']]+=row['consumption'];exposure[row['pid']]+=1
    survivors=founders & living
    meals=sum(totals[p] for p in founders)
    active=sum(exposure[p] for p in founders)
    survivor_meals=sum(totals[p] for p in survivors)
    return {'initial_people':len(founders),'surviving_initial_people':len(survivors),
            'dead_initial_people':len(founders)-len(survivors),
            'initial_person_ticks':len(founders)*ticks,
            'observed_initial_person_ticks':active,
            'initial_cohort_meals':meals,
            'meals_per_initial_person_tick_exact':str(F(meals,len(founders)*ticks)),
            'meals_per_observed_initial_person_tick_exact':str(F(meals,active)) if active else None,
            'survivor_selected_meals':survivor_meals,
            'meals_per_survivor_selected_person_tick_exact':str(F(survivor_meals,len(survivors)*ticks)) if survivors else None,
            'entrant_meals':sum(v for p,v in totals.items() if p not in founders),
            'entrant_observed_person_ticks':sum(v for p,v in exposure.items() if p not in founders),
            'living_entrants':len(living-founders)}


def _digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def _rng_states(world):
    return {name:rng.getstate() for name,rng in sorted(vars(world).items()) if isinstance(rng,Random)}


def run_pair(*,seed=0,ticks=12,config_overrides=None,enabled_arms=(False,True),regimes=None,randomization='continuous',track_entry_cohorts=False,site_actions=None,track_institutional_boundaries=False,track_meal_phase=False):
    """Clone one initialized world before toggling exit.

    Default continuous mode never re-seeds; opt-in keyed mode resets each named
    stream at each tick boundary and retains the declared seed schedule.

    Equal initial RNG state is not invariant common shocks after paths diverge.
    The same-toggle option is an identity diagnostic, not another treatment.
    """
    if type(track_meal_phase) is not bool:raise ValueError('Require boolean meal phase flag')
    if type(track_institutional_boundaries) is not bool:raise ValueError('Require boolean boundary audit flag')
    if type(track_entry_cohorts) is not bool:raise ValueError('Require boolean entry-cohort flag')
    if type(seed) is not int or type(ticks) is not int or not 1<=ticks<=120:
        raise ValueError('Require integer seed and ticks in [1,120]')
    if not isinstance(enabled_arms,(tuple,list)) or len(enabled_arms)!=2 or any(type(x) is not bool for x in enabled_arms):
        raise ValueError('Require two boolean exit-arm settings')
    if randomization not in ('continuous','tick_stream_keyed'):
        raise ValueError('Unknown randomization protocol')
    settings={} if config_overrides is None else deepcopy(config_overrides)
    if type(settings) is not dict or 'exit_enabled' in settings or 'horizon' in settings:
        raise ValueError('Scenario settings must exclude assigned exit_enabled and horizon')
    if regimes is not None and (not isinstance(regimes,(list,tuple)) or len(regimes)!=3 or any(r not in REGIMES for r in regimes)):
        raise ValueError('Require three supported initial regimes')
    world_class=MealPhaseWorld if track_meal_phase else IntegratedSocietyWorld
    base=world_class(seed=seed,config=IntegratedConfig(**settings,horizon=ticks,exit_enabled=True),
                                regimes=REGIMES if regimes is None else tuple(regimes))
    founders=tuple(sorted(p.pid for p in base.living()))
    origin={p.pid:p.group for p in base.living()}
    # Frozen technology/recipes are immutable; all mutable world state is copied.
    worlds=[deepcopy(base,{id(base.technology):base.technology}) for _ in range(2)]
    initial_rng=_rng_states(base)
    for world in worlds:
        if _rng_states(world)!=initial_rng or any(getattr(world,name) is getattr(base,name) for name in initial_rng):
            raise ArithmeticError('Every RNG stream must be independently cloned at identical state')
    for world,enabled in zip(worlds,enabled_arms):
        world.config=replace(world.config,exit_enabled=enabled)
        world.mechanism_config=world.config
        if site_actions is not None:world.set_actions(deepcopy(site_actions))
        world.check()
    ledgers=[EntryCohortLedger(founders) for _ in worlds] if track_entry_cohorts else None
    meal_audits=[MealAttributionAudit() for _ in worlds] if track_meal_phase else None
    boundary_audits=[BoundaryAudit() for _ in worlds] if track_institutional_boundaries else None
    history=[[],[]];rng_divergence=None
    stream_divergence={name:None for name in initial_rng}
    randomization_trace=[]
    for tick in range(1,ticks+1):
        if randomization=='tick_stream_keyed':
            records=[prepare_tick(w,namespace='paired-exit/v1') for w in worlds]
            if records[0]!=records[1] or _rng_states(worlds[0])!=_rng_states(worlds[1]):
                raise ArithmeticError('Keyed stream openings must match between arms')
            randomization_trace.append(records[0])
        for i,world in enumerate(worlds):
            opening={p.pid for p in world.living()}
            if boundary_audits is not None or meal_audits is not None:
                opening_labels={p.pid:dict(site=p.group,regime=world.societies[p.society]['regime'],alive=True) for p in world.living()}
            phase_start=len(world.meal_phase_rows) if meal_audits is not None else None
            start=len(world.observations)
            world.step();world.check()
            rows=world.observations[start:]
            if len(rows)!=len(opening) or {r['pid'] for r in rows}!=opening or any(r['tick']!=tick or r['scope']!='final_after_migration' for r in rows):
                raise ArithmeticError('Completed observations must cover exactly opening living people')
            if boundary_audits is not None or meal_audits is not None:
                closing_labels={p.pid:dict(site=p.group,regime=world.societies[p.society]['regime'],alive=p.alive) for p in world.people.values()}
            if boundary_audits is not None:
                boundary_audits[i].advance(tick,opening_labels,closing_labels,rows,founders)
            if meal_audits is not None:
                meal_audits[i].advance(tick,opening_labels,closing_labels,rows,world.meal_phase_rows[phase_start:],founders)
            if ledgers is not None:
                ledgers[i].advance(tick,world.people,{p.pid for p in world.living()},rows)
            summary=cohort_summary(founders,world.observations,{p.pid for p in world.living()},tick)
            history[i].append({'tick':tick,'population':len(world.living()),'inventory':world.inventory(),
                               'surviving_initial_people':summary['surviving_initial_people'],
                               'initial_cohort_meals':summary['initial_cohort_meals']})
        left_rng,right_rng=map(_rng_states,worlds)
        if set(left_rng)!=set(initial_rng) or set(right_rng)!=set(initial_rng):
            raise ArithmeticError('RNG stream inventory changed during assay')
        for name in initial_rng:
            if stream_divergence[name] is None and left_rng[name]!=right_rng[name]:stream_divergence[name]=tick
        if rng_divergence is None and left_rng!=right_rng:rng_divergence=tick
    arms=[]
    for arm_index,(world,trace) in enumerate(zip(worlds,history)):
        living={p.pid for p in world.living()}
        moves=[e for e in world.mechanism_events if e['event']=='migration_committed']
        rejection=Counter(e['reason'] for e in world.mechanism_events if e['event']=='migration_rejected')
        by_origin={str(site):cohort_summary([p for p in founders if origin[p]==site],
                   [r for r in world.observations if r['pid'] in origin and origin[r['pid']]==site],
                   living & {p for p in founders if origin[p]==site},ticks) for site in range(3)}
        arms.append({'exit_enabled':world.config.exit_enabled,'configuration':json.loads(json.dumps(asdict(world.config))),
                     **({'meal_phase_audit':meal_audits[arm_index].summary(),'meal_phase_sha256':_digest(world.meal_phase_rows)} if meal_audits is not None else {}),
                     **({'institutional_boundaries':boundary_audits[arm_index].summary()} if boundary_audits is not None else {}),
                     **({'entry_cohorts':ledgers[arm_index].summary()} if ledgers is not None else {}),
                     **({'barrier_accounting':{
                         'committed_site_ticks':sum(e['event']=='exit_barrier_committed' for e in world.mechanism_events),
                         'food_charged_within_governance':sum(e['food'] for e in world.mechanism_events if e['event']=='exit_barrier_committed'),
                         'reserved_labor_shifts':sum(e['labor'] for e in world.mechanism_events if e['event']=='exit_barrier_committed')}} if site_actions is not None else {}),
                     'cohort':cohort_summary(founders,world.observations,living,ticks),
                     'by_initial_site':by_origin,'trajectory':trace,
                     'committed_household_moves':len(moves),
                     'committed_person_moves':sum(len(e['household']) for e in moves),
                     'unique_initial_movers':len({p for e in moves for p in e['household']} & set(founders)),
                     'migration_food_cost':world.outflows['migration'],
                     'rejection_counts':dict(sorted(rejection.items())),
                     'closing_rng_sha256':_digest(_rng_states(world)),
                     'observation_sha256':_digest(world.observations)})
    left,right=[a['cohort'] for a in arms]
    return {'schema':'institutional-lab/paired-exit-cohort/v1','seed':seed,'ticks':ticks,
            **({'site_actions':deepcopy(worlds[0].mechanism_actions)} if site_actions is not None else {}),
            **({'initial_regimes':list(regimes)} if regimes is not None else {}),
            **({'randomization_protocol':'tick_stream_keyed',
                'randomization_trace':randomization_trace,
                'randomization_scope':'Each tick opens with matching named RNG states; within-tick person/event alignment is not guaranteed. This opt-in protocol is not the default continuous-stream process.'}
               if randomization=='tick_stream_keyed' else {}),
            'common_pre_intervention_initial_state_sha256':base.initial_integrated_state_hash,
            'common_initial_rng_sha256':_digest(initial_rng),
            'rng_streams':list(initial_rng),'first_closing_rng_divergence_by_stream':stream_divergence,
            'first_closing_rng_divergence_tick':rng_divergence,'arms':arms,
            'right_minus_left':{
                'surviving_initial_people':right['surviving_initial_people']-left['surviving_initial_people'],
                'initial_cohort_meals':right['initial_cohort_meals']-left['initial_cohort_meals'],
                'meals_per_initial_person_tick_exact':str(F(right['meals_per_initial_person_tick_exact'])-F(left['meals_per_initial_person_tick_exact']))},
            'scope':'Synthetic paired intervention on the exit-enabled configuration only. '
                    'Cloned initial people/resources/RNG; later RNG draw alignment is not guaranteed. '
                    'Fixed initial-person denominator counts realized meals after death as zero; this is '
                    'an accounting convention, not a utility-of-death judgment. Survivors are selected '
                    'post-treatment populations. Entrants are separate, not matched across arms. '
                    'Initial-site groups are not current-resident groups or fixed regime labels. '
                    'No empirical calibration, welfare scalar, causal human effect, institutional ranking or ESS proof.'}


def evaluate():
    # Explicit small development grid, no outcome-selected seeds or cases.
    settings=dict(founders_per_group=10,group_capacity=32,initial_food=24,maximum_age=18,maturity=2,
                  trace=True,genetic_strength=.4,genetic_mutation=0.,trait_mutation=0.,social_mutation=0.,
                  reproductive_mutation=0.,fertility_probability_low=.5,fertility_probability_high=1.,
                  status_threshold=100,partnership_limit=2,investment_endowment=2,bond_maintenance_cost=1,
                  conflict_enabled=True,resistance_enabled=True,social_genetics_enabled=True,
                  institutional_learning=0.,institutional_mutation=0.,monitoring_cost=0,
                  private_tax_per_adult=1,distribution_cash_limit=8)
    pairs=[{'environment':environment,**run_pair(seed=seed,ticks=12,
             config_overrides=dict(settings,environment=environment))}
           for environment in ('abundant','constrained') for seed in range(4)]
    return {'schema':'institutional-lab/paired-exit-development-grid/v1','pairs':pairs,
            'scope':'Eight retained synthetic development pairs, not independent empirical observations; '
                    'same declared initial food in both environments. No seed search, fitted parameter or hypothesis test.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
