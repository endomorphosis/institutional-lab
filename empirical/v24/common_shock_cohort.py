"""Source-margin cohorts under explicit common-uniform survivor labor shocks."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
from .source_margin_cohort import source_cohorts
from institutional_lab.cohort_ensemble import run_ensemble
from institutional_lab.lottery_cohort import lottery_ensemble
from institutional_lab.empirical_exit_game import _hash
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT,load_rows
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    from institutional_lab.common_shock_cohort import common_shock_ensemble
    construction=source_cohorts(path);matrix,fit=fit_window(path,24)
    config=dict(labor_matrix=matrix,net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,gains_per_resident=(40,40),ticks=6,
        destination_capacity=25,epsilon=F(1,10),initial_profile='HH')
    cases={name:{coupling:runner(case['residents'],seeds=list(range(8)),configuration=config) for coupling,runner in (('independent',run_ensemble),('common_uniform',common_shock_ensemble))}
        for name,case in construction['cases'].items()}
    return dict(schema='institutional-lab/common-shock-cohort-assessment/v1',construction=construction,exact_pre_origin_fit=fit,cases=cases,
        assumptions=['Same source-margin 100-resident roster, two ownership assignments, eight seeds 0..7, six opportunities, capacity 25 and priority admission.',
            'Same fiscal beliefs/rewards/gains/noise; only survivor labor dependence changes. Common quantiles are fresh each opportunity in declared E/U/N category order.'],
        limitations=['Marginal CPS transition rows do not identify cross-resident shock dependence. Neither coupling is an empirically calibrated joint law.',
            'Shared shocks are not used for policy or admission draws. Initial ownership/priority associations remain synthetic.',
            'Conditional run-level MCSE is not empirical uncertainty; shared seeds do not establish matched causal paths because draw consumption differs.',
            'No fairness/welfare/causal ranking or whole-society validation; earlier core forecasts lost to persistence.'],whole_society_validated=False,calendar_time_calibrated=False)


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
    print(json.dumps({name:{coupling:[float(F(v)) for v in case['summary']['mean']] for coupling,case in cases.items()} for name,cases in result['cases'].items()}))

if __name__=='__main__':main()
