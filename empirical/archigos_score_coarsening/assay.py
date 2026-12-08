"""Coarsen two already absorbing leader-spell forecasts without refitting."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from empirical.archigos_joint_trajectories import assay as joint

ROOT=Path(__file__).resolve().parents[2]
PRIOR='empirical/archigos_joint_trajectories/report.json'
PRIOR_SHA='049e1483c85ee13ebaa68b481071e6d7699082cd03b9a9440d0afb8609531744'
TARGETS=('path','timing','cause_at_five','any_exit_at_five')
CONT='continuing'
COMP='independent_conditioned'


def project(path,target):
    first,last=path
    if target=='path':
        return path
    if target=='timing':
        return 'early' if first!=CONT else 'continuing' if last==CONT else 'late'
    if target=='cause_at_five':
        return last
    if target=='any_exit_at_five':
        return 'still' if last==CONT else 'exited'
    raise ValueError(f'Unknown target {target}')


def from_path(s):
    path=tuple(s.split('→'))
    if len(path)!=2:
        raise ValueError(f'Malformed path {s}')
    return path


def project_law(mass,target):
    cells={project(k,target):F(0) for k in joint.VALID}
    if set(mass)!=set(joint.FULL) or any(v<0 for v in mass.values()) or sum(mass.values())!=1:
        raise ValueError('Invalid full trajectory law')
    for k,v in mass.items():
        if k not in joint.VALID:
            if v: raise ValueError('Comparator assigns mass to an impossible path')
        else:
            cells[project(k,target)] += v
    return cells


def target_gap(coherent,conditioned,paths,target):
    a=project_law(coherent,target)
    b=project_law(conditioned,target)
    return {p:joint.gap(b,a,project(p,target)) for p in paths}


def evaluate(prior):
    tables={}
    for g,v in prior['laws'].items():
        a,b=[{from_path(p):F(x) for p,x in v[k]['mass'].items()}
             for k in ('coherent',COMP)]
        tables[g]={t:target_gap(a,b,joint.VALID,t) for t in TARGETS}
    results={}
    for w,part in prior['windows'].items():
        total=0
        out={t:dict(cells=len({project(k,t) for k in joint.VALID}),unresolved=0,
                    paired_gap=[F(0),F(0)]) for t in TARGETS}
        blend=[F(0),F(0)]
        for g,counts in part['trajectory_counts'].items():
            for support,n in counts.items():
                paths=tuple(from_path(s) for s in support.split('|'))
                if not paths or len(paths)!=len(set(paths)) or n<=0:
                    raise ValueError('Invalid completion support')
                total+=n
                for t in TARGETS:
                    vals=[tables[g][t][p] for p in paths]
                    out[t]['unresolved']+=n*(len({project(p,t) for p in paths})>1)
                    out[t]['paired_gap'][0]+=n*min(vals)
                    out[t]['paired_gap'][1]+=n*max(vals)
                aggregate=[sum(tables[g][t][p] for t in TARGETS)/len(TARGETS) for p in paths]
                blend[0]+=n*min(aggregate)
                blend[1]+=n*max(aggregate)
        if not total:
            raise ValueError('Empty scoring cohort')
        for r in out.values():
            r['paired_gap']=[x/total for x in r['paired_gap']]
        baseline=part['trajectory_brier_baseline_minus_coherent'][COMP]
        if (total,out['path']['unresolved'],out['path']['paired_gap'])!=(
                baseline['n'],baseline['unresolved'],list(map(F,baseline['paired_gap']))):
            raise ValueError('Prior path score failed exact reproduction')
        all_separate=[sum(out[t]['paired_gap'][i] for t in TARGETS)/len(TARGETS)
                      for i in range(2)]
        both=[x/total for x in blend]
        if not all_separate[0]<=both[0]<=both[1]<=all_separate[1]:
            raise ValueError('Invalid containment')
        results[w]=dict(n=total,targets=out,
                        blend=dict(paired_gap=both,separate_relaxation=all_separate))
    return dict(schema='institutional-lab/archigos-score-coarsening/v1',
                source_sha256=prior['source_sha256'],prior_sha256=PRIOR_SHA,targets=TARGETS,
                windows=results)


def encode(report):
    return json.dumps(report,sort_keys=True,indent=2,default=str)+'\n'


def load_prior(source=None):
    raw=(ROOT/PRIOR).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PRIOR_SHA:
        raise ValueError('Prior trajectory report differs from the frozen archive')
    if source is not None:
        rebuilt=joint.report(joint.clock.read_records(source))
        if encode(rebuilt).encode()!=raw:
            raise ValueError('Official source replay differs from pinned trajectory report')
    return json.loads(raw)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,help='verify exact original Stata source and prior replay')
    print(encode(evaluate(load_prior(p.parse_args().source))),end='')
