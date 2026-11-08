"""Matched labor/exit scenarios with exact divisible finite-support value law."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_finite_support import evaluate_finite_support_exit
from institutional_lab.empirical_exit_game import _hash
from .labor_exit_bridge import assessment as outer_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v23.ingest import verify as verify_capacity


def assessment(labor_path,profile):
    outer=outer_assessment(labor_path,profile);cases={}
    for method,environments in outer['cases'].items():
        cases[method]={}
        for environment,case in environments.items():
            exact=evaluate_finite_support_exit(profile,state_values=tuple(map(F,case['labor_value_calculation']['state_owner_pv'])),
                state_shares=tuple(map(F,case['initial_state_shares'])),**{k:F(v) for k,v in case['scenario'].items()},
                departure_allowed=case['departure_allowed'],assume_emergency_capacity_transfers=True)
            cases[method][environment]=dict(finite_support=exact,
                labor_value_calculation=case['labor_value_calculation'],
                transport_assumptions=case['transport_assumptions'],
                previous_outer_bridge_sha256=_hash(case),
                previous_outer_loss_bounds=case['net_owner_loss_outer_bounds'],
                previous_outer_classification=case['outer_envelope_classification'])
    return dict(schema='institutional-lab/labor-exit-finite-support-assessment/v1',
        exact_labor_fit=outer['exact_labor_fit'],cases=cases,
        comparison_scope='Same1000 divisible mass, source constraints, demand, fiscal rewards, discount, horizon and slots as previous bridge; only value-law relaxation removed',
        limitations=['Sharpness is conditional divisible-mass optimization, not an empirically identified joint or exact finite-person population.',
            'Labor-derived values are risk-neutral expected receipts from explicit fiscal assumptions; no new observed fiscal rewards.',
            'No causal regime ranking, new Lean theorem or whole-society validation.'],whole_society_validated=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        labor=verify_sources();capacity=verify_capacity();path=ROOT/'sources/monthly.csv'
        result=assessment(path,load_capacity_profile())
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=labor,capacity=capacity,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({m:{e:c['finite_support']['classification'] for e,c in env.items()} for m,env in result['cases'].items()},indent=2))


if __name__=='__main__':main()
