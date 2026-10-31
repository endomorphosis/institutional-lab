"""Bounded seed0 neutral substrate controls, never a political branch runner."""
from collections import Counter
from pathlib import Path
import hashlib
import json
from institutional_lab.circular_recruitment import exact_json
from validation.v17_mechanisms.common_fixture import make_world


def run_control(ceiling=72, exit_enabled=False, ticks=12):
    if type(ticks) is not int or not 1<=ticks<=12:
        raise ValueError('neutral development is bounded to twelve ticks')
    w,initial=make_world(seed=0,ceiling=ceiling,exit_enabled=exit_enabled,horizon=ticks)
    rows=[]
    for _ in range(ticks):
        w.step();w.check()
        rows.append(dict(tick=w.tick,population=len(w.living()),
            population_by_site=[len(w.living(group=i)) for i in range(3)],
            biomass=[g['biomass'] for g in w.groups],banks=[s['bank'] for s in w.societies],
            private_food=sum(p.food for p in w.people.values()),
            food_escrow=sum(sum(x.values()) for x in w.claim_escrow),
            physical_inventory=w.inventory(),growth_total=w.growth_total,
            outflows=dict(w.outflows),physical_surplus_allowance=list(w.operating_budgets),
            households_by_size=dict(Counter(len(h) for i in range(3) for h in w.households(i)))))
    events=w.mechanism_events
    summary=dict(scope='seed0 neutral development only; identical rebate0/honest policy in all jurisdictions',
        ticks=w.tick,population=len(w.living()),population_by_site=rows[-1]['population_by_site'],
        births=w.reproductive_metrics['births'],deaths=w.reproductive_metrics['deaths'],
        funded_governance_site_ticks=sum(e['event']=='governance_committed' for e in w.circular_events),
        settlements=sum(e['event']=='residual_settlement' for e in events),
        successful_migrations=sum(e['event']=='migration_committed' for e in events),
        moved_people=sum(len(e['household']) for e in events if e['event']=='migration_committed'),
        moving_food=w.outflows['migration'],
        rejected_migrations=dict(Counter(e['reason'] for e in events if e['event']=='migration_rejected')),
        discretionary_allocations=sum(e.get('budget_allocated',0) for e in events if e['event']=='residual_settlement'),
        final_signed_allowance=list(w.operating_budgets),
        final_food_escrow=rows[-1]['food_escrow'],exact_ledger_and_person_receipts=True)
    return exact_json(dict(seed=0,initial=initial,summary=summary,rows=rows,final_report=w.report()))


if __name__=='__main__':
    directory=Path(__file__).parent/'development_results'
    directory.mkdir(exist_ok=True)
    for name,ceiling,exit_enabled in [('closed_capped',72,False),('closed_natural',None,False),('open_capped',72,True)]:
        result=run_control(ceiling,exit_enabled)
        (directory/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
        print(name,json.dumps(result['summary'],sort_keys=True),flush=True)
