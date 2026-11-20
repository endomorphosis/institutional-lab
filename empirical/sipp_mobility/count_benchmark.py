"""Descriptive edited-month count benchmark; no independence test p-value."""
from collections import Counter, defaultdict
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
PRIOR=ROOT/'validation/sipp_conditional_ratio/report.json'
PRIOR_HASH='45a5433915e7e2e6c88146ac657a281b867b2c808f72043d34e9c02e4c74a64c'


def independent_distribution(probabilities):
    """Exact Poisson-binomial convolution, including degenerate opportunities."""
    ps=list(probabilities)
    if not ps or any(type(p) not in (int,F) or not 0<=p<=1 for p in ps):
        raise ValueError('nonempty exact probability sequence required')
    dist=[F(1)]
    for p in ps:
        nxt=[F()]*(len(dist)+1)
        for k,x in enumerate(dist):
            nxt[k]+=x*(1-p); nxt[k+1]+=x*p
        dist=nxt
    return dist


def moments(dist):
    return dict(any=1-dist[0],repeat=sum(dist[2:],F()),
                mean=sum((k*p for k,p in enumerate(dist)),F()),
                factorial_second=sum((k*(k-1)*p for k,p in enumerate(dist)),F()))


def benchmark(count_mass,month_mass):
    if len(count_mass)!=12 or len(month_mass)!=11:
        raise ValueError('eleven opportunities required')
    if any(type(x) not in (int,F) or x<0 for x in [*count_mass,*month_mass]):
        raise ValueError('nonnegative exact masses required')
    total=sum(count_mass,F())
    if total<=0 or any(m>total for m in month_mass):raise ValueError('invalid total/month mass')
    actual=[m/total for m in count_mass]
    rates=[m/total for m in month_mass]
    obs=moments(actual)
    if sum(rates,F())!=obs['mean']:raise ValueError('count/month moment mismatch')
    p=obs['mean']/11
    predictions={'homogeneous':independent_distribution([p]*11),
                 'month_specific':independent_distribution(rates)}
    out={}
    for name,dist in predictions.items():
        predicted=moments(dist)
        out[name]=dict(distribution=[encoded(x) for x in dist],moments={k:encoded(v) for k,v in predicted.items()},
                       observed_minus_predicted={k:encoded(obs[k]-v) for k,v in predicted.items()})
    return dict(distribution=[encoded(x) for x in actual],monthly_flag_rates=[encoded(x) for x in rates],
                moments={k:encoded(v) for k,v in obs.items()},fitted_homogeneous_probability=encoded(p),
                benchmarks=out,design_based_p_value=None,
                scope='selected-domain weighted edited-month signal; in-sample descriptive mechanism check')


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
    mass=[F()]*12; people=[0]*12; months=[F()]*11
    for key in matched:
        p=primary[key]
        if not p['complete']:continue
        flags=[int(monthly[key][str(m)])>=2 for m in range(2,13)]
        k=sum(flags); w=p['weight']; people[k]+=1; mass[k]+=w
        for j,flag in enumerate(flags):months[j]+=w*flag
    def decoded(x):return F(x['numerator'])/F(x['denominator'])
    if (len(matched)!=prior['matched_december_people'] or sum(people)!=prior['domain_people']
        or sum(people[2:])!=prior['repeat_people']
        or sum(mass,F())!=decoded(prior['primary_matched_denominator'])
        or sum(mass[2:],F())!=decoded(prior['primary_matched_numerator'])):
        raise ValueError('frozen domain or repeat parity failed')
    return dict(prior_receipt_sha256=PRIOR_HASH,primary_source=prior['primary_source'],
                replicate_source=prior['replicate_source'],primary_no_december=excluded,
                domain_people=sum(people),count_people=people,
                count_weight_mass=[encoded(x) for x in mass],month_weight_mass=[encoded(x) for x in months],
                result=benchmark(mass,months))


if __name__=='__main__':
    import sys
    print(json.dumps(evaluate(sys.argv[1],sys.argv[2]),sort_keys=True,indent=2))
