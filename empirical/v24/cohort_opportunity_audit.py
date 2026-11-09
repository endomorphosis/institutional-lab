"""Run-level Monte Carlo precision with verified source transition inputs."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.cohort_ensemble import run_ensemble
from institutional_lab.lottery_cohort import lottery_ensemble
from institutional_lab.state_gated_cohort import gated_ensemble,simulate_state_gated_cohort
from institutional_lab.cohort_opportunity_audit import audit_opportunities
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
    cases={}
    for name,table in gates.items():
        cases[name]={}
        for rule in ('priority','uniform_lottery'):
            runs=[]
            for seed in range(16):
                trajectory=simulate_state_gated_cohort(residents,state_gates=table,admission_rule=rule,seed=seed,**dict(config,destination_capacity=5))
                audit=audit_opportunities(trajectory)
                runs.append(dict(seed=seed,trajectory_sha256=_hash(trajectory),audit_sha256=_hash(audit),
                    category_person_opportunities=audit['category_person_opportunities'],total_resident_opportunities=audit['total_resident_opportunities'],
                    by_owner_and_current_labor_state=audit['by_owner_and_current_labor_state'],
                    unmet_demand_person_opportunities=audit['unmet_demand_person_opportunities'],unique_ever_blocked_count=len(audit['unique_ever_blocked_ids']),
                    unique_ever_unaffordable_demander_count=len(audit['unique_ever_unaffordable_demander_ids']),unique_ever_rationed_count=len(audit['unique_ever_rationed_ids']),
                    departure_ids=[r['id'] for r in trajectory['departed_residents']],discounted_total=trajectory['discounted_total']))
            cases[name][rule]=dict(state_gates=table,admission_rule=rule,runs=runs,
                category_run_mean={key:str(sum(F(r['category_person_opportunities'][key]) for r in runs)/len(runs)) for key in runs[0]['category_person_opportunities']})
    return dict(schema='institutional-lab/cohort-opportunity-audit-assessment/v1',cases=cases,
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],
        simulation_configuration=dict(residents=residents,**{k:(str(v) if isinstance(v,F) else v) for k,v in config.items() if k!='labor_matrix'},destination_capacity=5),
        assumptions=['Same source-linked twenty-resident fixture and sixteen declared seeds 0..15; capacity 5, three gate tables, priority and lottery.',
            'Audit replays declared inputs to verify complete history before classifying actual-policy opportunities; it does not change the trajectory or RNG stream.'],
        limitations=['Unmet person-opportunities and unique ever-blocked people are distinct units; neither is a welfare measure or independent-observation sample.',
            'U-unaffordable and U-no-demand exits/fiscal flows can match despite different modeled categories. These hidden synthetic labels do not empirically identify mechanisms.',
            'Observed longitudinal demand, affordability, actual eligibility, capacity and admission records would be required to distinguish mechanisms.',
            'Replay verifies internal consistency, not source authenticity or real-world truth. CPS supplies no observed joint eligibility table; SHED not used.'],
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
    print(json.dumps({name:{rule:case['category_run_mean'] for rule,case in cases.items()} for name,cases in result['cases'].items()}))

if __name__=='__main__':main()
