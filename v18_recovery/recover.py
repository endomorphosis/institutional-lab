"""Separately authorized infrastructure recovery; never edits original sources/results."""
import argparse, gzip, hashlib, json, os, platform, shutil, sys, traceback
from pathlib import Path
from dataclasses import replace
ROOT=Path(__file__).resolve().parent.parent
SCIENCE=ROOT/'institutional_lab_v18'
sys.path.insert(0,str(SCIENCE))
from validation.v18_assay import runner as r
from validation.v17_assay.state import canonical_json,digest,require,write_json,state_hash
ORIGINAL=SCIENCE/'validation/v18_assay/results'
ORIGINAL_FREEZE=SCIENCE/'validation/v18_assay/freeze.json'
ORIGINAL_GO='1ba3e21e14b6cc7c1afe276e92ad60254ce19c317e73598fb7a1207fb4180946'
SEAL=ROOT/'v18_recovery/audit_sources/FIRST_ATTEMPT_FILES.json'
INTERRUPTED='planning/joint_s17002_favorable_p3/r1_b1_honest'
HERE=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):
    path=Path(path)
    if path.suffix=='.gz':
        with gzip.open(path,'rt') as f:return json.load(f)
    return json.loads(path.read_text())
def no_overwrite(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:json.dump(canonical_json(value),f,sort_keys=True,indent=2)

def relative_link(link,target,is_directory=False):
    link=Path(link);target=Path(target).resolve()
    link.symlink_to(os.path.relpath(target,link.parent.resolve()),target_is_directory=is_directory)
    require(link.resolve()==target,'relative artifact reference mismatch')

def own_sources():
    paths=[HERE/'recover.py',HERE/'RECOVERY_PLAN.md',HERE/'INCIDENT.json',HERE/'test_recovery.py',SEAL]
    paths += [p for p in (HERE/'audit_sources').glob('*') if p.is_file()]
    return {str(p.relative_to(ROOT)):sha(p) for p in paths}

def verify_original():
    frozen,h=r.read_freeze(ORIGINAL_FREEZE,ORIGINAL_GO)
    require(frozen['runtime']==dict(python=sys.version,platform=platform.platform()),'runtime drift')
    seal=load(SEAL);actual={str(p.relative_to(ORIGINAL)) for p in ORIGINAL.rglob('*') if p.is_file()}
    require(actual==set(seal),'original result inventory changed')
    for name,v in seal.items():
        p=ORIGINAL/name;require(p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'original artifact changed: '+name)
    require(not (ORIGINAL/'PLANNING_COMMITMENT.json').exists() and not (ORIGINAL/'STOP.json').exists(),'unexpected original terminal/commit state')
    marker=ORIGINAL_FREEZE.with_name(f'consumed_{ORIGINAL_GO}.json')
    backup=SEAL.parent/marker.name
    require(marker.read_bytes()==backup.read_bytes(),'original consumed marker changed')
    admissions=[load(p) for p in sorted((ORIGINAL/'admissions').glob('*.json'))]
    keys=[a['key'] for a in admissions]
    completed={str(p.parent.relative_to(ORIGINAL)) for p in ORIGINAL.glob('planning/*/*/completion.json')}
    require(len(keys)==172 and len(set(keys))==172 and len(completed)==171,'unexpected original counts')
    require(set(keys)-completed=={INTERRUPTED},'wrong interrupted branch')
    require(set(keys)<=set(r.registry()),'off-matrix original admission')
    return frozen,keys,completed

def compare_ticks(a,b):
    with gzip.open(Path(a)/'ticks.jsonl.gz','rt') as fa,gzip.open(Path(b)/'ticks.jsonl.gz','rt') as fb:
        aa=[json.loads(x) for x in fa];bb=[json.loads(x) for x in fb]
    require(len(aa)==len(bb)==12 and aa==bb,'replay tick rows differ')
    return dict(ticks=12,canonical_rows_hash=digest(aa),equal=True)

def freeze(path):
    frozen,keys,completed=verify_original()
    value=dict(schema='v18-infrastructure-recovery-v1',original_freeze=ORIGINAL_GO,sources=own_sources(),
        interrupted=INTERRUPTED,completed=sorted(completed),admitted=keys,
        new_logical_branches=260,logical_branches=432,logical_branch_ticks=5184,
        original_warmup_ticks=24,supplementary_warmup_replay_ticks=24,supplementary_branch_replay_ticks=12,
        total_physical_ticks=5244,runtime=frozen['runtime'],original_root=str(ORIGINAL))
    value['recovery_hash']=digest(value);no_overwrite(path,value);return value['recovery_hash']

def read_amendment(path,go):
    value=load(path);h=value.pop('recovery_hash')
    require(go==h==digest(value),'explicit matching recovery GO required')
    require(value['sources']==own_sources(),'recovery source/incident/seal drift')
    expected=dict(original_freeze=ORIGINAL_GO,interrupted=INTERRUPTED,new_logical_branches=260,logical_branches=432,logical_branch_ticks=5184,original_warmup_ticks=24,supplementary_warmup_replay_ticks=24,supplementary_branch_replay_ticks=12,total_physical_ticks=5244,runtime=dict(python=sys.version,platform=platform.platform()))
    require(all(value.get(k)==v for k,v in expected.items()),'wrong recovery scope/runtime')
    return value,h

def execute(manifest,go,destination):
    amendment,ah=read_amendment(manifest,go);frozen,admitted,completed=verify_original()
    require(admitted==amendment['admitted'] and sorted(completed)==amendment['completed'],'changed admission state')
    root=Path(destination);require(not root.exists(),'recovery output exists')
    no_overwrite(Path(manifest).with_name(f'consumed_recovery_{ah}.json'),dict(recovery_hash=ah,output=str(root.resolve())))
    root.mkdir(parents=True);no_overwrite(root/'RECOVERY_MANIFEST.json',dict(amendment,recovery_hash=ah))
    write_json(root/'manifest.json',dict(frozen,freeze_hash=ORIGINAL_GO))
    for p in sorted((ORIGINAL/'admissions').glob('*.json')):
        dst=root/'admissions'/p.name;dst.parent.mkdir(exist_ok=True);shutil.copyfile(p,dst)
    new_count=0;replay_count=0;snapshots={};tables={}
    try:
        # Replay, not value decoding: preserves the factory's mutable alias graph.
        for seed in r.design.SEEDS:
            require(r.sources()==frozen['sources'] and own_sources()==amendment['sources'],'source changed')
            no_overwrite(root/'supplementary_attempts'/f'warmup_s{seed}.json',dict(kind='warmup_replay',ticks=12,not_new_replicate=True))
            w,initial=r.initial_world(seed)
            require(canonical_json(initial)==load(ORIGINAL/f'warmup_initial_s{seed}.json.gz'),'warmup initial mismatch')
            path=root/'supplementary_warmup'/f's{seed}'
            r.trajectory(w,path,dict(seed=seed,source_hash=ORIGINAL_GO,kind='warmup'),lambda t:[dict(rebate=0,divert=False) for _ in range(3)])
            comparison=compare_ticks(ORIGINAL/f'warmup/s{seed}',path)
            require(load(path/'endpoint_state.json.gz')==load(ORIGINAL/f'warmup/s{seed}/endpoint_state.json.gz'),'warmup endpoint mismatch')
            no_overwrite(root/'replay_checks'/f'warmup_s{seed}.json',comparison);snapshots[seed]=w
        for key in sorted(completed):
            target=(ORIGINAL/key).resolve();link=root/key;link.parent.mkdir(parents=True,exist_ok=True)
            relative_link(link,target,is_directory=True);require(link.resolve()==target,'wrong original reference')
        for seed in r.design.SEEDS:
            relative_link(root/f'warmup_initial_s{seed}.json.gz',(ORIGINAL/f'warmup_initial_s{seed}.json.gz').resolve())
        relative_link(root/'warmup',(ORIGINAL/'warmup').resolve(),is_directory=True)
        for stage in ('planning','heldout'):
            if stage=='heldout':
                commitment={c['id']:r.summarize(tables[c['id']],r.baseline_actions(c)[c['permutation'].index('owner')]) for c in r.contexts()}
                no_overwrite(root/'PLANNING_COMMITMENT.json',commitment);commit_hash=sha(root/'PLANNING_COMMITMENT.json')
            for c in r.contexts():
                table={};site=c['permutation'].index('owner');snapshot=snapshots[c['seed']]
                actors=r.scoring.actors_at_decision(snapshot);base=r.baseline_actions(c)
                for action in r.MENU:
                    key=f'{stage}/{c["id"]}/{r.branch_id(action)}'
                    require(key in frozen['registry'],'off-matrix recovery key')
                    if key in completed:
                        table[r.branch_id(action)]=load(root/key/'payoffs.json.gz');continue
                    require(r.sources()==frozen['sources'] and own_sources()==amendment['sources'],'source changed before admission')
                    if stage=='heldout':require(sha(root/'PLANNING_COMMITMENT.json')==commit_hash,'planning commitment changed')
                    if key==INTERRUPTED:
                        require(replay_count==0 and key in admitted,'duplicate/wrong interrupted replay')
                        replay_count+=1;no_overwrite(root/'supplementary_attempts'/'branch_replay.json',dict(key=key,ticks=12,original_admission=172,not_new_replicate=True))
                    else:
                        require(key not in admitted and new_count<260,'duplicate/excess new admission')
                        admitted.append(key);new_count+=1
                        no_overwrite(root/'admissions'/f'{len(admitted):04d}.json',dict(key=key,ticks=12,source_hash=ORIGINAL_GO))
                    w=r.clone_world(snapshot,r.seeds(c['seed'],stage));w.mechanism_config=replace(w.mechanism_config,**r.design.CONDITIONS['favorable'],owner_exit_restriction_enabled=True)
                    metadata=dict(context=c,site=site,action=action,stage=stage,source_hash=ORIGINAL_GO,base_snapshot_hash=state_hash(snapshot),rng_seeds=r.seeds(c['seed'],stage))
                    result=r.trajectory(w,root/key,metadata,lambda t:r.actions_at(base,site,actors['executives'][site],action,t),actors)
                    if key==INTERRUPTED:
                        require(load(root/key/'initialization.json')==load(ORIGINAL/key/'initialization.json'),'interrupted initial mismatch')
                        no_overwrite(root/'replay_checks'/'interrupted_branch.json',compare_ticks(ORIGINAL/key,root/key))
                    table[r.branch_id(action)]=result
                if stage=='planning':tables[c['id']]=table
                else:write_json(root/'heldout_tables'/f'{c["id"]}.json.gz',table)
        require(new_count==260 and replay_count==1 and len(admitted)==432 and set(admitted)==set(r.registry()),'recovery budget/completeness')
        verify_original();require(own_sources()==amendment['sources'],'recovery source changed')
        no_overwrite(root/'EXECUTION_COMPLETE.json',dict(branches=432,branch_ticks=5184,warmup_ticks=24,source_hash=ORIGINAL_GO,recovery_hash=ah,supplementary_ticks=36,total_physical_ticks=5244))
        from validation.v18_assay.analysis import analyze
        analyze(root)
    except BaseException:
        no_overwrite(root/'STOP.json',dict(status='quarantined',traceback=traceback.format_exc(),new_admissions=new_count,replay_attempts=replay_count,policy='no automatic retry or replacement'))
        raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('freeze','execute'));p.add_argument('--manifest',required=True);p.add_argument('--go');p.add_argument('--output');a=p.parse_args()
    if a.mode=='freeze':print(freeze(a.manifest))
    else:execute(a.manifest,a.go,a.output)
