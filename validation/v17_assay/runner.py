"""Frozen first-decision assay orchestration; no execution without matching GO hash."""
import argparse,gzip,hashlib,json,platform,shutil,sys,traceback
from dataclasses import asdict
from pathlib import Path
from institutional_lab.circular_recruitment import exact_json
from validation.v17_mechanisms.common_fixture import make_world
from . import design,branches,scoring,ledgers
from .state import *
ROOT=Path(__file__).resolve().parents[2]


def source_files():
    paths=list((ROOT/'institutional_lab').glob('*.py'))
    paths+=list((ROOT/'validation/v17_assay').glob('*.py'))
    paths += [p for p in (ROOT/'validation/v17_assay/audit_sources').glob('*') if p.is_file()]
    paths+=list((ROOT/'tests').glob('*v17*.py'))
    paths += [ROOT/'validation/v17_assay/PROTOCOL.md',ROOT/'validation/v17_assay/PLAN_SNAPSHOT.md',
        ROOT/'validation/v16_headroom/common_fixture.py',ROOT/'validation/v17_mechanisms/common_fixture.py',
        ROOT/'docs/NEUTRAL_INSTITUTIONAL_SUBSTRATE.md',ROOT/'validation/v17_mechanisms/DEVELOPMENT_120TICK_RESULTS.md',
        ROOT/'validation/v17_mechanisms/V16_SCIENTIFIC_SOURCE_BASELINE.json',ROOT/'validation/v17_mechanisms/INHERITANCE_BOUNDARY.md',ROOT/'validation/v17_release_documentation/LINEAGE_PROVENANCE.json']
    return sorted(set(paths))

def sources():return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files()}


def snapshot_evidence(audit_directory=None, plan_path=None):
    """Copy finalized external evidence byte-for-byte before binding source hashes."""
    require(audit_directory is not None and plan_path is not None,
            'new study requires explicit audit_directory and plan_path; historical siblings are not implicit inputs')
    audit_directory=Path(audit_directory).resolve();plan_path=Path(plan_path).resolve()
    require(audit_directory.is_dir() and plan_path.is_file(), 'explicit audit directory and plan file must exist')
    directory=ROOT/'validation/v17_assay/audit_sources';directory.mkdir(exist_ok=True)
    origins=[]
    for original in sorted(p for p in audit_directory.iterdir() if p.is_file() and p.suffix in ('.py','.md','.json','.log','.txt')):
        target=directory/original.name
        if target.exists():require(target.read_bytes()==original.read_bytes(),'audit snapshot changed; preserve prior freeze')
        else:shutil.copyfile(original,target)
        origins.append(dict(original=str(original),snapshot=str(target.relative_to(ROOT)),sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
    require(any(Path(x['snapshot']).name.startswith('runner_') and Path(x['snapshot']).suffix=='.py' for x in origins) and any(Path(x['snapshot']).name.startswith('assay_') and Path(x['snapshot']).suffix=='.py' for x in origins),'final independent audit sources required')
    original=plan_path;target=ROOT/'validation/v17_assay/PLAN_SNAPSHOT.md'
    if target.exists():require(target.read_bytes()==original.read_bytes(),'plan snapshot changed')
    else:shutil.copyfile(original,target)
    return origins


def initial_world(seed):
    w,info=make_world(seed=seed,probability=design.PROBABILITY,ceiling=72,exit_enabled=False,rebates=(0,0,0),audit_effective=True,horizon=36,movement_fee_per_adult=0)
    require(w.tick==0,'initialization stepped')
    before=state_hash(w);checked_report(w);after=state_hash(w)
    return w,dict(seed=seed,config=asdict(w.config),mechanisms=asdict(w.mechanism_config),technology=typed(w.technology),
        initial_food=ledgers.food_stocks(w),initial_inventory=w.inventory(),state=typed(w.__dict__),globals=global_state(),state_hash=after,
        initial_report_check=dict(before=before,after=after,includes_all_rng=True))


def freeze(path, *, audit_directory=None, plan_path=None):
    path=Path(path);require(not path.exists(),'freeze exists; never overwrite')
    origins=snapshot_evidence(audit_directory, plan_path);source_map=sources();entries=[];states=[]
    scan=[p for base in (ROOT/'validation', ROOT/'history/frozen') for pattern in ('attempt.json', 'admissions/*.json', 'freeze.json') for p in base.rglob(pattern)]
    def prior_seed(value):
        if isinstance(value,dict):return any((key in ('seed','state_seed') and item in design.SEEDS if type(item) is int else False) or prior_seed(item) for key,item in value.items())
        if isinstance(value,list):return any(prior_seed(item) for item in value)
        return False
    prior=[str(p.relative_to(ROOT)) for p in scan if prior_seed(json.loads(p.read_text()))]
    require(not prior,'prior evaluation-seed attempt/admission found; no unseen-state claim')
    for seed in design.SEEDS:
        w,initial=initial_world(seed);states.append(dict(seed=seed,initial=exact_json(initial)))
    shard=path.parent/'initial_states.json.gz';require(not shard.exists(),'initial shard exists')
    write_json(shard,dict(schema='institutional-assay-initials/v1',entries=states))
    sha=hashlib.sha256(shard.read_bytes()).hexdigest()
    for i,item in enumerate(states):
        initial=item['initial'];entries.append(dict(seed=item['seed'],initial_ref=dict(path=shard.name,index=i,sha256=sha,initial_hash=digest(initial),state_hash=initial['state_hash']),
            config=initial['config'],mechanisms=initial['mechanisms'],technology=initial['technology'],initial_food=initial['initial_food']))
    contexts=design.contexts();joints=design.joint_cells()
    require(sum(sum(b['horizon'] for b in design.branches(c)) for c in contexts)+sum(c['horizon'] for c in joints)==design.BRANCH_TICKS,'budget design')
    require(sources()==source_map,'source changed during freeze')
    result=dict(schema='institutional-first-decision-freeze/v1',runtime=dict(python=sys.version,platform=platform.platform()),
        scope='finite paired local incentive and simultaneous-policy assay; not constitutions, population generalization or ESS',
        sources=source_map,audit_origins=origins,initials=entries,contexts=contexts,joint_cells=joints,
        branch_specifications=design.branches(contexts[0]),planning_seed_maps={str(seed):{str(stream):planning_seeds(seed,stream) for stream in design.STREAMS} for seed in design.SEEDS},
        branch_budget=design.BRANCH_TICKS,warmup_budget=design.WARMUP_TICKS,probability=design.PROBABILITY,conditions=design.CONDITIONS,
        protocol_hash=source_map['validation/v17_assay/PROTOCOL.md'],prior_attempt_scan=dict(scope='active validation and history/frozen attempt/admission/freeze records recursively keyed seed/state_seed equal to either evaluation seed',found=prior))
    result['freeze_hash']=digest(result);write_json(path,result);return result['freeze_hash']


def load_initial(entry,manifest_directory):
    ref=entry['initial_ref'];path=Path(manifest_directory)/ref['path']
    require(path.parent.resolve()==Path(manifest_directory).resolve(),'initial path escape')
    require(hashlib.sha256(path.read_bytes()).hexdigest()==ref['sha256'],'initial shard bytes')
    with gzip.open(path,'rt') as f:item=json.load(f)['entries'][ref['index']]
    require(item['seed']==entry['seed'],'initial seed reference')
    data=item['initial'];require(digest(data)==ref['initial_hash'] and data['state_hash']==ref['state_hash']==digest([data['state'],data['globals']]),'typed initial digest')
    require(all(data[k]==entry[k] for k in ('config','mechanisms','technology','initial_food')),'initial metadata reference')
    return data


def read_manifest(path,approval):
    result=json.loads(Path(path).read_text());claimed=result.pop('freeze_hash')
    require(digest(result)==claimed and approval==claimed,'explicit matching root-reviewed digest required')
    require(result['sources']==sources(),'source identity changed')
    require(result['contexts']==design.contexts() and result['joint_cells']==design.joint_cells(),'matrix changed')
    require(result['branch_budget']==15840 and result['warmup_budget']==24 and result['probability']==.65,'budget/fertility changed')
    return result


def read_payoff(path):
    with gzip.open(Path(path)/'payoffs.json.gz','rt') as f:return json.load(f)


def select_context(context,destination):
    directory=Path(destination)/'planning'/context['id'];choices={}
    for horizon in design.PLANNING_HORIZONS:
        table={}
        for spec in design.branches(context):
            if spec['kind']=='planning' and spec['horizon']==horizon:
                payoff=read_payoff(directory/spec['id'])
                require(payoff['provenance']['context']==context and payoff['provenance']['branch']==spec,'planning context metadata')
                table[(spec['rebate'],spec['divert'],spec['stream'])]=payoff
        for field in ('base_snapshot_hash','base_physical_hash','source_hash','actors_hash'):
            require(len({p['provenance'][field] for p in table.values()})==1,'mixed planning provenance: '+field)
        require(all(p['first_tick']==design.WARMUP+1 for p in table.values()),'planning warmup time mismatch')
        choices[str(horizon)]=dict(primary=scoring.authorize(table,context['seed'],context['site'],horizon),stock0=scoring.authorize(table,context['seed'],context['site'],horizon,stock_weight=F(0)))
    # Both paid runs retain identical prefixes under their same planning stream.
    for stream in design.STREAMS:
        for rebate in design.REBATES:
            for divert in design.FIRST_ACTIONS:
                files=[directory/f'plan_h{h}_s{stream}_r{rebate}_d{int(divert)}'/'ticks.jsonl.gz' for h in (12,24)]
                with gzip.open(files[0],'rt') as a,gzip.open(files[1],'rt') as b:
                    short=[json.loads(x) for x in a];long=[json.loads(x) for x in b]
                require(short==long[:12],'planning12/24 common-stream prefix mismatch')
    result=dict(context=context,choices=choices,planning_inputs={str(p.relative_to(Path(destination))):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.glob('*/payoffs.json.gz'))},prefixes_equal=True)
    write_json(Path(destination)/'decisions'/f"{context['id']}.json",result)
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('freeze','verify','run'));parser.add_argument('--freeze',required=True);parser.add_argument('--approval');parser.add_argument('--destination');parser.add_argument('--workers',type=int,default=4);parser.add_argument('--audit-directory');parser.add_argument('--plan-path');args=parser.parse_args()
    if args.mode=='freeze':print(freeze(args.freeze,audit_directory=args.audit_directory,plan_path=args.plan_path));return
    manifest=read_manifest(args.freeze,args.approval)
    if args.mode=='verify':
        for entry in manifest['initials']:load_initial(entry,Path(args.freeze).parent)
        print('sources, matrix, budget and all tick0 states verified');return
    require(args.destination,'destination required')
    from .execution import execute
    print(execute(args.freeze,args.destination,args.approval,args.workers))

if __name__=='__main__':main()
