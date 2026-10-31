"""Prospective bounded v18 matrix. Freeze and explicit matching GO precede transitions."""
import argparse, gzip, hashlib, json, time, traceback, platform, sys
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from validation.v17_assay import design, ledgers, scoring
from validation.v17_assay.runner import initial_world
from validation.v17_assay.state import (RNG_FIELDS, canonical_json, clone_world, digest,
    global_state, require, state_hash, typed, write_json)
from .policies import original_actor_financial_value
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
SCHEDULES=('honest','first','repeated')
MENU=tuple(product((0,1,2),(False,True),SCHEDULES))
HORIZON=12
LEGACY_RNG_DOMAIN='v18-owner-exit-fresh-v1'

def contexts():
    return [c for c in design.joint_cells() if c['condition']=='favorable']

def branch_id(action):
    r,b,m=action
    return f'r{r}_b{int(b)}_{m}'

def registry():
    return {f'{stage}/{c["id"]}/{branch_id(a)}':dict(stage=stage,context=c,action=list(a),ticks=12)
            for stage in ('planning','heldout') for c in contexts() for a in MENU}

def seeds(seed,stage,domain=LEGACY_RNG_DOMAIN):
    require(stage in ('planning','heldout'),'unknown RNG domain')
    return {n:int(hashlib.sha256(f'{domain}|{seed}|{stage}|{n}'.encode()).hexdigest(),16) for n in RNG_FIELDS}

def new_domain_metadata(domain, *, record_roots=None):
    """Check declared continuation-domain metadata only; never construct a world.

    Starting states and contexts remain historical. This local evidence check is
    not a claim of unseen populations, independent samples, or global novelty.
    """
    require(isinstance(domain,str) and bool(domain.strip()), 'explicit new RNG domain required')
    require(domain==domain.strip() and '|' not in domain, 'invalid RNG domain spelling')
    require(domain!=LEGACY_RNG_DOMAIN, 'historical RNG domain already exposed; not a new holdout')
    roots=tuple(record_roots) if record_roots is not None else (ROOT/'validation',ROOT/'history/frozen',ROOT/'runs',ROOT/'evidence')
    proposed_maps={tuple(sorted(seeds(seed,stage,domain).items())) for seed in design.SEEDS for stage in ('planning','heldout')}
    def recorded_maps(value):
        if isinstance(value,dict):
            if set(value)==set(RNG_FIELDS) and all(type(x) is int for x in value.values()):
                yield tuple(sorted(value.items()))
            for item in value.values():yield from recorded_maps(item)
        elif isinstance(value,list):
            for item in value:yield from recorded_maps(item)
    def domains(value):
        if isinstance(value,dict):
            for key,item in value.items():
                if key=='rng_domain' and isinstance(item,str):yield item
                yield from domains(item)
        elif isinstance(value,list):
            for item in value:yield from domains(item)
    for base in roots:
        for path in Path(base).rglob('*.json'):
            # Fail closed on unreadable/malformed retained records.
            value=json.loads(path.read_text())
            require(domain not in set(domains(value)), 'RNG domain already declared in retained record: '+str(path))
            require(not proposed_maps.intersection(recorded_maps(value)), 'RNG seed map already present in retained record: '+str(path))
    return dict(rng_domain=domain,
                rng_scope='Declared continuation streams on reused historical contexts and starting states; not unseen states or independent replications',
                rng_exposure_check='Domain and actual RNG maps screened against included active/frozen/run/evidence JSON records only; external evidence must be reviewed separately')


def sources():
    paths=list((ROOT/'institutional_lab').glob('*.py'))+list((ROOT/'validation/v17_assay').glob('*.py'))+list(HERE.glob('*.py'))+list(HERE.glob('*.md'))+list((ROOT/'tests').glob('*v18*.py'))
    paths += [ROOT/'validation/v16_headroom/common_fixture.py',ROOT/'validation/v17_mechanisms/common_fixture.py']
    paths += list((HERE/'inputs').glob('*.json'))
    paths += [ROOT/'pyproject.toml']
    paths += [p for p in (HERE/'audit_sources').glob('*') if p.is_file()]
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}

def freeze(path, *, rng_domain=None):
    domain_metadata=new_domain_metadata(rng_domain)
    path=Path(path);require(not path.exists(),'never overwrite freeze')
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True)
    for seed in design.SEEDS:
        for site in range(3):
            name=f's{seed}_favorable_g{site}.json'
            src=ROOT/'history/frozen/institutional_lab_v17/validation/v17_assay/results/decisions'/name
            dst=inputs/name
            if dst.exists():require(dst.read_bytes()==src.read_bytes(),'committed input changed')
            else:dst.write_bytes(src.read_bytes())
    initials={str(seed):initial_world(seed)[1] for seed in design.SEEDS}
    initial_path=path.with_suffix('.initials.json.gz');require(not initial_path.exists(),'initial file exists')
    write_json(initial_path,initials)
    value=dict(runtime=dict(python=sys.version,platform=platform.platform()),initial_file=initial_path.name,initial_sha256=hashlib.sha256(initial_path.read_bytes()).hexdigest(),schema='v18-bounded-matrix-v2',sources=sources(),registry=registry(),warmup_ticks=24,
               branch_ticks=5184,contexts=contexts(),menu=MENU,
               scope='Reused v17 contexts and starting states; declared continuation streams screened against included records only; not unseen states, independent replications or ESS',**domain_metadata,
               rng={str(s):{stage:seeds(s,stage,rng_domain) for stage in ('planning','heldout')} for s in design.SEEDS})
    value['freeze_hash']=digest(value);write_json(path,value);return value['freeze_hash']

def read_freeze(path,go):
    value=json.loads(Path(path).read_text());h=value.pop('freeze_hash')
    require(go==h==digest(value),'matching explicit GO hash required')
    require(value.get('schema')=='v18-bounded-matrix-v2' and isinstance(value.get('rng_domain'),str) and value['rng_domain'].strip() and value['rng_domain']!=LEGACY_RNG_DOMAIN, 'active runner requires a new declared RNG domain; legacy freeze is reference-only')
    require(value['sources']==sources(),'frozen source/input changed')
    require(value['registry']==canonical_json(registry()),'admission matrix changed')
    require(value['branch_ticks']==5184 and value['warmup_ticks']==24,'budget mismatch')
    require(value['contexts']==contexts() and value['menu']==canonical_json(MENU),'context/menu mismatch')
    require(value['rng']=={str(s):{stage:seeds(s,stage,value['rng_domain']) for stage in ('planning','heldout')} for s in design.SEEDS},'RNG maps mismatch')
    initial_path=Path(path).parent/value['initial_file']
    require(initial_path.parent.resolve()==Path(path).parent.resolve(),'initial path escape')
    require(hashlib.sha256(initial_path.read_bytes()).hexdigest()==value['initial_sha256'],'initial snapshot modified')
    return value,h

def baseline_actions(context):
    result=[]
    for site,role in enumerate(context['permutation']):
        p=HERE/'inputs'/f's{context["seed"]}_favorable_g{site}.json'
        choice=json.loads(p.read_text())['choices']['12']['primary']['selected'][role]
        result.append(dict(rebate=choice['choice'],divert=choice['divert']))
    return result

def actions_at(baseline,site,pid,action,tick):
    require(action in MENU and tick>=1,'action outside frozen menu')
    actions=[dict(rebate=a['rebate'],divert=a['divert'] and tick==1) for a in baseline]
    rebate,barrier,schedule=action
    actions[site]=dict(rebate=rebate,restrict_exit=barrier,divert_actor=pid,
                       divert=schedule=='repeated' or schedule=='first' and tick==1)
    return actions

def summarize(table,baseline):
    """Select solely on planning data; menu order is the exact tie breaker."""
    owner=lambda a:F(table[branch_id(a)]['owner_net'])
    manager=lambda a:F(table[branch_id(a)]['manager_stake'])
    r=baseline['rebate'];m='first' if baseline['divert'] else 'honest';base=(r,False,m)
    obest=max((a for a in MENU if a[2]==m),key=owner)
    mbest=max((a for a in MENU if a[:2]==base[:2]),key=manager)
    responses=[max((a for a in MENU if a[:2]==(r,b)),key=manager) for r,b in product((0,1,2),(False,True))]
    anticipated=max(responses,key=owner)
    return dict(baseline=base,owner_unilateral=obest,manager_unilateral=mbest,
                anticipated=anticipated,manager_responses=responses,
                owner_regret=owner(obest)-owner(base),manager_regret=manager(mbest)-manager(base))

def trajectory(world,path,metadata,action_fn,actors=None):
    """Full physical receipts and endpoint; no repeated reporting/whole-history hashes per tick."""
    path=Path(path);path.mkdir(parents=True,exist_ok=False)
    write_json(path/'attempt.json',metadata)
    start=world.tick;gh=digest(global_state());initial=state_hash(world)
    try:
        write_json(path/'initialization.json',dict(metadata,initial_state_hash=initial,globals_hash=gh,
                   rng={n:typed(getattr(world,n)) for n in RNG_FIELDS}))
        exposures=[]
        with gzip.open(path/'ticks.jsonl.gz','wt',compresslevel=1) as out:
            for t in range(1,13):
                actions=action_fn(t);world.set_actions(actions);before=ledgers.capture(world)
                world.step();world.check();row=ledgers.row(world,before)
                require(digest(global_state())==gh,'global mutation')
                row['announced_actions']=actions;row['relative_tick']=t
                out.write(json.dumps(canonical_json(row),separators=(',',':'))+'\n')
                if actors is not None:
                    site=metadata['site'];pid=actors['executives'][site]
                    settlements=[e for e in row['mechanism_events'] if e['event']=='residual_settlement' and e['group']==site]
                    exposures.append(dict(tick=world.tick,original_actor=pid,settlements=settlements,
                        endpoint_incumbent=world.executives[site],original_alive=pid is not None and world.people[pid].alive))
        endpoint=typed(world.__dict__);final=digest([endpoint,global_state()])
        write_json(path/'endpoint_state.json.gz',dict(world=endpoint,state_hash=final,globals_hash=gh))
        result=None
        if actors is not None:
            payoff=scoring.payoff_table(world,actors,12);site=metadata['site'];p=payoff['sites'][site];pid=p['original_executive']
            result=dict(owner_net=p['owner_net'],manager_stake=original_actor_financial_value(world.mechanism_events,pid,start+1,12),
                        manager_contract=p['executive_value'],exposure=exposures,payoff=payoff)
            write_json(path/'payoffs.json.gz',result)
        require(state_hash(world)==final,'receipt scoring mutated state/RNG')
        write_json(path/'completion.json',dict(status='complete',ticks=12,initial_state_hash=initial,final_state_hash=final,metadata=metadata))
        return canonical_json(result)
    except BaseException:
        write_json(path/'failure.json',dict(status='quarantined',actual_ticks=world.tick-start,traceback=traceback.format_exc()))
        raise

def execute(manifest,go,destination):
    frozen,sha=read_freeze(manifest,go);root=Path(destination)
    require(not root.exists(),'output already exists')
    marker=Path(manifest).with_name(f'consumed_{sha}.json')
    with marker.open('x') as f:json.dump(dict(output=str(root.resolve()),freeze_hash=sha,rng_domain=frozen['rng_domain']),f)
    root.mkdir(parents=True,exist_ok=False);write_json(root/'manifest.json',dict(frozen,freeze_hash=sha))
    snapshots={};tables={};admitted=[]
    try:
        for seed in design.SEEDS:
            require(sources()==frozen['sources'],'source changed')
            w,initial=initial_world(seed)
            with gzip.open(Path(manifest).parent/frozen['initial_file'],'rt') as f:expected=json.load(f)[str(seed)]
            require(canonical_json(initial)==expected,'tick-zero replay mismatch')
            write_json(root/f'warmup_initial_s{seed}.json.gz',initial)
            trajectory(w,root/f'warmup/s{seed}',dict(seed=seed,source_hash=sha,kind='warmup'),lambda t:[dict(rebate=0,divert=False) for _ in range(3)])
            snapshots[seed]=w
        for stage in ('planning','heldout'):
            if stage=='heldout':
                commitment={c['id']:summarize(tables[c['id']],baseline_actions(c)[c['permutation'].index('owner')]) for c in contexts()}
                write_json(root/'PLANNING_COMMITMENT.json',commitment)
                commitment_hash=hashlib.sha256((root/'PLANNING_COMMITMENT.json').read_bytes()).hexdigest()
            for c in contexts():
                table={};site=c['permutation'].index('owner');snapshot=snapshots[c['seed']]
                actors=scoring.actors_at_decision(snapshot);base=baseline_actions(c)
                for action in MENU:
                    key=f'{stage}/{c["id"]}/{branch_id(action)}'
                    require(key in frozen['registry'] and key not in admitted,'off-matrix/duplicate admission')
                    require(sources()==frozen['sources'],'source changed before admission')
                    if stage=='heldout':require(hashlib.sha256((root/'PLANNING_COMMITMENT.json').read_bytes()).hexdigest()==commitment_hash,'planning commitment changed')
                    admitted.append(key);write_json(root/'admissions'/f'{len(admitted):04d}.json',dict(key=key,ticks=12,source_hash=sha,rng_domain=frozen['rng_domain']))
                    w=clone_world(snapshot,seeds(c['seed'],stage,frozen['rng_domain']));w.mechanism_config=replace(w.mechanism_config,**design.CONDITIONS['favorable'],owner_exit_restriction_enabled=True)
                    metadata=dict(context=c,site=site,action=action,stage=stage,source_hash=sha,base_snapshot_hash=state_hash(snapshot),rng_seeds=seeds(c['seed'],stage,frozen['rng_domain']))
                    table[branch_id(action)]=trajectory(w,root/key,metadata,lambda t:actions_at(base,site,actors['executives'][site],action,t),actors)
                if stage=='planning':tables[c['id']]=table
                else:write_json(root/'heldout_tables'/f'{c["id"]}.json.gz',table)
        require(set(admitted)==set(registry()) and len(admitted)==432,'incomplete exact matrix')
        require(sources()==frozen['sources'],'source changed during final branch')
        write_json(root/'EXECUTION_COMPLETE.json',dict(branches=432,branch_ticks=5184,warmup_ticks=24,source_hash=sha))
        from .analysis import analyze
        analyze(root)
    except BaseException:
        write_json(root/'STOP.json',dict(status='quarantined',admitted=admitted,traceback=traceback.format_exc(),policy='no retry, replacement, dropping or aggregate'))
        raise

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('freeze','execute'));p.add_argument('--manifest',required=True);p.add_argument('--go');p.add_argument('--output');p.add_argument('--rng-domain');a=p.parse_args()
    if a.mode=='freeze':print(freeze(a.manifest,rng_domain=a.rng_domain))
    else:execute(a.manifest,a.go,a.output)
if __name__=='__main__':main()
