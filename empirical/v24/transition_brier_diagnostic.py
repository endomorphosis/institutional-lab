"""Origin-only matrix forecasts scored against observed transition distributions."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_exit_game import _hash, _jsonable
from institutional_lab.cohort_share_forecast import _distribution
from .rolling_share_forecast import evaluate as rolling_evaluate, METHODS
from .observed_core_turnover import evaluate as core_evaluate
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def brier_decomposition(predicted, observed):
    predicted=_distribution(predicted);observed=_distribution(observed)
    irreducible=1-sum(v*v for v in observed)
    excess=sum((a-b)**2 for a,b in zip(predicted,observed))
    expected=1+sum(v*v for v in predicted)-2*sum(a*b for a,b in zip(predicted,observed))
    if expected!=irreducible+excess:raise ValueError('Brier reconciliation failed')
    return dict(expected_brier=expected,observed_distribution_term=irreducible,excess_brier=excess)


def evaluate(path):
    forecasts=rolling_evaluate(path);observations=core_evaluate(path)
    origins={r['origin_month']:r for r in forecasts['origins']};records=[]
    for endpoint in observations['endpoints']:
        origin=origins[endpoint['origin_month']];joint=endpoint['core']['observed_core_joint']
        actual=[]
        for row in joint:
            values=tuple(map(F,row));mass=sum(values)
            if mass<=0:raise ValueError('positive observed core exposure for each state required')
            actual.append(tuple(v/mass for v in values))
        weights=tuple(map(F,origin['initial_shares']));models={}
        for name in METHODS:
            matrix=[tuple(map(F,row)) for row in origin['matrices'][name]]
            by_state={s:brier_decomposition(matrix[i],actual[i]) for i,s in enumerate('EUN')}
            models[name]=dict(by_state=by_state,
                equal_row_mean={k:sum(by_state[s][k] for s in 'EUN')/3 for k in by_state['E']},
                origin_stock_weighted_mean={k:sum(weights[i]*by_state[s][k] for i,s in enumerate('EUN')) for k in by_state['E']})
        records.append(dict(origin_month=endpoint['origin_month'],target_month=endpoint['target_month'],
            origin_stock_weights=weights,observed_transition_rows=actual,models=models))
    summary={}
    for weighting in ('equal_row_mean','origin_stock_weighted_mean'):
        summary[weighting]={name:{k:sum(r['models'][name][weighting][k] for r in records)/len(records)
            for k in ('expected_brier','observed_distribution_term','excess_brier')} for name in METHODS}
    return _jsonable(dict(schema='institutional-lab/transition-brier-development/v1',
        forecast_report_hash=_hash(forecasts),core_report_hash=_hash(observations),endpoints=records,summary=summary,
        evaluation_role='inspected_development_matrix_prediction_diagnostic',held_out_validation_established=False,whole_society_validated=False,
        limitations=['Predicted rows use only matrices available at each origin; outcomes are next-month normalized rounded core survey transition rows, not individual held-out outcomes.',
            'Expected multiclass Brier is sum over three one-hot outcome errors; no division by three. It equals 1-sum(q^2) plus sum((p-q)^2).',
            'Observed-distribution term is algebraic for the supplied q, not estimated irreducible population uncertainty. Excess score is discrepancy from that rounded empirical q.',
            'Equal-row and origin-stock weights are both retained. Stock weights are origin-only, not outcome-period exposures, and do not identify the observed core origin population.',
            'Identity is the individual-transition interpretation of the persistence benchmark; poor transition scoring does not discredit persistence as a stock forecast. Share-trend has no transition matrix and is not scored.',
            'Forecast windows overlap and sources were inspected and revised. No IID inference, statistical calibration, causal regime evidence or whole-society validation.']))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':main()
