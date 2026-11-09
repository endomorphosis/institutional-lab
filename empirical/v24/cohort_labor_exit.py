"""Bounded sampled cohort trajectories with verified source transition inputs."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.cohort_labor_exit import simulate_cohort
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);calculation=upstream['labor_value_calculation']
    matrix=tuple(tuple(map(F,row)) for row in calculation['matrix'])
    residents=[dict(id=f'o{i%2}_{i}',owner=i%2,labor_state=('U' if i%2==0 else 'E'),priority=i,
                    affordable=True,demand_H=False,demand_D=True) for i in range(20)]
    return dict(schema='institutional-lab/cohort-labor-exit-assessment/v1',
        cases={str(capacity):{str(seed):simulate_cohort(residents,labor_matrix=matrix,net_rewards=(6,1,2),discount=F(19,20),
            initial_horizon=12,destination_capacity=capacity,gains_per_resident=(40,40),ticks=12,seed=seed)
            for seed in (7,19,41)} for capacity in (0,5,20)},
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],
        assumptions=['Twenty synthetic residents, ten per owner, alternating priority U/E initial labels, all affordable and D-only demand. Not sampled from CPS or SHED.',
            'Rolling horizon 12, independent labor, asynchronous revision, strict priority, twelve opportunities, declared seeds 7/19/41.'],
        limitations=['Individual paths are demonstrations, not exact expectations or empirical estimates. No model selection or Monte Carlo uncertainty claim.',
            'Reusing seeds across capacities does not create matched causal paths: RNG draw consumption changes with departures.',
            'Source-derived CPS core is not a validated forecast; earlier inspected development backtests lost to persistence. Rewards, gain and policy cadence are stipulated.'],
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
    print(json.dumps({c:{seed:len(run['departed_residents']) for seed,run in runs.items()} for c,runs in result['cases'].items()}))

if __name__=='__main__':main()
