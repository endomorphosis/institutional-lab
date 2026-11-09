"""Source-share multinomial initialization contrasted with deterministic rounding."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.sampled_initial_cohort import sampled_ensemble
from .source_margin_cohort import source_cohorts
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    source=source_cohorts(path,n=20);shares=tuple(map(F,source['exact_stock_shares']));matrix,fit=fit_window(path,24)
    config=dict(labor_matrix=matrix,net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,gains_per_resident=(40,40),ticks=6,
        destination_capacity=5,epsilon=F(1,10),initial_profile='HH')
    pairs=[(i,1000+i) for i in range(16)]
    cases={owner:{rule:sampled_ensemble(shares,n=20,seed_pairs=pairs,ownership=owner,admission_rule=rule,configuration=config)
        for rule in ('priority','uniform_lottery')} for owner in ('balanced','assortative')}
    return dict(schema='institutional-lab/sampled-initial-cohort-assessment/v1',cases=cases,source_construction=source,exact_pre_origin_fit=fit,
        assumptions=['Sixteen declared initialization/dynamics seed pairs (i,1000+i), i=0..15; n=20, six opportunities and capacity 5.',
            'One multinomial composition and one dynamic trajectory per run; same fixed source shares and fiscal/noise assumptions across scenarios.'],
        limitations=['Hamilton n=20 deterministically omits initial U; multinomial absence is a random event under a stipulated count law, not evidence about the empirical population.',
            'Sample count means/covariances versus exact multinomial moments are descriptive diagnostics, without stochastic pass/fail thresholds or seed selection.',
            'Individual initial draws are exchangeable only for aggregate counts. Ownership/priority assignment conditional on counts remains synthetic.',
            'No empirical posterior, causal/welfare comparison or model validation. Source core previously lost to persistence; no 2024 data influence inputs.'],
        whole_society_validated=False,calendar_time_calibrated=False)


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
    case=result['cases']['balanced']['priority'];print(json.dumps(dict(count_mean=case['initial_count_sample_summary']['mean'],exact_absent_U=float(F(case['exact_initial_count_moments']['probability_state_absent'][1])),sample_absent_U=sum(r['initial_counts'][1]==0 for r in case['runs']))))

if __name__=='__main__':main()
