"""Financing scenarios with matching upfront-cost timing in every benchmark."""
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
from institutional_lab.liquid_stopping import solve,evaluate as evaluate_policy

BANKS=(0,2,6,None)
COST=2


def evaluate(path):
    forecasts=rolling(path);targets=transitions(path)['endpoints']
    origins={o['origin_month']:o for o in forecasts['origins']};buckets={};policy_hashes=[];outcome_hashes=[]
    for index in range(len(targets)-HORIZON+1):
        origin=origins[targets[index]['origin_month']];sequence=targets[index:index+HORIZON]
        if any(a['target_month']!=b['origin_month'] for a,b in zip(sequence,sequence[1:])):raise ValueError('Consecutive targets required')
        actual=tuple(tuple(tuple(map(F,row)) for row in t['observed_transition_rows']) for t in sequence)
        for bank in BANKS:
            for method in METHODS:
                matrix=tuple(tuple(map(F,row)) for row in origin['matrices'][method])
                for gain in GAINS:
                    for radius in RADII:
                        fitted=solve(matrix,REWARDS,COST,gain,bank,horizon=HORIZON,discount=DISCOUNT,radius=radius)
                        outcome=evaluate_policy(actual,REWARDS,COST,gain,bank,fitted['policy'],discount=DISCOUNT)
                        identity=dict(origin=origin['origin_month'],bank=bank,method=method,gain=gain,radius=radius)
                        policy_hashes.append(_hash(dict(**identity,fit=fitted)));outcome_hashes.append(_hash(dict(**identity,outcome=outcome)))
                        for weighting in ('equal_state','origin_stock'):
                            weights=(F(1,3),)*3 if weighting=='equal_state' else tuple(map(F,origin['initial_shares']))
                            weighted={}
                            for field in ('value','hindsight_value','regret','discounted_gross_receipts','discounted_cost',
                                          'discounted_extraction','terminal_unextracted_mass'):
                                weighted[field]=sum((w*r[field] for w,r in zip(weights,outcome)),F(0))
                            for field in ('extraction_mass_by_time','unfunded_extraction_mass_by_time'):
                                weighted[field]=[sum((w*r[field][t] for w,r in zip(weights,outcome)),F(0)) for t in range(HORIZON)]
                            buckets.setdefault((bank,method,radius,weighting),[]).append(weighted)
    summaries=[]
    for bank in BANKS:
        for weighting in ('equal_state','origin_stock'):
            for method in METHODS:
                for radius in RADII:
                    rows=buckets[(bank,method,radius,weighting)];n=len(rows)
                    record=dict(bank=bank,weighting=weighting,method=method,radius=radius)
                    for field in ('value','hindsight_value','regret','discounted_gross_receipts','discounted_cost',
                                  'discounted_extraction','terminal_unextracted_mass'):
                        record['mean_'+field]=sum((r[field] for r in rows),F(0))/n
                    for field in ('extraction_mass_by_time','unfunded_extraction_mass_by_time'):
                        record[field]=[sum((r[field][t] for r in rows),F(0))/n for t in range(HORIZON)]
                    summaries.append(record)
    return _jsonable(dict(schema='institutional-lab/liquid-stopping/v1',banks=BANKS,upfront_operating_cost=COST,
        gross_receipts=REWARDS,gains=GAINS,radii=RADII,horizon=HORIZON,discount=DISCOUNT,
        forecast_report_sha256=_hash(forecasts),policy_count=len(policy_hashes),
        ordered_policy_sha256=_hash(policy_hashes),ordered_outcome_sha256=_hash(outcome_hashes),summaries=summaries,
        scope='Cash must fund upfront cost before retention; next-state gross receipt replenishes cash. None bank is unlimited financing. '
              'All benchmarks share upfront-cost timing, unlike previous next-receipt-time cost assay. '
              'Initial bank constrains feasibility but is excluded from incremental payoff; cash flows already count receipts, so no duplicate terminal-bank salvage. '
              'Hindsight comparator has the same starting bank/feasibility; unfunded stops are feasibility events, not identified causal effects. '
              'Synthetic cost/banks, no cost estimation, credit pricing or observed institutional exit; inspected overlapping development paths, no confidence interval or welfare claim.'))


def retained():
    proof=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(path)
    result['source_verification']=proof;result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return result


if __name__=='__main__':print(json.dumps(retained(),indent=2))
