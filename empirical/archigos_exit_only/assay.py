"""Audit conditional exit categories with coupled denominator completions."""
import argparse
from fractions import Fraction as F
import hashlib
from itertools import accumulate
import json
from pathlib import Path

from empirical.archigos_score_coarsening import assay as coarsen

BASE='empirical/archigos_score_coarsening/report.json'
BASE_SHA='6b8c4020a806ced863c8aaec54407e22142bc5e0e8056313e70eaafc356a6b7c'
ROOT=coarsen.ROOT
CONT=coarsen.CONT
EVENTS=coarsen.joint.EVENTS
COMP=coarsen.COMP


def condition(dist):
    total=sum(dist[k] for k in EVENTS)
    if total<=0:
        raise ValueError('Forecast exit probability must be positive')
    return {k:dist[k]/total for k in EVENTS}


def window_report(counts,gaps,unconditional):
    fixed_exit=fixed_cont=0
    low=high=F(0)
    optional=[]
    for group, rows in counts.items():
        for support,n in rows.items():
            tail={coarsen.from_path(p)[1] for p in support.split('|')}
            exits=tail-{CONT}
            if n<=0 or not tail or not tail<=set(EVENTS)|{CONT}:
                raise ValueError('Invalid exit completion support')
            if not exits:
                fixed_cont+=n
                continue
            v=[gaps[group][k] for k in exits]
            interval=min(v),max(v)
            if CONT in tail:
                optional.extend([interval]*n)
            else:
                fixed_exit+=n
                low+=n*interval[0]
                high+=n*interval[1]
    # At exactly k added exits, select the k smallest local minima
    # or the k largest local maxima. The denominator is fixed in each row.
    minima=accumulate(sorted(x[0] for x in optional),initial=low)
    maxima=accumulate(sorted((x[1] for x in optional),reverse=True),initial=high)
    rows=[]
    for k,(lo,hi) in enumerate(zip(minima,maxima,strict=True)):
        n=fixed_exit+k
        if n:
            rows.append(dict(exit_n=n,paired_gap=[lo/n,hi/n]))
    overall=[min(r['paired_gap'][0] for r in rows),max(r['paired_gap'][1] for r in rows)] if rows else None
    attaining=[[r['exit_n'] for r in rows if r['paired_gap'][i]==v]
               for i,v in enumerate(overall)] if overall is not None else [[],[]]
    return dict(n=fixed_exit+fixed_cont+len(optional),fixed_exit=fixed_exit,
                fixed_continuing=fixed_cont,optional_exit=len(optional),
                empty_possible=fixed_exit==0,unconditional_gap=list(map(F,unconditional)),
                paired_gap=overall,attaining_exit_counts=attaining,by_exit_n=rows)


def evaluate(prior,base):
    gaps={}
    for group,v in prior['laws'].items():
        a,b=[condition(coarsen.project_law({coarsen.from_path(k):F(x) for k,x in v[name]['mass'].items()},
                                            'cause_at_five'))
             for name in ('coherent',COMP)]
        gaps[group]={k:coarsen.joint.gap(b,a,k) for k in EVENTS}
    windows={}
    for w,row in prior['windows'].items():
        inherited=base['windows'][w]
        windows[w]=window_report(row['trajectory_counts'],gaps,
                                 inherited['targets']['cause_at_five']['paired_gap'])
        if windows[w]['n']!=inherited['n']:
            raise ValueError('Prior cohort denominator changed')
    return dict(schema='institutional-lab/archigos-exit-only/v1',
                source_sha256=prior['source_sha256'],prior_sha256=coarsen.PRIOR_SHA,
                coarsening_sha256=BASE_SHA,windows=windows)


def load_base(prior,source=None):
    raw=(ROOT/BASE).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=BASE_SHA:
        raise ValueError('Run474 reference changed')
    if source is not None and coarsen.encode(coarsen.evaluate(prior)).encode()!=raw:
        raise ValueError('Run474 reference does not reproduce')
    return json.loads(raw)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,help='verify exact original Stata source and both prior replays')
    args=p.parse_args()
    prior=coarsen.load_prior(args.source)
    print(coarsen.encode(evaluate(prior,load_base(prior,args.source))),end='')
