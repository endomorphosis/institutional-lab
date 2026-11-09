"""CPS-linked survivor labor evolution versus frozen-process diagnostic."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.evolving_labor_exit import evolving_distribution
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);calculation=upstream['labor_value_calculation']
    values=tuple(map(F,calculation['state_owner_pv']));matrix=tuple(tuple(map(F,row)) for row in calculation['matrix'])
    fixture=upstream['scenarios']['one_shared_slot']['inputs']['residents'];residents=[dict(r,owner_pv=F(r['owner_pv'])) for r in fixture]
    cases={name:{str(capacity):evolving_distribution(residents,initial_labor_states={'o0_U':'U','o1_E':'E'},labor_matrix=p,state_owner_values=values,
        destination_capacity=capacity,gains_per_resident=(40,40),ticks=3) for capacity in (1,2)} for name,p in (('fitted_evolution',matrix),('identity_evolution',((1,0,0),(0,1,0),(0,0,1))))}
    return dict(schema='institutional-lab/labor-evolving-exit-assessment/v1',cases=cases,
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],labor_value_calculation=calculation,
        interpretation='Hold fitted valuation beliefs fixed in both processes; identity evolution is an intentionally frozen diagnostic, not a separately coherent valuation calibration.',
        assumptions=['Same two synthetic residents, per-current-resident gain 40, initial HH, noise 1/10. SHED not used; joint fixture not identified.',
            'Three opportunities each include one source-month labor transition after exit. This cadence bridge is assumed, not empirically estimated.'],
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
    print(json.dumps({m:{c:{i:float(F(v)) for i,v in r['per_resident_moved_probability'].items()} for c,r in cases.items()} for m,cases in result['cases'].items()}))

if __name__=='__main__':main()
