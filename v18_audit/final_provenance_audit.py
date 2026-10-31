"""Read-only final metadata, seals, unique budgets and recovery ancestry check."""
import gzip,json,hashlib,sys,os
from pathlib import Path
from audit_retained import ROOT,OUT,DATA,SHA,read,demand,fields
from validation.v18_assay import runner as r
sys.path.insert(0,str(ROOT/'v18_recovery2'))
import recover2 as z

def main():
    final=read(DATA/'EXECUTION_COMPLETE.json')
    demand(not (DATA/'STOP.json').exists(),'final quarantine')
    amendment,h=z.read_amendment(ROOT/'v18_recovery2/recovery2_freeze.json','7152a8af9b853130a1243ec0a52c422a05bbafeb87f1404a12f38977118a0dd5')
    z.verify_previous()
    demand(final['branches']==432 and final['branch_ticks']==5184 and final['warmup_ticks']==24 and final['supplementary_ticks']==72 and final['total_physical_ticks']==5280,'final budget')
    demand(hashlib.sha256((DATA/'PLANNING_COMMITMENT.json').read_bytes()).hexdigest()==z.COMMIT_SHA,'commitment changed')
    admissions=[read(p) for p in sorted((DATA/'admissions').glob('*.json'))]
    demand(len(admissions)==432 and len({a['key'] for a in admissions})==432,'unique admissions')
    warm={seed:read(DATA/f'warmup/s{seed}/endpoint_state.json.gz') for seed in (17001,17002)}
    for a in admissions:
        key=a['key'];e=r.registry()[key];c=e['context'];stage=e['stage'];site=c['permutation'].index('owner');path=DATA/key
        expected=dict(context=c,site=site,action=e['action'],stage=stage,source_hash=SHA,base_snapshot_hash=warm[c['seed']]['state_hash'],rng_seeds=r.seeds(c['seed'],stage))
        demand(read(path/'attempt.json')==expected,'attempt metadata')
        demand(read(path/'completion.json')['metadata']==expected,'completion metadata')
        init=read(path/'initialization.json');demand(all(init[k]==v for k,v in expected.items()),'initialization metadata')
        payoff=read(path/'payoffs.json.gz');pid=fields(warm[c['seed']]['world'])['executives'][1][site][1]
        demand(payoff['payoff']['sites'][site]['original_executive']==pid,'original payoff identity')
    for result in (r.HERE/'results_recovery',DATA):
        checks=[read(p) for p in sorted((result/'replay_checks').glob('*.json'))]
        demand(len(checks)==3 and all(c['equal'] and c['ticks']==12 for c in checks),'replay gate coverage')
        demands=[read(p) for p in (result/'supplementary_attempts').glob('*.json')]
        demand(len(demands)==3 and sum(x['ticks'] for x in demands)==36 and all(x['not_new_replicate'] for x in demands),'supplementary accounting')
    physical_branch_ticks=0;physical_branch_attempts=0;physical_warmup_ticks=0
    for result in (r.HERE/'results',r.HERE/'results_recovery',DATA):
        for stage in ('planning','heldout'):
            if not (result/stage).exists():continue
            for context in (result/stage).iterdir():
                for branch in context.iterdir():
                    if branch.is_symlink():continue
                    with gzip.open(branch/'ticks.jsonl.gz','rt') as stream:n=sum(1 for _ in stream)
                    demand(n==12,'physical retained branch tick count')
                    physical_branch_ticks+=n;physical_branch_attempts+=1
        warm_directory=result/('warmup' if result.name=='results' else 'supplementary_warmup')
        for warmup in warm_directory.iterdir():
            with gzip.open(warmup/'ticks.jsonl.gz','rt') as stream:n=sum(1 for _ in stream)
            demand(n==12,'physical warmup count');physical_warmup_ticks+=n
    demand(physical_branch_attempts==434 and physical_branch_ticks==5208 and physical_warmup_ticks==72,'observed physical execution accounting')
    manifest={}
    # Traverse known registry explicitly: Path.rglob does not follow directory references.
    for key in r.registry():
        for p in sorted((DATA/key).iterdir()):
            if p.is_file():manifest[str(p.relative_to(DATA))]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    (OUT/'FINAL_LOGICAL_BRANCH_ARTIFACTS.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    result=dict(status='PASS',logical_branches=432,logical_branch_ticks=5184,original_warmup_ticks=24,verification_ticks=72,total_physical_ticks=5280,
                metadata_and_original_person_identity='all 432 match frozen registry',commitment_sha256=z.COMMIT_SHA,logical_branch_artifact_files=len(manifest),physical_branch_attempts=physical_branch_attempts,physical_branch_ticks=physical_branch_ticks,physical_warmup_ticks=physical_warmup_ticks,
                prior_seals='all original and recovery1 files/references remain intact',source_chain='74 scientific +14 recovery1 +10 recovery2 hashes match')
    (OUT/'FINAL_PROVENANCE_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
