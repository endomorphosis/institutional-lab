"""Admission-backed annual outflow assay; synthetic mapping only."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.joint_admission_policy import compare

from .wealth_tax_design import Cell, PathBin, fit
from .wealth_tax_target import TARGET, exact

ROOT = Path(__file__).resolve().parents[2]
DESIGN_SHA = 'd02be5ae07b48f5c03577c8b0cf0e79696b3920af2482d2a535000c0265c00d7'
ORIGIN = 'O'
SITES = ('O','B','C')
INITIAL = dict(routine='O', sensitive1='O', sensitive2='O', stayer='O', entrant='C')
PRIORITY = tuple(INITIAL)
THRESHOLD = F(-1,100)
YEARS = (2005,2006,2007,2008)


def run_phase(locations, preferences, capacities, phase):
    """Run the existing engine; record choices without its payoff layer."""
    if any(r not in locations or not ds or locations[r] in ds for r,ds in preferences.items()):
        raise ValueError('applications must leave their current jurisdiction')
    applicants=[r for r in PRIORITY if r in preferences]
    if set(applicants)!=set(preferences):
        raise ValueError('all applicants need a fixed priority')
    # No economic loss or gain interpretation is imported from the engine.
    engine=compare([dict(id=r,destinations=list(preferences[r]),loss=0) for r in applicants],
                   capacities,preferences,applicants,gain=0)
    assigned=engine['fixed_priority']['assignment']
    after=dict(locations)
    moves=[]
    for a in assigned:
        r,d=a['resident'],a['destination']
        if r not in preferences or d not in preferences[r] or r in {e['person'] for e in moves}:
            raise AssertionError('invalid assignment from engine')
        moves.append(dict(person=r,origin=locations[r],destination=d))
        after[r]=d
    return after,dict(phase=phase,capacities=capacities,
                      applications=[dict(person=r,ranked_sites=list(preferences[r])) for r in applicants],
                      moves=moves, denied=[r for r in applicants if r not in {e['person'] for e in moves}])


def replay(initial, ledger):
    """Independently reconstruct sites from committed move records."""
    positions=dict(initial)
    for log in ledger:
        moved=set()
        for event in log['moves']:
            r,a,b=(event[k] for k in ('person','origin','destination'))
            if r in moved or r not in positions or positions[r]!=a or a==b or b not in SITES:
                raise ValueError('ledger is not a valid phase transition')
            positions[r]=b
            moved.add(r)
    return positions


def run(phase_one_c_slots, treated, year, log_net_of_tax):
    if type(phase_one_c_slots) is not int or phase_one_c_slots not in (0,1):
        raise ValueError('assay available C slots must be 0 or 1')
    if type(treated) is not bool or type(year) is not int or year not in YEARS:
        raise ValueError('assay requires Boolean group and designated synthetic calendar')
    if type(log_net_of_tax) not in (int,F) or log_net_of_tax>0:
        raise ValueError('log net-of-tax must be exact and nonpositive')
    preferences={'routine':['B']}
    if log_net_of_tax<THRESHOLD:
        preferences.update(sensitive1=['C'],sensitive2=['C'])
    mid,first=run_phase(INITIAL,preferences,dict(O=0,B=1,C=phase_one_c_slots),1)
    returning={'entrant':['O']}
    if mid['routine']=='B':
        returning['routine']=['O']
    end,second=run_phase(mid,returning,dict(O=2,B=0,C=0),2)
    ledger=[first,second]
    if replay(INITIAL,[first])!=mid or replay(INITIAL,ledger)!=end:
        raise AssertionError('ledger does not reproduce simulated sites')
    trajectories=[dict(person=r, start=INITIAL[r], interior=mid[r], end=end[r]) for r in PRIORITY]
    bins=Counter(tuple(t[k]!=ORIGIN for k in ('start','interior','end')) for t in trajectories)
    cell=Cell(treated,year,F(log_net_of_tax),tuple(PathBin(n,*key) for key,n in sorted(bins.items())))
    events=[m for log in ledger for m in log['moves']]
    out_ids={r for r in PRIORITY if INITIAL[r]==ORIGIN and end[r]!=ORIGIN}
    departed={m['person'] for m in events if m['origin']==ORIGIN and INITIAL[m['person']]==ORIGIN}
    returned={r for r in departed if end[r]==ORIGIN}
    if out_ids != departed-returned:
        raise AssertionError('gross endpoint outflows do not reconcile with departures and returns')
    detail=dict(treated=treated,year=year,policy_input=exact(log_net_of_tax),trajectories=trajectories,
                ledger=ledger,applications=sum(len(log['applications']) for log in ledger),
                denials=sum(len(log['denied']) for log in ledger),committed_moves=len(events),
                distinct_start_resident_departures=sorted(departed),start_resident_returned_by_year_end=sorted(returned),
                registered_annual_gross_outflow=sorted(out_ids))
    return cell,detail


def evaluate(root=ROOT):
    raw=(root/'validation/wealth_tax_exit_design/report.json').read_bytes()
    if sha256(raw).hexdigest()!=DESIGN_SHA:
        raise ValueError('pinned design receipt changed')
    scenarios={}
    for label,slots in [('capacity_closed_null',0),('capacity_open_responsive',1)]:
        all_runs=[run(slots,g,y,F(-12 + (5 if y>=2007 else 0) if g else -8,1000))
                  for g in (False,True) for y in YEARS]
        cells,paths=zip(*all_runs)
        estimate=fit(cells,outcome=TARGET.outcome,policy_variable=TARGET.policy_variable)
        for c,p in zip(estimate['cells'],paths):
            if c['gross_out']!=len(p['registered_annual_gross_outflow']):
                raise AssertionError('group-year fit disagrees with direct path ledger')
        scenarios[label]=dict(phase_one_C_slots=slots,design=estimate,paths=paths)
    return dict(
        predecessor_design_sha256=DESIGN_SHA,initial_sites=INITIAL,fixed_priority=PRIORITY,
        synthetic_reform_year=2007, threshold=exact(THRESHOLD),scenarios=scenarios,
        scope='paired reset synthetic admission-engine paths; conditional arithmetic; no external calibration',
        owner_loss=None,owner_discipline=None)


if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2,sort_keys=True))
