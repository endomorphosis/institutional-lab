"""Declining versus rolling valuation horizon under identical coupled dynamics."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.declining_labor_exit import declining_distribution
from institutional_lab.empirical_exit_game import _hash
from .evolving_labor_exit import assessment as rolling_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=rolling_assessment(path);cases={}
    for capacity,rolling in upstream['cases']['fitted_evolution'].items():
        inputs=rolling['inputs'];residents=[dict(r,owner_pv=F(r['owner_pv'])) for r in inputs['residents']]
        declining=declining_distribution(residents,initial_labor_states=inputs['initial_labor_states'],
            labor_matrix=tuple(tuple(map(F,row)) for row in inputs['labor_matrix']),net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,
            destination_capacity=int(capacity),gains_per_resident=(40,40),ticks=3)
        cases[capacity]=dict(rolling_12=rolling,declining_12_to_9=declining,rolling_assay_sha256=_hash(rolling))
    return dict(schema='institutional-lab/labor-valuation-aging/v1',cases=cases,upstream_rolling_assessment_sha256=_hash(upstream),
        exact_labor_fit=upstream['exact_labor_fit'],labor_value_calculation=upstream['labor_value_calculation'],
        assumptions=['Only valuation horizon aging changes. Same fitted labor evolution, initial U/E residents, rewards 6/1/2, discount 19/20, gain 40, noise 1/10 and initial HH.',
            'Each policy opportunity consumes one labor source-month in this assumed clock bridge; not estimated cadence or calendar validation.'],
        limitations=['No-further-exit continuation value proxy ignores future endogenous policies/departures; neither case is full dynamic optimization.',
            'Exact conditional probabilities are not empirical uncertainty, causal institution comparisons, realized fiscal receipts or resident welfare.',
            'CPS core is an empirical input, not validated forecasting; earlier development comparisons lost to persistence. SHED not used.'],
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
    print(json.dumps({c:{m:{i:float(F(p)) for i,p in r['per_resident_moved_probability'].items()} for m,r in v.items() if isinstance(r,dict)} for c,v in result['cases'].items()}))

if __name__=='__main__':main()
