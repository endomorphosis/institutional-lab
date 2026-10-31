"""Second infrastructure recovery: pinned commitment, no policy reselection."""
import argparse,hashlib,json,os,shutil,sys,traceback
from pathlib import Path
from dataclasses import replace
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'v18_recovery'))
import recover as q
r=q.r
HERE=Path(__file__).resolve().parent
PREVIOUS=r.HERE/'results_recovery'
FIRST_MANIFEST=ROOT/'v18_recovery/recovery_freeze_portable.json'
FIRST_GO='119b2bc0835a07dedccace4a83a280700558f9689cef7919ff54bb6b51f4c154'
COMMIT_SHA='050bcfb0cbe5b9d248fdb7fa02dc43191595a2a06f5370825004acabef813d1d'
INTERRUPTED='heldout/joint_s17002_favorable_p2/r2_b1_honest'
require=q.require;load=q.load;sha=q.sha;write=q.no_overwrite

def own_sources():
    paths=[HERE/'recover2.py',HERE/'test_recovery2.py',HERE/'RECOVERY_PLAN.md',HERE/'INCIDENT.json']
    paths += [p for p in (HERE/'audit_sources').glob('*') if p.is_file()]
    return {str(p.relative_to(ROOT)):sha(p) for p in paths}

def inventory(root):
    files={};links={}
    for directory,dirs,names in os.walk(root,followlinks=True):
        for name in dirs+names:
            p=Path(directory)/name
            if p.is_symlink():links[str(p.relative_to(root))]=os.readlink(p)
        for name in names:
            p=Path(directory)/name;files[str(p.relative_to(root))]=dict(bytes=p.stat().st_size,sha256=sha(p))
    return dict(files=files,links=links)

def verify_previous():
    first,firsthash=q.read_amendment(FIRST_MANIFEST,FIRST_GO)
    scientific,_,_=q.verify_original()
    require(inventory(PREVIOUS)==load(HERE/'audit_sources/PREVIOUS_RESULT_SEAL.json'),'prior recovery inventory/reference changed')
    require(sha(PREVIOUS/'PLANNING_COMMITMENT.json')==COMMIT_SHA,'pinned commitment changed')
    require(not (PREVIOUS/'STOP.json').exists() and not (PREVIOUS/'EXECUTION_COMPLETE.json').exists(),'unexpected prior status')
    marker=FIRST_MANIFEST.with_name(f'consumed_recovery_{FIRST_GO}.json')
    require(marker.read_bytes()==(HERE/'audit_sources'/marker.name).read_bytes(),'prior consumed marker changed')
    admitted=[load(p)['key'] for p in sorted((PREVIOUS/'admissions').glob('*.json'))]
    completed={str(p.parent.relative_to(PREVIOUS)) for stage in ('planning','heldout') for p in PREVIOUS.glob(stage+'/*/*/completion.json')}
    require(len(admitted)==len(set(admitted))==376 and len(completed)==375,'prior counts')
    require(set(admitted)-completed=={INTERRUPTED} and set(admitted)<=set(r.registry()),'prior partial/matrix mismatch')
    require(sum(k.startswith('planning/') for k in completed)==216,'planning incomplete')
    return scientific,first,admitted,completed

def scope():
    return dict(original_freeze=q.ORIGINAL_GO,previous_recovery=FIRST_GO,commitment_sha256=COMMIT_SHA,
        interrupted=INTERRUPTED,new_logical_branches=56,logical_branches=432,logical_branch_ticks=5184,
        original_warmup_ticks=24,previous_supplementary_ticks=36,supplementary_warmup_replay_ticks=24,
        supplementary_branch_replay_ticks=12,total_physical_ticks=5280,
        runtime=dict(python=sys.version,platform=q.platform.platform()))

def freeze(path):
    scientific,first,admitted,completed=verify_previous()
    value=dict(scope(),schema='v18-second-infrastructure-recovery-v1',sources=own_sources(),admitted=admitted,completed=sorted(completed))
    value['recovery_hash']=q.digest(value);write(path,value);return value['recovery_hash']

def read_amendment(path,go):
    value=load(path);h=value.pop('recovery_hash')
    require(go==h==q.digest(value),'matching second recovery GO required')
    require(all(value.get(k)==v for k,v in scope().items()),'second recovery scope/runtime mismatch')
    require(value['sources']==own_sources(),'second recovery source drift')
    return value,h

def execute(manifest,go,destination):
    amendment,ah=read_amendment(manifest,go);frozen,first,admitted,completed=verify_previous()
    require(admitted==amendment['admitted'] and sorted(completed)==amendment['completed'],'prior state changed')
    root=Path(destination);require(not root.exists(),'second output exists')
    write(Path(manifest).with_name(f'consumed_recovery2_{ah}.json'),dict(recovery_hash=ah,output=str(root.resolve())))
    root.mkdir(parents=True);write(root/'RECOVERY_MANIFEST.json',dict(amendment,recovery_hash=ah))
    q.write_json(root/'manifest.json',dict(frozen,freeze_hash=q.ORIGINAL_GO))
    # The established commitment is copied verbatim, NEVER recomputed.
    shutil.copyfile(PREVIOUS/'PLANNING_COMMITMENT.json',root/'PLANNING_COMMITMENT.json')
    require(sha(root/'PLANNING_COMMITMENT.json')==COMMIT_SHA,'commitment copy differs')
    for p in sorted((PREVIOUS/'admissions').glob('*.json')):
        dst=root/'admissions'/p.name;dst.parent.mkdir(exist_ok=True);shutil.copyfile(p,dst)
    new_count=0;replays=0;snapshots={}
    def guards():
        require(r.sources()==frozen['sources'] and q.own_sources()==first['sources'] and own_sources()==amendment['sources'],'source drift')
        require(sha(root/'PLANNING_COMMITMENT.json')==COMMIT_SHA,'pinned commitment drift')
    try:
        for seed in r.design.SEEDS:
            guards();write(root/'supplementary_attempts'/f'warmup_s{seed}.json',dict(ticks=12,not_new_replicate=True))
            w,initial=r.initial_world(seed)
            require(q.canonical_json(initial)==load(q.ORIGINAL/f'warmup_initial_s{seed}.json.gz'),'initial factory mismatch')
            path=root/'supplementary_warmup'/f's{seed}'
            r.trajectory(w,path,dict(seed=seed,source_hash=q.ORIGINAL_GO,kind='warmup'),lambda t:[dict(rebate=0,divert=False) for _ in range(3)])
            comparison=q.compare_ticks(q.ORIGINAL/f'warmup/s{seed}',path)
            require(load(path/'endpoint_state.json.gz')==load(q.ORIGINAL/f'warmup/s{seed}/endpoint_state.json.gz'),'warmup endpoint mismatch')
            write(root/'replay_checks'/f'warmup_s{seed}.json',comparison);snapshots[seed]=w
        for key in sorted(completed):
            link=root/key;link.parent.mkdir(parents=True,exist_ok=True);q.relative_link(link,(PREVIOUS/key).resolve(),is_directory=True)
        q.relative_link(root/'warmup',(q.ORIGINAL/'warmup').resolve(),is_directory=True)
        for seed in r.design.SEEDS:q.relative_link(root/f'warmup_initial_s{seed}.json.gz',(q.ORIGINAL/f'warmup_initial_s{seed}.json.gz').resolve())
        # Only heldout continuation; planning selection is never invoked.
        for c in r.contexts():
            site=c['permutation'].index('owner');snapshot=snapshots[c['seed']]
            actors=r.scoring.actors_at_decision(snapshot);base=r.baseline_actions(c);table={}
            for action in r.MENU:
                key=f'heldout/{c["id"]}/{r.branch_id(action)}'
                if key in completed:table[r.branch_id(action)]=load(root/key/'payoffs.json.gz');continue
                guards();require(key in frozen['registry'],'off-matrix key')
                if key==INTERRUPTED:
                    require(replays==0 and key in admitted,'duplicate replay');replays+=1
                    write(root/'supplementary_attempts/branch_replay.json',dict(key=key,ticks=12,original_admission=376,not_new_replicate=True))
                else:
                    require(key not in admitted and new_count<56,'duplicate/excess admission');admitted.append(key);new_count+=1
                    write(root/'admissions'/f'{len(admitted):04d}.json',dict(key=key,ticks=12,source_hash=q.ORIGINAL_GO))
                w=r.clone_world(snapshot,r.seeds(c['seed'],'heldout'));w.mechanism_config=replace(w.mechanism_config,**r.design.CONDITIONS['favorable'],owner_exit_restriction_enabled=True)
                metadata=dict(context=c,site=site,action=action,stage='heldout',source_hash=q.ORIGINAL_GO,base_snapshot_hash=q.state_hash(snapshot),rng_seeds=r.seeds(c['seed'],'heldout'))
                result=r.trajectory(w,root/key,metadata,lambda t:r.actions_at(base,site,actors['executives'][site],action,t),actors)
                if key==INTERRUPTED:
                    require(load(root/key/'initialization.json')==load(PREVIOUS/key/'initialization.json'),'interrupted initial mismatch')
                    write(root/'replay_checks/interrupted_branch.json',q.compare_ticks(PREVIOUS/key,root/key))
                table[r.branch_id(action)]=result
            q.write_json(root/'heldout_tables'/f'{c["id"]}.json.gz',table)
        require(new_count==56 and replays==1 and len(admitted)==432 and set(admitted)==set(r.registry()),'final budget/matrix mismatch')
        guards();verify_previous()
        write(root/'EXECUTION_COMPLETE.json',dict(branches=432,branch_ticks=5184,warmup_ticks=24,source_hash=q.ORIGINAL_GO,recovery_hash=ah,supplementary_ticks=72,total_physical_ticks=5280,commitment_sha256=COMMIT_SHA))
        from validation.v18_assay.analysis import analyze
        analyze(root)
    except BaseException:
        write(root/'STOP.json',dict(status='quarantined',traceback=traceback.format_exc(),new_admissions=new_count,replay_attempts=replays,policy='no automatic retry/reselection'))
        raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('freeze','execute'));p.add_argument('--manifest',required=True);p.add_argument('--go');p.add_argument('--output');a=p.parse_args()
    if a.mode=='freeze':print(freeze(a.manifest))
    else:execute(a.manifest,a.go,a.output)
