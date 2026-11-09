"""Synthetic expected fiscal-flow accounting with explicit within-tick timing."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.labor_exit_fiscal import fiscal_distribution
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);calculation=upstream['labor_value_calculation']
    matrix=tuple(tuple(map(F,row)) for row in calculation['matrix']);residents=[dict(r,owner_pv=F(r['owner_pv'])) for r in upstream['scenarios']['one_shared_slot']['inputs']['residents']]
    return dict(schema='institutional-lab/labor-exit-fiscal-assessment/v1',
        cases={mode:{str(capacity):fiscal_distribution(residents,initial_labor_states={'o0_U':'U','o1_E':'E'},labor_matrix=matrix,
            net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,destination_capacity=capacity,gains_per_resident=(40,40),valuation_mode=mode,ticks=3) for capacity in (0,1,2)} for mode in ('rolling','declining')},
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],labor_value_calculation=calculation,
        assumptions=['Capacity 0 is a no-exit counterfactual using the same stochastic rules/fixture, not fixed policies: capacity can change myopic decisions.',
            'Per-current-resident gain 40 and state rewards 6/1/2 are stipulated separate fiscal components, not CPS-estimated fiscal receipts. SHED not used.',
            'One monthly labor transition per policy opportunity is a clock bridge assumption. Fiscal flows exclude terminal valuation labels.'],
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
    print(json.dumps({m:{c:[float(F(v)) for v in r['fiscal_ledger']['expected_discounted_total']] for c,r in cases.items()} for m,cases in result['cases'].items()}))

if __name__=='__main__':main()
