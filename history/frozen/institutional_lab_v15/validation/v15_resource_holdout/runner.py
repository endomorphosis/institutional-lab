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
from validation.v14_controls.coupled_control import controller, make_world as development_world
from validation.v14_controls.whole_worker_reference import technology

ROOT=Path(__file__).resolve().parents[2]
HORIZON=480
VARIANTS=('core','energy1','energy3','growth80','growth120','buffer75','yield95')

def require(ok, message):
    if not ok: raise RuntimeError(message)

def typed(x):
    """Injective typed JSON representation; unknown types fail rather than disappear."""
    name=lambda v:type(v).__module__+'.'+type(v).__qualname__
    if x is None or type(x) in (bool,int,str): return [name(x),x]
    if type(x) is float: return ['float',x.hex()]
    if isinstance(x,F): return ['Fraction',x.numerator,x.denominator]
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
    return {name:typed({k:v for k,v in vars(importlib.import_module('institutional_lab.'+name)).items() if k.isupper()}) for name in GLOBAL_MODULES}
def state_hash(w): return digest([typed(w.__dict__),global_state()])
def write_json(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if path.suffix=='.gz':
        with gzip.open(path,'wt') as f: json.dump(exact_json(obj),f,separators=(',',':'))
    else: path.write_text(json.dumps(exact_json(obj),indent=2,sort_keys=True)+'\n')

def cells():
    return [dict(id=f'{v}_p{p}_s{s:02}',variant=v,probability=p,seed=s,horizon=HORIZON)
            for v in VARIANTS for p in (1,.65) for s in range(1,33 if v=='core' else 9)]

def make_world(cell):
    p=cell['probability'];v=cell['variant'];require(v in VARIANTS,'unknown variant')
    template,_=development_world(p,2)
    config=replace(template.config,horizon=cell['horizon'],renewable_regrowth_fraction={'growth80':.16,'growth120':.24}.get(v,.2))
    states=[ResourceState(refined=1,scrap=1,equipment=[Equipment(id=i,built=i-3,expires=i+1) for i in range(4)]) for _ in range(3)]
    w=CircularRecruitmentWorld(seed=cell['seed'],config=config,regimes=('resident_vote',)*3,
       technology=technology({'energy1':1,'energy3':3}.get(v,2),F(19,20) if v=='yield95' else F(1)),
       resource_states=states,resource_controller=controller,initial_override={'culture':'C'},
       reproductive_trait_override={'fertility':1,'investment':1,'status_choice':0,'pair_capacity':0,'stewardship':1})
    w.control_plans=[];allocation=[]
    for gi in range(3):
        members=sorted(w.living(group=gi),key=lambda p:p.pid)
        for j,q in enumerate(members): q.age=j
        for j in range(4): members[j].parents=(members[8+2*j].pid,members[9+2*j].pid)
        remaining=104
        for q in members:
            amount=min(q.food-4,remaining);q.food-=amount;remaining-=amount
        require(remaining==0,'startup stock transfer infeasible')
        w.groups[gi]['biomass']+=100;w.societies[gi]['bank']+=4
        baseline=[q.food for q in members]+[w.societies[gi]['bank']]
        values=baseline[:]
        if v=='buffer75':
            target=sum(baseline)*3//4
            values=[x*3//4 for x in baseline]
            order=sorted(range(len(values)),key=lambda i:(-(baseline[i]*3%4),i))
            for i in order[:target-sum(values)]:values[i]+=1
            require(sum(values)==141 and all(a<=b for a,b in zip(values,baseline)),'low buffer infeasible')
            for q,n in zip(members,values):q.food=n
            w.societies[gi]['bank']=values[-1]
            w.initial_inventory-=sum(baseline)-sum(values)
        allocation.append(dict(group=gi,pids=[q.pid for q in members],baseline_personal=baseline[:-1],personal=values[:-1],baseline_bank=baseline[-1],bank=values[-1],removed=sum(baseline)-sum(values)))
    require(w.inventory()==w.initial_inventory,'startup inventory')
    require(CircularRecruitmentWorld._pair_and_reproduce is RecruitmentWorld._pair_and_reproduce,'ordinary births overridden')
    w.check();initial_food=food_stocks(w)
    require(initial_food['physical']==[sum(a['personal'])+a['bank'] for a in allocation], 'initial edible ownership mismatch')
    return w,dict(initial_food=initial_food,allocation=allocation,config=asdict(config),technology=typed(w.technology),globals=global_state(),state=typed(w.__dict__),state_hash=state_hash(w))

def capture_before(w):
    return dict(resource_used=[s.cumulative_used for s in w.resource_states],people={p.pid:deepcopy(p) for p in w.people.values()},inventory=w.inventory(),growth=w.growth_total,outflows=dict(w.outflows),metrics=dict(w.reproductive_metrics),event=len(w.reproductive_events),circular=len(w.circular_events),conflict=len(w.conflict_events))

def validate_tick(w,b,ev,ce):
    births=[e for e in ev if e['event']=='birth']
    require(set(w.people)-set(b['people'])=={e['pid'] for e in births},'person injection')
    require(w.inventory()-b['inventory']+sum(w.outflows.values())-sum(b['outflows'].values())==w.growth_total-b['growth'],'food delta imbalance')
    require(sum(e['amount'] for e in ev if e['event']=='regrowth')==w.growth_total-b['growth'],'unnamed ecological influx')
    require(w.outflows['reproduction']-b['outflows']['reproduction']==sum(e['cost'] for e in births),'unfunded birth')
    for e in births:
        q=w.people[e['pid']]
        require(q.parents==tuple(e['parents']) and q.age==0 and q.food==0 and e['endowment']==0 and e['cost']==4,'birth provenance')
        require(all(w.people[pid].alive and w.people[pid].nutrition==2 for pid in q.parents),'invalid birth parent')
    committed=[e for e in ce if e['event']=='plan_committed'];rejected=[e for e in ce if e['event']=='plan_rejected']
    require(bool(committed)!=bool(rejected),'atomic plan disposition')
    expected=set();covered=set();dependent=[p for p in b['people'].values() if p.alive and p.age<4]
    for site in w.control_plans[-1]['sites']:
        for key,kids in site['care'].items():
            pid=int(key);q=b['people'][pid]
            require(kids and pid not in expected and q.alive and q.age>=4 and q.hunger<2,'invalid caregiver')
            expected.add(pid)
            for cid in kids:
                c=b['people'][cid]
                require(cid not in covered and c.alive and c.age<4 and pid in c.parents and c.group==q.group,'invalid child care')
                covered.add(cid)
        for pid in site['industry']:
            q=b['people'][pid];require(pid not in expected and q.alive and q.age>=4 and q.hunger<2,'invalid/duplicate industry worker');expected.add(pid)
    if rejected:expected=set()
    require(w.circular_reserved==expected,'reservation mismatch')
    harvest=[e for e in ev if e['event']=='harvest']
    require(not expected.intersection(e['pid'] for e in harvest),'double labor')
    require(w.outflows['circular_process']-b['outflows']['circular_process']==sum(e['food'] for e in committed),'unfunded industry')
    for gi,s in enumerate(w.resource_states):
        site_commits=[e for e in committed if e['group']==gi]
        require(s.cumulative_used-b['resource_used'][gi]==sum(F(e['energy']) for e in site_commits),'process energy mismatch')
        require(all(F(e['energy'])==2 and F(e['labor'])==2 and e['food']==2 for e in site_commits),'recipe cost mismatch')
        for e in ce:
            if e['event']=='service_allocation' and e['group']==gi:
                require(0<=e['allocated']<=e['paid']<=12 and e['unused']==e['paid']-e['allocated'],'invalid paid service')
        require(sum(getattr(s,k) for k in ('virgin','extracted','refined','scrap','dispersed','inaccessible'))+sum(e.mass for e in s.equipment)==s.initial_mass==6,'material imbalance')
        require(s.initial_energy+s.cumulative_delivered==s.storage+s.available_energy+s.cumulative_used+s.cumulative_spill,'energy imbalance')
        require(s.cumulative_delivered==w.tick*w.technology.delivered_energy and s.heat_rejected==s.cumulative_used,'energy injection or heat')
    return dict(dependent_child_ticks=len(dependent),planned_covered=len(covered),executed_covered=len(covered) if committed else 0,uncovered_no_eligible_parent=sum(len(s['uncovered_children']) for s in w.control_plans[-1]['sites']),care_shifts=len(w.circular_care))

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

def row(w,b,tracker):
    ev=w.reproductive_events[b['event']:];ce=w.circular_events[b['circular']:]
    care=validate_tick(w,b,ev,ce);living=w.living();births=[e for e in ev if e['event']=='birth']
    dead=[p for pid,p in w.people.items() if b['people'].get(pid) and b['people'][pid].alive and not p.alive]
    food=food_stocks(w)
    return dict(tick=w.tick,population=len(living),population_by_site=[sum(p.group==i for p in living) for i in range(3)],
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
    criteria=dict(completed=len(rows)==480,invariants=all(r['invariants_pass'] for r in rows),actual_productive_and_reproductive=bool(joint),population_90pct=all(r['population']*10>=72*9 for r in late),replacement=sum(r['births']-r['deaths'] for r in late)>=0,biomass_reserve=all(min(r['biomass'])>=400 for r in late),no_post_startup_starvation=not any('starvation' in cause and count for r in rows[24:] for cause,count in r['death_causes'].items()),endpoint_edible_funded=all(n>=F(initial_edible,3) for n in rows[-1]['food']),industrial_operational=not any(s['operational_loss'] for s in site),industrial_plans_accepted=all(sorted(e['group'] for e in r['circular_events'] if e['event']=='plan_committed')==[0,1,2] and not any(e['event']=='plan_rejected' for e in r['circular_events']) for r in rows))
    return dict(criteria=criteria,trend_diagnostics=dict(food_fitted_slope=F(sum((i-2)*x['food_mean'] for i,x in enumerate(windows)),10),biomass_fitted_slope=F(sum((i-2)*x['biomass_mean'] for i,x in enumerate(windows)),10),food_negative_slope_and_endpoint=food_decline,biomass_negative_slope_and_endpoint=biomass_decline),initial_edible=initial_edible,plan_rejections=dict(Counter(e['reason'] for r in rows for e in r['circular_events'] if e['event']=='plan_rejected')),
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
    paths=sorted((ROOT/'institutional_lab').glob('*.py'))+[ROOT/'validation/v14_controls/coupled_control.py',ROOT/'validation/v14_controls/whole_worker_reference.py',Path(__file__),ROOT/'validation/v15_resource_holdout/PROTOCOL.md',ROOT/'tests/test_resource_holdout.py']
    paths+=sorted((ROOT/'validation/v15_resource_audit').glob('*.py'))
    paths += [ROOT/'docs/SOCIETY_COMPARISON_GATE_PROPOSAL.md',ROOT/'docs/CIRCULAR_RESOURCE_MODEL.md',ROOT/'validation/v14_analysis/INDEPENDENT_ACTUAL_COUPLED_AUDIT.md',ROOT/'validation/v14_controls/COUPLED_RESULTS.md']
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}

def freeze(path):
    require(not Path(path).exists(),'freeze exists; never overwrite')
    initial=[]
    for cell in cells():
        w,data=make_world(cell)
        # Initialization only. No held-out trajectory or outcome is evaluated.
        checked_report(w)
        initial.append(dict(cell=cell,initial=data))
    result=dict(schema='resource-envelope-freeze/v1',runtime=dict(python=sys.version,implementation=platform.python_implementation(),platform=platform.platform()),scope='Scope N: nutrition-based child survival, costed planned care; not care-dependent human validation',sources=sources(),cells=initial)
    result['freeze_hash']=digest(result);write_json(path,result)
    return result['freeze_hash']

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
    require(all(initial[k]==entry[k] for k in ('config','technology','allocation','initial_food')),'initial index metadata mismatch')
    return initial

def compact_freeze(previous,path):
    """Representation-only conversion; never constructs or advances a world."""
    previous=Path(previous);path=Path(path);require(not path.exists(),'freeze exists; never overwrite')
    old=json.loads(previous.read_text());old_hash=old.pop('freeze_hash')
    require(digest(old)==old_hash,'previous freeze digest')
    require([e['cell'] for e in old['cells']]==cells(),'previous frozen matrix mismatch')
    entries=[];parity=[]
    for offset in range(0,len(old['cells']),16):
        batch=old['cells'][offset:offset+16];relative=f'initial_shards/{offset//16:02}.json.gz';shardpath=path.parent/relative
        require(not shardpath.exists(),'shard already exists')
        write_json(shardpath,dict(schema='resource-initial-shard/v1',entries=[dict(cell_id=e['cell']['id'],initial=e['initial']) for e in batch]))
        byte_hash=hashlib.sha256(shardpath.read_bytes()).hexdigest()
        for index,entry in enumerate(batch):
            initial=entry['initial'];ref=dict(path=relative,sha256=byte_hash,index=index,state_hash=initial['state_hash'],globals_hash=digest(initial['globals']),initial_hash=digest(initial))
            new=dict(cell=entry['cell'],initial_ref=ref,**{k:initial[k] for k in ('config','technology','allocation','initial_food')})
            restored=load_initial(new,path.parent)
            require(restored==initial,'representation changed initial state')
            parity.append(dict(cell_id=entry['cell']['id'],old_initial_hash=digest(initial),new_initial_hash=digest(restored),state_hash=initial['state_hash'],globals_hash=ref['globals_hash'],exact_object_equality=True))
            entries.append(new)
    evidence=dict(schema='initial-representation-parity/v1',previous_freeze_hash=old_hash,cells=parity,all_exact_equal=True)
    parity_path=path.parent/'initial_representation_parity.json';require(not parity_path.exists(),'parity file exists');write_json(parity_path,evidence)
    result=dict(schema='resource-envelope-freeze/v2',runtime=old['runtime'],scope=old['scope'],sources=sources(),cells=entries,
                representation=dict(previous_freeze_hash=old_hash,amendment='identical complete typed initial objects in bounded gzip shards; no initialization or science change',shard_cases_max=16,parity_file=parity_path.name,parity_sha256=hashlib.sha256(parity_path.read_bytes()).hexdigest()))
    result['freeze_hash']=digest(result);write_json(path,result);return result['freeze_hash']

def run_cell(cell,dest,expected):
    dest=Path(dest);require(not dest.exists(),'attempt directory exists');dest.mkdir(parents=True)
    write_json(dest/'attempt.json',dict(cell=cell,status='started'))
    w=None
    try:
        w,initial=make_world(cell);require(exact_json(initial)==expected,'frozen initialization mismatch')
        tracker=CohortTracker(w);rows=[];selected=cell['seed']==1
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
        cohorts=tracker.report();summary=summarize(rows,cohorts,sum(sum(a['personal'])+a['bank'] for a in initial['allocation']))
        write_json(dest/'cohorts.json.gz',cohorts);write_json(dest/'summary.json',summary)
        write_json(dest/'completion.json',dict(status='complete',ticks=w.tick,final_state_hash=state_hash(w),summary_hash=digest(exact_json(summary))))
        return summary
    except Exception:
        write_json(dest/'failure.json',dict(status='quarantined',tick=None if w is None else w.tick,traceback=traceback.format_exc()))
        raise

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['freeze','compact','run']);parser.add_argument('--freeze',required=True);parser.add_argument('--destination');parser.add_argument('--approval');parser.add_argument('--previous');args=parser.parse_args()
    if args.mode=='freeze':print(freeze(args.freeze));return
    if args.mode=='compact':require(args.previous,'previous freeze required');print(compact_freeze(args.previous,args.freeze));return
    manifest=json.loads(Path(args.freeze).read_text());claimed=manifest.pop('freeze_hash');require(digest(manifest)==claimed,'freeze digest mismatch');require(manifest['sources']==sources(),'source changed since freeze')
    require(args.approval==claimed,'explicit reviewed freeze hash required');require(args.destination,'destination required')
    for entry in manifest['cells']:
        summary=run_cell(entry['cell'],Path(args.destination)/entry['cell']['id'],load_initial(entry,Path(args.freeze).parent))
        print(entry['cell']['id'],summary['pass_core_criteria'],flush=True)
    aggregate(args.destination)

if __name__=='__main__':main()
