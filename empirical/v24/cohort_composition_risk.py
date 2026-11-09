"""Exact finite-cohort composition risk versus separate empirical discrepancy."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.cohort_composition_risk import composition_moments
from .source_margin_cohort import source_cohorts
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources

PRIOR=Path(__file__).resolve().parents[2]/'validation/cohort_share_forecast/development.json'


def assessment(path):
    matrix,fit=fit_window(path,24);cases={};construction={}
    for n in (20,40,100):
        c=source_cohorts(path,n=n);construction[str(n)]=dict(counts=c['integer_state_counts'],source_shares=c['exact_stock_shares'],source_stock_row=c['source_stock_row'],source_stock_row_sha256=c['source_stock_row_sha256'])
        cases[str(n)]={str(h):composition_moments(c['integer_state_counts'],tuple(map(F,c['exact_stock_shares'])),matrix,h) for h in (1,3,6,12)}
    return dict(schema='institutional-lab/cohort-composition-risk-assessment/v1',cases=cases,construction=construction,exact_pre_origin_fit=fit,
        prior_empirical_share_evaluation=dict(path='validation/cohort_share_forecast/development.json',sha256=hashlib.sha256(PRIOR.read_bytes()).hexdigest(),
            interpretation='Observed endpoint forecast discrepancy is evaluated separately. These model variances do not provide probabilistic intervals for those observations.'),
        limitations=['Same fixed December 2023 source shares and pooled 2022–2023 matrix; no future outcomes enter these moments.',
            'No exiting residents or institutional common policy shocks are included. Do not transfer independent-resident covariances to coupled exit simulations.',
            'Hamilton means differ from source-weighted means; only matched source-weighted total-covariance terms isolate initialization variation.',
            'This is conditional analytic model precision, not empirical validation, a convergence claim, survey uncertainty or causal inference.'],
        whole_society_validated=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=assessment(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False);result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')
    print(json.dumps({n:{h:dict(fixed_share_variance=[float(F(c['fixed_counts']['share_covariance'][i][i])) for i in range(3)],iid_share_variance=[float(F(c['iid_source_initialization']['share_covariance'][i][i])) for i in range(3)]) for h,c in cases.items()} for n,cases in result['cases'].items()}))

if __name__=='__main__':main()
