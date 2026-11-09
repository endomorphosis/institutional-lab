"""Hypothetical duration sensitivity sharing the same first-step source row."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.duration_labor import duration_labor
from institutional_lab.cohort_share_forecast import _distribution
from institutional_lab.empirical_exit_game import _hash,_jsonable
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def tilt_later_hazards(matrix, multiplier):
    if type(multiplier) not in (int,F) or multiplier<=0:raise ValueError('positive exact hazard odds multiplier required')
    if type(matrix) not in (list,tuple) or len(matrix)!=3:raise ValueError('three rows required')
    matrix=tuple(_distribution(row) for row in matrix);multiplier=F(multiplier)
    result=[]
    for i,row in enumerate(matrix):
        stay=row[i];leave=1-stay;new_leave=multiplier*leave/(stay+multiplier*leave)
        result.append(tuple(1-new_leave if j==i else (row[j]*new_leave/leave if leave else F(0)) for j in range(3)))
    return tuple(result)


def evaluate(path):
    matrix,fit=fit_window(path,24);cases={}
    for label,multiplier in (('half_exit_odds',F(1,2)),('homogeneous',F(1)),('double_exit_odds',F(2))):
        later=tilt_later_hazards(matrix,multiplier)
        cases[label]=dict(later_exit_odds_multiplier=multiplier,age_one_matrix=matrix,later_age_matrix=later,
            states={s:duration_labor(s,(matrix,)+(later,)*11,12) for s in 'EUN'})
    return _jsonable(dict(schema='institutional-lab/duration-labor-sensitivity/v1',source_fit=fit,fit_sha256=_hash(fit),cases=cases,
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['The pooled source rows are aggregate transitions, not age-one spell-start estimates. Using them at age one is an unvalidated bridge for this sensitivity illustration.',
            'All cases share first-step transitions. At consecutive ages>=2 the exit odds are multiplied by1/2,1 or2, preserving destination proportions conditional on exit. Multipliers are hypothetical, not empirical uncertainty bounds.',
            'Future aggregate transition matrices need not equal the original pooled fit: duration composition changes. This is not a simultaneous calibration to observed stocks, flows or spells.',
            'Starts in a new one-period spell; no elapsed-duration sampling correction, frailty, external-universe movement, causal policy effect or society validation. Existing defaults unchanged.']))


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
