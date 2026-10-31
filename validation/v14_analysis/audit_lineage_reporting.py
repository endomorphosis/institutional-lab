"""Independent Fraction ancestry oracle and complete-report noninterference."""
import json,pickle,hashlib
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from validation.v14_controls.coupled_control import make_world

def snapshot(w):
    state=dict(vars(w));state['technology']=(id(w.technology),repr(w.technology))
    return pickle.dumps(state)

def run(p,e):
    w,_=make_world(p,e)
    for _ in range(120):w.step()
    before=snapshot(w);report=w.report();after=snapshot(w)
    if before!=after:raise RuntimeError('report mutated full state or RNG')
    roots=set(w.initial_genomes)
    @lru_cache(None)
    def ancestry(pid):
        if pid in roots:return {pid:F(1)}
        result={}
        for parent in w.people[pid].parents:
            for root,share in ancestry(parent).items():result[root]=result.get(root,F(0))+share/2
        if sum(result.values())!=1:raise RuntimeError('origin shares fail unit sum')
        return result
    living=w.living();actual={x['pid']:x for x in report['lineage_success']}
    for root in roots:
        exact=sum((ancestry(person.pid).get(root,F(0)) for person in living if person.pid!=root),F(0))
        if actual[root]['descendant_share']!=float(exact):raise RuntimeError('ancestry differs from independent exact oracle')
    return dict(probability=p,energy=e,population=len(living),roots=len(roots),reported_roots=len(actual),people=len(w.people),state_unchanged=True,exact_oracle_match=True,
        genealogy_retained=all(w.people[gi*24+j].parents==(gi*24+8+2*j,gi*24+9+2*j) for gi in range(3) for j in range(4)),
        snapshot_sha256=hashlib.sha256(before).hexdigest())

if __name__=='__main__':print(json.dumps([run(1,2),run(1,1),run(.65,2)],indent=2))
