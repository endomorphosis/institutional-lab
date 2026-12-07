"""Finite equal-coverage allocation comparisons under unobserved take-up."""
import argparse
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'nhs_transfer_funnel'
OBS_SHA='4aadec988d39fd2a448f9f37ebfc7efff319921491e44a9cbe3c0616fd692c23'
BUDGETS=(1,8,15,27)
SIGNS=('-', '-0', '0', '0+', '+', '-0+')


def strata(source_dir=None):
    raw=(BASE/'observations.json').read_bytes()
    if sha256(raw).hexdigest()!=OBS_SHA:
        raise ValueError('Run470 observation pin drift')
    observed=json.loads(raw)['nottinghamshire']
    n,m,b=(observed[k] for k in ('requests','capacity_identified','accepted_alternative_care'))
    if not (0<=b<=m<=n):
        raise ValueError('Invalid nested observations')
    if source_dir is not None:
        pin=json.loads((BASE/'sources.json').read_text())['nottinghamshire']
        path=source_dir/pin['local_name']
        data=path.read_bytes()
        if sha256(data).hexdigest()!=pin['sha256'] or len(data)!=pin['bytes']:
            raise ValueError('Nottinghamshire source pin mismatch')
        p=str(pin['pdf_page'])
        text=subprocess.check_output(['pdftotext','-layout','-f',p,'-l',p,str(path),'-'],text=True)
        s=' '.join(text.split())
        found=re.search(r'(\d+) requests from patients who had been clinically validated.*?Capacity was identified for (\d+) patients and (\d+) of these patients accepted',s,re.I)
        if found is None or tuple(map(int,found.groups()))!=(n,m,b):
            raise ValueError('Source passage does not match frozen strata')
    return dict(already_accepted=b,resolution_pool=m-b,new_match_pool=n-m)


def overlap(n,w,k):
    if any(type(x) is not int for x in (n,w,k)) or not (0<=w<=n and 0<=k<=n):
        raise ValueError('Require integer subset and action sizes in pool')
    return max(0,k+w-n),min(k,w)


def sign_range(low,high):
    if low>high:
        raise ValueError('Invalid interval')
    return ('-' if low<0 else '')+('0' if low<=0<=high else '')+('+' if high>0 else '')


def compare(n,m,k,x,y):
    if type(n) is not int or type(m) is not int or min(n,m)<=0:
        raise ValueError('Both pools must be positive integer sizes')
    if k>min(n,m):
        raise ValueError('Pure arms must each cover the full budget')
    ar,br=overlap(n,x,k),overlap(m,y,k)
    lo,hi=ar[0]-br[1],ar[1]-br[0]
    ev=Fraction(k*x,n)-Fraction(k*y,m)
    pure_lo,pure_hi=max(ar[0],br[0]),max(ar[1],br[1])
    bounds=[tuple(map(sum,zip(overlap(n,x,a),overlap(m,y,k-a)))) for a in range(k+1)]
    return dict(k=k,x=x,y=y,resolution=list(ar),new_match=list(br),
                resolution_minus_new_match=[lo,hi],uniform_expected_difference=str(ev),
                best_guaranteed=max(v[0] for v in bounds),best_possible=max(v[1] for v in bounds),
                pure_best_guaranteed=pure_lo,pure_best_possible=pure_hi)


def grid(n,m,k):
    signs={s:0 for s in SIGNS}
    uniform={s:0 for s in ('-','0','+')}
    more_hi=more_lo=0
    for x in range(n+1):
        for y in range(m+1):
            q=compare(n,m,k,x,y)
            signs[sign_range(*q['resolution_minus_new_match'])]+=1
            u=x*m-y*n
            uniform[sign_range(u,u)]+=1
            more_hi+=q['best_possible']>q['pure_best_possible']
            more_lo+=q['best_guaranteed']>q['pure_best_guaranteed']
            assert q['best_possible']==min(k,x+y)
            assert q['best_guaranteed']==q['pure_best_guaranteed']
    return dict(k=k,scenario_count=(n+1)*(m+1),realized_sign_counts=signs,
                uniform_expected_sign_counts=uniform,
                split_strictly_improves_possible_count=more_hi,
                split_strictly_improves_guaranteed_count=more_lo)


def build(source_dir=None):
    observed=strata(source_dir)
    n,m=(observed[k] for k in ('resolution_pool','new_match_pool'))
    return dict(strata=observed,grids=[grid(n,m,k) for k in BUDGETS],
                worked=[compare(n,m,15,x,y) for x,y in ((8,10),(24,174),(9,60))])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--sources',type=Path)
    cli.add_argument('--output',type=Path,required=True)
    opt=cli.parse_args()
    opt.output.write_text(json.dumps(build(opt.sources),indent=2,sort_keys=True)+'\n',encoding='utf-8')
