"""Bounded seed0 neutral substrate controls, never a political branch runner."""
from collections import Counter
from pathlib import Path
import hashlib
import json
from institutional_lab.circular_recruitment import exact_json
from institutional_lab.recruitment_ecology import CohortTracker
import gzip
from validation.v17_mechanisms.common_fixture import make_world


def run_control(ceiling=72, exit_enabled=False, ticks=120, probability=1):
    if type(ticks) is not int or not 1<=ticks<=120:
        raise ValueError('root-authorized neutral development is bounded to120 ticks')
    w,initial=make_world(seed=0,probability=probability,ceiling=ceiling,exit_enabled=exit_enabled,horizon=ticks)
    tracker=CohortTracker(w)
    rows=[]
    for _ in range(ticks):
        tracker.step(w);w.check()
        rows.append(dict(tick=w.tick,population=len(w.living()),
            population_by_site=[len(w.living(group=i)) for i in range(3)],
            biomass=[g['biomass'] for g in w.groups],banks=[s['bank'] for s in w.societies],
            private_food=sum(p.food for p in w.people.values()),
            food_escrow=sum(sum(x.values()) for x in w.claim_escrow),
            physical_inventory=w.inventory(),growth_total=w.growth_total,
            outflows=dict(w.outflows),physical_surplus_allowance=list(w.operating_budgets),
            households_by_size=dict(Counter(len(h) for i in range(3) for h in w.households(i)))))
    events=w.mechanism_events
    cohorts=tracker.report()
    born=[r for r in cohorts['records'] if not r['founder']]
    summary=dict(scope='seed0 neutral development only; identical rebate0/honest policy in all jurisdictions',
        ticks=w.tick,probability=probability,population=len(w.living()),
        minimum_population=min(r['population'] for r in rows),
        born_matured=sum(r['mature_tick'] is not None for r in born),
        born_positive_harvest=sum(r['first_positive_harvest_tick'] is not None for r in born),
        born_reproduced=sum(r['first_reproduction_tick'] is not None for r in born),
        death_causes=dict(Counter(r['death_cause'] for r in cohorts['records'] if r['death_tick'] is not None)),population_by_site=rows[-1]['population_by_site'],
        births=w.reproductive_metrics['births'],deaths=w.reproductive_metrics['deaths'],
        funded_governance_site_ticks=sum(e['event']=='governance_committed' for e in w.circular_events),
        requested_governance_site_ticks=3*ticks,
        governance_omissions=dict(Counter(s['governance_omission'] for p in w.control_plans for s in p['sites'] if s['governance_omission'])),
        industry_omitted_site_ticks=sum(s['selected'] is None for p in w.control_plans for s in p['sites']),
        unmet_replacement_site_ticks=sum(s['unmet_replacement'] for p in w.control_plans for s in p['sites']),
        rejected_submitted_plans=dict(Counter(e['reason'] for e in w.circular_events if e['event']=='plan_rejected')),
        uncovered_child_ticks=sum(len(s['uncovered_children']) for p in w.control_plans for s in p['sites']),
        settlements=sum(e['event']=='residual_settlement' for e in events),
        successful_migrations=sum(e['event']=='migration_committed' for e in events),
        moved_people=sum(len(e['household']) for e in events if e['event']=='migration_committed'),
        moving_food=w.outflows['migration'],
        rejected_migrations=dict(Counter(e['reason'] for e in events if e['event']=='migration_rejected')),
        discretionary_allocations=sum(e.get('budget_allocated',0) for e in events if e['event']=='residual_settlement'),
        final_signed_allowance=list(w.operating_budgets),
        final_food_escrow=rows[-1]['food_escrow'],
        final_private_food=rows[-1]['private_food'],final_banks=rows[-1]['banks'],
        final_biomass=rows[-1]['biomass'],exact_ledger_and_person_receipts=True)
    return exact_json(dict(seed=0,initial=initial,summary=summary,rows=rows,cohorts=cohorts,control_plans=w.control_plans,final_report=w.report()))


if __name__=='__main__':
    directory=Path(__file__).parent/'development_results_120tick'
    directory.mkdir(exist_ok=True)
    sources={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [
        Path('institutional_lab/institutional_mechanisms.py'),Path('institutional_lab/claims_finance.py'),
        Path('institutional_lab/household_migration.py'),Path('validation/v17_mechanisms/common_fixture.py')]}
    summaries={}
    for probability in (1,.65):
        for name,ceiling,exit_enabled in [('closed_capped',72,False),('open_capped',72,True),('closed_natural',None,False)]:
            key=name+('_p1' if probability==1 else '_p065')
            print('START',key,flush=True)
            result=run_control(ceiling,exit_enabled,120,probability)
            result['source_hashes']=sources
            with gzip.open(directory/(key+'.json.gz'),'wt',encoding='utf-8') as stream:
                json.dump(result,stream,indent=2)
            summaries[key]=result['summary']
            (directory/'summaries.json').write_text(json.dumps(summaries,indent=2)+'\n')
            print(key,json.dumps(result['summary'],sort_keys=True),flush=True)
