"""Frozen stopping policies scored on subsequent core transition paths."""
import hashlib
import json
from fractions import Fraction as F
from .rolling_share_forecast import evaluate as rolling,METHODS
from .transition_brier_diagnostic import evaluate as transitions
from .exit_decision_diagnostic import REWARDS,DISCOUNT
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from institutional_lab.empirical_exit_game import _hash,_jsonable
from institutional_lab.stopping_exit import solve,evaluate_policy

RADII=(F(0),F(1,20),F(1,10))
GAINS=tuple(range(7))
HORIZON=3


def evaluate(path):
    forecast=rolling(path);targets=transitions(path)['endpoints'];by_origin={o['origin_month']:o for o in forecast['origins']}
    cases=[]
    for index in range(len(targets)-HORIZON+1):
        endpoint=targets[index];origin=by_origin[endpoint['origin_month']]
        sequence=targets[index:index+HORIZON]
        if any(a['target_month']!=b['origin_month'] for a,b in zip(sequence,sequence[1:])):
            raise ValueError('Consecutive target path required')
        actual=tuple(tuple(tuple(map(F,row)) for row in t['observed_transition_rows']) for t in sequence)
        records=[]
        for method in METHODS:
            matrix=tuple(tuple(map(F,row)) for row in origin['matrices'][method])
            max_tv=max(sum(abs(p-q) for p,q in zip(pred,row))/2 for m in actual for pred,row in zip(matrix,m))
            for gain in GAINS:
                for radius in RADII:
                    fitted=solve(matrix,REWARDS,gain,discount=DISCOUNT,horizon=HORIZON,radius=radius)
                    actions=tuple(layer['actions'] for layer in fitted['layers'])
                    evaluated=evaluate_policy(actual,REWARDS,gain,actions,discount=DISCOUNT)
                    records.append(dict(method=method,gain=gain,radius=radius,policy_by_remaining=actions,
                        frozen_policy_sha256=_hash(actions),robust_values=fitted['values'],
                        path_rows_covered=max_tv<=radius,maximum_path_row_tv=max_tv,**evaluated))
        cases.append(dict(origin_month=origin['origin_month'],target_months=[t['target_month'] for t in sequence],
            training_core_sha256=origin['training_core_sha256'],forecast_matrices_sha256=_hash(origin['matrices']),
            origin_stock_weights=origin['initial_shares'],records=records))
    summaries={}
    for weighting in ('equal_state','origin_stock'):
        summaries[weighting]=[]
        for method in METHODS:
            for radius in RADII:
                regrets=F(0);values=F(0);covered=F(0);changed=0
                for case in cases:
                    weights=(F(1,3),)*3 if weighting=='equal_state' else tuple(map(F,case['origin_stock_weights']))
                    for record in case['records']:
                        if record['method']!=method or record['radius']!=radius:continue
                        baseline=next(r for r in case['records'] if r['method']==method and r['gain']==record['gain'] and r['radius']==0)
                        regrets+=sum(w*v for w,v in zip(weights,record['regrets']))
                        values+=sum(w*v for w,v in zip(weights,record['values']))
                        covered+=record['path_rows_covered']
                        changed+=sum(a!=b for ra,rb in zip(record['policy_by_remaining'],baseline['policy_by_remaining']) for a,b in zip(ra,rb))
                n=len(cases)*len(GAINS)
                summaries[weighting].append(dict(method=method,radius=radius,mean_regret=regrets/n,mean_value=values/n,
                    path_coverage=covered/n,changed_policy_cell_fraction=F(changed,n*3*HORIZON)))
    return _jsonable(dict(schema='institutional-lab/stopping-exit/v1',horizon=HORIZON,receipts=REWARDS,discount=DISCOUNT,
        gains=GAINS,radii=RADII,development_grid_note='Trial gains0,3,6,9,12 yielded zero regret for every method/radius; after inspecting this, switched to the inherited integer0..6 grid. Exploratory, not preregistered.',forecast_report_sha256=_hash(forecast),cases=cases,summary=summaries,
        scope='Finite-horizon maximin payoff, not minimax regret. Each retain earns discounted next-state receipt plus continuation; '
              'extraction is terminal and gains current g; horizon-end salvage is zero. Stationary origin forecast with state/time rectangular TV adversary. '
              'Policies frozen before target path; observed monthly matrices evaluate expected values, not observed individual trajectories. '
              'Comparator knows the whole future matrix path. Overlapping inspected development data, no radius selection or confidence coverage. '
              'Synthetic policy-invariant labor transitions and receipts, not causal institutional exit or welfare evidence.'))


def retained():
    proof=verify_sources();path=ROOT/'sources/monthly.csv'
    result=evaluate(path);result['source_verification']=proof
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return result


if __name__=='__main__':print(json.dumps(retained(),indent=2))
