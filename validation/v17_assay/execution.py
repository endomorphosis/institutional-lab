"""Exact-budget phased execution, no-overwrite admission and fail-closed quarantine."""
import fcntl,gzip,hashlib,json,multiprocessing,os,time,traceback
from pathlib import Path
from . import design,runner,branches,scoring,ledgers
from .state import *
SNAPSHOTS={}
SNAPSHOT_HASHES={}
DECISIONS={}
MANIFEST={}
SOURCE_HASH=None
COMMITMENT_HASH=None
SUPERVISOR_PID=None


def atomic_publish(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name(path.name+f'.tmp.{os.getpid()}.{time.time_ns()}')
    try:
        with temp.open('x') as f:
            json.dump(canonical_json(data),f,separators=(',',':'));f.flush();os.fsync(f.fileno())
        try:os.link(temp,path)
        except FileExistsError:return False
        return True
    finally:temp.unlink(missing_ok=True)


def registry():
    result={f'warmup/s{s}':dict(kind='warmup',ticks=12,seed=s) for s in design.SEEDS}
    for context in design.contexts():
        for spec in design.branches(context):
            key=f"{spec['kind']}/{context['id']}/{spec['id']}"
            result[key]=dict(kind=spec['kind'],ticks=spec['horizon'],context=context,branch=spec)
    for cell in design.joint_cells():result[f"joint/{cell['id']}"]=dict(kind='joint',ticks=12,joint=cell)
    return result


def stop(root,reason):
    root=Path(root)
    with (root/'admission.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        return atomic_publish(root/'STOP.json',dict(status='correctness_quarantine',reason=reason,pid=os.getpid(),time_ns=time.time_ns(),policy='halt new admissions; finish admitted diagnostics; no retry/aggregate'))


def admit(root,key):
    root=Path(root);expected=registry();require(key in expected,'off-matrix admission')
    with (root/'admission.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (root/'STOP.json').exists():return False
        require(SUPERVISOR_PID is None or os.getpid()==SUPERVISOR_PID or os.getppid()==SUPERVISOR_PID,'supervisor died; stop new admission')
        require(runner.sources()==MANIFEST['sources'],'source changed before admission')
        receipts=[json.loads(p.read_text()) for p in (root/'admissions').glob('*.json')]
        require(key not in {x['key'] for x in receipts},'duplicate admission')
        item=expected[key];bucket=item['kind']=='warmup'
        total=sum(x['ticks'] for x in receipts if (x['kind']=='warmup')==bucket)+item['ticks']
        require(total <= (design.WARMUP_TICKS if bucket else design.BRANCH_TICKS),'attempt budget exceeded')
        require(atomic_publish(root/'admissions'/(hashlib.sha256(key.encode()).hexdigest()+'.json'),dict(key=key,**item,pid=os.getpid(),time_ns=time.time_ns())),'admission race')
    return True


def warmup(root,manifest_path):
    for entry in MANIFEST['initials']:
        seed=entry['seed'];key=f'warmup/s{seed}';require(admit(root,key),'warmup admission stopped')
        destination=Path(root)/key;destination.mkdir(parents=True)
        write_json(destination/'attempt.json',dict(seed=seed,status='started',ticks=12))
        w=None
        try:
            w,initial=runner.initial_world(seed)
            expected=runner.load_initial(entry,Path(manifest_path).parent)
            require(canonical_json(initial)==expected,'frozen tick0 initialization mismatch')
            globals_hash=digest(global_state())
            with gzip.open(destination/'ticks.jsonl.gz','wt') as out:
                for _ in range(12):
                    before=ledgers.capture(w);w.step();w.check();row=ledgers.row(w,before)
                    require(digest(global_state())==globals_hash,'warmup global mutation')
                    out.write(json.dumps(canonical_json(row),separators=(',',':'))+'\n');out.flush()
            before_report=state_hash(w);report=checked_report(w);after_report=state_hash(w)
            require(before_report==after_report,'warmup report mutation')
            write_json(destination/'endpoint_state.json.gz',dict(world=typed(w.__dict__),globals_hash=globals_hash,state_hash=after_report))
            write_json(destination/'endpoint_report.json.gz',report)
            write_json(destination/'completion.json',dict(seed=seed,status='complete',ticks=12,state_hash=after_report,
                initial_state_hash=initial['state_hash'],report_check=dict(before=before_report,after=after_report,globals_before=globals_hash,globals_after=digest(global_state()),includes_all_rng=True),
                rng_hashes={name:digest(typed(getattr(w,name))) for name in RNG_FIELDS},actors=scoring.actors_at_decision(w)))
            SNAPSHOTS[seed]=w;SNAPSHOT_HASHES[seed]=after_report
        except BaseException:
            write_json(destination/'failure.json',dict(status='quarantined',actual_ticks=None if w is None else w.tick,traceback=traceback.format_exc()))
            raise


def check_commitment(root):
    path=Path(root)/'PLANNING_COMMITMENT.json';value=json.loads(path.read_text());claimed=value.pop('commitment_hash')
    require(claimed==COMMITMENT_HASH==digest(value),'planning commitment changed')
    for name,sha in value['decision_files'].items():require(hashlib.sha256((Path(root)/name).read_bytes()).hexdigest()==sha,'decision file changed after commitment')
    return value


def stage_worker(stage,worker,jobs,root):
    current=None;completed=[]
    try:
        for job in jobs:
            if (Path(root)/'STOP.json').exists():break
            if stage in ('planning','evaluation'):
                context=job;world=SNAPSHOTS[context['seed']]
                for spec in design.branches(context):
                    if spec['kind']!=stage:continue
                    current=f"{stage}/{context['id']}/{spec['id']}"
                    if stage=='evaluation':check_commitment(root)
                    if not admit(root,current):break
                    branches.run_branch(world,context,spec,Path(root)/current,SNAPSHOT_HASHES[context['seed']],SOURCE_HASH)
                    completed.append(current)
                if stage=='planning' and not (Path(root)/'STOP.json').exists():runner.select_context(context,root)
            else:
                cell=job;current=f"joint/{cell['id']}";check_commitment(root)
                if not admit(root,current):break
                decisions=[DECISIONS[f"s{cell['seed']}_{cell['condition']}_g{i}"]['choices']['12']['primary'] for i in range(3)]
                branches.run_joint(SNAPSHOTS[cell['seed']],cell,decisions,Path(root)/current,SNAPSHOT_HASHES[cell['seed']],SOURCE_HASH,COMMITMENT_HASH)
                completed.append(current)
        atomic_publish(Path(root)/'workers'/f'{stage}_{worker}.json',dict(status='halted' if (Path(root)/'STOP.json').exists() else 'complete',jobs=jobs,completed=completed,pid=os.getpid()))
    except BaseException:
        detail=traceback.format_exc();stop(root,detail)
        atomic_publish(Path(root)/'workers'/f'{stage}_{worker}.json',dict(status='failed',current=current,traceback=detail,pid=os.getpid()))
        raise


def run_stage(stage,jobs,root,workers):
    require('fork' in multiprocessing.get_all_start_methods(),'frozen execution requires POSIX fork')
    partitions=[jobs[i::workers] for i in range(workers)]
    context=multiprocessing.get_context('fork');processes=[]
    try:
        for i,part in enumerate(partitions):
            p=context.Process(target=stage_worker,args=(stage,i,part,str(root)));p.start();processes.append(p)
        while any(p.is_alive() for p in processes):
            for i,p in enumerate(processes):
                if p.exitcode is not None and p.exitcode!=0:stop(root,f'{stage} worker{i} exited {p.exitcode}')
            time.sleep(.25)
        for p in processes:p.join()
    except BaseException:
        stop(root,traceback.format_exc())
        for p in processes:p.join()
        raise
    require(not (Path(root)/'STOP.json').exists(),'correctness stop')
    for i,p in enumerate(processes):
        require(p.exitcode==0,'worker exit failure')
        status=json.loads((Path(root)/'workers'/f'{stage}_{i}.json').read_text())
        require(status['status']=='complete' and status['jobs']==partitions[i],'worker partition status mismatch')
        expected=[]
        for job in partitions[i]:
            if stage=='joint':expected.append(f"joint/{job['id']}")
            else:expected += [f"{stage}/{job['id']}/{b['id']}" for b in design.branches(job) if b['kind']==stage]
        require(status['completed']==expected,'worker incomplete branch sequence')
    for seed,w in SNAPSHOTS.items():require(state_hash(w)==SNAPSHOT_HASHES[seed],'parent decision snapshot mutated')


def commit_choices(root):
    global COMMITMENT_HASH
    for context in design.contexts():
        path=Path(root)/'decisions'/f"{context['id']}.json";record=json.loads(path.read_text())
        require(record['context']==context,'decision context mismatch')
        require(len(record['planning_inputs'])==24,'planning table cardinality')
        for name,sha in record['planning_inputs'].items():require(hashlib.sha256((Path(root)/name).read_bytes()).hexdigest()==sha,'planning payoff input changed')
        DECISIONS[context['id']]=record
    value=dict(source_hash=SOURCE_HASH,decision_files={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((Path(root)/'decisions').glob('*.json'))},
        planning_worlds=720,planning_ticks=12960,time_ns=time.time_ns(),evaluation_admissions_so_far=0)
    require(not any(json.loads(p.read_text())['kind'] in ('evaluation','joint') for p in (Path(root)/'admissions').glob('*.json')),'evaluation preceded planning commitment')
    COMMITMENT_HASH=digest(value);value['commitment_hash']=COMMITMENT_HASH
    require(atomic_publish(Path(root)/'PLANNING_COMMITMENT.json',value),'planning commitment exists')


def final_verify(root):
    expected=registry();records=[json.loads(p.read_text()) for p in (Path(root)/'admissions').glob('*.json')]
    require(len(records)==len(expected) and {x['key'] for x in records}==set(expected),'full admission matrix mismatch')
    for item in records:
        require(all(item[k]==v for k,v in expected[item['key']].items()),'admission specification mismatch')
        done=json.loads((Path(root)/item['key']/'completion.json').read_text())
        require(done['status']=='complete' and done['ticks']==item['ticks'],'incomplete attempted trajectory')
        if item['kind']!='warmup':
            payoff=runner.read_payoff(Path(root)/item['key']);require(digest(payoff)==done['payoff_hash'],'retained payoff digest mismatch')
    require(sum(x['ticks'] for x in records if x['kind']!='warmup')==15840 and sum(x['ticks'] for x in records if x['kind']=='warmup')==24,'exact total budget')
    require(runner.sources()==MANIFEST['sources'],'final source changes')
    check_commitment(root)
    return dict(branch_worlds=960,branch_ticks=15840,warmup_worlds=2,warmup_ticks=24,source_hash=SOURCE_HASH,planning_commitment_hash=COMMITMENT_HASH,all_attempts_complete=True)


def execute(manifest_path,destination,approval,workers=4):
    global MANIFEST,SOURCE_HASH,SUPERVISOR_PID
    SUPERVISOR_PID=os.getpid()
    require(type(workers) is int and 1<=workers<=4,'workers must be1..4')
    MANIFEST=runner.read_manifest(manifest_path,approval);SOURCE_HASH=digest(MANIFEST['sources'])
    root=Path(destination).resolve();require(not root.exists(),'existing destination: no automatic resume')
    root.mkdir(parents=True);(root/'admissions').mkdir();(root/'workers').mkdir()
    atomic_publish(root/'execution.json',dict(freeze_hash=approval,source_hash=SOURCE_HASH,workers=workers,start_time_ns=time.time_ns(),process_method='fork; parent snapshots checked unchanged after each stage',budget=dict(branch=15840,warmup=24)))
    try:
        warmup(root,manifest_path)
        run_stage('planning',design.contexts(),root,workers);commit_choices(root)
        run_stage('evaluation',design.contexts(),root,workers)
        run_stage('joint',design.joint_cells(),root,workers)
        verification=final_verify(root)
        from .analysis import aggregate
        summary=aggregate(root)
        atomic_publish(root/'EXECUTION_COMPLETE.json',dict(status='complete',freeze_hash=approval,**verification,end_time_ns=time.time_ns()))
        return summary
    except BaseException:
        stop(root,traceback.format_exc())
        for item in (root/'admissions').glob('*.json'):
            record=json.loads(item.read_text());path=root/record['key']
            if path.exists():atomic_publish(path/'QUARANTINED_DIAGNOSTIC.json',dict(reason='whole assay correctness quarantine; not valid outcome evidence'))
        raise
