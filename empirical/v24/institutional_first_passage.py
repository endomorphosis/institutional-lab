"""Conditional strategy-update first-passage diagnostics, not empirical time forecasts."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import _hash, _jsonable
from institutional_lab.institutional_first_passage import first_passage
from .institutional_revision import assessment as revision_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v23.ingest import verify as verify_capacity


def assessment(labor_path,profile):
    upstream=revision_assessment(labor_path,profile);cases={}
    for method,environments in upstream['cases'].items():
        cases[method]={}
        for environment,case in environments.items():
            endpoints={}
            for endpoint,source in case['endpoints'].items():
                revision=source['revision']
                rows=tuple(tuple(map(F,row)) for row in revision['transition_rows_down_stay_up'])
                passage=first_passage(rows)
                pi=tuple(map(F,revision['stationary']))
                if passage['renewal_stationary_endpoint_probabilities']!=(pi[0],pi[-1]):
                    raise ValueError('stationary renewal identity failed')
                endpoints[endpoint]=dict(first_passage=_jsonable(passage),
                    revision_assay_sha256=_hash(revision),
                    attainable_divisible_mass_witness_sha256=source['attainable_divisible_mass_witness_sha256'],
                    stationary_endpoint_probabilities=[str(pi[0]),str(pi[-1])],
                    mean_honor_strategy_fraction=revision['mean_honor_strategy_fraction'],
                    parameters=revision['parameters'],N=revision['N'],mutation=revision['mutation'])
            cases[method][environment]=dict(endpoints=endpoints,
                finite_support_assay_sha256=case['finite_support_assay_sha256'],
                source_profile_sha256=case['source_profile_sha256'])
    return dict(schema='institutional-lab/institutional-first-passage/v1',cases=cases,
        whole_society_validated=False,calendar_time_calibrated=False,
        revision_assessment_sha256=_hash(upstream),
        assumptions=upstream['assumptions']+[
            'All L/B/S/g/loss inputs are stipulated decision-date PV per adult-equivalent; a revision step is not a CPS month.',
            'Repeated fixed payoffs govern strategy updates, not a cash-flow ledger repeatedly charging the same twelve-month loss.',
            'N=4 counts strategy owners, not the1000 resident-equivalent cohort or CPS/SHED sample.'],
        limitations=upstream['limitations']+[
            'Expected first-passage update counts are not calendar forecasts, mixing times, or finite-horizon success probabilities.',
            'External exit capacity is held fixed, not jointly cleared across competing owners or endogenously updated as strategy composition changes.',
            'First hitting all-H or all-D is not permanent: positive mutation continues. Boundary holding includes the update that leaves.',
            'Endpoint loss stress cases are not bounds on first-passage uncertainty; stationary mass alone does not describe approach speed.'])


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
    print('Saved all twelve conditional first-passage assessments.')


if __name__=='__main__':main()
