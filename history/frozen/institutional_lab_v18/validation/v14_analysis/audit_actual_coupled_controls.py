"""Independent exact tick recheck; no model edits or parameter search."""
import json, hashlib, inspect
from pathlib import Path
from copy import deepcopy
from fractions import Fraction as F
from validation.v14_controls.coupled_control import make_world
from institutional_lab.circular_recruitment import CircularRecruitmentWorld
from institutional_lab.recruitment_ecology import RecruitmentWorld

ROOT=Path(__file__).resolve().parents[2]
def require(condition,message):
    if not condition:raise RuntimeError(message)

def audit(p,energy,name):
    w,initial=make_world(p,energy)
    true_initial=deepcopy(initial)
    require(w.inventory()==w.initial_inventory,'startup food injection')
    require(CircularRecruitmentWorld._pair_and_reproduce is RecruitmentWorld._pair_and_reproduce,'nonordinary birth method')
    retained=json.loads((ROOT/'validation/v14_controls/coupled_results'/f'{name}.json').read_text())
    checks=0;uncovered=0;care_shifts=0;outflow_start=dict(w.outflows);food_rows=[]
    for tick in range(1,121):
        before=deepcopy(w.people);old_ids=set(w.people);evstart=len(w.reproductive_events)
        old_inventory=w.inventory();old_growth=w.growth_total;old_out=sum(w.outflows.values())
        w.step()
        events=w.reproductive_events[evstart:];births=[e for e in events if e['event']=='birth']
        new_ids=set(w.people)-old_ids
        require(new_ids=={e['pid'] for e in births},'person injection')
        require(w.inventory()-old_inventory+sum(w.outflows.values())-old_out==w.growth_total-old_growth,'food increment ledger')
        require(sum(e['amount'] for e in events if e['event']=='regrowth')==w.growth_total-old_growth,'unnamed ecological influx')
        for e in births:
            child=w.people[e['pid']]
            require(child.parents==tuple(e['parents']) and child.age==0 and child.food==0,'newborn endowment or genealogy')
            require(e['cost']==4 and e['endowment']==0,'birth affordability record')
            require(all(w.people[pid].alive and w.people[pid].nutrition==2 for pid in child.parents),'unfed or dead birth parent')
        plan=w.control_plans[-1];expected_reserved=set();covered=set()
        for site in plan['sites']:
            for pid,kids in site['care'].items():
                pid=int(pid);require(kids,'empty care reservation');expected_reserved.add(pid)
                q=before[pid];require(q.alive and q.age>=4 and q.hunger<2,'incapable care worker')
                for cid in kids:
                    require(cid not in covered,'duplicate childcare accounting');covered.add(cid)
                    c=before[cid];require(c.alive and c.age<4 and pid in c.parents and c.society==q.society,'invalid care relation')
            require(not expected_reserved.intersection(site['industry']),'care/industry overlap')
            for pid in site['industry']:
                q=before[pid];require(q.alive and q.age>=4 and q.hunger<2,'incapable industrial worker');expected_reserved.add(pid)
            for cid in site['uncovered_children']:
                c=before[cid]
                require(not any(before[pid].alive and before[pid].age>=4 and before[pid].hunger<2 and before[pid].group==c.group for pid in c.parents),'false uncovered child')
            uncovered+=len(site['uncovered_children'])
        harvest=[e for e in events if e['event']=='harvest']
        if energy==2:
            require(w.circular_reserved==expected_reserved,'actual labor reservations differ')
            require(not expected_reserved.intersection(e['pid'] for e in harvest),'double harvest/industry/care labor')
            care_shifts+=sum(len(s['care']) for s in plan['sites'])
        else:require(not w.circular_reserved,'rejected labor reserved')
        for s in w.resource_states:
            require(sum(getattr(s,k) for k in ('virgin','extracted','refined','scrap','dispersed','inaccessible'))+sum(e.mass for e in s.equipment)==6,'material mass')
            require(s.initial_energy+s.cumulative_delivered==s.storage+s.available_energy+s.cumulative_used+s.cumulative_spill,'energy balance')
            require(s.heat_rejected==s.cumulative_used,'energy heat double count')
            require(s.cumulative_used==(2*tick if energy==2 else 0),'energy cost execution')
        row=retained['rows'][tick-1]
        require(row['population']==len(w.living())==72,'retained population replay')
        require(row['resources']==[s.report() for s in w.resource_states],'retained resources replay')
        require(row['harvest_workers']==[e['pid'] for e in harvest],'retained labor replay')
        require(row['private_food']==sum(q.food for q in w.living()) and row['banks']==[s['bank'] for s in w.societies],'retained food replay')
        require(row['biomass']==[g['biomass'] for g in w.groups],'retained biomass replay')
        food_rows.append(row['private_food']+sum(row['banks']));checks+=1
    require(w.outflows['reproduction']==1440,'birth total cost')
    require(w.outflows['circular_process']==(720 if energy==2 else 0),'process food total')
    return dict(name=name,ticks_checked=checks,births=360,uncovered_children=uncovered,actual_care_shifts=care_shifts,
        true_initial_biomass=[g['biomass'] for g in true_initial['groups']],retained_initial_biomass=[g['biomass'] for g in retained['initial']['groups']],
        food_tick96=food_rows[95],food_final=food_rows[-1],last24_food_min=min(food_rows[-24:]),last24_food_max=max(food_rows[-24:]),
        final_outflows=dict(w.outflows),checks_pass=True)
if __name__=='__main__':
    result=[audit(1,2,'fertility_one'),audit(1,1,'energy_negative'),audit(.65,2,'fertility_065_smoke')]
    print(json.dumps(result,indent=2))
