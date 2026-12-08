"""Weighted linked savings-band changes with bounded aggregate disclosure."""
import argparse
from collections import Counter
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from pathlib import Path
import re

from empirical.shed_panel import report as panel

PIN='96b4c69aa981ba2bdf416daaf8b338bce93762632ba1dbdf3e0d8a8e8881aef4'
MIN_CELL=20
BASE=('Under $100','$100 to $499','$500 to $999','$1,000 to $1,999')
OLD=BASE+('$2,000 or more',)
NEW=BASE+('$2,000 to $4,999','$5,000 or more')
BANDS=(0,1,2)


def band(value,form):
    if value not in form:
        raise ValueError('Unexpected savings response')
    return min(form.index(value),2)


def unique(seen,sid):
    if not re.fullmatch(r'[0-9]+',sid) or sid in seen:
        raise ValueError('Invalid or duplicate survey ID')
    seen.add(sid)


def imputed(flag):
    if flag not in ('0','1'):
        raise ValueError('Invalid imputation flag')
    return flag=='1'


def link(old,new):
    if hashlib.sha256((panel.HERE/'sources.json').read_bytes()).hexdigest()!=PIN:
        raise ValueError('Linked source manifest changed')
    prior={}
    seen=set()
    for sid,v,flag in panel.checked_rows(old,2024,('shedid','EF7','EF7_iflag')):
        unique(seen,sid)
        prior[sid]=(band(v,OLD),imputed(flag))
    seen=set()
    cols=('shedid','panel_weight','dov_ef7','EF7','EF7A','EF7_iflag','EF7A_iflag')
    result=[]
    for sid,w,which,o,a,fo,fa in panel.checked_rows(new,2025,cols):
        unique(seen,sid)
        if which=='1' and not a and fa=='0':
            latest,flag,same=band(o,OLD),imputed(fo),True
        elif which=='0' and not o and fo=='0':
            latest,flag,same=band(a,NEW),imputed(fa),False
        else:
            raise ValueError('Unexpected questionnaire routing')
        if w:
            if sid not in prior:
                raise ValueError('Positive panel weight without prior link')
            before,prior_flag=prior[sid]
            result.append((before,latest,panel.panel_units(w),same,prior_flag or flag))
    if (len(prior),len(seen),len(result))!=(12295,12934,4419):
        raise ValueError('Panel denominator changed')
    return result


def classify(b,threshold):
    if threshold==400 and b==1:
        return (0,1)
    return (int(b==2),)


def measures(a,b):
    return dict(old=a,new=b,both=int(a==b==1),gained=int(a<b),
                lost=int(a>b),switch=int(a!=b),net=b-a)


def statistics(n,mass,threshold):
    total=sum(mass.values())
    if not n or not total:
        raise ValueError('Empty eligible cohort')
    bounds={key:[0,0] for key in measures(0,0)}
    for (a,b),w in mass.items():
        possibilities=[measures(x,y) for x,y in product(classify(a,threshold),
                                                         classify(b,threshold))]
        for key,pair in bounds.items():
            pair[0]+=w*min(r[key] for r in possibilities)
            pair[1]+=w*max(r[key] for r in possibilities)
    ol,ou=bounds['old']
    nl,nu=bounds['new']
    bounds['unlinked_both']=[max(0,ol+nl-total),min(ou,nu)]
    return {k:[round(F(10000*v,total)) for v in x] for k,x in bounds.items()}


def describe(rows):
    counts,mass=Counter(),Counter()
    for a,b,w,_,_ in rows:
        counts[a,b]+=1
        mass[a,b]+=w
    if any(counts[a,b]<MIN_CELL for a,b in product(BANDS,repeat=2)):
        return dict(suppressed=True)
    return dict(n=len(rows),thresholds={str(x):statistics(len(rows),mass,x) for x in (400,500)})


def build(rows):
    frames=dict(same_form=[r for r in rows if r[3]],pooled_forms=rows,
                same_form_no_imputation=[r for r in rows if r[3] and not r[4]])
    return dict(schema='shed-readiness-v1',source_manifest_sha256=PIN,panel_n=len(rows),
                frames={name:describe(r) for name,r in frames.items()})


def encode(out):
    return json.dumps(out,indent=2,sort_keys=True)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('old','new'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    print(encode(build(link(a.old,a.new))),end='')
