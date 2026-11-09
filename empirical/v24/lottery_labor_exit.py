"""Shared-slot priority versus lottery under evolving labor and noisy owner revision."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.lottery_labor_exit import admission_fiscal_distribution
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);calculation=upstream['labor_value_calculation']
    matrix=tuple(tuple(map(F,row)) for row in calculation['matrix']);residents=[dict(r,owner_pv=F(r['owner_pv'])) for r in upstream['scenarios']['one_shared_slot']['inputs']['residents']]
    def compare(initial):
        return {rule:{str(capacity):admission_fiscal_distribution(residents,initial_labor_states={'o0_U':'U','o1_E':'E'},labor_matrix=matrix,
            net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,destination_capacity=capacity,gains_per_resident=(40,40),admission_rule=rule,initial_profile=initial,ticks=3) for capacity in (0,1,2)} for rule in ('priority','uniform_lottery')}
    return dict(schema='institutional-lab/lottery-labor-exit-assessment/v1',cases=compare('HH'),
        initial_DD_contention_stress=compare('DD'),
        scenario_note='Original HH fixture retained: single-owner updates and D-only demand prevent contested free-slot admission, hence rules agree. Separately labeled DD initial-policy stress permits contention; not a replacement headline or outcome-selected estimate.',
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],labor_value_calculation=calculation,
        assumptions=['Capacity 0 is a no-exit counterfactual using the same stochastic rules/fixture, not fixed policies: capacity can change myopic decisions.',
            'Per-current-resident gain 40 and state rewards 6/1/2 are stipulated separate fiscal components, not CPS-estimated fiscal receipts. SHED not used.',
            'One monthly labor transition per policy opportunity is a clock bridge assumption. Fiscal flows exclude terminal valuation labels.',
            'Within each separately labeled initial-policy scenario only admission rule changes: fixed priority versus uniform lottery. Owners compare risk-neutral EXPECTED retained PV before allocation; actual lottery outcomes remain stochastic branches.'],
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
    print(json.dumps({m:{c:[float(F(v)) for v in r['fiscal_total_moments']['mean']] for c,r in cases.items()} for m,cases in result['cases'].items()}))

if __name__=='__main__':main()
