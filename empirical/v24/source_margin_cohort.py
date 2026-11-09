"""December 2023 stock-margin cohorts under synthetic ownership assignments."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
from institutional_lab.source_margin_cohort import construct_cohorts
from institutional_lab.cohort_ensemble import run_ensemble
from institutional_lab.lottery_cohort import lottery_ensemble
from institutional_lab.empirical_exit_game import _hash
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT,load_rows
from empirical.v22.fetch_sources import verify_sources


def source_cohorts(path,n=100):
    load_rows(path)
    with Path(path).open(newline='') as stream:rows=list(csv.DictReader(stream))
    selected=[r for r in rows if r['month']=='2023-12']
    if len(selected)!=1:raise ValueError('unique December 2023 stock row required')
    row={key:selected[0][key] for key in ('month','E','U','N')}
    for state in 'EUN':
        if re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,6})?',row[state]) is None:raise ValueError('stock masses require bounded plain decimals')
    result=construct_cohorts(tuple(F(row[s]) for s in 'EUN'),n=n)
    result['source_stock_row']=row;result['source_stock_row_sha256']=_hash(row)
    result['source_units']='Thousands of people, published rounded seasonally adjusted E/U/N stock estimates; no additional seasonal adjustment.'
    return result


def assessment(path):
    construction=source_cohorts(path);matrix,fit=fit_window(path,24)
    config=dict(labor_matrix=matrix,net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,gains_per_resident=(40,40),ticks=6,
        destination_capacity=25,epsilon=F(1,10),initial_profile='HH')
    cases={name:{rule:runner(case['residents'],seeds=list(range(8)),configuration=config) for rule,runner in (('priority',run_ensemble),('uniform_lottery',lottery_ensemble))}
        for name,case in construction['cases'].items()}
    return dict(schema='institutional-lab/source-margin-cohort-assessment/v1',construction=construction,exact_pre_origin_fit=fit,cases=cases,
        assumptions=['Cohort size 100 with 50 residents per owner, source stock margins fixed at December 2023; pooled 2022–2023 transition fit is separate.',
            'Eight declared seeds 0..7, six opportunities, capacity 25, rewards 6/1/2, gain 40, discount 19/20, horizon 12, noise 1/10, HH. No outcome-based selection.'],
        limitations=['Stock margins do not identify ownership-state, priority, affordability, willingness or fiscal values. These joint assignments remain synthetic.',
            'Integer Hamilton apportionment approximates proportions; cohort 100 is not the CPS sample or 100 representative surveyed individuals.',
            'Conditional Monte Carlo precision is not empirical uncertainty, welfare or causal institutional comparison. Shared seeds are not matched causal trajectories.',
            'Source matrix previously lost to persistence in inspected development forecasts; integration does not validate it. No 2024 data are used in construction or fitting.'],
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
    print(json.dumps(dict(state_counts=result['construction']['integer_state_counts'],owner_counts={k:v['owner_by_state_counts'] for k,v in result['construction']['cases'].items()},means={n:{r:c['summary']['mean'] for r,c in cases.items()} for n,cases in result['cases'].items()})))

if __name__=='__main__':main()
