"""Read-only observer replay; no engine writes, mutations, RNG calls, or padded tails."""
import sys,json,gzip,statistics,collections,concurrent.futures,argparse
from pathlib import Path
ANALYSIS_DIR=Path(__file__).resolve().parent
PROJECT_ROOT=ANALYSIS_DIR.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(PROJECT_ROOT))
from institutional_lab import full_stress_experiments as f

def run(old):
    snaps=[];original=f.snapshot
    def observe(w,deaths=0):
        result=original(w,deaths)
        people=w.living(); food=sorted(p.food for p in people); n=len(food)
        hunger2=[p for p in people if p.hunger>=2]
        snaps.append(dict(tick=w.tick,population=n,personal_food=sum(food),bank_food=sum(s['bank'] for s in w.societies),total_food=result['total_food_inventory'],biomass=sum(result['biomass']),minerals=sum(w.minerals),hunger2=len(hunger2),hunger2_food=sum(p.food for p in hunger2),hungry_food_short=sum(p.hunger>=2 and p.food<2 for p in people),hunger2_with_others_surplus=sum(p.hunger>=2 and p.food<2 and sum(max(0,q.food-2) for q in people if q.society==p.society and q.pid!=p.pid)+w.societies[p.society]['bank']>=2-p.food for p in people),top20_food_share=sum(food[-max(1,(n+4)//5):])/sum(food) if sum(food) else None,food_gini=sum((2*i-n-1)*x for i,x in enumerate(food,1))/(n*sum(food)) if n and sum(food) else None))
        return result
    f.snapshot=observe
    row,report,state,cohort=f.run_world((old['cell'],old['seed']),True)
    f.snapshot=original
    assert f.canonical(row)==f.canonical(old),(old['condition_id'],old['seed'],'row parity')
    records=cohort['records']; causes=collections.Counter(p['death_cause'] for p in records)
    return dict(condition_id=old['condition_id'],seed=old['seed'],environment=old['cell']['environment'],exact_row_report_state_cohort_parity=True,deaths_by_cause=dict(causes),births=len([p for p in records if not p['founder']]),born_worked=sum(not p['founder'] and p['first_work_capable_tick'] is not None for p in records),born_reproduced=sum(not p['founder'] and p['first_reproduction_tick'] is not None for p in records),observations=snaps)

def dist(xs):return dict(min=min(xs),median=statistics.median(xs),max=max(xs),mean=statistics.mean(xs),total=sum(xs))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=ANALYSIS_DIR)
    args=parser.parse_args()
    output=args.output_dir.resolve();output.mkdir(parents=True,exist_ok=True)
    rows=[json.loads(line) for path in sorted((PROJECT_ROOT/'validation'/'v13_full_stress').glob('raw_part*.jsonl.gz')) for line in gzip.open(path,'rt')]
    base={}
    for env in ['abundant','constrained','scarce','all']:
        rr=[r for r in rows if env=='all' or r['cell']['environment']==env]
        base[env]=dict(worlds=len(rr),extinction_tick=dist([r['actual_ticks'] for r in rr]),final_biomass=dist([sum(r['history'][-1]['biomass']) for r in rr]),final_food=dist([r['history'][-1]['total_food_inventory'] for r in rr]),final_minerals=dist([r['observed']['mineral_ledger']['remaining'] for r in rr]),retired_material=dist([r['observed']['mineral_ledger']['retired'] for r in rr]),active_capital=dist([r['observed']['mineral_ledger']['active_capital'] for r in rr]),worlds_zero_minerals=sum(r['observed']['mineral_ledger']['remaining']==0 for r in rr),worlds_zero_biomass=sum(sum(r['history'][-1]['biomass'])==0 for r in rr),zero_biomass_groups=sum(x==0 for r in rr for x in r['history'][-1]['biomass']),initial_minerals_total=sum(r['observed']['mineral_ledger']['initial'] for r in rr),outflows=dict(sum((collections.Counter(r['ledger']['outflows']) for r in rr),collections.Counter())),births=sum(r['births'] for r in rr),matured=sum(r['cohort_summary']['mature_survivors'] for r in rr))
    with open(output/'retained_stock_summary.json','w') as out:json.dump(base,out,indent=2)
    print(json.dumps(base),flush=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool,gzip.open(output/'observer_replays.jsonl.gz','wt') as out:
        for i,result in enumerate(pool.map(run,rows),1):
            out.write(json.dumps(result)+'\n')
            if i%48==0:print('replayed',i,flush=True)
    print('all 432 exact parity',flush=True)
