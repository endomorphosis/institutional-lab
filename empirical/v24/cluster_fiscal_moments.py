"""Source-linked exact conditional owner receipt risk for fixed cluster assignments."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.cluster_fiscal_moments import cluster_fiscal_moments
from .source_margin_cohort import source_cohorts
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    construction=source_cohorts(path);matrix,fit=fit_window(path,24)
    residents=sorted(construction['cases']['balanced']['residents'],key=lambda r:r['priority'])
    cases={}
    for name,size,roster in [(f'priority_size_{s}',s,residents) for s in (1,5,20,100)]+[('owner_sorted_size_5',5,sorted(residents,key=lambda r:(r['owner'],r['priority'])))]:
        tables=[]
        for start in range(0,len(roster),size):
            group=roster[start:start+size]
            tables.append([[sum(r['owner']==owner and r['labor_state']==state for r in group) for state in 'EUN'] for owner in (0,1)])
        cases[name]=cluster_fiscal_moments(tables,matrix,(6,1,2),F(19,20))
    return dict(schema='institutional-lab/cluster-fiscal-assessment/v1',source_stock_row=construction['source_stock_row'],
        exact_pre_origin_fit=fit,cases=cases,
        limitations=['Same source-margin balanced 100-person roster and total owner/state counts; only stipulated cluster membership changes.',
                     'Owner-sorted grouping also changes within-cluster labor composition, not a pure causal ownership intervention.',
                     'No admission or extraction occurs in this diagnostic. CPS marginals identify neither clustering nor fiscal rewards.',
                     'Revised-vintage inputs and prior long-horizon forecast failures remain. Exact scenario moments are not empirical evidence of institutional performance.'],whole_society_validated=False)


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
