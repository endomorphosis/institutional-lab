"""Frozen four-process execution only; atomic fail-closed admission and metadata."""
import fcntl, hashlib, json, multiprocessing, os, time, traceback
from pathlib import Path
from validation.v16_headroom import runner as r


def atomic_publish(path, payload):
    """Publish complete fsynced JSON once. Existing bytes are never replaced."""
    path=Path(path);temp=path.with_name(path.name+f'.tmp.{os.getpid()}.{time.time_ns()}')
    try:
        with temp.open('x') as f:
            json.dump(payload,f,sort_keys=True);f.flush();os.fsync(f.fileno())
        try:os.link(temp,path)
        except FileExistsError:return False
        return True
    finally:
        temp.unlink(missing_ok=True)


def assignments(count, workers):
    r.require(type(workers) is int and 1<=workers<=4,'workers must be1..4')
    return [list(range(i,count,workers)) for i in range(workers)]


def stop(root, reason):
    root=Path(root)
    # Same auto-release OS lock linearizes failure publication against admissions.
    with (root/'admission.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        return atomic_publish(root/'STOP.json',dict(status='correctness_quarantine',time_ns=time.time_ns(),pid=os.getpid(),reason=reason,policy='halt new admissions; retain admitted diagnostics; no aggregate or automatic resume'))


def child(manifest_path,destination,worker,indices,approved):
    root=Path(destination)
    try:
        manifest=r.read_manifest(manifest_path,approved)
        completed=[]
        for index in indices:
            with (root/'admission.lock').open('a') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX)
                if (root/'STOP.json').exists():break
                r.require(r.sources()==manifest['sources'],'sources changed before admission')
                entry=manifest['cells'][index];dest=root/entry['cell']['id']
                r.require(not dest.exists(),'attempt exists before admission')
                r.require(atomic_publish(root/'admissions'/f'{index:03}.json',dict(index=index,cell=entry['cell'],worker=worker,pid=os.getpid(),time_ns=time.time_ns())),'duplicate admission')
            r.run_cell(entry['cell'],dest,r.load_initial(entry,Path(manifest_path).parent))
            completed.append(index)
        atomic_publish(root/f'worker{worker}.json',dict(status='complete' if completed==indices else 'halted',completed=completed,indices=indices,pid=os.getpid()))
    except BaseException:
        details=traceback.format_exc();stop(root,details)
        atomic_publish(root/f'worker{worker}.json',dict(status='failed',traceback=details,pid=os.getpid()))
        raise


def execute(manifest_path,destination,approved,workers=4):
    manifest=r.read_manifest(manifest_path,approved)
    root=Path(destination);r.require(not root.exists(),'destination exists; preserve prior attempt')
    root.mkdir(parents=True);(root/'admissions').mkdir()
    partitions=assignments(len(manifest['cells']),workers)
    atomic_publish(root/'execution.json',dict(freeze_hash=approved,workers=workers,partitions=partitions,start_time_ns=time.time_ns(),source_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    context=multiprocessing.get_context('spawn');processes=[]
    try:
        for i,indices in enumerate(partitions):
            p=context.Process(target=child,args=(str(Path(manifest_path).resolve()),str(root.resolve()),i,indices,approved));p.start();processes.append(p)
        while any(p.is_alive() for p in processes):
            for i,p in enumerate(processes):
                if p.exitcode is not None and p.exitcode!=0:stop(root,f'worker{i} abnormal exit {p.exitcode}')
            time.sleep(1)
        for p in processes:p.join()
        for i,p in enumerate(processes):
            r.require(p.exitcode==0,f'worker{i} failed')
            state=json.loads((root/f'worker{i}.json').read_text())
            r.require(state['status']=='complete' and state['completed']==partitions[i],'worker incomplete')
        r.require(not (root/'STOP.json').exists(),'correctness stop present')
        r.require(r.sources()==manifest['sources'],'final sources changed')
        r.require(len(list((root/'admissions').glob('*.json')))==len(manifest['cells']),'admission count mismatch')
        for index,entry in enumerate(manifest['cells']):
            admission=json.loads((root/'admissions'/f'{index:03}.json').read_text())
            r.require(admission['index']==index and admission['cell']==entry['cell'] and index in partitions[admission['worker']],'admission mapping mismatch')
            done=json.loads((root/entry['cell']['id']/'completion.json').read_text())
            r.require(done['status']=='complete' and done['ticks']==480,'incomplete cell')
            summary=json.loads((root/entry['cell']['id']/'summary.json').read_text())
            r.require(done['summary_hash']==r.digest(summary),'completion summary digest mismatch')
        result=r.aggregate(root)
        atomic_publish(root/'EXECUTION_COMPLETE.json',dict(status='complete',worlds=len(manifest['cells']),freeze_hash=approved,end_time_ns=time.time_ns()))
        return result
    except BaseException:
        stop(root,traceback.format_exc())
        # Admitted work may finish as retained diagnostics; never kill partial cells.
        for p in processes:p.join()
        for path in (root/'admissions').glob('*.json'):
            item=json.loads(path.read_text());dest=root/item['cell']['id']
            if dest.exists():atomic_publish(dest/'QUARANTINED_DIAGNOSTIC.json',dict(reason='panel correctness stop; not valid panel evidence',stop_file='../STOP.json'))
        raise
