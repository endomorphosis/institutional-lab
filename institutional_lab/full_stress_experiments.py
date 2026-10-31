"""Source-frozen finite integrated-layer stress; not institutional ESS."""
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
import argparse, gzip, hashlib, json, platform, tarfile
from .recruitment_ecology import RecruitmentConfig, RecruitmentWorld, CohortTracker
from .recruitment_experiments import summarize_cohorts
from .multilevel import REGIMES
from .viability_baselines import snapshot, viability_gate
from .viable_invasion_experiments import canonical, digest, state_digest, _state_value, _run_jobs, _write

SCHEMA='institutional-lab/full-stress/v13'
SEEDS=tuple(range(13000,13008))
HORIZON=1000
EXITS={'closed':(0.,2),'cheap':(.2,0),'costly':(.2,6)}

def design():
    return [dict(panel='full_stress',environment=e,exit_scenario=x,mutation=m,rotation=r,
                 condition_id=f'{e}/{x}/mutation{m}/rotation{r}')
            for e,x,m,r in product(('abundant','constrained','scarce'),EXITS,(0.,.01),range(3))]

def config(cell):
    values=asdict(RecruitmentConfig())
    values.update({k:cell['mutation'] for k in values if k.endswith('_mutation')})
    values.update(environment=cell['environment'],horizon=HORIZON,maturity=4,maximum_age=24,
        bond_reserve_food=0,reproductive_roles='complementary',signal_linkage='recombining',
        exit_probability=EXITS[cell['exit_scenario']][0],exit_cost=EXITS[cell['exit_scenario']][1])
    return RecruitmentConfig(**values)

def census(world):
    return dict(tick=world.tick,population=len(world.living()),
        site_populations=[len(world.living(society=i)) for i in range(3)],
        regimes=[s['regime'] for s in world.societies],
        lineages=[s['institution_lineage'] for s in world.societies])

def run_world(job,full=False):
    cell,seed=job;r=cell['rotation'];regimes=REGIMES[r:]+REGIMES[:r]
    world=RecruitmentWorld(seed,config(cell),regimes=regimes)
    tracker=CohortTracker(world);history=[snapshot(world,0)];institutions=[census(world)];deaths=0
    for _ in range(HORIZON):
        if not world.living():break
        adults={p.pid for p in world.living(adult=True)}
        tracker.step(world)
        deaths+=sum(not world.people[pid].alive for pid in adults)
        history.append(snapshot(world,deaths));institutions.append(census(world))
    report=world.report();cohort=tracker.report()
    event_counts={k:dict(Counter(str(e.get('event','unspecified')) for e in v))
                  for k,v in report.items() if k.endswith('_events') and isinstance(v,list)}
    observed={k:v for k,v in report.items() if k.endswith('_metrics') or k.endswith('_ledger') or k.endswith('trait_counts') or k in ('gene_events','initial_allele_ones','final_allele_ones')}
    row=dict(schema=SCHEMA,panel='full_stress',condition_id=cell['condition_id'],cell=cell,seed=seed,
        config=asdict(world.config),actual_ticks=world.tick,planned_horizon=HORIZON,
        stopped_reason='demographic_absorption' if not world.living() else 'horizon_censored',
        extinction_tick=world.tick if not world.living() else None,
        population=len(world.living()),births=sum(s['births'] for s in world.societies),
        deaths=sum(s['deaths'] for s in world.societies),history=history,institution_history=institutions,
        gate=viability_gate(history,world.config) if world.tick>=24 else dict(passed=False,status='insufficient_observed_history'),
        ledger=report['ledger'],observed=observed,event_counts=event_counts,
        societies=report['societies'],measurement_gaps=['failed_exit_attempts_not_instrumented','removal_attempts_and_failures_not_separately_instrumented','owner_cashflow_and_market_value_not_implemented'],cohort_summary=summarize_cohorts(cohort),
        parent_outcomes=[dict(pid=p.pid,parents=list(p.parents),offspring=p.offspring,
            matured_offspring=p.matured_offspring,alive=p.alive) for p in world.people.values()],
        full_report_sha256=digest(report),final_state_sha256=state_digest(world),cohort_sha256=digest(cohort))
    if full:return row,report,_state_value(vars(world)),cohort
    return row

def provenance():
    root=Path(__file__).resolve().parents[1]
    names=sorted(str(p.relative_to(root)) for p in (root/'institutional_lab').glob('*.py'))
    names+=['tests/test_full_stress.py','tests/test_owner_incentives.py','docs/FULL_STRESS_PROTOCOL.md']
    hashes={n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in names}
    return dict(files_sha256=hashes,combined_sha256=digest(hashes))

def freeze(output_dir):
    output=Path(output_dir)
    if output.exists() and any(output.iterdir()):raise FileExistsError('fresh empty directory required')
    output.mkdir(parents=True,exist_ok=True);source=provenance();root=Path(__file__).resolve().parents[1]
    frozen=dict(schema=SCHEMA,frozen_utc=datetime.now(timezone.utc).isoformat(),provenance=source,
        python_version=platform.python_version(),seeds=SEEDS,horizon=HORIZON,worlds=432,
        design=[dict(**c,effective_config=asdict(config(c))) for c in design()],
        replay_specs=[dict(environment=e,exit_scenario='cheap',mutation=.01,rotation=0,seed=SEEDS[0])
                      for e in ('abundant','constrained','scarce')])
    _write(output/'design.json',frozen)
    with tarfile.open(output/'sources.tar.gz','w:gz') as archive:
        for name in source['files_sha256']:archive.add(root/name,arcname=name)
    return frozen

def summarize(rows):
    expected={(c['condition_id'],s) for c in design() for s in SEEDS}
    actual={(r['condition_id'],r['seed']) for r in rows}
    if actual!=expected or len(rows)!=len(expected):raise RuntimeError('incomplete or duplicate design')
    return dict(schema=SCHEMA,worlds=len(rows),extinct=sum(r['extinction_tick'] is not None for r in rows),
        horizon_censored=sum(r['extinction_tick'] is None for r in rows),
        actual_ticks_total=sum(r['actual_ticks'] for r in rows),
        actual_ticks_range=[min(r['actual_ticks'] for r in rows),max(r['actual_ticks'] for r in rows)],
        births_total=sum(r['births'] for r in rows),gate_passes=sum(r['gate']['passed'] for r in rows),
        cells=[dict(cell=c,worlds=len(rr),extinct=sum(r['extinction_tick'] is not None for r in rr),
                    ticks=[r['actual_ticks'] for r in rr],births=[r['births'] for r in rr],
                    gate_passes=sum(r['gate']['passed'] for r in rr))
               for c in design() for rr in [[r for r in rows if r['condition_id']==c['condition_id']]]],
        inference='Finite owner-franchise approximation stress, no residual-value optimizer, no political invasion or ESS verdict. No post-extinction resource states simulated.')

def run_study(output_dir,workers=4):
    output=Path(output_dir);frozen=json.loads((output/'design.json').read_text())
    if provenance()!=frozen['provenance']:raise RuntimeError('frozen source mismatch')
    if any(output.glob('raw*')):raise FileExistsError('attempt already started; preserve it')
    rows,_=_run_jobs([(c,s) for c in design() for s in SEEDS],run_world,output/'raw',workers)
    if provenance()!=frozen['provenance']:raise RuntimeError('source changed during study')
    _write(output/'summary.json',summarize(rows));replays=[]
    for spec in frozen['replay_specs']:
        old=next(r for r in rows if r['seed']==spec['seed'] and all(r['cell'][k]==v for k,v in spec.items() if k!='seed'))
        new,report,state,cohort=run_world((old['cell'],old['seed']),True)
        if canonical(new)!=canonical(old):raise RuntimeError('replay mismatch')
        path=output/f"replay_{spec['environment']}.json.gz"
        with gzip.GzipFile(filename=str(path),mode='wb',mtime=0) as handle:
            handle.write(canonical(dict(row=new,report=report,state=state,cohort=cohort)))
        replays.append(dict(**spec,exact_match=True,row_sha256=digest(new)))
    if provenance()!=frozen['provenance']:raise RuntimeError('source changed before manifest')
    _write(output/'manifest.json',dict(schema=SCHEMA,provenance=frozen['provenance'],exact_replays=replays,
        artifacts=[dict(filename=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                   for p in sorted(output.iterdir()) if p.is_file()]))
    return summarize(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output-dir',required=True)
    parser.add_argument('--freeze',action='store_true');parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    if args.workers<1:raise ValueError('positive workers required')
    result=freeze(args.output_dir) if args.freeze else run_study(args.output_dir,args.workers)
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
