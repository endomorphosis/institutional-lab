"""Frozen bounded v0.12 reserve/lifecycle mechanism experiment; no invasions."""
from __future__ import annotations
from collections import Counter
from copy import deepcopy
from dataclasses import asdict
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from statistics import mean
import argparse
import gzip
import hashlib
import json
import platform
import tarfile

from .reproductive_ecology import ReproductiveWorld
from .recruitment_ecology import RecruitmentConfig, RecruitmentWorld, CohortTracker
from .multilevel import REGIMES
from .viability_baselines import snapshot
from .viable_invasion_experiments import (canonical,digest,state_digest,_state_value,config_for,
    strategy_vector,_packed,_run_jobs,_write,validate_rows)

SCHEMA='institutional-lab/recruitment/v1'
SEEDS=tuple(range(12000,12008))
HORIZON=120
ENVIRONMENTS=('abundant','constrained','scarce')
STRATEGIES=('00','01','10','11')


def design():
    return [dict(panel='recruitment',environment=e,resident=r,bond_reserve_food=b,maturity=m,
                 profile_id='low_friction_bond0_age24',
                 condition_id=f'{e}/{r}/reserve{b}/maturity{m}')
            for e,r,b,m in product(ENVIRONMENTS,STRATEGIES,(2,0),(2,4))]


def config(cell):
    values=asdict(config_for(cell['environment'],cell['profile_id'],HORIZON))
    values.update(maturity=cell['maturity'],bond_reserve_food=cell['bond_reserve_food'])
    return RecruitmentConfig(**values)


def run_world(job,full=False):
    cell,seed=job
    world=RecruitmentWorld(seed,config(cell),regimes=REGIMES,
        reproductive_trait_override=strategy_vector(cell['resident']))
    tracker=CohortTracker(world)
    initial_people=[dict(pid=p.pid,age=p.age,adult=p.age>=world.config.maturity,
        remaining_to_maximum_age=max(0,world.config.maximum_age-p.age),
        food=p.food,society=p.society) for p in world.living()]
    deaths=[0,0,0];history=[snapshot(world,0)]
    for _ in range(HORIZON):
        adults={p.pid:p.society for p in world.living(adult=True)}
        tracker.step(world)
        for pid,site in adults.items():
            if not world.people[pid].alive:deaths[site]+=1
        history.append(snapshot(world,sum(deaths)))
    row=_packed(world,cell,seed,0,history)
    # The inherited packer's seed-based detailed subset is not this protocol's rule.
    row.pop('audit',None)
    cohort=tracker.report()
    cohort['summary']=summarize_cohorts(cohort)
    row.update(initial_people=initial_people,cohorts=cohort,cohort_report_sha256=digest(cohort))
    if full:return row,world.report(),_state_value(vars(world))
    return row


def summarize_cohorts(cohort):
    """Birth denominators and maturity-conditioned follow-up are never mixed.

    Horizon-complete rates use all births whose target tick is <= horizon,
    including deaths before maturity. Death is competing, never censoring.
    """
    tick=cohort['tick']; maturity=cohort['maturity']
    births=[r for r in cohort['records'] if not r['founder']]
    def alive_at(r,t):return r['death_tick'] is None or r['death_tick']>t
    result=dict(births=len(births),alive_offspring=sum(r['alive'] for r in births),
        mature_survivors=sum(r['mature_tick'] is not None for r in births),
        adult_person_ticks=sum(r['adult_ticks_survived'] for r in births),
        work_capable_person_ticks=sum(r['work_capable_ticks'] for r in births),
        positive_harvest_person_ticks=sum(r['positive_harvest_ticks'] for r in births),
        net_food_producing_person_ticks=sum(r.get('net_food_producing_ticks',0) for r in births),
        adequately_fed_adult_person_ticks=sum(r.get('adequately_fed_adult_ticks',0) for r in births),
        care_received=sum(r['care_received'] for r in births),
        birth_endowment=sum(r['birth_endowment'] or 0 for r in births),
        inherited_copies={locus:sum(r['inherited_copies'][locus] for r in births)
                          for locus in cohort['totals']['inherited_copies']})
    for endpoint in ('first_work_capable_tick','first_survived_adult_tick','first_reproduction_tick'):
        result[endpoint]=dict(observed=sum(r[endpoint] is not None for r in births),
            competing_death=sum(r[endpoint] is None and not r['alive'] for r in births),
            right_censored=sum(r[endpoint] is None and r['alive'] for r in births),
            birth_to_event_or_exit_person_ticks=sum(min(x for x in (r[endpoint],r['death_tick'],tick) if x is not None)-r['birth_tick'] for r in births))
    for delta in (1,3,6):
        eligible=[r for r in births if r['birth_tick']+maturity+delta<=tick]
        survived=sum(alive_at(r,r['birth_tick']+maturity+delta) for r in eligible)
        matured=[r for r in births if r['mature_tick'] is not None]
        exposed=[r for r in matured if r['mature_tick']+delta<=tick]
        conditional=sum(alive_at(r,r['mature_tick']+delta) for r in exposed)
        result['birth_age_maturity_plus'+str(delta)]=dict(horizon_complete_births=len(eligible),
            alive=survived,dead=len(eligible)-survived,
            horizon_incomplete_births=len(births)-len(eligible),
            survival_fraction=survived/len(eligible) if eligible else None)
        result['conditional_maturity_plus'+str(delta)]=dict(mature_survivors=len(matured),
            horizon_complete_matured=len(exposed),alive=conditional,dead=len(exposed)-conditional,
            horizon_incomplete_matured=len(matured)-len(exposed),
            survival_fraction=conditional/len(exposed) if exposed else None)
    return result


def provenance():
    root=Path(__file__).resolve().parents[1]
    names=sorted(str(p.relative_to(root)) for p in (root/'institutional_lab').glob('*.py'))
    names+=sorted(str(p.relative_to(root)) for p in (root/'tests').glob('*recruitment*.py'))
    names+=['docs/RECRUITMENT_EXPERIMENTS.md','docs/RECRUITMENT_INFERENCE_LIMITS.md','docs/RECRUITMENT_MODEL.md',
        'validation/v12_diagnostics/recruitment_independent_tests.txt',
        'validation/v12_diagnostics/recruitment_primary_tests.txt',
        'validation/v12_diagnostics/recruitment_independent_review.md',
        'validation/v12_diagnostics/diagnose_demography.py',
        'validation/v12_diagnostics/DEMOGRAPHIC_BOTTLENECK_MEMO.md',
        'validation/v12_diagnostics/demography_evidence.json',
        'docs/RECRUITMENT_FORMALIZATION.md',
        'lean/RecruitmentAccounting.lean','lean/RecruitmentAccountingAudit.lean',
        'lean/RecruitmentAccountingRegression.lean',
        'validation/v12-recruitment-formalization-manifest.json',
        'validation/v12-lean-recruitment.log','validation/v12-recruitment-semantic-tests.log']
    hashes={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in names}
    return dict(files_sha256=hashes,combined_sha256=digest(hashes))


def _flatten_numbers(value,prefix=''):
    out={}
    if isinstance(value,dict):
        for k,v in value.items():out.update(_flatten_numbers(v,prefix+'.'+str(k) if prefix else str(k)))
    elif type(value) in (int,float,bool):out[prefix]=float(value)
    return out


def metrics(row):
    # Fixed engine metrics plus numeric aggregate observer outcomes. Person/cohort
    # lists are deliberately not flattened into independent experimental units.
    result={k:float(v) for k,v in row['metrics'].items() if type(v) in (int,float,bool)}
    result['gate_pass']=int(row['gate']['passed'])
    result.update({'cohort.'+k:v for k,v in _flatten_numbers(row['cohorts']['summary']).items()})
    result.update({'reproductive.'+k:v for k,v in _flatten_numbers(row['reproductive_metrics']).items()})
    return result


def summarize(rows):
    expected={(c['condition_id'],s) for c in design() for s in SEEDS}
    index={(r['condition_id'],r['seed']):r for r in rows}
    if len(index)!=len(rows) or set(index)!=expected:raise RuntimeError('incomplete/duplicate fixed design')
    cells=[]
    for cell in design():
        rr=[index[cell['condition_id'],s] for s in SEEDS]
        mm=[metrics(r) for r in rr];keys=set.intersection(*(set(m) for m in mm))
        cells.append(dict(**cell,worlds=len(rr),gate_passes=sum(r['gate']['passed'] for r in rr),
            gate_failures=dict(Counter(x for r in rr for x in r['gate']['failure_reasons'])),
            means={k:mean(m[k] for m in mm) for k in sorted(keys)},
            by_seed=[dict(seed=r['seed'],metrics=metrics(r)) for r in rr]))
    lookup={(r['environment'],r['resident'],r['cell']['bond_reserve_food'],r['cell']['maturity'],r['seed']):metrics(r) for r in rows}
    contrasts=[]
    def contrast(label,e,r,terms,extra=None):
        pairs=[[lookup[e,rr,b,m,s] for rr,b,m,weight in terms] for s in SEEDS]
        keys=set.intersection(*(set(v) for pp in pairs for v in pp))
        deltas={k:[sum(weight*pp[i][k] for i,(*_,weight) in enumerate(terms)) for pp in pairs] for k in sorted(keys)}
        contrasts.append(dict(kind=label,environment=e,resident=r,**(extra or {}),
            seed_order=SEEDS,metrics={k:dict(seed_differences=d,mean_difference=mean(d)) for k,d in deltas.items()}))
    for e,r in product(ENVIRONMENTS,STRATEGIES):
        for m in (2,4):contrast('reserve0_minus2',e,r,[(r,0,m,1),(r,2,m,-1)],dict(maturity=m))
        for b in (2,0):contrast('maturity4_minus2',e,r,[(r,b,4,1),(r,b,2,-1)],dict(bond_reserve_food=b))
        contrast('reserve_by_maturity_interaction',e,r,[(r,0,4,1),(r,2,4,-1),(r,0,2,-1),(r,2,2,1)])
    for e,b,m in product(ENVIRONMENTS,(2,0),(2,4)):
        for f in '01':contrast('investment1_minus0',e,f+'*',[(f+'1',b,m,1),(f+'0',b,m,-1)],dict(bond_reserve_food=b,maturity=m))
        for i in '01':contrast('fertility1_minus0',e,'*'+i,[('1'+i,b,m,1),('0'+i,b,m,-1)],dict(bond_reserve_food=b,maturity=m))
    return dict(schema=SCHEMA,accounting=validate_rows(rows),cells=cells,contrasts=contrasts,
        world_count=len(rows),political_invasion_worlds=0,
        inference='Synthetic matched-seed model contrasts; no parameter ranking, human causation, stationary viability or ESS.')


def legacy_check(cell,seed):
    control={**cell,'bond_reserve_food':2,'maturity':2}
    row,report,state=run_world((control,seed),True)
    legacy=ReproductiveWorld(seed,config_for(cell['environment'],cell['profile_id'],HORIZON),REGIMES,
        reproductive_trait_override=strategy_vector(cell['resident']))
    for _ in range(HORIZON):legacy.step()
    actual=deepcopy(report);actual['config'].pop('bond_reserve_food')
    expected=legacy.report()
    if canonical(actual)!=canonical(expected):raise RuntimeError('legacy engine boundary mismatch')
    state['config'].pop('bond_reserve_food')
    legacy_state=_state_value(vars(legacy))
    if canonical(state)!=canonical(legacy_state):raise RuntimeError('legacy complete state/RNG mismatch')
    return dict(environment=cell['environment'],resident=cell['resident'],seed=seed,
        legacy_report_sha256=digest(expected),compatible_report_sha256=digest(actual),exact_match=True,
        legacy_state_sha256=digest(legacy_state),compatible_state_sha256=digest(state),
        comparison='complete report and instance/RNG state excluding explicit new bond_reserve_food config field')


def run_study(output_dir,workers=4):
    output=Path(output_dir)
    if output.exists() and any(output.iterdir()):raise FileExistsError('fresh empty output directory required')
    output.mkdir(parents=True,exist_ok=True)
    source=provenance();root=Path(__file__).resolve().parents[1]
    frozen=dict(schema=SCHEMA,frozen_utc=datetime.now(timezone.utc).isoformat(),provenance=source,
        python_version=platform.python_version(),seeds=SEEDS,horizon=HORIZON,design=design(),
        worlds=384,prior_evidence='v11 discovery384 plus12 overlapping observational replays; hypothesis generation only',
        lifecycle_caveat='maturity affects generated founder ages, dependent duration and remaining adult life; no founder equalization',
        no_adaptation='no seed/parameter additions or gate relaxation; no political or ESS invasions',
        replay_specs=[dict(environment=e,resident='11',bond_reserve_food=0,maturity=4,seed=SEEDS[-1]) for e in ENVIRONMENTS])
    _write(output/'recruitment_v012_design.json',frozen)
    with tarfile.open(output/'recruitment_v012_sources.tar.gz','w:gz') as archive:
        for name in source['files_sha256']:archive.add(root/name,arcname=name)
    rows,artifacts=_run_jobs([(c,s) for c in design() for s in SEEDS],run_world,output/'recruitment_v012_raw',workers)
    if provenance()!=source:raise RuntimeError('source changed during experiment: preserve invalidated attempt')
    summary=summarize(rows)
    _write(output/'recruitment_v012_summary.json',summary)
    replays=[];legacy=[]
    for spec in frozen['replay_specs']:
        old=next(r for r in rows if r['seed']==spec['seed'] and all(r['cell'][k]==v for k,v in spec.items() if k!='seed'))
        new,report,state=run_world((old['cell'],old['seed']),True)
        if canonical(new)!=canonical(old):raise RuntimeError('exact replay mismatch')
        replay_path=output/f'recruitment_v012_full_replay_{spec["environment"]}.json.gz'
        with gzip.GzipFile(filename=str(replay_path),mode='wb',mtime=0) as handle:handle.write(canonical(dict(row=new,full_report=report,full_state=state)))
        replays.append(dict(**spec,exact_match=True,full_report_sha256=digest(report),row_sha256=digest(new)))
        legacy.append(legacy_check(old['cell'],old['seed']))
    if provenance()!=source:raise RuntimeError('source changed before manifest')
    artifacts=[dict(filename=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(output.iterdir()) if p.is_file()]
    _write(output/'recruitment_v012_artifacts.json',dict(schema=SCHEMA,provenance=source,artifacts=artifacts,
        exact_replays=replays,legacy_checks=legacy,worlds=len(rows),political_invasion_worlds=0))
    return dict(worlds=len(rows),gate_passes=sum(r['gate']['passed'] for r in rows),exact_replays=len(replays),legacy_checks=len(legacy))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',required=True,type=Path)
    parser.add_argument('--workers',default=4,type=int)
    args=parser.parse_args()
    if args.workers<1:raise ValueError('positive workers required')
    print(json.dumps(run_study(args.output_dir,args.workers)),flush=True)

if __name__=='__main__':main()
