"""Declared operating-cost scenarios activate genuine early stopping choices."""
import hashlib
import json
from fractions import Fraction as F
from .rolling_share_forecast import evaluate as rolling,METHODS
from .transition_brier_diagnostic import evaluate as transitions
from .stopping_exit import RADII,GAINS,HORIZON
from .exit_decision_diagnostic import REWARDS,DISCOUNT
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from institutional_lab.empirical_exit_game import _hash,_jsonable
from institutional_lab.stopping_exit import solve
from institutional_lab.stopping_occupancy import audit

COSTS=(0,1,2,3)


def evaluate(path):
    forecasts=rolling(path);targets=transitions(path)['endpoints']
    origins={o['origin_month']:o for o in forecasts['origins']}
    buckets={};policy_hashes=[];audit_hashes=[]
    for index in range(len(targets)-HORIZON+1):
        endpoint=targets[index];origin=origins[endpoint['origin_month']]
        sequence=targets[index:index+HORIZON]
        if any(a['target_month']!=b['origin_month'] for a,b in zip(sequence,sequence[1:])):
            raise ValueError('Consecutive target months required')
        actual=tuple(tuple(tuple(map(F,row)) for row in t['observed_transition_rows']) for t in sequence)
        for cost in COSTS:
            receipts=tuple(r-cost for r in REWARDS)
            for method in METHODS:
                matrix=tuple(tuple(map(F,row)) for row in origin['matrices'][method])
                for gain in GAINS:
                    for radius in RADII:
                        fitted=solve(matrix,receipts,gain,discount=DISCOUNT,horizon=HORIZON,radius=radius)
                        policy=tuple(layer['actions'] for layer in fitted['layers'])
                        identity=dict(origin=origin['origin_month'],cost=cost,method=method,gain=gain,radius=radius)
                        policy_hashes.append(_hash(dict(**identity,policy=policy,values=fitted['values'])))
                        for weighting in ('equal_state','origin_stock'):
                            initial=(F(1,3),)*3 if weighting=='equal_state' else tuple(map(F,origin['initial_shares']))
                            result=audit(actual,receipts,gain,policy,initial,discount=DISCOUNT)
                            # Fixed-policy cost equals c per retained transition; receipts below are net.
                            retained_pv=sum((DISCOUNT**(t+1)*sum(layer['closing_mass'],F(0))
                                             for t,layer in enumerate(result['layers'])),F(0))
                            result['discounted_operating_cost']=cost*retained_pv
                            result['discounted_gross_receipts']=result['discounted_receipts']+result['discounted_operating_cost']
                            buckets.setdefault((cost,method,radius,weighting),[]).append((gain,result))
                            audit_hashes.append(_hash(dict(**identity,weighting=weighting,audit=result)))
    summaries=[]
    for cost in COSTS:
        for weighting in ('equal_state','origin_stock'):
            for method in METHODS:
                for radius in RADII:
                    rows=buckets[(cost,method,radius,weighting)];results=[r for _,r in rows];n=len(results)
                    def mean(field):return sum((r[field] for r in results),F(0))/n
                    summaries.append(dict(cost=cost,net_receipts=[r-cost for r in REWARDS],weighting=weighting,method=method,radius=radius,
                        mean_value=mean('value'),mean_hindsight_value=mean('hindsight_value'),mean_regret=mean('regret'),
                        mean_discounted_gross_receipts=mean('discounted_gross_receipts'),
                        mean_discounted_operating_cost=mean('discounted_operating_cost'),
                        mean_discounted_net_receipts=mean('discounted_receipts'),
                        mean_discounted_extraction=mean('discounted_extraction'),
                        extraction_mass_by_time=[sum((sum(r['layers'][t]['extracted_mass'],F(0)) for r in results),F(0))/n for t in range(HORIZON)],
                        mean_terminal_unextracted_mass=mean('terminal_unextracted_mass'),
                        regret_by_time=[sum((sum(r['layers'][t]['discounted_regret_contributions'],F(0)) for r in results),F(0))/n for t in range(HORIZON)],
                        by_gain=[dict(gain=g,mean_regret=sum((r['regret'] for gain,r in rows if gain==g),F(0))/(n//len(GAINS)),
                            early_extraction_mass=sum((sum((sum(layer['extracted_mass'],F(0)) for layer in r['layers'][:-1]),F(0))
                                for gain,r in rows if gain==g),F(0))/(n//len(GAINS))) for g in GAINS]))
    return _jsonable(dict(schema='institutional-lab/stopping-cost/v1',operating_costs=COSTS,gross_receipts=REWARDS,
        horizon=HORIZON,discount=DISCOUNT,gains=GAINS,radii=RADII,forecast_report_sha256=_hash(forecasts),
        policy_count=len(policy_hashes),audit_count=len(audit_hashes),ordered_policy_sha256=_hash(policy_hashes),
        ordered_audit_sha256=_hash(audit_hashes),summaries=summaries,
        scope='Cost charged per retained transition at next-receipt time, none after extraction. Signed net owner receipts allowed without liquidity/borrowing constraints. '
              'Costs0,1,2,3 declared before running this assay; inherited gains were exploratory in prior work. '
              'Frozen maximin rectangular-TV policies, expected evaluation on revised monthly core paths and hindsight comparator. '
              'No cost estimation, scenario selection, observed institutional exit, causal effect, confidence interval or welfare ranking.'))


def retained():
    proof=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(path)
    result['source_verification']=proof;result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return result


if __name__=='__main__':print(json.dumps(retained(),indent=2))
