"""Chronological joint edited-month rates on the frozen selected SIPP domain."""
from collections import defaultdict
from fractions import Fraction as F
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile
from .conditional_ratio import encoded
from .ingest import read_records
from .replicate_join import collapse
ROOT=Path(__file__).resolve().parents[2]
PRIOR=ROOT/'validation/sipp_count_benchmark/report.json'
PRIOR_HASH='da7449d062594389334b14dfb57f5056a83a9d53f8dadcc4d47f8ab78461f662'


def summarize(histories):
    total=F(); people=0; months=[F()]*11; joint={(i,j):F() for i in range(11) for j in range(i+1,11)}
    support={p:0 for p in joint}; count_pairs=F(); count_mass=[F()]*12
    for flags,w in histories:
        if len(flags)!=11 or any(type(x) not in (int,bool) or x not in (0,1) for x in flags):
            raise ValueError('eleven binary flags required')
        if type(w) not in (int,F) or w<0:raise ValueError('exact nonnegative weight required')
        total+=w; people+=1; k=sum(flags); count_pairs+=F(w)*k*(k-1)/2; count_mass[k]+=w
        for i,x in enumerate(flags):months[i]+=w*x
        for p in joint:
            x=flags[p[0]]*flags[p[1]]; joint[p]+=w*x; support[p]+=x
    if total<=0:raise ValueError('positive domain mass required')
    if sum(joint.values(),F())!=count_pairs:raise AssertionError('pair/count identity')
    qs=[x/total for x in months]
    expected={p:qs[p[0]]*qs[p[1]] for p in joint}
    observed={p:joint[p]/total for p in joint}
    e=sum(expected.values(),F()); o=sum(observed.values(),F())
    multiplier=o/e if e else None
    feasible=multiplier is not None and multiplier>=1 and multiplier*max(qs)<=1
    def record(pairs):
        n=len(pairs); a=sum((observed[p] for p in pairs),F()); b=sum((expected[p] for p in pairs),F())
        ratio=a/b if b else None
        return dict(calendar_pairs=n,person_pair_opportunities=n*people,
                    raw_joint_pair_occurrences=sum(support[p] for p in pairs),
                    weighted_pair_denominator=encoded(total*n),
                    weighted_joint_pair_mass=encoded(sum((joint[p] for p in pairs),F())),
                    mean_joint_rate=encoded(a/n),mean_independent_rate=encoded(b/n),
                    excess_mean_joint_rate=encoded((a-b)/n),
                    joint_to_independent=encoded(ratio) if ratio is not None else None,
                    relative_to_global_multiplier=encoded(ratio/multiplier) if ratio is not None and multiplier else None,
                    stable_propensity_mean_joint_rate=encoded(multiplier*b/n) if feasible else None)
    return dict(domain_people=people,domain_weight=encoded(total),
                count_weight_mass=[encoded(x) for x in count_mass],month_weight_mass=[encoded(x) for x in months],
                pair_cells=[dict(first_month=i+2,second_month=j+2,**record([(i,j)])) for i,j in joint],
                by_lag=[dict(lag=lag,**record([p for p in joint if p[1]-p[0]==lag])) for lag in range(1,11)],
                adjacent=record([p for p in joint if p[1]-p[0]==1]),
                nonadjacent=record([p for p in joint if p[1]-p[0]>1]),
                joint_pair_sum=encoded(o),half_factorial_second=encoded(count_pairs/total),
                independent_pair_sum=encoded(e),global_multiplier=encoded(multiplier) if multiplier is not None else None,
                stable_propensity=dict(feasible=feasible,active_probability=encoded(1/multiplier) if feasible else None,
                    active_multiplier=encoded(multiplier) if feasible else None,
                    inactive_probability=encoded(1-1/multiplier) if feasible else None),
                design_based_p_value=None,
                scope='in-sample selected weighted edited-month chronology; no causal or population uncertainty claim')


def evaluate(primary_dir,replicate_dir):
    prior_raw=PRIOR.read_bytes()
    if hashlib.sha256(prior_raw).hexdigest()!=PRIOR_HASH:raise ValueError('prior receipt changed')
    prior=json.loads(prior_raw)
    monthly=defaultdict(dict)
    def records():
        for r in read_records(primary_dir,extra_fields=('WPFINWGT',)):
            # Eligibility and code validation remain delegated to frozen collapse.
            monthly[(r['SSUID'],r['PNUM'])][r['MONTHCODE']]=r['TMOVER']
            yield r
    primary,excluded=collapse(records())
    directory=Path(replicate_dir)
    for name,info in prior['replicate_source']['files'].items():
        h=hashlib.sha256()
        with (directory/name).open('rb') as f:
            for block in iter(lambda:f.read(1048576),b''):h.update(block)
        if h.hexdigest()!=info['sha256']:raise ValueError('replicate source hash mismatch')
    fields=[x['name'] for x in json.loads((directory/'rw2023_schema.json').read_text())]
    ix={x:fields.index(x) for x in ('SSUID','PNUM','MONTHCODE','SPANEL','SWAVE')}
    matched=set()
    with zipfile.ZipFile(directory/'rw2023_csv.zip') as z:
        if z.namelist()!=['rw2023.csv']:raise ValueError('unexpected archive member')
        with z.open('rw2023.csv') as raw,io.TextIOWrapper(raw,encoding='utf-8-sig',newline='') as f:
            rows=csv.reader(f,delimiter='|')
            if next(rows)!=[x.lower() for x in fields]:raise ValueError('replicate header mismatch')
            for row in rows:
                if len(row)!=len(fields):raise ValueError('replicate row width mismatch')
                if row[ix['MONTHCODE']].strip()!='12':continue
                key=tuple(row[ix[x]].strip() for x in ('SSUID','PNUM'))
                if key in matched or key not in primary:raise ValueError('replicate key mismatch')
                p=primary[key]
                if tuple(int(row[ix[x]]) for x in ('SPANEL','SWAVE'))!=(p['panel'],p['wave']):
                    raise ValueError('replicate panel mismatch')
                matched.add(key)
    result=summarize(([int(monthly[key][str(m)])>=2 for m in range(2,13)],primary[key]['weight'])
                     for key in matched if primary[key]['complete'])
    if (result['domain_people']!=prior['domain_people']
        or result['count_weight_mass']!=prior['count_weight_mass']
        or result['month_weight_mass']!=prior['month_weight_mass']):
        raise ValueError('frozen domain, count or monthly marginal parity failed')
    return dict(prior_receipt_sha256=PRIOR_HASH,primary_source=prior['primary_source'],
                replicate_source=prior['replicate_source'],primary_no_december=excluded,result=result)


if __name__=='__main__':
    import sys
    print(json.dumps(evaluate(sys.argv[1],sys.argv[2]),sort_keys=True,indent=2))
