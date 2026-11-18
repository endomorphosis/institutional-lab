"""Scenario robustness, not confidence sets, for origin-frozen exit decisions."""
import hashlib
import json
from fractions import Fraction as F
from .rolling_share_forecast import evaluate as rolling,METHODS
from .transition_brier_diagnostic import evaluate as transitions
from .exit_decision_diagnostic import REWARDS,DISCOUNT
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from institutional_lab.empirical_exit_game import _hash,_jsonable
from institutional_lab.robust_exit_decision import value_bounds,decision

RADII=(F(0),F(1,100),F(1,20),F(1,10))
GAINS=tuple(range(7))


def evaluate(path):
    forecasts=rolling(path);targets=transitions(path)
    origins={o['origin_month']:o for o in forecasts['origins']};records=[]
    receipts=tuple(DISCOUNT*r for r in REWARDS)
    for endpoint in targets['endpoints']:
        origin=origins[endpoint['origin_month']]
        for method in METHODS:
            for i,state in enumerate('EUN'):
                p=tuple(map(F,origin['matrices'][method][i]))
                q=tuple(map(F,endpoint['observed_transition_rows'][i]))
                predicted=sum(a*b for a,b in zip(p,receipts));observed=sum(a*b for a,b in zip(q,receipts))
                tv=sum(abs(a-b) for a,b in zip(p,q))/2
                scenarios=[]
                for radius in RADII:
                    bounds=value_bounds(p,receipts,radius)
                    decisions=[decision(bounds['lower'],bounds['upper'],g) for g in GAINS]
                    regrets=[max(observed,g)-(observed if d['action']=='retain' else g) for g,d in zip(GAINS,decisions)]
                    scenarios.append(dict(radius=radius,**bounds,actions=[d['action'] for d in decisions],
                        ambiguous_gains=sum(d['consensus']=='ambiguous' for d in decisions),
                        changed_actions=sum(d['action']!=('retain' if predicted>=g else 'extract') for g,d in zip(GAINS,decisions)),
                        grid_mean_regret=sum(regrets)/len(GAINS),grid_max_regret=max(regrets),
                        row_covered=tv<=radius,value_covered=bounds['lower']<=observed<=bounds['upper']))
                records.append(dict(origin_month=origin['origin_month'],target_month=endpoint['target_month'],
                    method=method,state=state,origin_stock_weight=F(origin['initial_shares'][i]),
                    training_core_sha256=origin['training_core_sha256'],forecast_row_sha256=_hash(p),
                    predicted_value=predicted,observed_value=observed,observed_row_tv=tv,scenarios=scenarios))
    summaries={}
    for weighting in ('equal_state','origin_stock'):
        summaries[weighting]={}
        for method in METHODS:
            rows=[r for r in records if r['method']==method];out=[]
            for j,radius in enumerate(RADII):
                def mean(field):
                    return sum((F(1,3) if weighting=='equal_state' else r['origin_stock_weight'])*r['scenarios'][j][field]
                               for r in rows)/len(origins)
                out.append(dict(radius=radius,mean_grid_regret=mean('grid_mean_regret'),
                    row_coverage=mean('row_covered'),value_coverage=mean('value_covered'),
                    ambiguous_gain_fraction=mean('ambiguous_gains')/len(GAINS),
                    changed_action_fraction=mean('changed_actions')/len(GAINS)))
            summaries[weighting][method]=out
    return _jsonable(dict(schema='institutional-lab/robust-exit-decision/v1',
        forecast_report_sha256=_hash(forecasts),receipts=receipts,radii=RADII,gains=GAINS,
        records=records,summary=summaries,
        scope='Origin-frozen row forecasts and prespecified TV-radius scenarios, not statistically calibrated confidence sets. '
              'Deterministic pure-action minimax regret over each row ball, not randomized minimax or maximin payoff; ties retain. Observed revised core rows only evaluate coverage/regret. '
              'Seven gains equally weighted, not a continuous or observed gain distribution. Certain affordable departure, invariant transitions and receipts are stipulated. '
              'Previously inspected overlapping development windows; no tuned radius, independent holdout, causal institutional effect or welfare ranking.'))


def retained():
    proof=verify_sources();path=ROOT/'sources/monthly.csv'
    result=evaluate(path);result['source_verification']=proof
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return result


if __name__=='__main__':print(json.dumps(retained(),indent=2))
