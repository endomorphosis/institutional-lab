"""Seed0 development only; deliberately not a holdout runner or gate verdict."""
import json
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path

from institutional_lab.circular_recruitment import exact_json
from institutional_lab.recruitment_ecology import CohortTracker
from validation.v16_headroom.common_fixture import make_world


def run_development(probability=1, ticks=120):
    if type(ticks) is not int or not 1 <= ticks <= 120:
        raise ValueError('development controls are bounded to 1..120 ticks')
    world, initial = make_world(seed=0, probability=probability, horizon=ticks)
    tracker = CohortTracker(world)
    rows = []
    for _ in range(ticks):
        rstart, cstart = len(world.reproductive_events), len(world.circular_events)
        outflows = dict(world.outflows)
        tracker.step(world)
        world.check()
        events = world.reproductive_events[rstart:]
        receipts = world.circular_events[cstart:]
        sites = []
        for gi in range(3):
            harvest = [e for e in events if e['event']=='harvest' and e['group']==gi]
            plan = world.control_plans[-1]['sites'][gi]
            governance = [e for e in receipts if e['event']=='governance_committed' and e['group']==gi]
            industries = [e for e in receipts if e['event']=='plan_committed' and e['group']==gi]
            gworkers = {pid for e in governance for pid in e['workers']}
            iworkers = {pid for e in industries for pid in e['workers']}
            cworkers = {int(pid) for pid in plan['care']}
            hworkers = {e['pid'] for e in harvest}
            sets = [gworkers,iworkers,cworkers,hworkers]
            if any(a & b for i,a in enumerate(sets) for b in sets[i+1:]):
                raise RuntimeError('development independent duplicate-shift check')
            state = world.resource_states[gi]
            material = sum(getattr(state,k) for k in ('virgin','extracted','refined','scrap','dispersed','inaccessible'))+sum(e.mass for e in state.equipment)
            if material != state.initial_mass:
                raise RuntimeError('development independent material check')
            if state.initial_energy+state.cumulative_delivered != state.storage+state.available_energy+state.cumulative_used+state.cumulative_spill:
                raise RuntimeError('development independent energy check')
            sites.append(dict(group=gi,population=len(world.living(group=gi)),
                biomass=world.groups[gi]['biomass'],bank=world.societies[gi]['bank'],
                private_food=sum(p.food for p in world.living(group=gi)),
                harvest_workers=sorted(hworkers),care_workers=sorted(cworkers),
                industry_workers=sorted(iworkers),governance_workers=sorted(gworkers),
                governance_food=sum(e['food'] for e in governance),
                requested_governance_workers=plan['governance_requested_workers'],
                requested_governance_food=plan['governance_requested_food'],
                gross_harvest=sum(e['amount'] for e in harvest),
                net_harvest=sum(e['amount']-min(1,e['amount']) for e in harvest),
                resource=state.report()))
        rows.append(dict(tick=world.tick,sites=sites,
            outflows={k:v-outflows.get(k,0) for k,v in world.outflows.items()},
            births=[e for e in events if e['event']=='birth'],
            circular_receipts=receipts,controller_plan=world.control_plans[-1]))
    cohorts=tracker.report()
    born=[r for r in cohorts['records'] if not r['founder']]
    summary=dict(scope='seed0 development; no holdout or political inference',
        ticks=world.tick,population=len(world.living()),
        births=world.reproductive_metrics['births'],deaths=world.reproductive_metrics['deaths'],
        born_matured=sum(r['mature_tick'] is not None for r in born),
        born_positive_harvest=sum(r['first_positive_harvest_tick'] is not None for r in born),
        born_reproduced=sum(r['first_reproduction_tick'] is not None for r in born),
        governance_site_ticks=sum(len(e['governance_workers'])==e['requested_governance_workers']
            and e['governance_food']==e['requested_governance_food'] for r in rows for e in r['sites']),
        requested_governance_site_ticks=3*ticks,
        plan_rejections=dict(Counter(e['reason'] for e in world.circular_events if e['event']=='plan_rejected')),
        final_food=sum(p.food for p in world.living())+sum(s['bank'] for s in world.societies),
        final_biomass=[g['biomass'] for g in world.groups],
        death_causes=dict(Counter(r['death_cause'] for r in cohorts['records'] if r['death_tick'] is not None)),
        exact_ledgers_and_worker_disjointness=True)
    return exact_json(dict(seed=0,scope=summary['scope'],probability=probability,
        config=asdict(world.config),initial=initial,summary=summary,rows=rows,
        cohorts=cohorts,final_report=world.report()))


if __name__=='__main__':
    directory=Path(__file__).parent/'development_results'
    directory.mkdir(exist_ok=True)
    for probability in (1,.65):
        result=run_development(probability)
        name='fertility_one' if probability==1 else 'fertility_065'
        (directory/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
        print(name,json.dumps(result['summary'],sort_keys=True),flush=True)
