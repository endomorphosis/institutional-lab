"""Predeclared actual circular-adapter coupling controls; never force births."""
import json, hashlib
from copy import deepcopy
from collections import Counter, defaultdict
from dataclasses import asdict
from institutional_lab.circular_resources import Equipment, ResourceState, ResourceOrder, ResourcePlan
from institutional_lab.circular_recruitment import CircularRecruitmentWorld, TickPlan, SitePlan, CareAssignment, exact_json
from institutional_lab.recruitment_ecology import RecruitmentConfig, CohortTracker
from validation.v14_controls.whole_worker_reference import technology


def controller(world):
    care=[];sites=[];diagnostics=[]
    for gi in range(len(world.groups)):
        eligible={p.pid:p for p in world.living(group=gi,adult=True) if world._eligible(p)}
        assignments=defaultdict(list);uncovered=[]
        for child in sorted((p for p in world.living(group=gi) if p.age<world.config.maturity),key=lambda p:p.pid):
            candidates=[pid for pid in child.parents if pid in eligible]
            if not candidates:uncovered.append(child.pid);continue
            pid=min(candidates,key=lambda pid:(len(assignments.get(pid,())),pid));assignments[pid].append(child.pid)
        for pid,kids in assignments.items():care.append(CareAssignment(pid,tuple(kids)))
        workers=tuple(p.pid for p in sorted(eligible.values(),key=lambda p:(-p.age,p.pid)) if p.pid not in assignments)[:2]
        state=world.resource_states[gi]
        orders=[ResourceOrder('operate',quantity=3,equipment_id=e.id) for e in state.equipment if e.built<world.tick<=e.expires]
        if state.equipment:orders.append(ResourceOrder('retire',equipment_id=min(state.equipment,key=lambda e:(e.expires,e.id)).id))
        orders.extend((ResourceOrder('recycle'),ResourceOrder('build')))
        rich=sorted(world.living(group=gi),key=lambda p:(-p.food,p.pid))
        donor=next((p.pid for p in rich if p.food>=4),None)
        sites.append(SitePlan(gi,ResourcePlan(tuple(orders)),workers,((donor,2),)))
        diagnostics.append(dict(group=gi,care={str(pid):kids for pid,kids in assignments.items()},
            uncovered_children=uncovered,industry=list(workers),food_source=donor))
    world.control_plans.append(dict(tick=world.tick,sites=diagnostics))
    return TickPlan(tuple(sites),tuple(care))


def make_world(probability,energy):
    c=RecruitmentConfig(environment='abundant',horizon=120,groups_per_society=1,
        founders_per_group=24,group_capacity=24,initial_food=12,maturity=4,maximum_age=24,
        genetic_strength=0,genetic_mutation=0,cultural_mutation=0,reproductive_mutation=0,
        cultural_learning=0,institutional_learning=0,institutional_mutation=0,
        exit_probability=0,conflict_enabled=False,resistance_enabled=False,social_genetics_enabled=False,
        monitoring_cost=0,resource_planning_enabled=True,initial_minerals=0,
        harvest_reserve_fraction=.8,renewable_regrowth_fraction=.2,bond_maintenance_cost=0,
        bond_reserve_food=0,investment_endowment=0,care_budget_high=3,
        fertility_probability_low=probability,fertility_probability_high=probability,
        birth_interval_low=1,birth_interval_high=1)
    states=[ResourceState(refined=1,scrap=1,equipment=[Equipment(id=i,built=i-3,expires=i+1) for i in range(4)]) for _ in range(3)]
    w=CircularRecruitmentWorld(seed=0,config=c,regimes=('resident_vote',)*3,
        technology=technology(energy),resource_states=states,resource_controller=controller,
        initial_override={'culture':'C'},
        reproductive_trait_override={'fertility':1,'investment':1,'status_choice':0,'pair_capacity':0,'stewardship':1})
    w.control_plans=[]
    for gi in range(3):
        members=sorted(w.living(group=gi),key=lambda p:p.pid)
        for j,p in enumerate(members):p.age=j
        for j in range(4):members[j].parents=(members[8+2*j].pid,members[9+2*j].pid)
        remaining=104
        for p in members:
            amount=min(p.food-4,remaining);p.food-=amount;remaining-=amount
        if remaining:raise RuntimeError('startup stock transfer infeasible')
        w.groups[gi]['biomass']+=100;w.societies[gi]['bank']+=4
    w.check()
    initial=dict(people=[asdict(p) for p in w.people.values()],groups=deepcopy(w.groups),
        banks=[s['bank'] for s in w.societies],resources=[s.report() for s in w.resource_states])
    return w,initial


def run_case(probability,energy):
    w,initial=make_world(probability,energy)
    initial_hash=hashlib.sha256(json.dumps(exact_json(initial),sort_keys=True).encode()).hexdigest()
    tracker=CohortTracker(w);rows=[]
    for _ in range(120):
        before=set(p.pid for p in w.living());event_start=len(w.reproductive_events);circ_start=len(w.circular_events)
        tracker.step(w);w.check()
        events=w.reproductive_events[event_start:];circ=w.circular_events[circ_start:]
        harvest=[e for e in events if e['event']=='harvest'];births=[e for e in events if e['event']=='birth']
        rows.append(dict(tick=w.tick,population=len(w.living()),population_by_site=[len(w.living(group=i)) for i in range(3)],
            births=len(births),deaths=len(before-set(p.pid for p in w.living())),
            biomass=[g['biomass'] for g in w.groups],private_food=sum(p.food for p in w.living()),banks=[s['bank'] for s in w.societies],
            gross_harvest=sum(e['amount'] for e in harvest),net_harvest=sum(e['amount']-min(1,e['amount']) for e in harvest),
            harvest_workers=[e['pid'] for e in harvest],positive_harvest_workers=[e['pid'] for e in harvest if e['amount']>0],
            care_food=sum(e['amount'] for e in events if e['event']=='parental_care'),
            circular_events=circ,resources=[s.report() for s in w.resource_states]))
        if not w.living():break
    cohorts=tracker.report();born=[r for r in cohorts['records'] if not r['founder']]
    summary=dict(ticks=w.tick,population=len(w.living()),births=sum(r['births'] for r in rows),deaths=sum(r['deaths'] for r in rows),
        born=len(born),born_matured=sum(r['mature_tick'] is not None for r in born),
        born_positive_harvest=sum(r['first_positive_harvest_tick'] is not None for r in born),
        born_net_food=sum(r['first_net_food_producing_tick'] is not None for r in born),
        born_reproduced=sum(r['first_reproduction_tick'] is not None for r in born),
        plan_rejections=dict(Counter(e['reason'] for e in w.circular_events if e['event']=='plan_rejected')),
        committed_site_plans=sum(e['event']=='plan_committed' for e in w.circular_events),
        death_causes=dict(Counter(r['death_cause'] for r in cohorts['records'] if r['death_tick'] is not None)),
        first_population_below_initial=next((r['tick'] for r in rows if r['population']<72),None),
        final_biomass=rows[-1]['biomass'],final_food=rows[-1]['private_food']+sum(rows[-1]['banks']),
        actual_care_food=sum(r['care_food'] for r in rows),ledgers_pass=True)
    try:
        final_report=w.report()
    except KeyError as exc:
        final_report={'report_error':type(exc).__name__+': '+str(exc),
            'scope':'inherited coevolution ancestry report assumes founder parent IDs precede children; simulation and cohort/resource ledgers retained'}
    return exact_json(dict(seed=0,probability=probability,energy=energy,config=asdict(w.config),initial=initial,
        initial_hash=initial_hash,summary=summary,
        rows=rows,control_plans=w.control_plans,cohorts=cohorts,final_report=final_report))

if __name__=='__main__':
    import sys
    destination=sys.argv[1]
    for name,p,e in [('fertility_one',1,2),('energy_negative',1,1),('fertility_065_smoke',.65,2)]:
        result=run_case(p,e)
        with open(destination+'/'+name+'.json','w') as f:json.dump(result,f,indent=2)
        print(name,json.dumps(result['summary'],sort_keys=True),flush=True)
