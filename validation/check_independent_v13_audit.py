"""Independent exact linear solves, not the module's product formula."""
import sys,json
from pathlib import Path
from fractions import Fraction as F
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from institutional_lab.institutional_stationarity import SCENARIOS, transitions,stationary,fixation
from institutional_lab.full_stress_experiments import design,config

def solve(a,b):
    a=[list(row)+[v] for row,v in zip(a,b)];n=len(a)
    for i in range(n):
        k=next(k for k in range(i,n) if a[k][i]);a[i],a[k]=a[k],a[i]
        x=a[i][i];a[i]=[v/x for v in a[i]]
        for j in range(n):
            if j!=i:
                x=a[j][i];a[j]=[v-x*w for v,w in zip(a[j],a[i])]
    return tuple(row[-1] for row in a)
checks=0
for g in SCENARIOS.values():
    for n in (2,3,7):
        for mu in (F(1,10),F(1,2),F(9,10)):
            rows=transitions(g,n,mu);p=[[F(0) for _ in range(n+1)] for _ in range(n+1)]
            for i,(d,s,u) in enumerate(rows):
                p[i][i]=s
                if i:p[i][i-1]=d
                if i<n:p[i][i+1]=u
            a=[[p[j][i]-int(i==j) for j in range(n+1)] for i in range(n)] + [[F(1)]*(n+1)]
            assert solve(a,[F(0)]*n+[F(1)])==stationary(g,n,mu);checks+=1
        rows=transitions(g,n,0)
        a=[];b=[]
        for i in range(1,n):
            d,s,u=rows[i];a.append([F(int(i==j))-(d if j==i-1 else s if j==i else u if j==i+1 else 0) for j in range(1,n)])
            b.append(u if i==n-1 else F(0))
        assert solve(a,b)==fixation(g,n)[1:-1];checks+=1
for cell in design():
    c=config(cell)
    assert 3*c.groups_per_society*c.group_capacity==144
    assert c.maximum_age==24 and c.partnership_limit<=2
    assert max(c.fertility_probability_low,c.fertility_probability_high)<F(2,3)
    assert c.reproductive_enabled
print(json.dumps({'independent_exact_linear_solves':checks,'demographic_config_checks':len(design()),'passed':True}))
# Optional completed-study artifact audit. No simulation or source mutation.
if len(sys.argv)>1:
    import gzip,hashlib,tarfile
    out=Path(sys.argv[1]); frozen=json.loads((out/'design.json').read_text());manifest=json.loads((out/'manifest.json').read_text())
    assert manifest['provenance']==frozen['provenance']
    for name,sha in frozen['provenance']['files_sha256'].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name
    with tarfile.open(out/'sources.tar.gz') as archive:
        for name,sha in frozen['provenance']['files_sha256'].items():
            assert hashlib.sha256(archive.extractfile(name).read()).hexdigest()==sha,name
    for a in manifest['artifacts']:
        p=out/a['filename'];assert p.stat().st_size==a['bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']
    rows=[]
    for p in sorted(out.glob('raw_part*.jsonl.gz')):
        with gzip.open(p,'rt') as f:rows += [json.loads(line) for line in f]
    expected={(c['condition_id'],s) for c in frozen['design'] for s in frozen['seeds']}
    assert len(rows)==len(expected)==432
    assert {(r['condition_id'],r['seed']) for r in rows}==expected
    aggregate={}
    for r in rows:
        t=r['actual_ticks'];assert 0<=t<=frozen['horizon']
        assert [s['tick'] for s in r['history']]==list(range(t+1))
        assert [s['tick'] for s in r['institution_history']]==list(range(t+1))
        assert r['history'][-1]['population']==r['population']
        assert all(s['population']>0 for s in r['history'][:-1])
        assert r['population']==36+r['births']-r['deaths']
        assert r['ledger']['balance']==r['observed']['mineral_ledger']['balance']==0
        assert 'trait_counts' in r['observed']
        if r['population']==0:
            assert r['stopped_reason']=='demographic_absorption' and r['extinction_tick']==t
        else:
            assert r['stopped_reason']=='horizon_censored' and r['extinction_tick'] is None and t==frozen['horizon']
        for layer,events in r['event_counts'].items():
            aggregate.setdefault(layer,0);aggregate[layer]+=sum(events.values())
    print(json.dumps({'raw_worlds_verified':len(rows),'actual_ticks':sum(r['actual_ticks'] for r in rows),'extinct':sum(r['population']==0 for r in rows),'event_counts_by_layer':aggregate,'artifact_provenance_passed':True}))
