"""Execution-only deterministic sharding; frozen scientific runner is never edited."""
import argparse, hashlib, json, multiprocessing as mp, os, time, traceback, fcntl
from contextlib import contextmanager
from pathlib import Path
from validation.v15_resource_holdout import runner as r

SCIENCE='076f5d69637906ed83cc75df7190884bc55d20d029c60dc733e77dc1ee07c944'
ROOT=Path(__file__).resolve().parents[2]

@contextmanager
def admission_lock(path):
    # POSIX flock is automatically released even when a worker dies abruptly.
    with Path(path).open('a') as handle:
        fcntl.flock(handle.fileno(),fcntl.LOCK_EX)
        try:yield
        finally:fcntl.flock(handle.fileno(),fcntl.LOCK_UN)

def assignments():
    return [[i for i in range(32,160) if (i-32)%3==worker] for worker in range(3)]

def read(path):return json.loads(Path(path).read_text())
def write(path,value):r.write_json(path,value)
def source_hash():return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
def verified_science(path):
    manifest=read(path);claim=manifest.pop('freeze_hash')
    r.require(claim==SCIENCE and r.digest(manifest)==claim,'science manifest digest')
    r.require(manifest['sources']==r.sources(),'frozen science source mismatch')
    r.require([e['cell'] for e in manifest['cells']]==r.cells(),'science matrix mismatch')
    return manifest

def prepare(science,destination,path):
    science=Path(science).resolve();destination=Path(destination).resolve();path=Path(path).resolve()
    r.require(not path.exists(),'execution manifest already exists')
    manifest=verified_science(science);parts=assignments()
    r.require(sorted(sum(parts,[]))==list(range(32,160)),'partition coverage')
    for i,e in enumerate(manifest['cells']):
        if i>=32:r.require(not (destination/e['cell']['id']).exists(),'tail already attempted')
    plan=dict(schema='execution-only-dispatch/v1',science_freeze=str(science),science_hash=SCIENCE,
        destination=str(destination),dispatcher_source=str(Path(__file__).resolve()),dispatcher_sha256=source_hash(),
        original_session=52381,original_liveness='agent verifies tool session52381 and writes original_session_status.json; terminated session permits classifying incomplete prefix diagnostics without an endless wait',original_prefix_indices=list(range(32)),worker_indices=parts,
        max_additional_processes=3,model_changes=False,retention_changes=False,
        failure_policy='publish global admission stop; no new tail admissions; let admitted cells finish; atomically place labeled nonresult admission barrier at next unstarted original-prefix path; preserve every partial artifact',
        normal_original_stop='after prefix32, existing-path guard at actual existing index32 stops before world initialization or attempted-cell mutation; retained separately as expected orchestration admission stop with observed admitted/completed status, not assumed completion')
    plan['execution_hash']=r.digest(plan);write(path,plan);return plan['execution_hash']

def verify_plan(path):
    plan=read(path);claim=plan.pop('execution_hash');r.require(r.digest(plan)==claim,'execution manifest digest')
    r.require(plan['dispatcher_sha256']==source_hash(),'dispatcher changed')
    r.require(plan['worker_indices']==assignments() and plan['original_prefix_indices']==list(range(32)),'execution partition changed')
    manifest=verified_science(plan['science_freeze'])
    return plan,manifest,claim

def publish_stop(directory,kind,detail):
    path=Path(directory)/'STOP_ADMISSIONS.json';path.parent.mkdir(parents=True,exist_ok=True)
    record=dict(kind=kind,detail=detail,time_ns=time.time_ns(),is_scientific_result=False)
    try:
        with path.open('x') as f:json.dump(record,f);f.flush();os.fsync(f.fileno())
    except FileExistsError:pass
    return path

def may_admit(directory,event):return not (event is not None and event.is_set()) and not (Path(directory)/'STOP_ADMISSIONS.json').exists()

def stop_original_admissions(manifest,destination,directory):
    """A labeled file is a guard/barrier, NEVER a world/result directory."""
    evidence=Path(directory)/'original_admission_barrier.json'
    if evidence.exists():return read(evidence)
    destination=Path(destination)
    for index in range(32):
        path=destination/manifest['cells'][index]['cell']['id']
        if path.exists():continue  # Existing directory means already admitted; do not interrupt it.
        record=dict(kind='NONRESULT_ORCHESTRATION_ADMISSION_BARRIER',index=index,path=str(path),
                    time_ns=time.time_ns(),reason='global correctness/orchestration stop; never initialize this cell',is_scientific_result=False)
        try:
            with path.open('x') as f:json.dump(record,f);f.flush();os.fsync(f.fileno())
        except FileExistsError:continue
        write(evidence,record);return record
    record=dict(kind='prefix_already_admitted',time_ns=time.time_ns(),is_scientific_result=False)
    write(evidence,record);return record

def worker(number,plan_path,directory,event,lock):
    directory=Path(directory);status=directory/f'worker{number}_status.json';log=directory/f'worker{number}_admissions.jsonl'
    completed=[]
    try:
        plan,manifest,_=verify_plan(plan_path);destination=Path(plan['destination'])
        for index in plan['worker_indices'][number]:
            with admission_lock(lock):
                if not may_admit(directory,event):
                    write(status,dict(status='admission_stopped',completed=completed));return
                r.require(manifest['sources']==r.sources(),'science source changed before admission')
                entry=manifest['cells'][index];target=destination/entry['cell']['id']
                r.require(not target.exists(),'duplicate/unexpected case admission')
                with log.open('a') as f:f.write(json.dumps(dict(index=index,cell_id=entry['cell']['id'],admitted_ns=time.time_ns()))+'\n');f.flush()
            initial=r.load_initial(entry,Path(plan['science_freeze']).parent)
            result=r.run_cell(entry['cell'],target,initial)
            completed.append(dict(index=index,cell_id=entry['cell']['id'],pass_core_criteria=result['pass_core_criteria'],quarantined_diagnostic=not may_admit(directory,event)))
            write(status,dict(status='running',completed=completed))
        write(status,dict(status='complete',completed=completed))
    except BaseException:
        failure=dict(worker=number,traceback=traceback.format_exc(),completed=completed)
        # Publish stop under the same admission lock. Already-admitted cells may finish.
        with admission_lock(lock):
            publish_stop(directory,'worker_failure',failure)
        write(status,dict(status='failed',**failure))
        raise

def quarantine_diagnostics(manifest,destination,directory):
    destination=Path(destination);directory=Path(directory);stop=read(directory/'STOP_ADMISSIONS.json');cutoff=stop['time_ns']
    while True:
        affected=[];pending=False
        for index,entry in enumerate(manifest['cells']):
            path=destination/entry['cell']['id']
            if not path.is_dir():continue
            completion=path/'completion.json';failure=path/'failure.json'
            if not completion.exists() or completion.stat().st_mtime_ns>=cutoff:
                affected.append(dict(cell_id=entry['cell']['id'],classification='quarantined_diagnostic_not_gate_evidence',completed=completion.exists(),failed=failure.exists()))
                if index<32 and not completion.exists() and not failure.exists():
                    liveness=directory/'original_session_status.json'
                    terminated=liveness.exists() and read(liveness).get('session')==52381 and read(liveness).get('alive') is False
                    if not terminated:pending=True
                    else:affected[-1]['original_session_terminated']=True
        write(directory/'quarantined_diagnostics.json',dict(global_panel_status='quarantined_no_gate_or_aggregate',stop=stop,affected=affected))
        if not pending:return
        time.sleep(1)

def run(plan_path,directory):
    directory=Path(directory);r.require(not directory.exists(),'execution attempt directory exists');directory.mkdir(parents=True)
    plan,manifest,claim=verify_plan(plan_path);destination=Path(plan['destination'])
    write(directory/'start.json',dict(execution_hash=claim,science_hash=SCIENCE,time_ns=time.time_ns()))
    context=mp.get_context('spawn');event=None;lock=str(directory/'admission.lock')
    processes=[context.Process(target=worker,args=(n,str(plan_path),str(directory),event,lock)) for n in range(3)]
    for process in processes:process.start()
    observed_deaths=set()
    while any(p.is_alive() for p in processes):
        failures=list(destination.glob('*/failure.json'))
        if failures:
            with admission_lock(lock):publish_stop(directory,'science_case_failure',dict(paths=[str(p) for p in failures]))
        for number,process in enumerate(processes):
            if process.exitcode is not None and process.exitcode!=0 and number not in observed_deaths:
                observed_deaths.add(number)
                with admission_lock(lock):publish_stop(directory,'worker_exit',dict(worker=number,exitcode=process.exitcode))
        if not may_admit(directory,event):stop_original_admissions(manifest,destination,directory)
        time.sleep(1)
    for process in processes:process.join()
    for number,process in enumerate(processes):
        if process.exitcode!=0:
            with admission_lock(lock):publish_stop(directory,'worker_exit',dict(worker=number,exitcode=process.exitcode))
    if not may_admit(directory,event):
        stop_original_admissions(manifest,destination,directory)
        quarantine_diagnostics(manifest,destination,directory)
        write(directory/'result.json',dict(status='quarantined_orchestration',science_hash=SCIENCE,worker_exitcodes=[p.exitcode for p in processes]));return
    try:
        statuses=[read(directory/f'worker{n}_status.json') for n in range(3)]
        r.require(all(s['status']=='complete' for s in statuses),'missing successful worker completion')
        done_indices=sorted(x['index'] for s in statuses for x in s['completed'])
        r.require(done_indices==list(range(32,160)),'tail not completed exactly once')
        write(directory/'result.json',dict(status='tail_complete',science_hash=SCIENCE,completed_indices=done_indices,worker_exitcodes=[p.exitcode for p in processes]))
        # Original prefix is separately monitored; aggregate only when all160 are complete.
        if all((destination/e['cell']['id']/'completion.json').is_file() for e in manifest['cells']):
            r.require(manifest['sources']==r.sources(),'science source changed at aggregation')
            for e in manifest['cells']:
                path=destination/e['cell']['id'];completion=read(path/'completion.json');summary=read(path/'summary.json')
                r.require(completion['status']=='complete' and completion['ticks']==480 and completion['summary_hash']==r.digest(summary),'invalid completion')
            aggregate=r.aggregate(destination);write(directory/'all160_complete.json',dict(science_hash=SCIENCE,core_pass=aggregate['core_pass'],requires_independent_audit=True))
    except BaseException:
        failure=dict(traceback=traceback.format_exc())
        with admission_lock(lock):publish_stop(directory,'final_orchestration_verification',failure)
        stop_original_admissions(manifest,destination,directory)
        quarantine_diagnostics(manifest,destination,directory)
        write(directory/'result.json',dict(status='quarantined_orchestration',science_hash=SCIENCE,**failure))
        raise

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','verify','run']);p.add_argument('--plan',required=True);p.add_argument('--science');p.add_argument('--destination');p.add_argument('--attempt');a=p.parse_args()
    if a.mode=='prepare':print(prepare(a.science,a.destination,a.plan));return
    if a.mode=='verify':print(verify_plan(a.plan)[2]);return
    r.require(a.attempt,'execution attempt path required');run(a.plan,a.attempt)

if __name__=='__main__':main()
