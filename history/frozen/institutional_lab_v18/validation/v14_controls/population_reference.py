"""Exact deterministic feasibility witness, separate from stochastic reproduction.

Uses production ResourceState transaction API, finite people with actual events,
explicit meals/childcare/paid births; not an integrated RecruitmentWorld proof.
"""
from fractions import Fraction as F
from dataclasses import dataclass, field
import json
from institutional_lab.circular_resources import (Recipe, ResourceTechnology,
    Equipment, ResourceState, ResourceOrder, ResourcePlan, begin_tick, end_tick,
    quote_plan, commit_plan, check_ledgers)

@dataclass
class Person:
    id: int
    age: int
    born: int = 0
    alive: bool = True
    parents: tuple = ()
    first_work: int | None = None
    first_parent: int | None = None
    first_mature: int | None = None


def technology(energy=2, recovery=F(1)):
    recipes={op:Recipe(energy=0,labor=0,food=0,capacity=0)
             for op in ('mine','refine','build','retire','recycle','operate')}
    recipes.update(recycle=Recipe(energy=1,labor=1,food=0,capacity=1),
        build=Recipe(energy=1,labor=1,food=2,capacity=1),
        retire=Recipe(energy=0,labor=0,food=0,capacity=1),
        operate=Recipe(energy=0,labor=0,food=0,capacity=36))
    return ResourceTechnology(delivered_energy=energy,recycle_yield=recovery,
        lifetime=4,service_per_equipment=9,recipes=recipes)


def run_reference(energy=2,recovery=F(1),growth_rate=72,ticks=240):
    tech=technology(energy,recovery)
    state=ResourceState(refined=1,scrap=1,equipment=[
        Equipment(id=i,built=i-3,expires=i+1) for i in range(4)])
    people=[Person(i,i) for i in range(24)]
    biomass=144;food=24;initial=biomass+food;growth_total=0;outflow=0
    births=deaths=0;rows=[];failure=None
    for tick in range(1,ticks+1):
        alive=sorted((p for p in people if p.alive),key=lambda p:p.age)
        adults=[p for p in alive if p.age>=4];children=[p for p in alive if p.age<4]
        if len(adults)!=20 or len(children)!=4:raise RuntimeError('cohort budget')
        harvesters=adults[:18];industry=adults[18:];parents=harvesters[:2]
        assignments={p.id:dict(harvest=F(3,4),care=F(0),reproduction=F(0),industry=F(0)) for p in harvesters}
        for p in harvesters[2:]: assignments[p.id]['care']=F(1,4)
        for p in parents: assignments[p.id]['reproduction']=F(1,4)
        for p in industry: assignments[p.id]=dict(harvest=F(0),care=F(0),reproduction=F(0),industry=F(1))
        labor={pid:sum(costs.values()) for pid,costs in assignments.items()}
        if sum(a['care'] for a in assignments.values())!=len(children):raise RuntimeError('child care')
        if sum(a['reproduction'] for a in assignments.values())!=F(1,2):raise RuntimeError('reproduction labor')
        if sum(labor.values())!=20 or any(v>1 for v in labor.values()):raise RuntimeError('labor')
        growth=min(growth_rate,216-biomass)
        gross=min(72,biomass+growth)
        begin_tick(state,tech,tick)
        oldest=min(state.equipment,key=lambda e:e.expires)
        plan=ResourcePlan(tuple([ResourceOrder('operate',quantity=9,equipment_id=e.id)
                   for e in state.equipment]+[ResourceOrder('retire',equipment_id=oldest.id),
                   ResourceOrder('recycle'),ResourceOrder('build')]))
        quote=quote_plan(state,plan,tech,available_labor=2,funded_food=2)
        if not quote.accepted:
            failure={'tick':tick,'reason':quote.reason};end_tick(state,tech);break
        if sum(quote.service.values())<36:
            failure={'tick':tick,'reason':'harvest_service'};end_tick(state,tech);break
        # Full maintenance/birth/fabrication plan must be feasible; no free birth.
        if food+gross-18 < 48+4+2:
            failure={'tick':tick,'reason':'food_budget','available':food+gross-18,'required':54}
            end_tick(state,tech);break
        transition=commit_plan(state,plan,tech,available_labor=2,funded_food=2)
        if not transition.accepted:raise RuntimeError('quote/commit mismatch')
        biomass+=growth-gross;growth_total+=growth
        food+=gross-18-48-4-2;outflow+=18+48+4+2
        for p in adults:
            if p.first_work is None:p.first_work=tick
        for p in alive:
            p.age+=1
            if p.age==4:p.first_mature=tick
            if p.age>=24:p.alive=False;deaths+=1
        for p in parents:
            if not p.alive:raise RuntimeError('dead parent')
            if p.first_parent is None:p.first_parent=tick
        people.append(Person(len(people),0,born=tick,parents=tuple(p.id for p in parents)));births+=1
        end_tick(state,tech);check_ledgers(state)
        if sorted(e.expires-tick for e in state.equipment)!=[1,2,3,4]:raise RuntimeError('equipment age recurrence')
        if biomass+food+outflow != initial+growth_total:raise RuntimeError('food ledger')
        if sorted(p.age for p in people if p.alive)!=list(range(24)):raise RuntimeError('cohort recurrence')
        rows.append(dict(tick=tick,population=24,adults=20,children=4,food=food,
            biomass=biomass,capital=len(state.equipment),refined=str(state.refined),
            scrap=str(state.scrap),inaccessible=str(state.inaccessible),births=births,deaths=deaths,
            industrial_energy=str(transition.energy),labor=str(sum(labor.values())),
            equipment_expiry_offsets=sorted(e.expires-tick for e in state.equipment),
            assignments={str(pid):{k:str(v) for k,v in costs.items()} for pid,costs in assignments.items()}))
    born=[p for p in people if p.born>0]
    return dict(parameters={'energy':energy,'recovery':str(recovery),'growth':growth_rate,'ticks':ticks},
        completed_ticks=len(rows),failure=failure,births=births,deaths=deaths,
        born_matured=sum(p.first_mature is not None for p in born),
        born_actually_worked=sum(p.first_work is not None for p in born),
        born_actually_parented=sum(p.first_parent is not None for p in born),
        state=state.report(),rows=rows)


def run_all():
    return {'positive':run_reference(),'energy_shortfall':run_reference(energy=1),
            'material_loss':run_reference(recovery=F(1,2)),
            'food_deficit':run_reference(growth_rate=60)}

if __name__=='__main__':print(json.dumps(run_all(),indent=2))
