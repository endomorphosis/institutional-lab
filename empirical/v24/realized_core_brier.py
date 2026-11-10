"""Origin-only matrix forecasts scored against observed transition distributions."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_exit_game import _hash, _jsonable
from .transition_brier_diagnostic import brier_decomposition
from .rolling_share_forecast import evaluate as rolling_evaluate, METHODS
from .observed_core_turnover import evaluate as core_evaluate
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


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
        weights=tuple(map(F,origin['initial_shares']))
        core_weights=tuple(map(F,endpoint['core']['core_origin_shares']))
        core_mass=F(endpoint['core']['core_mass_thousands']);models={}
        for name in METHODS:
            matrix=[tuple(map(F,row)) for row in origin['matrices'][name]]
            by_state={s:brier_decomposition(matrix[i],actual[i]) for i,s in enumerate('EUN')}
            models[name]=dict(by_state=by_state,
                equal_row_mean={k:sum(by_state[s][k] for s in 'EUN')/3 for k in by_state['E']},
                origin_stock_weighted_mean={k:sum(weights[i]*by_state[s][k] for i,s in enumerate('EUN')) for k in by_state['E']},
                realized_core_origin_weighted_mean={k:sum(core_weights[i]*by_state[s][k] for i,s in enumerate('EUN')) for k in by_state['E']})
        records.append(dict(origin_month=endpoint['origin_month'],target_month=endpoint['target_month'],
            origin_stock_weights=weights,realized_core_origin_weights=core_weights,
            realized_core_mass_thousands=core_mass,observed_transition_rows=actual,models=models))
    summary={}
    for weighting in ('equal_row_mean','origin_stock_weighted_mean','realized_core_origin_weighted_mean'):
        summary[weighting]={name:{k:sum(r['models'][name][weighting][k] for r in records)/len(records)
            for k in ('expected_brier','observed_distribution_term','excess_brier')} for name in METHODS}
    # Pool represented-core person-transition masses across endpoints. This is
    # distinct from an equal-month mean of per-endpoint core-weighted scores.
    total_mass=sum(r['realized_core_mass_thousands'] for r in records)
    pooled={name:{k:sum(r['realized_core_mass_thousands'] *
        r['models'][name]['realized_core_origin_weighted_mean'][k] for r in records)/total_mass
        for k in ('expected_brier','observed_distribution_term','excess_brier')} for name in METHODS}
    return _jsonable(dict(schema='institutional-lab/realized-core-brier-development/v1',
        forecast_report_hash=_hash(forecasts),core_report_hash=_hash(observations),endpoints=records,summary=summary,
        pooled_realized_core_mass_thousands=total_mass,pooled_realized_core_weighted_summary=pooled,
        evaluation_role='inspected_development_matrix_prediction_diagnostic',held_out_validation_established=False,whole_society_validated=False,
        limitations=['Predicted rows use only matrices available at each origin; outcomes are next-month normalized rounded core survey transition rows, not individual held-out outcomes.',
            'Expected multiclass Brier is sum over three one-hot outcome errors; no division by three. It equals 1-sum(q^2) plus sum((p-q)^2).',
            'Observed-distribution term is algebraic for the supplied q, not estimated irreducible population uncertainty. Excess score is discrepancy from that rounded empirical q.',
            'Equal-row, origin-stock and realized core-origin weights are retained. Stock weights are origin-only and do not identify the core origin population; core weights use target-month realized flow masses and are descriptive outcome-dependent scoring weights, not available at the forecast origin.',
            'The pooled core-weighted summary weights each endpoint by its realized core mass; it is distinct from an equal-month average of core-weighted scores. Flow masses are survey estimates in thousands of person-transitions, not unique people or independent observations.',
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
