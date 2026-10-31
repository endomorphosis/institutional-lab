"""Post-freeze independent reconciliation only; no new endpoint or simulation.
Reconstruct functional replacement directly from retained ordinary birth/harvest
rather than trusting CohortTracker's reported first-event fields. Frozen source
files are never edited by this supplemental evidence checker.
"""
import argparse,gzip,hashlib,json
from pathlib import Path

def read(path):
    with gzip.open(path,'rt') as f:return json.load(f)
def need(ok,why):
    if not ok:raise RuntimeError(why)
def audit(path):
    cohorts=read(path/'cohorts.json.gz')['records'];records={r['pid']:r for r in cohorts}
    initial={r['pid'] for r in cohorts if r['founder']};born={};harvest={};parenthood={};children={}
    with gzip.open(path/'ticks.jsonl.gz','rt') as f:
        for line in f:
            row=json.loads(line)
            for e in row['reproductive_events']:
                if e['event']=='harvest' and e['amount']>0:harvest.setdefault(e['pid'],row['tick'])
                if e['event']=='birth':
                    need(e['pid'] not in born,'duplicate birth ID')
                    born[e['pid']]=(row['tick'],e)
                    for p in e['parents']:
                        parenthood.setdefault(p,row['tick']);children.setdefault(p,[]).append(e['pid'])
    need(set(records)==initial|set(born),'cohort membership')
    for pid,r in records.items():
        need(r['first_positive_harvest_tick']==harvest.get(pid),'positive harvest first event')
        need(r['first_reproduction_tick']==parenthood.get(pid),'parenthood first event')
        need(r['children']==children.get(pid,[]),'actual offspring IDs')
        if pid not in initial:
            tick,e=born[pid]
            need(r['birth_tick']==tick and r['parents']==e['parents'],'ordinary birth provenance')
            need(r['birth_endowment']==e['endowment']==0 and e['cost']==4,'ordinary birth funding')
    productive=set(born)&set(harvest);reproductive=set(born)&set(parenthood);joint=productive&reproductive
    summary=json.loads((path/'summary.json').read_text())
    need(summary['productive_born']==len(productive),'productive count')
    need(summary['reproductive_born']==len(reproductive),'reproductive count')
    need(summary['joint_productive_reproductive_born']==len(joint),'joint replacement count')
    descendants=sum(any(p not in initial for p in e['parents']) for _,e in born.values())
    need(summary['descendants_of_post_initial_births']==descendants,'actual descendant count')
    need(summary['criteria']['actual_productive_and_reproductive']==bool(joint),'functional criterion')
    return dict(cell_id=path.name,post_initial_births=len(born),productive=len(productive),reproductive=len(reproductive),joint=len(joint),actual_descendants=descendants,pass_event_reconciliation=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('destination');p.add_argument('--output',required=True);a=p.parse_args()
    root=Path(a.destination);results=[]
    for completion in sorted(root.glob('*/completion.json')):results.append(audit(completion.parent))
    out=dict(scope='post-freeze read-only event reconciliation; no new decision criteria',checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),completed_cells=len(results),results=results)
    Path(a.output).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
