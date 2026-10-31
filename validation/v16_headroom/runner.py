"""Frozen finite synthetic resource-envelope experiment; no historical engine edits."""
import argparse, gzip, hashlib, inspect, json, random, traceback, importlib, math, sys, platform
from collections import Counter, defaultdict
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import asdict, fields, is_dataclass, replace
from fractions import Fraction as F
from pathlib import Path
from types import FunctionType, MappingProxyType
from institutional_lab.circular_resources import Equipment, ResourceState
from institutional_lab.circular_recruitment import CircularRecruitmentWorld, exact_json
from institutional_lab.recruitment_ecology import RecruitmentWorld, CohortTracker
from validation.v16_headroom.common_fixture import neutral_headroom_controller as controller, make_world as fixture_world

ROOT=Path(__file__).resolve().parents[2]
HORIZON=480
VARIANTS=('core','no_overhead','service3','energy3','labor3','food6')

def require(ok, message):
    if not ok: raise RuntimeError(message)

def typed(x):
    """Injective typed JSON representation; unknown types fail rather than disappear."""
    name=lambda v:type(v).__module__+'.'+type(v).__qualname__
    if x is None or type(x) in (bool,int,str): return [name(x),x]
    if type(x) is float: return ['float',x.hex()]
    if type(x) is F: return ['Fraction',x.numerator,x.denominator]
    if type(x) is random.Random:
        return ['Random',typed(x.getstate()),typed(x.__dict__)]
    if isinstance(x,FunctionType):
        require(x is controller and not x.__closure__ and not x.__defaults__ and not x.__kwdefaults__ and not x.__dict__, 'unapproved or stateful controller')
        return ['function',x.__module__,x.__qualname__,hashlib.sha256(inspect.getsource(x).encode()).hexdigest()]
    if is_dataclass(x):
        extra=set(vars(x))-{f.name for f in fields(x)}
        require(not extra, 'dataclass has extra state: '+str(extra))
        return [name(x),[[f.name,typed(getattr(x,f.name))] for f in fields(x)]]
    if isinstance(x,Mapping):
        require(type(x) in (dict,MappingProxyType,Counter,defaultdict) and not getattr(x,'__dict__',{}), 'unsupported mapping state')
        rows=[[typed(k),typed(v)] for k,v in x.items()]
        # Preserve mapping iteration order: it can affect trajectories.
        result=[name(x),rows]
        if hasattr(x,'default_factory'):
            factory=x.default_factory
            require(factory in (None,int,list,set,dict), 'unknown defaultdict factory')
            result.append(None if factory is None else factory.__name__)
        return result
    if type(x) in (list,tuple): return [name(x),[typed(v) for v in x]]
    if type(x) in (set,frozenset): return [name(x),sorted([typed(v) for v in x],key=lambda v:json.dumps(v,sort_keys=True))]
    raise TypeError('unsupported state type '+name(x))

def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
GLOBAL_MODULES=('circular_resources','multilevel','conflict','strategic','coevolution','resistance','social_genetics','reproductive_ecology','recruitment_ecology','circular_recruitment','evolution')
def global_state():
    return {name:typed({k:v for k,v in vars(importlib.import_module('institutional_lab.'+name)).items() if k.isupper()}) for name in GLOBAL_MODULES} | {'fixture':typed({k:v for k,v in vars(importlib.import_module('validation.v16_headroom.common_fixture')).items() if k.isupper() and k!='F'})}
def state_hash(w): return digest([typed(w.__dict__),global_state()])
def write_json(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if path.suffix=='.gz':
        with gzip.open(path,'wt') as f: json.dump(exact_json(obj),f,separators=(',',':'))
    else: path.write_text(json.dumps(exact_json(obj),indent=2,sort_keys=True)+'\n')

def cells():
    return [dict(id=f'{v}_p{p}_s{seed}',variant=v,probability=p,seed=seed,horizon=HORIZON)
            for v in VARIANTS for p in (1,.65)
            for seed in range(16001,16009 if v=='core' else 16003)]

def make_world(cell):
    v=cell['variant']; require(v in VARIANTS,'unknown variant')
    w,_=fixture_world(seed=cell['seed'], probability=cell['probability'],horizon=cell['horizon'],
        energy=3 if v=='energy3' else 4,service=3 if v=='service3' else 5,
        governance_workers=0 if v=='no_overhead' else 3 if v=='labor3' else 1,
        governance_food=0 if v=='no_overhead' else 6 if v=='food6' else 2)
    require(w.inventory()==w.initial_inventory,'startup inventory')
    require(CircularRecruitmentWorld._pair_and_reproduce is RecruitmentWorld._pair_and_reproduce,'ordinary births overridden')
    w.check()
    allocation=[dict(group=i,pids=[p.pid for p in w.living(group=i)],personal=[p.food for p in w.living(group=i)],bank=w.societies[i]['bank']) for i in range(3)]
    return w,exact_json(dict(initial_food=food_stocks(w),allocation=allocation,config=asdict(w.config),technology=typed(w.technology),scenario=w.headroom_parameters.copy(),globals=global_state(),state=typed(w.__dict__),state_hash=state_hash(w)))

def capture_before(w):
    return dict(displaced=set(w._displaced),harvest_excluded=set(w._harvest_excluded),food=food_stocks(w),banks=[s['bank'] for s in w.societies],biomass=[g['biomass'] for g in w.groups],bonus=dict(w.circular_bonus),resource_used=[s.cumulative_used for s in w.resource_states],people={p.pid:deepcopy(p) for p in w.people.values()},inventory=w.inventory(),growth=w.growth_total,outflows=dict(w.outflows),metrics=dict(w.reproductive_metrics),event=len(w.reproductive_events),circular=len(w.circular_events),conflict=len(w.conflict_events))

def validate_tick(w,b,ev,ce):
    births=[e for e in ev if e['event']=='birth']
    require(not w.config.conflict_enabled and not b['displaced'] and not b['harvest_excluded'] and not w._displaced and not w._harvest_excluded,'unexpected exclusion change in conflict-disabled fixture')
    require(set(w.people)-set(b['people'])=={e['pid'] for e in births},'person injection')
    require(w.inventory()-b['inventory']+sum(w.outflows.values())-sum(b['outflows'].values())==w.growth_total-b['growth'],'food delta imbalance')
    require(sum(e['amount'] for e in ev if e['event']=='regrowth')==w.growth_total-b['growth'],'unnamed ecological influx')
    require(w.outflows['reproduction']-b['outflows']['reproduction']==sum(e['cost'] for e in births),'unfunded birth')
    for e in births:
        q=w.people[e['pid']]
        require(q.parents==tuple(e['parents']) and q.age==0 and q.food==0 and e['endowment']==0 and e['cost']==4,'birth provenance')
        require(all(w.people[pid].alive and w.people[pid].nutrition==2 for pid in q.parents),'invalid birth parent')
    committed=[e for e in ce if e['event']=='plan_committed']
    governance=[e for e in ce if e['event']=='governance_committed']
    rejected=[e for e in ce if e['event']=='plan_rejected']
    requests=[e for e in ce if e['event']=='governance_request']
    require(len(requests)==1 and requests[0]['accepted']==(not rejected),'atomic disposition')
    require(not rejected or not(committed or governance),'partial atomic commit')
    expected=set();covered=set();private=Counter();banks=Counter()
    dependent=[p for p in b['people'].values() if p.alive and p.age<w.config.maturity]
    def worker(pid,gi):
        q=b['people'][pid]
        require(pid not in expected and q.alive and q.age>=w.config.maturity and q.hunger<2 and q.group==gi and pid not in w._displaced and pid not in w._harvest_excluded,'invalid/duplicate worker')
        expected.add(pid)
    def funding(sources,gi,bill):
        require(sum(n for _,n in sources)==bill,'funding total')
        for pid,n in sources:
            require(type(n) is int and n>=0,'invalid contribution')
            if pid is None:banks[gi]+=n
            else:
                require(b['people'][pid].alive and b['people'][pid].group==gi,'funding access')
                private[pid]+=n
    for site in w.control_plans[-1]['sites']:
        gi=site['group']
        require(site['eligible_adults']==sum(p.alive and p.group==gi and p.age>=w.config.maturity and p.hunger<2 for p in b['people'].values()),'eligible adult count mismatch')
        for key,kids in site['care'].items():
            pid=int(key);worker(pid,gi)
            require(bool(kids),'empty care')
            for cid in kids:
                c=b['people'][cid]
                require(cid not in covered and c.alive and c.age<w.config.maturity and pid in c.parents and c.group==gi,'invalid child care')
                covered.add(cid)
        for pid in site['governance']:worker(pid,gi)
        funding(site['governance_food_sources'],gi,site['governance_requested_food'] if site['governance'] else 0)
        selected=site['selected']
        if selected:
            for pid in selected['workers']:worker(pid,gi)
            funding(selected['food_sources'],gi,F(selected['costs']['food']))
            calculated={name:sum(F(o['quantity'])*getattr(w.technology.recipes[o['operation']],name) for o in selected['operations']) for name in ('energy','labor','food')}
            require(calculated=={k:F(v) for k,v in selected['costs'].items()},'quoted recipe costs mismatch')
        actual=[e for e in committed if e['group']==gi]
        gov=[e for e in governance if e['group']==gi]
        require(len(actual)==(int(selected is not None) if not rejected else 0),'industrial omission/receipt mismatch')
        require(len(gov)==(int(bool(site['governance'])) if not rejected else 0),'governance omission/receipt mismatch')
        if actual:
            e=actual[0];require(e['workers']==selected['workers'] and all(F(e[k])==F(selected['costs'][k]) for k in ('energy','labor','food')),'industry receipt mismatch')
        if gov:
            e=gov[0];require(e['workers']==site['governance'] and e['food']==site['governance_requested_food'] and e['food_sources']==site['governance_food_sources'] and e['direct_energy']==e['direct_material']==0,'governance receipt mismatch')
    require(all(b['people'][pid].food>=n+2 for pid,n in private.items()) and all(b['banks'][i]>=n for i,n in banks.items()),'preharvest aggregate overclaim')
    if rejected:expected=set()
    require(w.circular_reserved==expected,'reservation mismatch')
    planned_care={int(pid):tuple(kids) for site in w.control_plans[-1]['sites'] for pid,kids in site['care'].items()}
    require({a.caregiver:tuple(a.children) for a in w.circular_care}==({} if rejected else planned_care),'executed care mismatch')
    harvest=[e for e in ev if e['event']=='harvest']
    require(not expected.intersection(e['pid'] for e in harvest),'double labor')
    require(w.outflows['circular_process']-b['outflows']['circular_process']==sum(e['food'] for e in committed),'unfunded industry')
    require(w.outflows['governance_activity']-b['outflows']['governance_activity']==sum(e['food'] for e in governance),'unfunded governance')
    for gi,s in enumerate(w.resource_states):
        require(s.cumulative_used-b['resource_used'][gi]==sum(F(e['energy']) for e in committed if e['group']==gi),'process energy mismatch')
        allocations=[e for e in ce if e['event']=='service_allocation' and e['group']==gi]
        site=w.control_plans[-1]['sites'][gi];selected=site['selected']
        require(len(allocations)==(int(selected is not None) if not rejected else 0),'service allocation receipt count')
        for e in allocations:
            if e['event']=='service_allocation' and e['group']==gi:
                require(e['paid']==selected['paid_service']==sum(F(o['quantity']) for o in selected['operations'] if o['operation']=='operate'),'paid operation token mismatch')
                require(0<=e['allocated']<=e['paid']<=4*w.technology.service_per_equipment and e['unused']==e['paid']-e['allocated'],'invalid paid service')
                require(e['allocated']==sum(n for pid,n in w.circular_bonus.items() if w.people[pid].group==gi),'service allocation identity')
        require(sum(getattr(s,k) for k in ('virgin','extracted','refined','scrap','dispersed','inaccessible'))+sum(e.mass for e in s.equipment)==s.initial_mass==6,'material imbalance')
        require(s.initial_energy+s.cumulative_delivered==s.storage+s.available_energy+s.cumulative_used+s.cumulative_spill,'energy imbalance')
        require(s.cumulative_delivered==w.tick*w.technology.delivered_energy and s.heat_rejected==s.cumulative_used,'energy injection or heat')
    return dict(dependent_child_ticks=len(dependent),planned_covered=len(covered),executed_covered=len(covered) if not rejected else 0,uncovered_no_eligible_parent=sum(len(s['uncovered_children']) for s in w.control_plans[-1]['sites']),care_shifts=len(w.circular_care))


def material_vector(report):
    return {**{k:F(v) for k,v in report['stocks'].items()},'embodied':F(report['material']['embodied']),**{k:F(v) for k,v in report['energy'].items()}}

def pair_observation(w):
    adults=w.living(adult=True);eligible=kin=0
    for i,a in enumerate(adults):
        for b in adults[i+1:]:
            if a.society!=b.society:continue
            if w.close_kin(a.pid,b.pid):kin+=1;continue
            if w.accepts_partner(a.pid,b.pid) and w.accepts_partner(b.pid,a.pid):eligible+=1
    return dict(stage='post_tick_observation_not_birth_phase_opportunities',compatible_pairs_ignoring_degree_and_vacancy=eligible,kin_excluded_pairs=kin)

def food_stocks(w):
    require(len(w.groups)==len(w.societies)==3 and all(g['society']==i for i,g in enumerate(w.groups)), 'ambiguous escrow site allocation')
    escrow=[sum(t['escrow'].get(i,0) for t in w.treaties) for i in range(3)]
    personal=[sum(p.food for p in w.people.values() if p.group==i) for i in range(3)]
    living=[sum(p.food for p in w.living(group=i)) for i in range(3)]
    available=[living[i]+w.societies[i]['bank'] for i in range(3)]
    physical=[personal[i]+w.societies[i]['bank']+escrow[i] for i in range(3)]
    require(sum(physical)==w.inventory()-sum(g['biomass'] for g in w.groups),'site physical food inventory mismatch')
    return dict(physical=physical,available=available,escrow=escrow,nonliving_personal=[personal[i]-living[i] for i in range(3)])

def headroom_metrics(w,b,ev,ce,food):
    result=[]
    for gi,plan in enumerate(w.control_plans[-1]['sites']):
        gov=[e for e in ce if e['event']=='governance_committed' and e['group']==gi]
        industry=[e for e in ce if e['event']=='plan_committed' and e['group']==gi]
        harvest=[e for e in ev if e['event']=='harvest' and e['group']==gi]
        paid=sum(e['paid'] for e in ce if e['event']=='service_allocation' and e['group']==gi)
        allocated=sum(e['allocated'] for e in ce if e['event']=='service_allocation' and e['group']==gi)
        gov_ids=[pid for e in gov for pid in e['workers']]
        gross=sum(e['amount'] for e in harvest);effort=sum(min(1,e['amount']) for e in harvest)
        maintenance=sum(w.people[pid].nutrition for pid,p in b['people'].items() if p.alive and p.group==gi)
        reproduction=sum(e['cost'] for e in ev if e['event']=='birth' and e['group']==gi)
        activity=sum(e['food'] for e in gov);fabrication=sum(e['food'] for e in industry)
        outflows=dict(maintenance=maintenance,effort=effort,reproduction=reproduction,governance_activity=activity,circular_process=fabrication)
        net=gross-sum(outflows.values())
        require(food['physical'][gi]-b['food']['physical'][gi]==net,'site edible budget')
        growth=sum(e['amount'] for e in ev if e['event']=='regrowth' and e['group']==gi)
        require(w.groups[gi]['biomass']-b['biomass'][gi]==growth-gross,'site biomass budget')
        requested=plan['governance_requested_workers'];required_food=plan['governance_requested_food']
        funded=len(gov_ids)==requested and activity==required_food
        liquid=b['banks'][gi]+sum(max(0,p.food-2) for p in b['people'].values() if p.alive and p.group==gi)
        selected=plan['selected'];quoted=(required_food if plan['governance'] else 0)+(F(selected['costs']['food']) if selected else 0)
        used=sum(min(w.circular_bonus.get(e['pid'],0),max(0,e['amount']-(e['request']-w.circular_bonus.get(e['pid'],0)))) for e in harvest)
        require(0<=used<=allocated<=paid,'realized service bounds')
        required_bill=required_food+(w.technology.recipes['build'].food if plan['replacement_needed'] else 0)
        result.append(dict(group=gi,governance_required_shifts=requested,governance_required_food=required_food,
            governance_workers=gov_ids,governance_funded= funded,governance_food=activity,governance_direct_energy=0,governance_direct_material=0,
            governance_coverage=None if requested==0 else F(len(gov_ids),requested),
            care_workers=[a.caregiver for a in w.circular_care if w.people[a.caregiver].group==gi],
            industry_workers=[pid for e in industry for pid in e['workers']],harvest_workers=[e['pid'] for e in harvest],
            preharvest_person_state={pid:dict(age=p.age,hunger=p.hunger,displaced=pid in b['displaced'],harvest_excluded=pid in b['harvest_excluded']) for pid,p in b['people'].items() if p.alive and p.group==gi},
            preharvest_bank=b['banks'][gi],preharvest_private={pid:p.food for pid,p in b['people'].items() if p.alive and p.group==gi},
            preharvest_liquid_above_meals=liquid,selected_food_bill=quoted,required_food_bill=required_bill,selected_liquid_slack=liquid-quoted,liquid_funding_slack=liquid-required_bill,requested_governance_plus_selected_industry_slack=liquid-required_food-(F(selected['costs']['food']) if selected else 0),
            gross_harvest=gross,net_harvest=gross-effort,realized_net_food=net,food_outflows=outflows,
            service_paid=paid,service_allocated=allocated,
            service_used=used,service_unallocated=paid-allocated,service_allocated_not_used=allocated-used,service_total_unused=paid-used,eligible_adults=plan['eligible_adults'],
            full_replacement_funded=bool(industry) and selected['candidate']=='full_replacement',
            starvation_deaths=[]))
    for key in w.outflows:
        require(sum(r['food_outflows'].get(key,0) for r in result)==w.outflows[key]-b['outflows'].get(key,0),'site outflow reconciliation: '+key)
    return result

def row(w,b,tracker):
    ev=w.reproductive_events[b['event']:];ce=w.circular_events[b['circular']:]
    care=validate_tick(w,b,ev,ce);living=w.living();births=[e for e in ev if e['event']=='birth']
    dead=[p for pid,p in w.people.items() if b['people'].get(pid) and b['people'][pid].alive and not p.alive]
    food=food_stocks(w)
    metrics=headroom_metrics(w,b,ev,ce,food)
    for p in dead:
        if 'starvation' in tracker.records[p.pid]['death_cause']:metrics[p.group]['starvation_deaths'].append(p.pid)
    return dict(headroom=metrics,tick=w.tick,population=len(living),population_by_site=[sum(p.group==i for p in living) for i in range(3)],
        age_by_site=[dict(Counter(p.age for p in living if p.group==i)) for i in range(3)],
        births=len(births),births_by_site=[sum(e['group']==i for e in births) for i in range(3)],deaths=len(dead),deaths_by_site=[sum(p.group==i for p in dead) for i in range(3)],
        death_causes=dict(Counter(tracker.records[p.pid]['death_cause'] for p in dead)),
        food=food['physical'],immediately_available_food=food['available'],owned_escrow=food['escrow'],nonliving_personal_food=food['nonliving_personal'],biomass=[g['biomass'] for g in w.groups],private_food=[sum(p.food for p in living if p.group==i) for i in range(3)],banks=[s['bank'] for s in w.societies],
        functioning=[sum(e.built<w.tick<=e.expires for e in s.equipment) for s in w.resource_states],
        next_tick_functioning=[sum(e.built<w.tick+1<=e.expires for e in s.equipment) for s in w.resource_states],
        resources=[s.report() for s in w.resource_states],growth=w.growth_total-b['growth'],outflows={k:v-b['outflows'].get(k,0) for k,v in w.outflows.items()},
        pair_count=len(w.pairs),pair_observation=pair_observation(w),vacancies=[w.config.group_capacity-sum(p.group==i for p in living) for i in range(3)],
        reproductive_metrics_delta={k:v-b['metrics'].get(k,0) for k,v in w.reproductive_metrics.items()},care=care,service_paid=sum(e.get('paid',0) for e in ce if e['event']=='service_allocation'),service_allocated=sum(e.get('allocated',0) for e in ce if e['event']=='service_allocation'),
        reproductive_events=ev,circular_events=ce,conflict_events=w.conflict_events[b['conflict']:],control_plan=w.control_plans[-1],
        invariants_pass=True)

def checked_report(w):
    before=state_hash(w);r=w.report();require(state_hash(w)==before,'report mutated state or RNG');return r

# Summary is deliberately independent of model checks and avoids floating acceptance thresholds.
def summarize(rows,cohorts,initial_edible=564):
    late=rows[-120:];records=[r for r in cohorts['records'] if not r['founder']]
    productive=[r for r in records if r['first_positive_harvest_tick'] is not None]
    reproductive=[r for r in records if r['first_reproduction_tick'] is not None]
    joint=[r for r in productive if r['first_reproduction_tick'] is not None]
    all_records={r['pid']:r for r in cohorts['records']}
    strict_later=[r for r in joint if any(all_records[c]['birth_tick'] is not None and all_records[c]['birth_tick']>r['first_positive_harvest_tick'] for c in r.get('children',[]))]
    windows=[]
    for offset in range(0,120,24):
        part=late[offset:offset+24]
        windows.append(dict(start=part[0]['tick'],end=part[-1]['tick'],births=sum(r['births'] for r in part),deaths=sum(r['deaths'] for r in part),population=[r['population'] for r in part],replacement_ratio=None if not sum(r['deaths'] for r in part) else F(sum(r['births'] for r in part),sum(r['deaths'] for r in part)),food_mean=F(sum(sum(r['food']) for r in part),len(part)),biomass_mean=F(sum(sum(r['biomass']) for r in part),len(part))))
    def decline(values):return sum((i-2)*x for i,x in enumerate(values))<0 and values[-1]<values[0]
    food_decline=decline([x['food_mean'] for x in windows]);biomass_decline=decline([x['biomass_mean'] for x in windows])
    rolling=[]
    # All 97 full 24-observation windows wholly within final120; change also references preceding stock.
    for start in range(len(rows)-120,len(rows)-23):
        part=rows[start:start+24];prev=rows[start-1]
        rolling.append(dict(start=part[0]['tick'],end=part[-1]['tick'],births=sum(r['births'] for r in part),deaths=sum(r['deaths'] for r in part),population_min=min(r['population'] for r in part),food_delta=[part[-1]['food'][i]-prev['food'][i] for i in range(3)],biomass_delta=[part[-1]['biomass'][i]-prev['biomass'][i] for i in range(3)],food_min=[min(r['food'][i] for r in part) for i in range(3)],biomass_min=[min(r['biomass'][i] for r in part) for i in range(3)]))
    for result in rolling:
        start=result['start']-1;end=result['end']-1;part=rows[start:end+1];previous=rows[start-1]
        result['resource_delta']=[{k:v-material_vector(previous['resources'][i])[k] for k,v in material_vector(rows[end]['resources'][i]).items()} for i in range(3)]
        result['resource_min']=[{k:min(material_vector(r['resources'][i])[k] for r in part) for k in material_vector(rows[end]['resources'][i])} for i in range(3)]
    site=[]
    for gi in range(3):
        fm=[F(sum(r['food'][gi] for r in late[j:j+24]),24) for j in range(0,120,24)];bm=[F(sum(r['biomass'][gi] for r in late[j:j+24]),24) for j in range(0,120,24)]
        site.append(dict(group=gi,population_min=min(r['population_by_site'][gi] for r in late),population_90pct=all(r['population_by_site'][gi]*10>=24*9 for r in late),replacement=sum(r['births_by_site'][gi]-r['deaths_by_site'][gi] for r in late),replacement_pass=sum(r['births_by_site'][gi]-r['deaths_by_site'][gi] for r in late)>=0,food_window_means=fm,biomass_window_means=bm,food_decline=decline(fm),biomass_decline=decline(bm),operational_loss=any(r['next_tick_functioning'][gi]!=4 for r in rows),endpoint_edible_funded=rows[-1]['food'][gi]>=F(initial_edible,3),biomass_reserve=all(r['biomass'][gi]>=400 for r in late)))
    criteria=dict(completed=len(rows)==480,invariants=all(r['invariants_pass'] for r in rows),actual_productive_and_reproductive=bool(joint),population_90pct=all(r['population']*10>=72*9 for r in late),replacement=sum(r['births']-r['deaths'] for r in late)>=0,biomass_reserve=all(min(r['biomass'])>=400 for r in late),no_starvation=not any('starvation' in cause and count for r in rows for cause,count in r['death_causes'].items()),endpoint_edible_funded=all(n>=F(initial_edible,3) for n in rows[-1]['food']),industrial_operational=not any(s['operational_loss'] for s in site),industrial_plans_accepted=all(sorted(e['group'] for e in r['circular_events'] if e['event']=='plan_committed')==[0,1,2] and not any(e['event']=='plan_rejected' for e in r['circular_events']) for r in rows))
    for gi,record in enumerate(site):
        metrics=[r['headroom'][gi] for r in rows]
        def stats(values):
            values=sorted(values)
            return None if not values else dict(minimum=values[0],p05=values[max(0,math.ceil(len(values)*.05)-1)],median=values[max(0,math.ceil(len(values)*.5)-1)])
        record.update(strict_later_parenthood_pids=[r['pid'] for r in strict_later if r['birth_group']==gi],actual_productive_and_reproductive=any(r['birth_group']==gi for r in joint),
            governance_funded=all(m['governance_funded'] for m in metrics),
            replacement_funded=all(m['full_replacement_funded'] for m in metrics),
            no_starvation=not any(m['starvation_deaths'] for m in metrics),
            final_window_edible_nondepletion=sum(r['food'][gi] for r in late[-24:])>=sum(r['food'][gi] for r in late[:24]),
            governance_coverage=stats([m['governance_coverage'] for m in metrics if m['governance_coverage'] is not None]),
            liquid_funding_slack=stats([m['liquid_funding_slack'] for m in metrics]),
            selected_liquid_slack=stats([m['selected_liquid_slack'] for m in metrics]),
            requested_governance_plus_selected_industry_slack=stats([m['requested_governance_plus_selected_industry_slack'] for m in metrics]),
            realized_net_food=stats([m['realized_net_food'] for m in metrics]),
            food_fitted_slope=F(sum((j-2)*x for j,x in enumerate(record['food_window_means'])),10),
            biomass_fitted_slope=F(sum((j-2)*x for j,x in enumerate(record['biomass_window_means'])),10),
            first_sustained_decline_24ticks=next((rows[j]['tick'] for j in range(len(rows)-23) if all(r['population_by_site'][gi]<24 for r in rows[j:j+24])),None))
    criteria.update(actual_productive_and_reproductive=all(s['actual_productive_and_reproductive'] for s in site),
        population_90pct=all(s['population_90pct'] for s in site),replacement=all(s['replacement_pass'] for s in site),
        governance_funded=all(s['governance_funded'] for s in site),
        replacement_funded=all(s['replacement_funded'] for s in site),
        final_window_edible_nondepletion=all(s['final_window_edible_nondepletion'] for s in site))
    return dict(strict_later_parenthood_pids=[r['pid'] for r in strict_later],criteria=criteria,trend_diagnostics=dict(food_fitted_slope=F(sum((i-2)*x['food_mean'] for i,x in enumerate(windows)),10),biomass_fitted_slope=F(sum((i-2)*x['biomass_mean'] for i,x in enumerate(windows)),10),food_negative_slope_and_endpoint=food_decline,biomass_negative_slope_and_endpoint=biomass_decline),initial_edible=initial_edible,plan_rejections=dict(Counter(e['reason'] for r in rows for e in r['circular_events'] if e['event']=='plan_rejected')),
        care_totals={key:sum(r['care'][key] for r in rows) for key in rows[0]['care']},
        total_named_regrowth=sum(r['growth'] for r in rows),total_outflows=dict(sum((Counter(r['outflows']) for r in rows),Counter())),pass_core_criteria=all(criteria.values()),site=site,final_five_windows=windows,rolling24_final120=rolling,
        paid_service=sum(r['service_paid'] for r in rows),allocated_service=sum(r['service_allocated'] for r in rows),
        total_births=sum(r['births'] for r in rows),total_deaths=sum(r['deaths'] for r in rows),death_causes=dict(sum((Counter(r['death_causes']) for r in rows),Counter())),
        productive_born=len(productive),reproductive_born=len(reproductive),joint_productive_reproductive_born=len(joint),complete_observation_born=sum(r['birth_tick']<=456 for r in records),late_incomplete_horizon_born=sum(r['birth_tick']>456 for r in records),right_censored_late_born=sum(r['birth_tick']>456 and r['alive'] for r in records),late_born_observed_deaths=sum(r['birth_tick']>456 and not r['alive'] for r in records),
        descendants_of_post_initial_births=sum(any(pid>=72 for pid in r['parents']) for r in records),founders_aged_out=not any(r['alive'] for r in cohorts['records'] if r['founder']),
        extinction_tick=next((r['tick'] for r in rows if r['population']==0),None),first_sustained_decline_24ticks=next((rows[i]['tick'] for i in range(len(rows)-23) if all(r['population']<72 for r in rows[i:i+24])),None),
        minima={key:[min(r[key][i] for r in rows) for i in range(3)] for key in ('food','biomass','functioning','next_tick_functioning')})

def exact_binomial_interval(k,n):
    # Clopper-Pearson via binomial tails, 95% equal-tailed; numeric bisection only for reporting.
    def tail(p,lo,hi):return sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(lo,hi+1))
    def solve(fn,increasing):
        a,b=0.,1.
        for _ in range(80):
            m=(a+b)/2
            if (fn(m)<.025)==increasing:a=m
            else:b=m
        return (a+b)/2
    return [0. if k==0 else solve(lambda p:tail(p,k,n),True),1. if k==n else solve(lambda p:tail(p,0,k),False)]

def aggregate(destination):
    destination=Path(destination);groups=[]
    for variant in VARIANTS:
        for p in (1,.65):
            selected=[c for c in cells() if c['variant']==variant and c['probability']==p]
            summaries=[json.loads((destination/c['id']/'summary.json').read_text()) for c in selected]
            failures=sum(not s['pass_core_criteria'] for s in summaries)
            groups.append(dict(variant=variant,probability=p,n=len(selected),failures=failures,failure_fraction=failures/len(selected),failure_interval95=exact_binomial_interval(failures,len(selected)),criterion_failures={key:sum(not s['criteria'][key] for s in summaries) for key in summaries[0]['criteria']},site_failures={key:sum(any(not site[key] for site in s['site']) for s in summaries) for key in ('population_90pct','replacement_pass')}))
    result=dict(scope='finite synthetic Scope N only; no political comparison',core_pass=all(g['failures']==0 for g in groups if g['variant']=='core'),conditions=groups)
    write_json(destination/'aggregate.json',result);return result

def sources():
    paths=sorted((ROOT/'institutional_lab').glob('*.py'))
    paths+=sorted((ROOT/'validation/v16_headroom').glob('*.py'))
    paths+=sorted((ROOT/'validation/v16_independent_audit').glob('*.py'))
    paths+=sorted((ROOT/'tests').glob('test*headroom*.py'))
    paths+=sorted((ROOT/'tests').glob('test*governance*.py'))
    paths += [ROOT/'validation/v16_headroom/PROTOCOL_DRAFT.md',ROOT/'validation/v16_headroom/RUNNER_RETENTION.md',ROOT/'validation/v16_headroom/V14_SOURCE_BASELINE.json',ROOT/'validation/v16_independent_audit/INDEPENDENT_PREFLIGHT.md']
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}

def freeze(path):
    path=Path(path);require(not path.exists(),'freeze exists; never overwrite')
    require(not any(c['seed'] in range(16001,16009) for c in cells()),
            'retired v16 seeds already exposed; a new holdout requires a separately designed protocol')
    frozen_sources=sources()
    identities={c['id'] for c in cells()}
    prior=[str(p.relative_to(ROOT)) for p in (ROOT/'validation').rglob('attempt.json') if p.parent.name in identities]
    require(not prior,'prior heldout attempt found; do not reuse unseen-seed claim')
    entries=[]
    for offset in range(0,len(cells()),6):
        batch=cells()[offset:offset+6];items=[]
        for cell in batch:
            w,initial=make_world(cell);checked_report(w)
            require(w.tick==0,'freeze must not step')
            items.append(dict(cell_id=cell['id'],initial=initial))
        relative=f'initial_shards/{offset//6:02}.json.gz';shardpath=path.parent/relative
        require(not shardpath.exists(),'shard exists')
        write_json(shardpath,dict(schema='headroom-initial-shard/v1',entries=items))
        sha=hashlib.sha256(shardpath.read_bytes()).hexdigest()
        for i,(cell,item) in enumerate(zip(batch,items)):
            initial=item['initial']
            entry=dict(cell=cell,initial_ref=dict(path=relative,sha256=sha,index=i,initial_hash=digest(initial),state_hash=initial['state_hash'],globals_hash=digest(initial['globals'])),**{k:initial[k] for k in ('config','technology','allocation','initial_food','scenario')})
            require(load_initial(entry,path.parent)==initial,'initial roundtrip')
            entries.append(entry)
    require(sources()==frozen_sources,'source changed during initial-state freeze')
    result=dict(schema='neutral-headroom-freeze/v1',runtime=dict(python=sys.version,platform=platform.platform()),scope='Scope N; common hypothetical technology, funded cost capacity only',sources=frozen_sources,cells=entries,replay_seeds=[16001],shard_cases_max=6,prior_attempt_scan=dict(scope='validation/**/attempt.json matching matrix case IDs',found=prior))
    result['freeze_hash']=digest(result);write_json(path,result);return result['freeze_hash']

def load_initial(entry,manifest_directory):
    """Read one bounded shard and verify both file bytes and complete initial object."""
    ref=entry['initial_ref'];path=Path(manifest_directory)/ref['path']
    require(path.parent.resolve()==(Path(manifest_directory)/'initial_shards').resolve(),'invalid shard path')
    require(hashlib.sha256(path.read_bytes()).hexdigest()==ref['sha256'],'initial shard byte hash')
    with gzip.open(path,'rt') as f:shard=json.load(f)
    item=shard['entries'][ref['index']]
    require(item['cell_id']==entry['cell']['id'],'initial shard cell identity')
    initial=item['initial']
    require(digest(initial)==ref['initial_hash'],'complete initial object digest')
    require(initial['state_hash']==ref['state_hash']==digest([initial['state'],initial['globals']]),'typed initial state/global digest')
    require(digest(initial['globals'])==ref['globals_hash'],'initial globals digest')
    require(all(initial[k]==entry[k] for k in ('config','technology','allocation','initial_food','scenario')),'initial index metadata mismatch')
    return initial

def run_cell(cell,dest,expected):
    dest=Path(dest);require(not dest.exists(),'attempt directory exists');dest.mkdir(parents=True)
    write_json(dest/'attempt.json',dict(cell=cell,status='started'))
    w=None
    try:
        w,initial=make_world(cell);require(exact_json(initial)==expected,'frozen initialization mismatch')
        tracker=CohortTracker(w);rows=[];selected=cell['seed']==16001
        write_json(dest/'initial.json.gz',initial)
        write_json(dest/'reports/000.json.gz',checked_report(w))
        if selected:write_json(dest/'replays/000.json.gz',typed(w.__dict__))
        with gzip.open(dest/'ticks.jsonl.gz','wt') as out:
            for tick in range(1,481):
                before=capture_before(w);tracker.step(w);w.check();r=row(w,before,tracker);rows.append(r)
                out.write(json.dumps(exact_json(r),separators=(',',':'))+'\n');out.flush()
                if tick%24==0:
                    write_json(dest/f'reports/{tick:03}.json.gz',checked_report(w))
                    if selected:write_json(dest/f'replays/{tick:03}.json.gz',typed(w.__dict__))
        cohorts=tracker.report();summary=summarize(rows,cohorts,sum(initial['initial_food']['physical']))
        write_json(dest/'cohorts.json.gz',cohorts);write_json(dest/'summary.json',summary)
        write_json(dest/'completion.json',dict(status='complete',ticks=w.tick,final_state_hash=state_hash(w),summary_hash=digest(exact_json(summary))))
        return summary
    except Exception:
        write_json(dest/'failure.json',dict(status='quarantined',tick=None if w is None else w.tick,traceback=traceback.format_exc()))
        raise

def read_manifest(path,approved):
    manifest=json.loads(Path(path).read_text());claimed=manifest.pop('freeze_hash')
    require(digest(manifest)==claimed,'freeze digest mismatch')
    require(approved==claimed,'explicit root-approved freeze hash required')
    require(manifest['sources']==sources(),'source changed since freeze')
    require([e['cell'] for e in manifest['cells']]==cells(),'matrix mismatch')
    return manifest

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['freeze','run','verify']);parser.add_argument('--freeze',required=True);parser.add_argument('--destination');parser.add_argument('--approval');parser.add_argument('--workers',type=int,default=4);args=parser.parse_args()
    if args.mode=='freeze':print(freeze(args.freeze));return
    manifest=read_manifest(args.freeze,args.approval)
    if args.mode=='verify':
        for entry in manifest['cells']:load_initial(entry,Path(args.freeze).parent)
        print('sources, matrix and all initial shards verified');return
    require(args.destination,'destination required')
    from validation.v16_headroom.execution import execute
    print(execute(args.freeze,args.destination,args.approval,args.workers))

if __name__=='__main__':main()

