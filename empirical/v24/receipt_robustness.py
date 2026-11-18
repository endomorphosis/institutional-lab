"""Receipt-transport sensitivity of decision-regret forecast rankings."""
import hashlib
import json
from fractions import Fraction as F
from .rolling_share_forecast import evaluate as rolling,METHODS
from .transition_brier_diagnostic import evaluate as transitions
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from institutional_lab.empirical_exit_game import _hash,_jsonable
from institutional_lab.receipt_robustness import extrema

DISCOUNT=F(19,20)
PAIRS=(('lagged','expanding_pooled'),('lagged','persistence'),('expanding_pooled','persistence'))


def evaluate(path):
    forecasts=rolling(path);observed=transitions(path)
    origins={r['origin_month']:r for r in forecasts['origins']};matrices={}
    for weighting in ('equal_state','origin_stock'):
        errors={name:[[F(0) for _ in range(3)] for _ in range(3)] for name in METHODS}
        for endpoint in observed['endpoints']:
            origin=origins[endpoint['origin_month']]
            for i in range(3):
                weight=F(1,3) if weighting=='equal_state' else F(origin['initial_shares'][i])
                q=tuple(map(F,endpoint['observed_transition_rows'][i]))
                for name in METHODS:
                    error=[F(v)-q[j] for j,v in enumerate(origin['matrices'][name][i])]
                    for j in range(3):
                        for k in range(3):errors[name][j][k]+=weight*DISCOUNT**2*error[j]*error[k]/(2*len(observed['endpoints']))
        matrices[weighting]={'method_regret_quadratics':errors,'comparisons':[]}
        for first,second in PAIRS:
            difference=[[errors[first][j][k]-errors[second][j][k] for k in range(3)] for j in range(3)]
            matrices[weighting]['comparisons'].append({'first':first,'second':second,'difference_matrix':difference,**extrema(difference)})
    return _jsonable({'schema':'institutional-lab/receipt-robustness/v1','forecast_report_sha256':_hash(forecasts),
        'endpoint_count':len(observed['endpoints']),'discount':DISCOUNT,'gain_cap':1,
        'normalized_prior_receipts':(F(2,3),F(1,9),F(2,9)),
        'weightings':matrices,
        'scope':'All nonnegative E/U/N net receipt vectors with sum1, one common vector across endpoints; uniform gains0..1. '
                'Stationary synthetic retention/extraction game assumptions unchanged. Forecasts are origin-only; target core rows score expected receipts. '
                'Bounds audit unknown receipt transport, not empirical owner incomes, causal exit responses or observed gain distributions. '
                'No receipt vector is fitted or selected; extrema are assumption stress witnesses, not recommended policies.'})


def retained():
    proof=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(path)
    result['source_verification']=proof;result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return result


if __name__=='__main__':print(json.dumps(retained(),indent=2,allow_nan=False))
