"""Independent v16 artifact audit: no scientific runner/model imports or stepping."""
import argparse,gzip,hashlib,json,math
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

def require(ok,why):
    if not ok:raise RuntimeError(why)
def read(path):
    with (gzip.open(path,'rt') if str(path).endswith('.gz') else open(path)) as f:return json.load(f)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
@lru_cache(maxsize=1)
def verified_shard(path,sha256):
    path=Path(path);require(hashlib.sha256(path.read_bytes()).hexdigest()==sha256,'initial shard bytes')
    shard=read(path);require(shard['schema']=='headroom-initial-shard/v1','initial shard schema')
    require(len(shard['entries'])<=6,'oversized initial shard')
    return shard

def load_initial(entry,directory):
    if 'initial' in entry:return entry['initial']
    ref=entry['initial_ref'];shard=verified_shard(str(directory/ref['path']),ref['sha256'])
    record=shard['entries'][ref['index']];require(record['cell_id']==entry['cell']['id'],'initial shard cell')
    initial=record['initial']
    require(digest(initial)==ref['initial_hash'],'initial object digest')
    require(digest(initial['globals'])==ref['globals_hash'],'initial globals digest')
    require(digest([initial['state'],initial['globals']])==ref['state_hash']==initial['state_hash'],'initial state digest')
    for key in ('config','technology','allocation','initial_food','scenario'):
        require(entry[key]==initial[key],'compact metadata mismatch '+key)
    return initial

def simple(x):
    tag=x[0]
    if tag in ('builtins.int','builtins.str','builtins.bool','builtins.NoneType'):return x[1]
    if tag=='float':return float.fromhex(x[1])
    if tag=='Fraction':return F(x[1],x[2])
    if tag in ('builtins.tuple','builtins.list','builtins.set','builtins.frozenset'):return [simple(v) for v in x[1]]
    if tag=='Random' or tag=='function':return x
    if len(x)>=2 and isinstance(x[1],list):
        if tag in ('builtins.dict','collections.Counter','collections.defaultdict','mappingproxy','builtins.mappingproxy'):
            return {simple(k):simple(v) for k,v in x[1]}
        return {k:simple(v) for k,v in x[1]}
    raise ValueError('unknown typed tag '+tag)

STOCKS=('virgin','extracted','refined','scrap','dispersed','inaccessible')
def check_resource(previous,current,operations,technology,tick,next_id,accepted):
    stocks={k:F(previous[k]) for k in STOCKS};old={e['id']:e for e in previous['equipment']}
    reserve=Counter();output=Counter();amount=Counter();cost={k:F(0) for k in ('energy','labor','food')};service=Counter();retired=set();built=[]
    for op in operations if accepted else []:
        name=op['operation'];q=F(op['quantity']);require(name in ('operate','build','retire','recycle') and q>=0,'unsupported/negative operation')
        amount[name]+=q;recipe=technology['recipes'][name]
        require(amount[name]<=recipe['capacity'],'recipe capacity')
        for key in cost:cost[key]+=q*recipe[key]
        if name in ('operate','build','retire'):require(q.denominator==1,'fractional unit')
        if name=='recycle':
            reserve['scrap']+=q;output['refined']+=q*technology['recycle_yield']
            loss=q*(1-technology['recycle_yield']);output['inaccessible']+=loss*technology['loss_to_inaccessible'];output['dispersed']+=loss*(1-technology['loss_to_inaccessible'])
        elif name=='build':
            reserve['refined']+=q*technology['equipment_mass']
            for _ in range(int(q)):
                built.append(dict(id=next_id,owner=None,mass=technology['equipment_mass'],built=tick,expires=tick+technology['lifetime']));next_id+=1
        else:
            eid=op['equipment_id'];require(eid in old,'old equipment missing');e=old[eid]
            if name=='operate':
                require(e['built']<tick<=e['expires'],'unserviceable equipment');service[eid]+=q
                require(service[eid]<=technology['service_per_equipment'],'equipment service cap')
            else:
                require(q==1 and eid not in retired,'duplicate retirement');retired.add(eid)
                require(e['expires']<=tick,'neutral planner retired equipment early')
                output['scrap']+=e['mass']*technology['collection_yield']
                loss=e['mass']*(1-technology['collection_yield']);output['inaccessible']+=loss*technology['loss_to_inaccessible'];output['dispersed']+=loss*(1-technology['loss_to_inaccessible'])
    require(all(v<=stocks[k] for k,v in reserve.items()),'same-tick outputs spent as old inputs')
    expected={k:stocks[k]-reserve[k]+output[k] for k in STOCKS}
    require(expected=={k:F(v) for k,v in current['stocks'].items()},'resource compartment transition')
    equipment=[dict(e) for eid,e in old.items() if eid not in retired]+built
    actual=[{k:(F(v) if k=='mass' else v) for k,v in e.items() if k!='serviceable'} for e in current['equipment']]
    require(actual==equipment,'equipment lifecycle transition')
    require(F(current['material']['embodied'])==sum(e['mass'] for e in equipment),'embodied material')
    require(all(e['serviceable']==(e['built']<tick<=e['expires']) for e in current['equipment']),'equipment availability report')
    require(sum(expected.values())+sum(e['mass'] for e in equipment)==F(current['material']['initial'])==6,'material total')
    energy={k:F(v) for k,v in current['energy'].items()}
    require(energy['cumulative_used']-previous['cumulative_used']==cost['energy'],'operation energy payment')
    require(energy['cumulative_delivered']==tick*technology['delivered_energy'],'delivered energy boundary')
    require(energy['initial_energy']+energy['cumulative_delivered']==sum(energy[k] for k in ('storage','available_energy','cumulative_used','cumulative_spill')),'electricity conservation')
    require(energy['heat_rejected']==energy['cumulative_used'],'heat accounting')
    next_state=dict(expected,equipment=equipment,cumulative_used=energy['cumulative_used'])
    return next_state,next_id,cost,sum(service.values())

def audit_rows(cell,initial,rows,cohorts,report_root=None,completion=None):
    state=simple(initial['state']);tech=simple(initial['technology']);people=state['people'];records={c['pid']:c for c in cohorts['records']};initial_ids=set(people)
    require(set(records)>=initial_ids,'founder records')
    physical=initial['initial_food']['physical'];biomass=[g['biomass'] for g in state['groups']];banks=initial['allocation'];banks=[x['bank'] for x in banks]
    prior_resources=state['resource_states'];next_ids=[s['next_equipment_id'] for s in prior_resources];cumulative_out=Counter();cumulative_growth=0;gov_food=gov_shifts=0
    observed_births={};first_harvest={};parent_times={};children={}
    for tick,row in enumerate(rows,1):
        require(row['tick']==tick,'tick sequence');events=row['reproductive_events'];ce=row['circular_events']
        births=[e for e in events if e['event']=='birth'];commits=[e for e in ce if e['event']=='plan_committed'];gov=[e for e in ce if e['event']=='governance_committed'];reject=[e for e in ce if e['event']=='plan_rejected'];requests=[e for e in ce if e['event']=='governance_request']
        require(len(requests)==1 and requests[0]['accepted']==(not reject),'atomic acceptance receipt')
        require(not reject or not(commits or gov),'partial rejected transaction')
        for e in births:
            pid=e['pid'];require(pid not in initial_ids|set(observed_births),'duplicate person')
            require(e['cost']==4 and e['endowment']==0,'birth funding');observed_births[pid]=(tick,e)
            for parent in e['parents']:parent_times.setdefault(parent,[]).append(tick);children.setdefault(parent,[]).append(pid)
        require(len(births)==row['births'],'birth count')
        require(row['population_by_site']==[sum(c['group']==g and (c['founder'] or c['birth_tick']<=tick) and (c['death_tick'] is None or c['death_tick']>tick) for c in records.values()) for g in range(3)],'site population provenance')
        require(row['population']==sum(row['population_by_site']),'population total')
        require(row['births_by_site']==[sum(e['group']==g for e in births) for g in range(3)],'site births')
        require(row['deaths_by_site']==[sum(c['group']==g and c['death_tick']==tick for c in records.values()) for g in range(3)],'site deaths')
        deaths=Counter(c['death_cause'] for c in records.values() if c['death_tick']==tick)
        require(dict(deaths)==row['death_causes'] and sum(deaths.values())==row['deaths'],'death provenance')
        out=Counter();reserved=[];all_harvest=[]
        for gi,m in enumerate(row['headroom']):
            plan=row['control_plan']['sites'][gi];pre={int(k):v for k,v in m['preharvest_person_state'].items()};food={int(k):v for k,v in m['preharvest_private'].items()}
            expected_alive={pid for pid,c in records.items() if c['group']==gi and (c['founder'] or c['birth_tick']<tick) and (c['death_tick'] is None or c['death_tick']>=tick)}
            require(set(pre)==set(food)==expected_alive,'preharvest living membership')
            for pid,q in pre.items():
                age=people[pid]['age']+tick-1 if pid in initial_ids else tick-records[pid]['birth_tick']-1
                require(q['age']==age and 0<=q['hunger']<3,'preharvest age/hunger')
            eligible={pid for pid,q in pre.items() if q['age']>=initial['config']['maturity'] and q['hunger']<2 and not q['displaced'] and not q['harvest_excluded']}
            require(m['eligible_adults']==len(eligible),'eligible count')
            require(m['preharvest_bank']==banks[gi],'preharvest bank snapshot')
            require(sum(food.values())+banks[gi]==physical[gi],'preharvest edible snapshot')
            actual_g=[e for e in gov if e['group']==gi];actual_i=[e for e in commits if e['group']==gi];selected=plan['selected']
            require(len(actual_g)==(int(bool(plan['governance'])) if not reject else 0),'governance omission mismatch')
            require(len(actual_i)==(int(selected is not None) if not reject else 0),'industry omission mismatch')
            care=list(map(int,plan['care'])) if not reject else [];governors=[pid for e in actual_g for pid in e['workers']];industry=[pid for e in actual_i for pid in e['workers']]
            require(m['care_workers']==care and m['governance_workers']==governors and m['industry_workers']==industry,'actual worker receipts')
            require(set(care+governors+industry)<=eligible,'ineligible paid worker')
            reserved+=care+governors+industry
            covered=set()
            for parent,kids in plan['care'].items():
                parent=int(parent);require(parent in eligible and bool(kids),'invalid care worker')
                for cid in kids:
                    require(cid in pre and pre[cid]['age']<initial['config']['maturity'] and parent in records[cid]['parents'] and cid not in covered,'invalid dependent care')
                    covered.add(cid)
            private=Counter();bank_claim=0
            for sources in ([e['food_sources'] for e in actual_g]+([selected['food_sources']] if actual_i else [])):
                for pid,n in sources:
                    require(type(n)is int and n>=0,'food contribution')
                    if pid is None:bank_claim+=n
                    else:require(pid in pre,'donor access');private[pid]+=n
            require(bank_claim<=banks[gi] and all(food[pid]>=n+2 for pid,n in private.items()),'shared funding overclaim')
            required_g=initial['scenario']['governance_workers'];required_f=initial['scenario']['governance_food'];paid_f=sum(e['food'] for e in actual_g)
            require(m['governance_required_shifts']==required_g and m['governance_required_food']==required_f,'target changed')
            require(m['governance_food']==paid_f and m['governance_funded']==(len(governors)==required_g and paid_f==required_f),'governance funded flag')
            coverage=None if not required_g else F(len(governors),required_g)
            require((None if m['governance_coverage'] is None else F(m['governance_coverage']))==coverage,'coverage')
            require(all(e['direct_energy']==e['direct_material']==0 for e in actual_g),'undeclared governance resource charge')
            require(all(sum(n for _,n in e['food_sources'])==e['food'] for e in actual_g),'governance funding receipt')
            prior_resources[gi],next_ids[gi],cost,paid_service=check_resource(prior_resources[gi],row['resources'][gi],selected['operations'] if selected else [],tech,tick,next_ids[gi],bool(actual_i))
            require(sum(F(e['energy']) for e in actual_i)==cost['energy'] and sum(F(e['labor']) for e in actual_i)==cost['labor'] and sum(e['food'] for e in actual_i)==cost['food'],'industry costs')
            require(cost['labor']<=len(industry),'free industrial labor')
            harvest=[e for e in events if e['event']=='harvest' and e['group']==gi];pids=[e['pid'] for e in harvest]
            require(pids==m['harvest_workers'] and set(pids)<=eligible,'harvester eligibility');all_harvest+=pids
            for e in harvest:
                require(0<=e['request']-4<=initial['config']['capital_limit'],'harvest request/service bound')
                if e['amount']>0:first_harvest.setdefault(e['pid'],tick)
            gross=sum(e['amount'] for e in harvest);effort=sum(min(1,e['amount']) for e in harvest);growth=sum(e['amount'] for e in events if e['event']=='regrowth' and e['group']==gi)
            require(row['biomass'][gi]-biomass[gi]==growth-gross,'site biomass ledger')
            f=m['food_outflows'];require(f['effort']==effort and f['reproduction']==4*sum(e['group']==gi for e in births) and f['governance_activity']==paid_f and F(f['circular_process'])==cost['food'],'site expenditure')
            require(0<=f['maintenance']<=2*len(pre),'maintenance/double meal')
            net=gross-sum(f.values());require(row['food'][gi]-physical[gi]==net==m['realized_net_food'],'site food ledger')
            require(m['gross_harvest']==gross and m['net_harvest']==gross-effort,'harvest accounting')
            require(row['immediately_available_food'][gi]==row['private_food'][gi]+row['banks'][gi] and row['food'][gi]==row['immediately_available_food'][gi]+row['owned_escrow'][gi]+row['nonliving_personal_food'][gi],'food compartments')
            allocated=sum(e['allocated'] for e in ce if e['event']=='service_allocation' and e['group']==gi);used=sum(min(e['request']-4,max(0,e['amount']-4)) for e in harvest)
            require(0<=used<=allocated<=paid_service,'service use bounds')
            require(sum(e['paid'] for e in ce if e['event']=='service_allocation' and e['group']==gi)==paid_service,'paid service receipts')
            for key,value in dict(service_paid=paid_service,service_allocated=allocated,service_used=used,service_unallocated=paid_service-allocated,service_allocated_not_used=allocated-used,service_total_unused=paid_service-used).items():require(F(m[key])==value,'service field '+key)
            liquid=banks[gi]+sum(max(0,n-2) for n in food.values());selected_bill=(required_f if plan['governance'] else 0)+(F(selected['costs']['food']) if selected else 0);required_bill=required_f+(tech['recipes']['build']['food'] if plan['replacement_needed'] else 0)
            for key,value in dict(preharvest_liquid_above_meals=liquid,selected_food_bill=selected_bill,required_food_bill=required_bill,selected_liquid_slack=liquid-selected_bill,liquid_funding_slack=liquid-required_bill,requested_governance_plus_selected_industry_slack=liquid-required_f-(F(selected['costs']['food']) if selected else 0)).items():require(F(m[key])==value,'funding slack '+key)
            require(m['full_replacement_funded']==(bool(actual_i) and selected['candidate']=='full_replacement'),'replacement receipt')
            require(row['next_tick_functioning'][gi]==sum(e['built']<tick+1<=e['expires'] for e in row['resources'][gi]['equipment']),'next-tick capacity')
            out.update(f);gov_food+=paid_f;gov_shifts+=len(governors)
        require(len(reserved)==len(set(reserved)) and len(all_harvest)==len(set(all_harvest)) and not set(reserved)&set(all_harvest),'duplicate worker shifts')
        require(all(out.get(k,0)==v for k,v in row['outflows'].items()),'global outflow reconciliation')
        cumulative_out.update(row['outflows']);cumulative_growth+=row['growth']
        require(sum(row['food'])+sum(row['biomass'])+sum(cumulative_out.values())==state['initial_inventory']+cumulative_growth,'global food inventory')
        physical=row['food'];biomass=row['biomass'];banks=row['banks']
        if report_root is not None and tick%24==0:
            report=read(report_root/f'reports/{tick:03}.json.gz')
            require(report['ledger']['remaining']==sum(physical)+sum(biomass) and report['ledger']['renewable_input']==cumulative_growth and report['ledger']['outflows']==dict(cumulative_out),'complete-report food ledger')
            require(report['circular_resources']==row['resources'] and report['final_population']==row['population'],'complete-report resources/population')
            require(report['governance_ledger']['activity_food_consumed']==gov_food and report['governance_ledger']['funded_worker_shifts']==gov_shifts,'complete-report governance ledger')
            if cell['seed']==16001:
                raw=read(report_root/f'replays/{tick:03}.json.gz');checkpoint=simple(raw)
                require(checkpoint['tick']==tick and checkpoint['growth_total']==cumulative_growth and checkpoint['outflows']==dict(cumulative_out),'typed checkpoint ledger')
                if tick==480:require(digest([raw,initial['globals']])==completion['final_state_hash'],'final state digest')
    require(set(records)==initial_ids|set(observed_births),'ordinary birth/cohort membership')
    for pid,c in records.items():
        require(c['first_positive_harvest_tick']==first_harvest.get(pid) and c['first_reproduction_tick']==(parent_times[pid][0] if parent_times.get(pid) else None),'cohort first functional event')
        require(c['children']==children.get(pid,[]),'cohort offspring')
        if pid not in initial_ids:
            tick,e=observed_births[pid];require(c['birth_tick']==tick and c['parents']==e['parents'] and c['birth_endowment']==e['endowment'],'birth record')
    return dict(ticks=len(rows),independent_accounting=True,governance_food=gov_food,governance_shifts=gov_shifts)

def check_summary(rows,cohorts,summary,initial):
    late=rows[-120:];born=[c for c in cohorts['records'] if not c['founder']];byid={c['pid']:c for c in cohorts['records']}
    joint=[c for c in born if c['first_positive_harvest_tick'] is not None and c['first_reproduction_tick'] is not None]
    later=[c['pid'] for c in joint if any(byid[k]['birth_tick']>c['first_positive_harvest_tick'] for k in c['children'])]
    require(summary['strict_later_parenthood_pids']==later,'strict subsequent parenthood')
    checks=dict(completed=len(rows)==480,invariants=all(r['invariants_pass'] for r in rows),actual_productive_and_reproductive=all(any(c['birth_group']==g for c in joint) for g in range(3)),population_90pct=all(min(r['population_by_site'])>=22 for r in late),replacement=all(sum(r['births_by_site'][g]-r['deaths_by_site'][g] for r in late)>=0 for g in range(3)),biomass_reserve=all(min(r['biomass'])>=400 for r in late),no_starvation=not any(n for r in rows for cause,n in r['death_causes'].items() if 'starvation' in cause),endpoint_edible_funded=all(rows[-1]['food'][g]>=initial['initial_food']['physical'][g] for g in range(3)),industrial_operational=all(r['next_tick_functioning']==[4,4,4] for r in rows),industrial_plans_accepted=all(sorted(e['group'] for e in r['circular_events'] if e['event']=='plan_committed')==[0,1,2] and not any(e['event']=='plan_rejected' for e in r['circular_events']) for r in rows),governance_funded=all(m['governance_funded'] for r in rows for m in r['headroom']),replacement_funded=all(m['full_replacement_funded'] for r in rows for m in r['headroom']),final_window_edible_nondepletion=all(sum(r['food'][g] for r in late[-24:])>=sum(r['food'][g] for r in late[:24]) for g in range(3)))
    require(summary['criteria']==checks and summary['pass_core_criteria']==all(checks.values()),'frozen gate reconciliation')
    for g,s in enumerate(summary['site']):
        require(s['population_min']==min(r['population_by_site'][g] for r in late),'site population minimum')
        require(s['replacement']==sum(r['births_by_site'][g]-r['deaths_by_site'][g] for r in late),'site replacement')
        require(s['strict_later_parenthood_pids']==[p for p in later if byid[p]['birth_group']==g],'site subsequent parenthood')
        for key in ('governance_coverage','liquid_funding_slack','selected_liquid_slack','requested_governance_plus_selected_industry_slack','realized_net_food'):
            values=sorted(F(r['headroom'][g][key]) for r in rows if r['headroom'][g][key] is not None)
            expected=None if not values else dict(minimum=values[0],p05=values[(len(values)+19)//20-1],median=values[(len(values)+1)//2-1])
            actual=None if s[key] is None else {k:F(v) for k,v in s[key].items()}
            require(actual==expected,'site quantile '+key)
    require(len(summary['rolling24_final120'])==97,'rolling window count')
    for start,window in zip(range(len(rows)-120,len(rows)-23),summary['rolling24_final120']):
        part=rows[start:start+24];prev=rows[start-1]
        require((window['start'],window['end'])==(part[0]['tick'],part[-1]['tick']),'window placement')
        for key in ('food','biomass'):
            require(window[key+'_delta']==[part[-1][key][g]-prev[key][g] for g in range(3)],'rolling stock delta')
            require(window[key+'_min']==[min(r[key][g] for r in part) for g in range(3)],'rolling stock minimum')
    def vector(resource):return {**{k:F(v) for k,v in resource['stocks'].items()},'embodied':F(resource['material']['embodied']),**{k:F(v) for k,v in resource['energy'].items()}}
    for start,window in zip(range(len(rows)-120,len(rows)-23),summary['rolling24_final120']):
        for g in range(3):
            vectors=[vector(r['resources'][g]) for r in rows[start:start+24]];before=vector(rows[start-1]['resources'][g])
            require({k:F(v) for k,v in window['resource_delta'][g].items()}=={k:v-before[k] for k,v in vectors[-1].items()},'rolling resource delta')
            require({k:F(v) for k,v in window['resource_min'][g].items()}=={k:min(v[k] for v in vectors) for k in before},'rolling resource minima')
    for key in ('births','deaths'):require(summary['total_'+key]==sum(r[key] for r in rows),'total '+key)
    require(summary['care_totals']==dict(sum((Counter(r['care']) for r in rows),Counter())),'care totals')
    return checks

def audit_cell(path):
    path=Path(path);initial=read(path/'initial.json.gz');cell=read(path/'attempt.json')['cell'];completion=read(path/'completion.json')
    with gzip.open(path/'ticks.jsonl.gz','rt') as f:rows=[json.loads(line) for line in f]
    cohorts=read(path/'cohorts.json.gz');summary=read(path/'summary.json')
    require(completion['status']=='complete' and completion['ticks']==480 and len(rows)==480,'completion')
    require(digest(summary)==completion['summary_hash'],'summary digest')
    require(not (path/'failure.json').exists(),'quarantine is not gate evidence')
    result=audit_rows(cell,initial,rows,cohorts,path,completion)
    result['criteria']=check_summary(rows,cohorts,summary,initial);result['cell']=cell;return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cell_directory');p.add_argument('--output');a=p.parse_args();result=audit_cell(a.cell_directory)
    encoded=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if a.output:Path(a.output).write_text(encoded)
    print(encoded)
