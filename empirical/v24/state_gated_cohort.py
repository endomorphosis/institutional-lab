"""Run-level Monte Carlo precision with verified source transition inputs."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.cohort_ensemble import run_ensemble
from institutional_lab.lottery_cohort import lottery_ensemble
from institutional_lab.state_gated_cohort import gated_ensemble
from institutional_lab.labor_exit_fiscal_moments import fiscal_moment_distribution
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);calculation=upstream['labor_value_calculation']
    matrix=tuple(tuple(map(F,row)) for row in calculation['matrix'])
    residents=[dict(id=f'o{i%2}_{i}',owner=i%2,labor_state=('U' if i%2==0 else 'E'),priority=i,
                    affordable=True,demand_H=False,demand_D=True) for i in range(20)]
    config=dict(labor_matrix=matrix,net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,
                gains_per_resident=(40,40),ticks=12,epsilon=F(1,10),initial_profile='HH')
    neutral={state:dict(affordable=True,demand_H=True,demand_D=True) for state in 'EUN'}
    gates={'neutral':neutral,'U_unaffordable':{s:dict(v,affordable=(s!='U')) for s,v in neutral.items()},
        'U_no_demand':{s:dict(v,demand_H=(s!='U'),demand_D=(s!='U')) for s,v in neutral.items()}}
    cases={name:{rule:{str(c):gated_ensemble(residents,state_gates=table,admission_rule=rule,seeds=list(range(16)),configuration=dict(config,destination_capacity=c))
        for c in (0,5,20)} for rule in ('priority','uniform_lottery')} for name,table in gates.items()}
    return dict(schema='institutional-lab/state-gated-cohort-assessment/v1',cases=cases,
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],
        assumptions=['Twenty synthetic alternating owner 0/U and owner 1/E residents, all baseline affordable and D-only demand; sixteen declared seeds 0..15.',
            'Rewards 6/1/2, gain 40, discount 19/20, rolling horizon 12, independent labor, asynchronous revision, twelve opportunities.',
            'Global current-state gates AND baseline flags. U-unaffordable and U-no-demand scenarios are synthetic and can be exit-observationally equivalent.'],
        limitations=['CPS supplies transition marginals, not joint labor/affordability/willingness. SHED not used.',
            'Conditional run-level Monte Carlo summaries are not empirical parameter uncertainty, causal effects or welfare.',
            'Same seeds do not create matched causal contrasts; draw use can diverge. Earlier inspected core forecasts lost to persistence.'],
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
    print(json.dumps({name:{rule:{c:float(F(case['summary']['mean'][2])) for c,case in cases.items()} for rule,cases in rules.items()} for name,rules in result['cases'].items()}))

if __name__=='__main__':main()
