"""Equal-exposure policy-information protocols before shared admission."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.sequential_labor_exit import sweep_fiscal_distribution
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);calculation=upstream['labor_value_calculation']
    matrix=tuple(tuple(map(F,row)) for row in calculation['matrix']);residents=[dict(r,owner_pv=F(r['owner_pv'])) for r in upstream['scenarios']['one_shared_slot']['inputs']['residents']]
    return dict(schema='institutional-lab/sequential-sweep-labor-exit-assessment/v1',
        cases={revision:{admission:{str(capacity):sweep_fiscal_distribution(residents,initial_labor_states={'o0_U':'U','o1_E':'E'},labor_matrix=matrix,
            net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,destination_capacity=capacity,gains_per_resident=(40,40),revision_rule=revision,admission_rule=admission,ticks=3) for capacity in (0,1,2)} for admission in ('priority','uniform_lottery')} for revision in ('synchronous','sequential_random_order')},
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],labor_value_calculation=calculation,
        assumptions=['Original HH, same synthetic U/E residents, fitted physical/valuation matrix, rewards 6/1/2, gain 40, discount 19/20, noise 1/10, three opportunities.',
            'Synchronous draws against old opponent actions; sequential random order draws each owner once and lets the second observe the first action. Same pre-exit payoff table throughout.',
            'Both make two decisions per opportunity, then one extraction/admission/labor step. Equal exposure is a model control, not empirical causal identification.'],
        limitations=['CPS supplies marginal transition evidence only; policy cadence, fiscal rewards and joint resident fixture are unestimated. SHED not used.',
            'Exact conditional model distributions are not empirical uncertainty, observed fiscal revenue, welfare or fairness measures.'],whole_society_validated=False,calendar_time_calibrated=False)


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
    print(json.dumps({r:{a:{c:{i:float(F(v)) for i,v in case['per_resident_moved_probability'].items()} for c,case in cases.items()} for a,cases in admissions.items()} for r,admissions in result['cases'].items()}))

if __name__=='__main__':main()
