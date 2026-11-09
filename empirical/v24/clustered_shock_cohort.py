"""Synthetic cluster sizes between independent and whole-cohort labor shocks."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.clustered_shock_cohort import clustered_shock_ensemble
from .source_margin_cohort import source_cohorts
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    construction=source_cohorts(path);matrix,fit=fit_window(path,24)
    residents=construction['cases']['balanced']['residents']
    ordered=sorted(residents,key=lambda r:r['priority'])
    config=dict(labor_matrix=matrix,net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,gains_per_resident=(40,40),ticks=6,
        destination_capacity=25,epsilon=F(1,10),initial_profile='HH')
    cases={str(size):clustered_shock_ensemble(residents,labor_clusters={r['id']:f'c{i//size}' for i,r in enumerate(ordered)},seeds=list(range(8)),configuration=config) for size in (1,5,20,100)}
    return dict(schema='institutional-lab/clustered-shock-assessment/v1',source_stock_row=construction['source_stock_row'],
        exact_pre_origin_fit=fit,cases=cases,
        assumptions=['Balanced 100-person source-margin roster, clusters of consecutive global-priority residents, sizes1/5/20/100, fixed membership.',
                     'Eight declared seeds0..7, six opportunities,25 slots and prior fiscal/noise assumptions.'],
        limitations=['Cluster sizes and membership are synthetic, not observed household, workplace, sector or geographic groups.',
                     'Common marginal transition rows do not identify cluster dependence. Shared seeds are not matched causal comparisons; RNG consumption differs.',
                     'Conditional sampled fiscal outcomes are not welfare or empirical uncertainty. Earlier transition forecasts lose to persistence.'],whole_society_validated=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=assessment(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':main()
