"""Run-level Monte Carlo precision with verified source transition inputs."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.cohort_ensemble import run_ensemble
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
    cases={str(c):run_ensemble(residents,seeds=list(range(16)),configuration=dict(config,destination_capacity=c)) for c in (0,5,20)}
    tiny=upstream['scenarios']['one_shared_slot']['inputs']['residents']
    exact=fiscal_moment_distribution([dict(r,owner_pv=F(r['owner_pv'])) for r in tiny],initial_labor_states={'o0_U':'U','o1_E':'E'},
            **dict(config,destination_capacity=1,ticks=3))
    small=[dict({k:v for k,v in r.items() if k!='owner_pv'},labor_state=('U' if r['owner']==0 else 'E')) for r in tiny]
    ensemble=run_ensemble(small,seeds=list(range(32)),configuration=dict(config,destination_capacity=1,ticks=3))
    means=list(map(F,ensemble['summary']['mean']));moments=exact['fiscal_total_moments']
    diagnostic=dict(ensemble=ensemble,exact_assay_sha256=_hash(exact),exact_fiscal_moments=moments,
        exact_expected_occupancy=exact['expected_destination_occupancy'],
        sample_minus_exact_fiscal_mean=[str(means[i]-F(moments['mean'][i])) for i in (0,1)],
        interpretation='Fiscal covariance comparison uses top-left 2x2 sample covariance versus exact fiscal covariance. Occupancy has an exact mean only here; no exact mixed covariance claim. Diagnostic discrepancies are retained, not random pass/fail tests.')
    return dict(schema='institutional-lab/cohort-ensemble-assessment/v1',cases=cases,tiny_diagnostic=diagnostic,
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],
        assumptions=['Sixteen predeclared seeds 0..15 per 20-resident capacity case. Separate 32-run tiny diagnostic uses seeds 0..31. No outcome-based selection.',
            'Same synthetic alternating U/E owner fixture and fixed rewards/gains/discount/noise; source supplies only the transition matrix.'],
        limitations=['All uncertainty summaries describe conditional simulator precision, not empirical estimation uncertainty or causal contrasts.',
            'CPS core previously lost to persistence in inspected development forecasts; simulation integration does not validate it. SHED not used.'],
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
    print(json.dumps({c:case['summary']['mcse'] for c,case in result['cases'].items()}))

if __name__=='__main__':main()
