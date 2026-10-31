"""Two-stage synthetic viability screens and matched full-strategy challenges.

No human calibration, stationary ESS inference, or political-winner selection.
Historical v0.10 engines and experiment files remain unchanged.
"""
from __future__ import annotations
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, is_dataclass
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from random import Random
import gzip
import hashlib
import json
import platform
from statistics import mean
import time

from .reproductive_ecology import ReproductiveConfig, ReproductiveWorld
from .multilevel import REGIMES
from .conflict_experiments import regime_rotations
from .coevolution_experiments import paired_statistics, _numeric
from .viability_baselines import profiles, viability_gate, select_profiles, snapshot

SCHEMA='institutional-lab/viable-invasion/v1'
STRATEGIES=('00','01','10','11')
LOCI=('fertility','investment')
DISCOVERY_SEEDS=tuple(range(100,104))
HELDOUT_SEEDS=tuple(range(1000,1008))
DIAGNOSTIC_HORIZON=72
BURN_IN=72
FOLLOW_UP=48
RAW_SHARD_WORLDS=64
MAX_RAW_SHARD_BYTES=12_000_000


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def digest(value):return hashlib.sha256(canonical(value)).hexdigest()


def _state_value(value):
    if isinstance(value,Random):return {'random_state':value.getstate()}
    if is_dataclass(value):return _state_value(asdict(value))
    if isinstance(value,dict):return {k:_state_value(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [_state_value(v) for v in value]
    if isinstance(value,set):return sorted((_state_value(v) for v in value),key=lambda v:canonical(v))
    if value is None or type(value) in (int,float,str,bool):return value
    raise TypeError('Unserialized world state: '+type(value).__name__)


def state_digest(world):
    """Complete instance state, including RNGs and caches, not only public report."""
    return digest(_state_value(vars(world)))


def step_snapshot(world, deaths):
    adults={p.pid:p.society for p in world.living(adult=True)}
    world.step()
    for pid,site in adults.items():
        if not world.people[pid].alive:deaths[site]+=1
    return snapshot(world,sum(deaths))


def strategy_vector(code):
    if code not in STRATEGIES:raise ValueError('strategy must be 00,01,10,11')
    return dict(zip(LOCI,map(int,code)))


def changed_loci(resident,challenger):
    a,b=strategy_vector(resident),strategy_vector(challenger)
    return tuple(locus for locus in LOCI if a[locus]!=b[locus])


def all_strategy_counts(world):
    counts=dict.fromkeys(STRATEGIES,0)
    for person in world.living():
        g=world.reproductive_genomes[person.pid]
        counts[''.join(str(g[locus]) for locus in LOCI)]+=1
    return counts


def config_for(environment,profile_id,horizon):
    profile=next(p for p in profiles() if p['profile_id']==profile_id)
    settings=dict(environment=environment,horizon=horizon,trace=True,
        defection_temptation=5,exit_probability=0.,initial_minerals=0,
        institutional_learning=.1,institutional_mutation=0.,reproductive_mutation=0.,
        social_mutation=0.,genetic_mutation=0.,trait_mutation=0.,cultural_mutation=0.,
        attitude_mutation=0.,ideology_innovation=0.)
    settings.update(profile['overrides'])
    return ReproductiveConfig(**settings)


def apply_institution_intervention(world,site,challenger=None):
    """Tag origins identically in both arms. None leaves every actual rule intact.

    Only the named site's franchise rule changes in treatment; controllers,
    resources, people and RNGs are not reset. Origin labels are tracing metadata.
    """
    if type(site) is not int or not 0<=site<3:raise ValueError('site must be 0..2')
    if challenger is not None and challenger not in REGIMES:raise ValueError('unknown challenger')
    before=[s['regime'] for s in world.societies]
    for si,society in enumerate(world.societies):society['institution_lineage']=si
    if challenger is not None:world.societies[site]['regime']=challenger
    return dict(site=site,actual_incumbent=before[site],pre_regimes=before,
        challenger=challenger,effective_rule=world.societies[site]['regime'],
        changed=challenger is not None and challenger!=before[site],
        control=challenger is None,
        controller_unchanged=True,
        post_regimes=[s['regime'] for s in world.societies])


def _origin_snapshot(world,labels):
    people=world.living();n=len(people);out={}
    for name,loci in [('fertility',('fertility',)),('investment',('investment',)),('joint',LOCI)]:
        carriers=[p for p in people if all(world._re_origin_markers[labels[locus]]['values'].get(p.pid,0) for locus in loci)]
        out[name]=dict(mass=len(carriers),adult_mass=sum(p.age>=world.config.maturity for p in carriers),
            frequency=len(carriers)/n if n else None)
    return out


def trajectory_row(world,labels,site):
    people=world.living();n=len(people)
    return dict(tick=world.tick,population=n,adult_population=len(world.living(adult=True)),
        strategies=all_strategy_counts(world),origins=_origin_snapshot(world,labels) if labels else None,
        regimes=[s['regime'] for s in world.societies],
        lineages=[s['institution_lineage'] for s in world.societies],
        site_populations=[len(world.living(society=si)) for si in range(3)],
        focal_site=site)


def _packed(world,cell,seed,rotation,history,pre=None,intervention=None,path=None,labels=None):
    result=world.report();people=world.living();n=len(people)
    row=dict(cell=cell,condition_id=cell['condition_id'],panel=cell['panel'],
        environment=cell['environment'],profile_id=cell['profile_id'],resident=cell.get('resident'),
        seed=seed,rotation=rotation,config=result['config'],history=history,
        gate=viability_gate(history,world.config),
        ledger=result['ledger'],mineral_ledger=result['mineral_ledger'],
        initial_reproductive_trait_counts=result['initial_reproductive_trait_counts'],
        reproductive_trait_counts=result['reproductive_trait_counts'],
        reproductive_trait_ledger=result['reproductive_trait_ledger'],
        reproductive_metrics=result['reproductive_metrics'],
        full_report_sha256=digest(result),final_state_sha256=state_digest(world),
        event_hashes={name:digest(result[name]) for name in ('reproductive_events','reproductive_trait_events')},
        metrics=dict(population=n,adults=len(world.living(adult=True)),births=sum(s['births'] for s in world.societies),
            matured=sum(s['matured'] for s in world.societies),world_extinct=int(n==0),
            population_time=sum(r['population'] for r in history[1:]),
            biomass=sum(g['biomass'] for g in world.groups),
            strategy_counts=all_strategy_counts(world)))
    if pre is not None:
        row.update(pre=pre,intervention=intervention,path=path,
            introduction_records=list(world.reproductive_introductions),
            marginal_origin_paths={locus:[r for r in result['reproductive_introduction_trajectories'] if r['label']==label] for locus,label in (labels or {}).items()})
        row['metrics'].update(births_post=row['metrics']['births']-pre['births'],matured_post=row['metrics']['matured']-pre['matured'],
            population_time_post=sum(r['population'] for r in path[1:]),
            introduced=int(intervention['status']=='introduced'))
        if labels:
            for origin in ('fertility','investment','joint'):
                rows=[r['origins'][origin] for r in path]
                row['metrics'].update({origin+'_origin_final_mass':rows[-1]['mass'],
                    origin+'_origin_final_adult_mass':rows[-1]['adult_mass'],
                    origin+'_origin_mass_time':sum(r['mass'] for r in rows[1:]),
                    origin+'_origin_final_frequency':rows[-1]['frequency'],
                    origin+'_temporary_absence':sum(r['mass']==0 for r in rows),
                    origin+'_reassemblies':sum(a['mass']==0 and b['mass']>0 for a,b in zip(rows,rows[1:]))})
            pid=pre['focal_pid'];person=world.people[pid]
            row['metrics']['focal_matured_offspring_post']=person.matured_offspring-pre['focal_matured_offspring']
        if cell['panel']=='institutions' and intervention['status']=='introduced':
            rule=intervention['effective_rule'];site=pre['focal_site']
            row['metrics']['occupied_origin_rule_sites']=sum(s['institution_lineage']==site and s['regime']==rule and bool(world.living(society=si)) for si,s in enumerate(world.societies))
            row['metrics']['occupied_origin_sites']=sum(s['institution_lineage']==site and bool(world.living(society=si)) for si,s in enumerate(world.societies))
    detailed=(seed==DISCOVERY_SEEDS[0] if cell['panel']=='diagnostics' else seed==HELDOUT_SEEDS[0] and rotation==0)
    if detailed:row['audit']={name:result[name] for name in ('reproductive_events','reproductive_trait_events','reproductive_trajectories')}
    return row


def diagnostic_job(job):
    cell,seed=job
    world=ReproductiveWorld(seed,config_for(cell['environment'],cell['profile_id'],DIAGNOSTIC_HORIZON),
        REGIMES,reproductive_trait_override=strategy_vector(cell['resident']))
    deaths=[0,0,0];history=[snapshot(world,0)]
    for _ in range(DIAGNOSTIC_HORIZON):history.append(step_snapshot(world,deaths))
    return _packed(world,cell,seed,0,history)


def challenge_job(job):
    cell,seed,rotation=job
    config=config_for(cell['environment'],cell['profile_id'],BURN_IN+FOLLOW_UP)
    resident=cell.get('resident')
    world=ReproductiveWorld(seed,config,regime_rotations()[rotation],
        reproductive_trait_override=strategy_vector(resident) if resident else None)
    deaths=[0,0,0];history=[snapshot(world,0)]
    for _ in range(BURN_IN):history.append(step_snapshot(world,deaths))
    site=(seed+rotation)%3
    eligible=sorted(world.living(society=site,adult=True),key=lambda p:p.pid)
    focal=eligible[(5*seed)%len(eligible)] if eligible else None
    gate=viability_gate(history,config)
    pre=dict(state_sha256=state_digest(world),report_sha256=digest(world.report()),gate=gate,
        focal_site=site,focal_pid=focal.pid if focal else None,
        focal_matured_offspring=focal.matured_offspring if focal else None,
        actual_regimes=[s['regime'] for s in world.societies],actual_incumbent=world.societies[site]['regime'],
        births=sum(s['births'] for s in world.societies),matured=sum(s['matured'] for s in world.societies),
        all_strategies=all_strategy_counts(world),population=len(world.living()))
    labels={}
    if not gate['passed']:
        intervention=dict(status='not_introduced_nonviable_prefix',failure_reasons=gate['failure_reasons'])
    elif focal is None:
        intervention=dict(status='not_introduced_no_focal_adult')
    elif cell['panel']=='joint':
        target=cell['challenger'] if cell['arm']=='mutant' else resident
        values=strategy_vector(target)
        for locus in LOCI:
            labels[locus]='focal_'+locus
            world.introduce_reproductive_trait(focal.pid,locus,values[locus],labels[locus])
        intervention=dict(status='introduced',resident=resident,target=target,arm=cell['arm'],
            changed_loci=list(changed_loci(resident,target)),initial_fraction=1/len(world.living()))
    else:
        intervention=dict(status='introduced',**apply_institution_intervention(world,site,cell.get('challenger')))
    path=[trajectory_row(world,labels,site)]
    for _ in range(FOLLOW_UP):
        history.append(step_snapshot(world,deaths));path.append(trajectory_row(world,labels,site))
    return _packed(world,cell,seed,rotation,history,pre,intervention,path,labels)


def diagnostic_design():
    return [dict(panel='diagnostics',environment=e,profile_id=p['profile_id'],resident=r,
        condition_id=f'{e}/{p["profile_id"]}/{r}')
        for e in ('abundant','constrained','scarce') for p in profiles() for r in STRATEGIES]


def challenge_design(selected):
    joint=[];institutions=[]
    for entry in selected:
        e,p=entry['environment'],entry['profile_id']
        for resident in STRATEGIES:
            neutral=f'{e}/{p}/{resident}/neutral'
            for challenger in (None,)+tuple(s for s in STRATEGIES if s!=resident):
                joint.append(dict(panel='joint',environment=e,profile_id=p,resident=resident,
                    challenger=challenger,arm='neutral' if challenger is None else 'mutant',baseline=neutral,
                    condition_id=neutral if challenger is None else f'{e}/{p}/{resident}/to_{challenger}'))
        neutral=f'{e}/{p}/statusquo'
        for challenger in (None,)+REGIMES:
            institutions.append(dict(panel='institutions',environment=e,profile_id=p,challenger=challenger,
                arm='neutral' if challenger is None else 'challenger',baseline=neutral,
                condition_id=neutral if challenger is None else f'{e}/{p}/install_{challenger}'))
    return dict(joint=joint,institutions=institutions)


def provenance():
    root=Path(__file__).resolve().parents[1]
    names=['institutional_lab/__init__.py','institutional_lab/viable_invasion_experiments.py',
        'institutional_lab/viability_baselines.py','institutional_lab/reproductive_ecology.py',
        'institutional_lab/reproductive_ecology_experiments.py','institutional_lab/social_genetics.py',
        'institutional_lab/resistance.py','institutional_lab/coevolution.py','institutional_lab/strategic.py',
        'institutional_lab/conflict.py','institutional_lab/multilevel.py',
        'institutional_lab/coevolution_experiments.py','institutional_lab/conflict_experiments.py',
        'institutional_lab/strategic_experiments.py','institutional_lab/stress_experiments.py',
        'docs/VIABLE_INVASION_EXPERIMENTS.md','tests/test_viable_invasion_experiments.py',
        'tests/test_viability_baselines.py','tests/test_viable_invasion_audit.py']
    hashes={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in names}
    return dict(files_sha256=hashes,combined_sha256=digest(hashes))


def validate_rows(rows):
    for r in rows:
        l=r['ledger'];m=r['mineral_ledger']
        if l['initial']+l['renewable_input']!=l['remaining']+sum(l['outflows'].values()):raise RuntimeError('food ledger')
        if m['remaining']+m['active_capital']+m['retired']!=m['initial']:raise RuntimeError('mineral ledger')
        for locus,counts in r['reproductive_trait_counts'].items():
            events=r['reproductive_trait_ledger'][locus]
            for allele in (0,1):
                expected=r['initial_reproductive_trait_counts'][locus][str(allele)]+events[f'birth_inherited_{allele}']+events[f'mutation_{1-allele}_to_{allele}']-events[f'mutation_{allele}_to_{1-allele}']-events[f'deaths_{allele}']+events[f'intervention_{1-allele}_to_{allele}']-events[f'intervention_{allele}_to_{1-allele}']
                if expected!=counts[str(allele)]:raise RuntimeError('allele ledger')
        if sum(r['metrics']['strategy_counts'].values())!=r['metrics']['population']:raise RuntimeError('strategy census')
    return dict(worlds=len(rows),food_mineral_allele_ledgers=True,phenotype_census=True)


def _metric(row,name):
    return row['metrics'].get(name)


def summarize_challenges(rows,cells):
    index={(r['condition_id'],r['seed'],r['rotation']):r for r in rows}
    contrasts=[];matched=0
    for cell in cells:
        if cell['arm']=='neutral':continue
        metrics=['population','population_time_post','births_post','matured_post']
        if cell['panel']=='joint':
            loci=changed_loci(cell['resident'],cell['challenger'])
            origin=loci[0] if len(loci)==1 else 'joint'
            metrics += [origin+'_origin_final_mass',origin+'_origin_final_adult_mass',origin+'_origin_mass_time','focal_matured_offspring_post']
        else:metrics += ['occupied_origin_rule_sites','occupied_origin_sites']
        for seed in HELDOUT_SEEDS:
            for rotation in range(3):
                a=index[(cell['condition_id'],seed,rotation)];b=index[(cell['baseline'],seed,rotation)]
                if a['pre']!=b['pre']:raise RuntimeError('prestate or RNG matching failed')
                matched+=1
                if cell['panel']=='institutions' and b['intervention']['status']=='introduced':
                    if b['intervention']['pre_regimes']!=b['intervention']['post_regimes']:raise RuntimeError('neutral changed constitution')
        for metric in metrics:
            values=[];exposed=[]
            for seed in HELDOUT_SEEDS:
                diffs=[];n=0
                for rotation in range(3):
                    a=index[(cell['condition_id'],seed,rotation)];b=index[(cell['baseline'],seed,rotation)]
                    x,y=_metric(a,metric),_metric(b,metric)
                    if a['intervention']['status']=='introduced':n+=1
                    diffs.append(x-y if _numeric(x) and _numeric(y) else None)
                values.append(mean(diffs) if all(_numeric(d) for d in diffs) else None);exposed.append(n)
            contrasts.append(dict(condition_id=cell['condition_id'],baseline=cell['baseline'],metric=metric,
                exposure_rotations_by_seed=exposed,**paired_statistics(values,len(HELDOUT_SEEDS))))
    incumbent_strata=[]
    if cells and cells[0]['panel']=='institutions':
        for cell in cells:
            if cell['arm']=='neutral':continue
            for incumbent in REGIMES:
                for metric in ('occupied_origin_rule_sites','occupied_origin_sites','population','population_time_post'):
                    values=[];counts=[]
                    for seed in HELDOUT_SEEDS:
                        differences=[]
                        for rotation in range(3):
                            a=index[(cell['condition_id'],seed,rotation)];b=index[(cell['baseline'],seed,rotation)]
                            x,y=_metric(a,metric),_metric(b,metric)
                            if a['pre']['actual_incumbent']==incumbent and a['intervention']['status']=='introduced' and _numeric(x) and _numeric(y):differences.append(x-y)
                        counts.append(len(differences));values.append(mean(differences) if differences else None)
                    incumbent_strata.append(dict(condition_id=cell['condition_id'],actual_incumbent=incumbent,metric=metric,
                        exposed_rotations_by_seed=counts,**paired_statistics(values,len(HELDOUT_SEEDS))))
    return dict(matched_pairs=matched,contrasts=contrasts,actual_incumbent_strata=incumbent_strata,
        status_counts=dict(Counter(r['intervention']['status'] for r in rows)),
        actual_incumbent_counts=dict(Counter(r['pre']['actual_incumbent'] for r in rows)),
        rule_change_counts=dict(Counter(str(r['intervention'].get('changed')) for r in rows if r['panel']=='institutions')),
        estimand='complete three-rotation seed averages; genotype-origin metrics undefined without viable exposure; government contrasts install rule versus actual evolved statusquo')


def _run_jobs(jobs,worker,output,workers):
    output=Path(output);rows=[];paths=[];handle=None
    pool=ProcessPoolExecutor(max_workers=workers) if workers>1 else None
    start=time.monotonic()
    try:
        iterator=pool.map(worker,jobs,chunksize=1) if pool else map(worker,jobs)
        for index,row in enumerate(iterator,1):
            if (index-1)%RAW_SHARD_WORLDS==0:
                if handle:handle.close()
                path=output.with_name(output.name+f'_part{len(paths)+1:03d}.jsonl.gz');paths.append(path)
                handle=gzip.GzipFile(filename=str(path),mode='wb',mtime=0)
            handle.write(canonical(row)+b'\n');rows.append(row)
            if index%24==0 or index==len(jobs):print(json.dumps(dict(panel=row['panel'],completed=index,total=len(jobs),seconds=time.monotonic()-start)),flush=True)
    finally:
        if handle:handle.close()
        if pool:pool.shutdown(wait=True)
    if any(p.stat().st_size>MAX_RAW_SHARD_BYTES for p in paths):raise RuntimeError('shard cap exceeded')
    return rows,[dict(filename=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths]


def _write(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def run_study(output_dir,workers=4):
    output=Path(output_dir);output.mkdir(parents=True,exist_ok=True)
    prefix=output/'viable_invasion_v011_'
    first=Path(str(prefix)+'diagnostic_design.json')
    if first.exists():raise FileExistsError('fresh output directory required')
    source=provenance()
    frozen=dict(schema=SCHEMA,stage=1,attempt_status='corrected accounting replay of same384conditions; not an independent new sample',
        original_bundle_sha256='a516fda954b8a477588406445bc42ae4e1483e3edc402387bb6f1b6541535968',
        correction_note='Escrow-inclusive food accounting and matching72tick heldoutburn were requested before original outcomes were exposed during terminal-status inspection. Original completed attempt retained separately. No profile, diagnostic physical parameter, seed, or selection-order changes.',
        frozen_utc=datetime.now(timezone.utc).isoformat(),provenance=source,
        python_version=platform.python_version(),profiles=profiles(),design=diagnostic_design(),
        discovery_seeds=DISCOVERY_SEEDS,heldout_seeds=HELDOUT_SEEDS,diagnostic_horizon=DIAGNOSTIC_HORIZON,
        burn_in=BURN_IN,follow_up=FOLLOW_UP,selection='first fixed-order profile per ecology with >=3/4 viable discovery seeds for at least one of four resident vectors',
        maximum_challenge_worlds=1440,no_pass_policy='retain failure map; no new profiles, seeds or parameter retuning',
        audit_subset='diagnostics seed100 eachcell; heldout seed1000 rotation0 eachcell',
        diagnostic_replay_specs=[dict(environment=e,profile_id=profiles()[0]['profile_id'],resident='11',seed=DISCOVERY_SEEDS[-1]) for e in ('abundant','constrained','scarce')],
        challenge_replay_rule='eachselectedprofile: joint10to01, institutionstatusquo, institutioninstallneo_monarchy; seed1007rotation2')
    _write(first,frozen)
    jobs=[(cell,seed) for cell in diagnostic_design() for seed in DISCOVERY_SEEDS]
    rows,artifacts=_run_jobs(jobs,diagnostic_job,Path(str(prefix)+'diagnostics'),workers)
    if provenance()!=source:raise RuntimeError('source changed during diagnostics')
    selection=select_profiles(rows)
    _write(Path(str(prefix)+'diagnostic_summary.json'),dict(schema=SCHEMA,accounting=validate_rows(rows),selection=selection,
        rows=[{k:r[k] for k in ('environment','profile_id','resident','seed','gate','metrics','full_report_sha256')} for r in rows]))
    selected=[dict(environment=e,profile_id=p) for e,p in selection['selected'].items() if p is not None]
    designs=challenge_design(selected)
    second=Path(str(prefix)+'challenge_design.json')
    _write(second,dict(schema=SCHEMA,stage=2,frozen_utc=datetime.now(timezone.utc).isoformat(),provenance=source,
        diagnostic_design_sha256=hashlib.sha256(first.read_bytes()).hexdigest(),
        diagnostic_summary_sha256=hashlib.sha256(Path(str(prefix)+'diagnostic_summary.json').read_bytes()).hexdigest(),
        selected=selected,heldout_seeds=HELDOUT_SEEDS,designs=designs,burn_in=BURN_IN,follow_up=FOLLOW_UP,
        world_runs=sum(len(cells)*len(HELDOUT_SEEDS)*3 for cells in designs.values())))
    summaries={};retained_panels={}
    for panel,cells in designs.items():
        if provenance()!=source:raise RuntimeError('source changed before heldout stage')
        jobs=[(cell,seed,rotation) for cell in cells for seed in HELDOUT_SEEDS for rotation in range(3)]
        panelrows,raw=_run_jobs(jobs,challenge_job,Path(str(prefix)+panel),workers)
        if provenance()!=source:raise RuntimeError('source changed during heldout stage')
        summary=dict(schema=SCHEMA,panel=panel,accounting=validate_rows(panelrows),**summarize_challenges(panelrows,cells)) if cells else dict(schema=SCHEMA,panel=panel,worlds=0,reason='no viable discovery profile')
        _write(Path(str(prefix)+panel+'_summary.json'),summary);summaries[panel]=summary;retained_panels[panel]=panelrows;artifacts+=raw
    for suffix in ('diagnostic_design.json','diagnostic_summary.json','challenge_design.json','joint_summary.json','institutions_summary.json'):
        p=Path(str(prefix)+suffix);artifacts.append(dict(filename=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    replays=[]
    for spec in frozen['diagnostic_replay_specs']:
        old=next(r for r in rows if all(r[k]==v for k,v in spec.items()))
        new=diagnostic_job((old['cell'],old['seed']))
        if canonical(new)!=canonical(old):raise RuntimeError('diagnostic exact replay mismatch')
        replays.append(dict(panel='diagnostics',condition_id=old['condition_id'],seed=old['seed'],rotation=0,exact_match=True,full_report_sha256=old['full_report_sha256']))
    for entry in selected:
        e,p=entry['environment'],entry['profile_id']
        for panel,condition in [('joint',f'{e}/{p}/10/to_01'),('institutions',f'{e}/{p}/statusquo'),('institutions',f'{e}/{p}/install_neo_monarchy')]:
            old=next(r for r in retained_panels[panel] if r['condition_id']==condition and r['seed']==HELDOUT_SEEDS[-1] and r['rotation']==2)
            new=challenge_job((old['cell'],old['seed'],old['rotation']))
            if canonical(new)!=canonical(old):raise RuntimeError('heldout exact replay mismatch')
            replays.append(dict(panel=panel,condition_id=condition,seed=old['seed'],rotation=old['rotation'],exact_match=True,full_report_sha256=old['full_report_sha256']))
    if provenance()!=source:raise RuntimeError('source changed before final manifest')
    _write(Path(str(prefix)+'artifacts.json'),dict(schema=SCHEMA,provenance=source,artifacts=artifacts,replays=replays,
        diagnostic_worlds=len(rows),challenge_worlds=sum(s.get('accounting',{}).get('worlds',0) for s in summaries.values())))
    return selection


def main(argv=None):
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parents[1]/'examples')
    args=parser.parse_args(argv)
    if args.workers<1:raise ValueError('positive workers required')
    print(json.dumps(run_study(args.output_dir,args.workers)),flush=True)

if __name__=='__main__':main()
