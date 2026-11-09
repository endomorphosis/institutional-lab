"""Source-linked one-step nominal-order sensitivity; no exit simulation."""
import argparse
import hashlib
import json
from pathlib import Path
from institutional_lab.quantile_order_sensitivity import quantile_order_sensitivity
from .source_margin_cohort import source_cohorts
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    construction = source_cohorts(path)
    matrix, fit = fit_window(path, 24)
    counts = construction['integer_state_counts']
    return dict(schema='institutional-lab/quantile-order-assessment/v1',
        source_stock_row=construction['source_stock_row'],
        source_stock_row_sha256=construction['source_stock_row_sha256'],
        exact_pre_origin_fit=fit,
        moments=quantile_order_sensitivity(counts, matrix),
        limitations=['December 2023 apportioned 100-person composition and pooled 2022–2023 matrix; no admission or ownership effects.',
                     'This stipulated fixed roster is not a surveyed cohort. CPS marginals do not identify common-shock category ordering.',
                     'Earlier inspected development forecasts lose to persistence at longer horizons. This calculation is not a new validation.'],
        whole_society_validated=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args=parser.parse_args(); output=args.output.resolve(); empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources(); path=ROOT/'sources/monthly.csv'; result=assessment(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':main()
