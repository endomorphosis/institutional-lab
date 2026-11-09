"""Twelve-month frozen-blend error accounting on inspected stock paths."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.forecast_error_transport import decompose_forecast_error
from institutional_lab.empirical_exit_game import _hash
from .blend_horizon_diagnostic import evaluate as horizon_evaluate
from .online_transition_blend import evaluate as blend_evaluate
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def evaluate(path):
    horizons=horizon_evaluate(path);blend=blend_evaluate(path)
    matrices={r['origin_month']:r['transition_matrix'] for r in blend['endpoints']}
    with Path(path).open(newline='') as stream:rows=list(csv.DictReader(stream))
    indices={r['month']:i for i,r in enumerate(rows)};records=[]
    for endpoint in horizons['by_horizon']['12']['endpoints']:
        index=indices[endpoint['origin_month']];segment=rows[index:index+13]
        shares=[tuple(F(r[s])/sum(F(r[t]) for t in 'EUN') for s in 'EUN') for r in segment]
        result=decompose_forecast_error(shares,tuple(tuple(map(F,row)) for row in matrices[endpoint['origin_month']]))
        if result['endpoint_total_variation']!=endpoint['total_variation']['online_blend']:raise ValueError('endpoint score mismatch')
        records.append(dict(origin_month=endpoint['origin_month'],target_month=endpoint['target_month'],
            observed_path_months=[r['month'] for r in segment],decomposition=result))
    return dict(schema='institutional-lab/forecast-error-transport-development/v1',horizon_report_hash=_hash(horizons),endpoints=records,
        forecast_valid=False,evaluation_role='ex_post_algebraic_diagnostic',held_out_validation_established=False,whole_society_validated=False,
        limitations=['Uses the full observed future stock path only to diagnose prior frozen forecasts. Residuals are unavailable at the forecast origin.',
            'Residuals combine all departures from the frozen closed-core law, including model mismatch, evolving transitions, population scope and measurement/adjustment effects; no causal separation.',
            'All thirteen eligible twelve-month origins retained. Overlapping paths and revised-vintage inspected source stocks preclude independent holdout inference.',
            'Exact algebra and numerical tests are not Lean-checked proof, empirical institutional effect or society validation.'])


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
