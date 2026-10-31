"""Independent retained-artifact reconciliation, deliberately not importing runner/model.

Run only on completed frozen cells; --cell permits incremental completed-cell checks.
This is not an independent stochastic replicate or substitute for full panel review.
"""
import argparse,gzip,hashlib,json
from fractions import Fraction as F
from collections import Counter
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
    shard=read(path);require(shard['schema']=='resource-initial-shard/v1','initial shard schema')
    require(len(shard['entries'])<=16,'oversized initial shard')
    return shard

def load_initial(entry,directory):
    if 'initial' in entry:return entry['initial']
    ref=entry['initial_ref'];shard=verified_shard(str(directory/ref['path']),ref['sha256'])
    record=shard['entries'][ref['index']];require(record['cell_id']==entry['cell']['id'],'initial shard cell')
    initial=record['initial']
    require(digest(initial)==ref['initial_hash'],'initial object digest')
    require(digest(initial['globals'])==ref['globals_hash'],'initial globals digest')
    require(digest([initial['state'],initial['globals']])==ref['state_hash']==initial['state_hash'],'initial state digest')
    for key in ('config','technology','allocation','initial_food'):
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
def audit_cell(entry,destination):
    cell=entry['cell'];path=destination/cell['id'];done=read(path/'completion.json')
    require(done['status']=='complete' and done['ticks']==480,'incomplete cell')
    initial=read(path/'initial.json.gz');require(initial==entry['initial'],'initial freeze mismatch')
    state=simple(initial['state']);people=state['people'];initial_ids=set(people)
    initial_food=[sum(p['food'] for p in people.values() if p['group']==i)+state['societies'][i]['bank'] for i in range(3)]
    require(initial['initial_food']['physical']==initial_food,'initial physical food attribution')
    initial_inventory=state['initial_inventory'];inventory=initial_inventory
    cumulative_growth=0;cumulative_outflows=Counter()
    previous_population=[24]*3;used=[F(0)]*3;ids=set(initial_ids)
    with gzip.open(path/'ticks.jsonl.gz','rt') as f:rows=[json.loads(line) for line in f]
    require(len(rows)==480,'row count')
    cohorts=read(path/'cohorts.json.gz')['records'];cohort_ids={c['pid'] for c in cohorts}
    for tick,row in enumerate(rows,1):
        require(row['tick']==tick,'nonconsecutive ticks')
        events=row['reproductive_events'];ce=row['circular_events']
        births=[e for e in events if e['event']=='birth']
        require(row['births']==len(births),'birth count')
        expected_deaths=Counter(c['death_cause'] for c in cohorts if c['death_tick']==tick)
        require(dict(expected_deaths)==row['death_causes'] and sum(expected_deaths.values())==row['deaths'],'cohort death reconciliation')
        for e in births:
            require(e['pid'] not in ids and all(p in ids for p in e['parents']),'nonordinary/duplicate person')
            require(e['cost']==4 and e['endowment']==0,'birth cost')
            ids.add(e['pid'])
        require(row['outflows']['reproduction']==4*len(births),'birth food outflow')
        growth=sum(e['amount'] for e in events if e['event']=='regrowth')
        require(growth==row['growth'],'unnamed growth')
        for gi in range(3):
            require(row['immediately_available_food'][gi]==row['private_food'][gi]+row['banks'][gi],'available food')
            require(row['food'][gi]==row['immediately_available_food'][gi]+row['owned_escrow'][gi]+row['nonliving_personal_food'][gi],'physical food attribution')
            require(row['owned_escrow'][gi]>=0 and row['nonliving_personal_food'][gi]>=0,'negative food compartment')
        current=sum(row['food'])+sum(row['biomass'])
        require(current-inventory+sum(row['outflows'].values())==growth,'food/biomass reconciliation')
        inventory=current;cumulative_growth+=growth;cumulative_outflows.update(row['outflows'])
        if tick%24==0:
            report=read(path/f'reports/{tick:03}.json.gz')
            require(report['ledger']['initial']==initial_inventory and report['ledger']['remaining']==current,'full report inventory')
            require(report['ledger']['renewable_input']==cumulative_growth and report['ledger']['outflows']==dict(cumulative_outflows),'full report flows')
            require(report['circular_resources']==row['resources'] and report['final_population']==row['population'],'full report resources/population')
            if cell['seed']==1:
                checkpoint=read(path/f'replays/{tick:03}.json.gz');checkpoint_state=simple(checkpoint)
                require(checkpoint_state['tick']==tick,'checkpoint tick')
                require(checkpoint_state['growth_total']==cumulative_growth,'checkpoint growth')
                require(checkpoint_state['outflows']==dict(cumulative_outflows),'checkpoint outflows')
                if tick==480:require(digest([checkpoint,initial['globals']])==done['final_state_hash'],'final state digest')
        require(sum(row['population_by_site'])==row['population'],'site population')
        for gi in range(3):
            require(row['population_by_site'][gi]-previous_population[gi]==row['births_by_site'][gi]-row['deaths_by_site'][gi],'site demography')
        previous_population=row['population_by_site']
        commits=[e for e in ce if e['event']=='plan_committed'];rejects=[e for e in ce if e['event']=='plan_rejected']
        require((len(commits)==3 and not rejects) or (not commits and len(rejects)==1),'atomic disposition')
        reserved=[]
        if commits:
            for site in row['control_plan']['sites']:
                reserved+=list(map(int,site['care']))+site['industry']
        require(len(reserved)==len(set(reserved)),'duplicate workers')
        harvest=[e['pid'] for e in events if e['event']=='harvest']
        require(len(harvest)==len(set(harvest)) and not set(harvest).intersection(reserved),'harvest overlap')
        require(row['outflows']['circular_process']==sum(e['food'] for e in commits),'industry food')
        for gi,s in enumerate(row['resources']):
            mass=sum(F(v) for v in s['stocks'].values())+sum(F(e['mass']) for e in s['equipment'])
            require(mass==F(s['material']['initial'])==6,'material conservation')
            e={k:F(v) for k,v in s['energy'].items()}
            require(e['initial_energy']+e['cumulative_delivered']==sum(e[k] for k in ('storage','available_energy','cumulative_used','cumulative_spill')),'electricity conservation')
            require(e['cumulative_delivered']==tick*({'energy1':1,'energy3':3}.get(cell['variant'],2)),'energy boundary')
            require(e['heat_rejected']==e['cumulative_used'],'heat accounting')
            require(e['cumulative_used']-used[gi]==sum(F(e['energy']) for e in commits if e['group']==gi),'paid energy')
            used[gi]=e['cumulative_used']
            require(row['next_tick_functioning'][gi]==sum(q['built']<tick+1<=q['expires'] for q in s['equipment']),'capacity reporting')
    require(ids==cohort_ids,'cohort/person provenance')
    summary=read(path/'summary.json');require(digest(summary)==done['summary_hash'],'summary digest')
    require(len(summary['rolling24_final120'])==97,'rolling windows count')
    late=rows[360:];born=[c for c in cohorts if not c['founder']]
    criteria=dict(completed=True,invariants=all(r['invariants_pass'] for r in rows),
        actual_productive_and_reproductive=any(c['first_positive_harvest_tick'] is not None and c['first_reproduction_tick'] is not None for c in born),
        population_90pct=all(r['population']>=65 for r in late),
        replacement=sum(r['births'] for r in late)>=sum(r['deaths'] for r in late),
        biomass_reserve=all(b>=400 for r in late for b in r['biomass']),
        no_post_startup_starvation=not any(c['death_tick'] is not None and c['death_tick']>=25 and 'starvation' in c['death_cause'] for c in cohorts),
        endpoint_edible_funded=all(rows[-1]['food'][i]>=initial_food[i] for i in range(3)),
        industrial_operational=all(all(n==4 for n in r['next_tick_functioning']) for r in rows),
        industrial_plans_accepted=all(sorted(e['group'] for e in r['circular_events'] if e['event']=='plan_committed')==[0,1,2] and not any(e['event']=='plan_rejected' for e in r['circular_events']) for r in rows))
    require(criteria==summary['criteria'],'independent gate criteria mismatch')
    require(all(criteria.values())==summary['pass_core_criteria'],'gate conjunction')
    for gi,site in enumerate(summary['site']):
        require(site['population_min']==min(r['population_by_site'][gi] for r in late),'site min population')
        require(site['replacement']==sum(r['births_by_site'][gi]-r['deaths_by_site'][gi] for r in late),'site replacement')
    for i,window in enumerate(summary['final_five_windows']):
        part=late[i*24:i*24+24]
        require(F(window['food_mean'])==F(sum(sum(r['food']) for r in part),24),'window food mean')
        require(F(window['biomass_mean'])==F(sum(sum(r['biomass']) for r in part),24),'window biomass mean')
    for got,start in zip(summary['rolling24_final120'],range(360,457)):
        part=rows[start:start+24];previous=rows[start-1]
        require(got['start']==start+1 and got['end']==start+24,'rolling position')
        for key in ('food','biomass'):
            require(got[key+'_delta']==[part[-1][key][i]-previous[key][i] for i in range(3)],'rolling stock delta')
            require(got[key+'_min']==[min(r[key][i] for r in part) for i in range(3)],'rolling stock min')
    return dict(id=cell['id'],ticks=480,independent_ledgers=True,initial_edible_by_site=initial_food,summary_criteria=summary['criteria'])
def main():
    p=argparse.ArgumentParser();p.add_argument('freeze');p.add_argument('destination');p.add_argument('--cell');p.add_argument('--output',required=True);a=p.parse_args()
    m=read(a.freeze);h=m.pop('freeze_hash');require(digest(m)==h,'freeze hash')
    root=Path(__file__).resolve().parents[2]
    for name,expected in m['sources'].items():
        require(hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,'frozen source changed: '+name)
    if 'representation' in m:
        rep=m['representation'];require(hashlib.sha256((Path(a.freeze).parent/rep['parity_file']).read_bytes()).hexdigest()==rep['parity_sha256'],'representation parity artifact hash')
    results=[]
    for e in m['cells']:
        if a.cell and e['cell']['id']!=a.cell:continue
        loaded=dict(e);loaded['initial']=load_initial(e,Path(a.freeze).parent)
        results.append(audit_cell(loaded,Path(a.destination)))
    require(results,'no matching cells')
    Path(a.output).write_text(json.dumps(dict(freeze_hash=h,cells_checked=len(results),ticks_checked=sum(r['ticks'] for r in results),results=results),indent=2)+'\n')
if __name__=='__main__':main()
