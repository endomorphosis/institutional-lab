"""Replay a bounded sensitivity on the published SVB P&A projection."""
import csv
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
LIMITS=(0,500,1000,2500,2600,2900,3000,5000,10000,15000)
TERMS=('premium','no_share','commercial','combined','note','nonconforming','equity')

def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def observations(path):
    with path.open(newline='',encoding='utf-8') as file:
        rows={}
        for r in csv.DictReader(file):
            k=r.pop('id')
            if k in rows or r['winning'] not in ('Y','N') or any(r[f] not in ('Y','N')
                    for f in ('note','nonconforming','equity')):
                raise ValueError('bad or repeated bid record')
            for f in ('discount_m','asset_m','discount_pct'):
                r[f]=int(r[f]) if r[f] else None
            if r['discount_m'] is None or r['discount_m']<0:
                raise ValueError('invalid nominal discount')
            rows[k]=r
    if [k for k,r in rows.items() if r['winning']=='Y']!=['W']:
        raise ValueError('missing or ambiguous winner')
    return rows

def sensitivity(gaps,b):
    if b<0:
        raise ValueError('radius must be nonnegative')
    always=[k for k,d in gaps.items() if d+b<0]
    possible=[k for k,d in gaps.items() if d-b<0]
    ties=[k for k,d in gaps.items() if -b<=d<=b]
    return dict(bound_m=b,guaranteed_strictly_lower=always,possibly_strictly_lower=possible,
        tie_possible=ties,best_strict_rank=1+len(always),worst_strict_rank=1+len(possible),
        best_rank_all_relative_offsets_m=b,worst_rank_all_relative_offsets_m=-b)

def evaluate(rows):
    winner=rows['W']
    all_deposits={k:r for k,r in rows.items() if r['deposits']=='All Deposits'}
    screens=dict(all_pa=rows,all_deposits_label=all_deposits,
        same_printed_single_assets={k:r for k,r in all_deposits.items() if r['asset_m']==winner['asset_m']},
        same_printed_terms={k:r for k,r in all_deposits.items() if
                            all(r[f]==winner[f] for f in TERMS)})
    result={}
    for name,bids in screens.items():
        gaps={k:r['discount_m']-winner['discount_m'] for k,r in bids.items() if k!='W'}
        percent_better=[k for k,r in bids.items() if
                        r['discount_pct'] is not None and r['discount_pct']<winner['discount_pct']]
        win_size=winner['asset_m']
        result[name]=dict(rows=list(bids),
          lower_nominal=[k for k,d in gaps.items() if d<0],
          lower_percent=percent_better, nominal_gaps_m=gaps,
          tie_relative_offset_m={k:-d for k,d in gaps.items()},
          no_single_published_percent=[k for k,r in bids.items() if r['discount_pct'] is None],
          same_printed_assets=[k for k,r in bids.items() if r['asset_m']==win_size],
          sensitivity=[sensitivity(gaps,b) for b in LIMITS])
    return result

def report():
    p=HERE/'rows.csv'
    pins=json.loads((HERE/'sources.json').read_text(encoding='utf-8'))
    sha=file_sha(p)
    if sha!=pins['projection']['sha256'] or p.stat().st_size!=pins['projection']['bytes']:
        raise ValueError('projection hash or length changed')
    return dict(schema='institutional-lab/fdic-bid-comparability/v1',
        usd_unit='millions',projection_sha256=sha,scopes=evaluate(observations(p)))

if __name__=='__main__':
    print(json.dumps(report(),indent=2,sort_keys=True))
