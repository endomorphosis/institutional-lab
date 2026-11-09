"""Verified labor PVs in an explicitly synthetic shared-capacity two-owner game."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
from institutional_lab.shared_exit_game import evaluate_shared_exit
from institutional_lab.empirical_exit_game import _hash,_jsonable
from .labor_exit_bridge import fit_exact_core
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    matrix,fit=fit_exact_core(path)
    calculation=labor_owner_values(matrix,(6,1,2),F(19,20),12)
    values=calculation['state_owner_pv']
    # Explicit illustrative gain40 lies between synthetic U and E expected PVs.
    definitions=(('o0_U',0,1,False,True,0),('o1_E',1,0,False,True,1))
    residents=[dict(id=label,owner=owner,owner_pv=values[state],affordable=True,demand_H=h,demand_D=d,priority=priority)
               for label,owner,state,h,d,priority in definitions]
    scenarios={name:evaluate_shared_exit(residents,capacity=capacity,extraction_gains=(40,40))
               for name,capacity in (('one_shared_slot',1),('ample_shared_slots',2))}
    return _jsonable(dict(schema='institutional-lab/labor-two-owner-shared-exit/v1',exact_labor_fit=fit,
        labor_value_calculation=calculation,resident_labor_states={r[0]:('E','U','N')[r[2]] for r in definitions},scenarios=scenarios,
        transport_assumption='CPS core mechanism transported to two synthetic residents with explicit fiscal rewards; not observed owner receipts.',
        affordability_status='Both residents affordable by scenario assumption. SHED is not used; no calibration or compatibility with SHED margins claimed.',
        units='Two indivisible synthetic residents; slots count persons; PV/gain in stipulated currency. No normalized 1000-mass interpretation.',
        timing='Owner policies chosen simultaneously; one common allocation; departure before next receipts; immediate gain plus retained 12-period discounted net receipts.',
        source_fit_sha256=_hash(dict(matrix=matrix,fit=fit)),whole_society_validated=False,calendar_time_calibrated=False))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        verification=verify_sources();path=ROOT/'sources/monthly.csv';result=assessment(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=verification,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v['pure_nash_profiles'] for k,v in result['scenarios'].items()}))

if __name__=='__main__':main()
