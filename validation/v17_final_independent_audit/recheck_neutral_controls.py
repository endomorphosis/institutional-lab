"""Independent replay of ONLY three already-declared seed0 neutral controls."""
import json
from pathlib import Path
from validation.v17_mechanisms.common_fixture import make_world

def require(condition,message):
    if not condition:raise RuntimeError(message)

def run(name,ceiling,exit_enabled):
    w,_=make_world(seed=0,ceiling=ceiling,exit_enabled=exit_enabled,horizon=12)
    retained=json.loads((Path(__file__).resolve().parents[2]/'history/frozen/institutional_lab_v17/validation/v17_mechanisms/development_results'/f'{name}.json').read_text())
    for tick in range(1,13):
        oldfood={pid:p.food for pid,p in w.people.items()};inv=w.inventory();growth=w.growth_total;out=sum(w.outflows.values())
        w.step()
        require(w.inventory()-inv+sum(w.outflows.values())-out==w.growth_total-growth,'global food')
        gross=sum(e['amount'] for e in w.reproductive_events if e['event']=='harvest')
        allocations=sum(e['budget_allocated'] for e in w.mechanism_events if e['event']=='residual_settlement')
        require(sum(w.operating_budgets)==gross-sum(w.outflows.values())-allocations,'signed surplus')
        for pid,p in w.people.items():
            delta=sum(f['credit']-f['debit'] for f in w._personal_flows if f['tick']==tick and f['pid']==pid)
            require(oldfood.get(pid,0)+delta==p.food,'individual receipts')
        row=retained['rows'][tick-1]
        require(row['population']==len(w.living()),'retained population')
        require(row['banks']==[s['bank'] for s in w.societies],'retained bank')
        require(row['private_food']==sum(p.food for p in w.people.values()),'retained private food')
        require(row['physical_surplus_allowance']==list(w.operating_budgets),'retained signed allowance')
        require(row['biomass']==[g['biomass'] for g in w.groups],'retained biomass')
    moves=[e for e in w.mechanism_events if e['event']=='migration_committed']
    return dict(name=name,ticks=12,all_individual_global_surplus_ledgers=True,retained_rows_match=True,population=len(w.living()),births=w.reproductive_metrics['births'],deaths=w.reproductive_metrics['deaths'],moves=len(moves),move_household_sizes=[len(e['household']) for e in moves],moving_food=w.outflows['migration'],final_signed_allowance=w.operating_budgets)
if __name__=='__main__':print(json.dumps([run('closed_capped',72,False),run('closed_natural',None,False),run('open_capped',72,True)],indent=2))
