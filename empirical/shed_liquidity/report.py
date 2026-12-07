"""Weighted SHED respondent overlap and band-based capacity bounds."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from empirical.shed_liquidity.project import project

HERE=Path(__file__).resolve().parent
PROJECT='b44d95298fee799831c5650d9b7332422e18d931fb28115aba8d0fcfa93496b4'
DESIGN='171a57af8ef285d12df006f0c69fda1c5c03ba3d0198d1eef65f7b548f35b025'
HEAD=['imputed','route','savings','cash','family_hyp','family_actual','n','w']


def load(aggregate):
    if hashlib.sha256(aggregate.encode()).hexdigest()!=PROJECT:
        raise ValueError('projection differs')
    reader=csv.DictReader(aggregate.splitlines())
    if reader.fieldnames!=HEAD:
        raise ValueError('projection fields differ')
    return [dict(r,n=int(r['n']),w=int(r['w'])) for r in reader]


def totals(rows):
    rows=list(rows)
    return {k:sum(r[k] for r in rows) for k in ('n','w')}


def share(n,d):
    return str(F(n,d)) if d else None


def describe(rows):
    total=totals(rows)
    n=total['w']
    w=lambda col,code: sum(r['w'] for r in rows if r[col]==code)
    lo,mid,hi=[w('savings',x) for x in ('low','middle','high')]
    return dict(**total,cash_only=share(w('cash','1'),n),hypothetical=share(w('family_hyp','1'),n),
                savings_weight=dict(low=lo,middle=mid,high=hi),
                savings_can_400=[share(hi,n),share(hi+mid,n)])


def linked(rows):
    if any(r['family_actual'] not in ('0','1') for r in rows):
        raise ValueError('structural skips are not actual negatives')
    cells={a+b:totals(r for r in rows if (r['family_hyp'],r['family_actual'])==(a,b))
           for a in ('0','1') for b in ('0','1')}
    mass={k:v['w'] for k,v in cells.items()}
    w=sum(mass.values())
    h,a=mass['10']+mass['11'],mass['01']+mass['11']
    j=mass['11']
    return dict(cells=cells,observed_overlap=share(j,w),margins_overlap=[share(max(0,h+a-w),w),share(min(h,a),w)],
                independent_overlap=share(h*a,w*w),actual_rate=share(a,w),hyp_rate=share(h,w),
                actual_given_hyp=share(j,h),hyp_given_actual=share(j,a))


def build(rows):
    out={}
    for name in ('released','no_imputation'):
        selected=[r for r in rows if name=='released' or r['imputed']=='0']
        routed=[r for r in selected if r['route']!='outside']
        groups={'all':selected,'routed':routed}
        groups.update({route:[r for r in selected if r['route']==route]
                       for route in ('outside','difficult_paid','unpaid')})
        groups.update({'actual_'+c:[r for r in routed if r['family_actual']==c] for c in ('0','1')})
        out[name]=dict(groups={k:describe(v) for k,v in groups.items()},
                       linked={k:linked(groups[k]) for k in ('routed','difficult_paid','unpaid')})
    return dict(schema='shed-liquidity-v1',projection_sha256=PROJECT,design_sha256=DESIGN,
                weight_scale=10000,samples=out)


def render(raw):
    if hashlib.sha256((HERE/'DESIGN.md').read_bytes()).hexdigest()!=DESIGN:
        raise ValueError('design differs')
    return json.dumps(build(load(project(raw))),indent=2,sort_keys=True)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    opt=parser.parse_args()
    opt.output.write_text(render(opt.raw),encoding='utf8')


if __name__=='__main__':
    main()
