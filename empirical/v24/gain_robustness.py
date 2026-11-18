"""All-common-gain sensitivity of retained decision forecast comparisons."""
import json
from fractions import Fraction as F
from .exit_decision_diagnostic import retained as decisions
from institutional_lab.gain_robustness import analyze
from institutional_lab.empirical_exit_game import _hash,_jsonable

PAIRS=(('lagged','expanding_pooled'),('lagged','persistence'),('expanding_pooled','persistence'))


def evaluate():
    source=decisions();n=len(source['endpoints']);weightings={}
    for weighting in ('equal_state','origin_stock'):
        comparisons=[]
        for first,second in PAIRS:
            rows=[]
            for endpoint in source['endpoints']:
                for i,state in enumerate('EUN'):
                    a=endpoint['models'][first][state];b=endpoint['models'][second][state]
                    if a['observed_retention_value']!=b['observed_retention_value']:raise ArithmeticError('Common comparator required')
                    rows.append({'first_prediction':F(a['predicted_retention_value']),
                                 'second_prediction':F(b['predicted_retention_value']),
                                 'observed_value':F(a['observed_retention_value']),
                                 'weight':(F(1,3) if weighting=='equal_state' else F(endpoint['origin_stock_weights'][i]))/n})
            result=analyze(rows)
            expected=F(source['summary'][weighting][first]['uniform_gain_mean_regret'])-F(source['summary'][weighting][second]['uniform_gain_mean_regret'])
            if result['uniform_gain_mean_difference']!=expected:raise ArithmeticError('Piecewise integral must reproduce previous uniform-gain comparison')
            comparisons.append({'first':first,'second':second,**result})
        weightings[weighting]=comparisons
    return _jsonable({'schema':'institutional-lab/empirical-gain-robustness/v1',
                     'decision_report_sha256':_hash(source),'endpoint_count':n,
                     'net_rewards':source['net_rewards'],'discount':source['discount'],'gain_cap':6,
                     'weightings':weightings,
                     'scope':'Existing origin-only CPS forecasts in a stipulated one-period retention/extraction game. '
                             'Fixed6/1/2 receipts and19/20 discount; no empirical gain distribution assumed. '
                             'One shared gain across cases, not independently adversarial gains per person or month. '
                             'Thresholds/ties/limits retained exactly. Revised inspected core rows are not causal institutional exits, human policy outcomes or independent validation.'})


if __name__=='__main__':print(json.dumps(evaluate(),indent=2,allow_nan=False))
