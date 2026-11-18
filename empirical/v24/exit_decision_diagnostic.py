"""Origin-only empirical transition forecasts evaluated in a synthetic exit game."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path
from .transition_brier_diagnostic import evaluate as transitions
from .rolling_share_forecast import METHODS
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from institutional_lab.empirical_exit_game import _hash,_jsonable
from institutional_lab.exit_decision_score import score

REWARDS=(6,1,2)
DISCOUNT=F(19,20)


def evaluate(path):
    source=transitions(path);records=[]
    # Transition predictions already frozen at each origin; their row probabilities
    # can be recovered from the underlying rolling forecast rather than target scores.
    from .rolling_share_forecast import evaluate as rolling
    forecasts=rolling(path);by_origin={r['origin_month']:r for r in forecasts['origins']}
    for endpoint in source['endpoints']:
        origin=by_origin[endpoint['origin_month']];models={}
        observed=[DISCOUNT*sum(F(p)*reward for p,reward in zip(row,REWARDS)) for row in endpoint['observed_transition_rows']]
        predictions={name:[DISCOUNT*sum(F(p)*reward for p,reward in zip(row,REWARDS))
                           for row in origin['matrices'][name]] for name in METHODS}
        for name in METHODS:
            models[name]={state:score(predictions[name][i],observed[i]) for i,state in enumerate('EUN')}
        records.append({'origin_month':endpoint['origin_month'],'target_month':endpoint['target_month'],
                        'training_core_sha256':origin['training_core_sha256'],
                        'origin_stock_weights':origin['initial_shares'],
                        'frozen_prediction_sha256':_hash(predictions),'models':models})
    summaries={}
    fields=('uniform_gain_mean_regret','always_retain_uniform_gain_mean_regret','always_extract_uniform_gain_mean_regret')
    for weighting in ('equal_state','origin_stock'):
        summaries[weighting]={}
        for name in METHODS:
            summaries[weighting][name]={field:sum(sum((F(1,3) if weighting=='equal_state' else F(record['origin_stock_weights'][i]))*
                    record['models'][name][state][field] for i,state in enumerate('EUN')) for record in records)/len(records)
                for field in fields}
    return _jsonable({'schema':'institutional-lab/exit-decision-development/v1','net_rewards':REWARDS,'discount':DISCOUNT,
            'horizon':1,'gain_cap':6,'forecast_report_sha256':_hash(forecasts),
            'endpoints':records,'summary':summaries,
            'scope':'Previously inspected revised-vintage CPS core E/U/N transitions, origin-only forecasts, next-month expected-value scoring. '
                    'Synthetic net owner receipts6/1/2, discount19/20, certain affordable departure after extraction and no departure after retention. '
                    'Receipts, extraction gains, ownership, exit demand and policy-invariant labor transitions are assumptions, not estimated mechanisms. '
                    'Uniform gains0..6 and origin-stock/equal-state weighting are scenarios; no gain tuning or model selection. '
                    'Core labor transitions are not institutional exits. No causal institutional validation, individual payoff realization, confidence interval or welfare ranking.'})


def retained():
    proof=verify_sources();path=ROOT/'sources/monthly.csv'
    result=evaluate(path);result['source_verification']=proof
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return result


if __name__=='__main__':print(json.dumps(retained(),indent=2,allow_nan=False))
