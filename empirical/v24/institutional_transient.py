"""Finite-horizon institutional endpoint stresses: occupancy is not ever-hit probability."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import _hash, _jsonable
from institutional_lab.institutional_transient import transient_assessment, numerical_transient
from institutional_lab.institutional_first_passage import _check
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
                revision=source['revision'];n=revision['N']
                rows=tuple(tuple(map(F,row)) for row in revision['transition_rows_down_stay_up'])
                pi=tuple(map(F,revision['stationary']));starts={}
                for start in (0,n//2,n):
                    results={target:transient_assessment(rows,start=start,target=target,horizon=4) for target in (0,n)}
                    distribution=results[n]['final_distribution']
                    tv=_check(sum((abs(a-b) for a,b in zip(distribution,pi)),F(0))/2)
                    exact=dict(final_distribution=distribution,total_variation_to_stationary=tv,
                        boundary_hits={str(target):{k:v for k,v in result.items() if k!='final_distribution'} for target,result in results.items()})
                    # Exact self-contained API output remains hash-linked; report is a compact
                    # display approximation, not input to subsequent exact calculations.
                    numerical={}
                    for target in (0,n):
                        output=numerical_transient(rows,start=start,target=target,horizons=(4,25,100,500))
                        for record in output['records'].values():
                            record['total_variation_to_stationary']=sum(abs(p-float(q)) for p,q in zip(record['final_distribution'],pi))/2
                        output['exact_four_update_max_absolute_difference']=max(abs(p-float(q)) for p,q in zip(output['records'][4]['final_distribution'],distribution))
                        output['exact_four_update_first_hit_absolute_difference']=abs(output['records'][4]['ever_hit_by_horizon']-float(results[target]['ever_hit_by_horizon']))
                        numerical[str(target)]=output
                    starts[str(start)]=dict(numerical_horizons=numerical,exact_diagnostic_sha256=_hash(exact),
                        final_distribution_approx=[float(p) for p in distribution],
                        total_variation_to_stationary_approx=float(tv),
                        boundary_hits_approx={str(target):dict(
                            first_hit_cdf=[float(p) for p in result['first_hit_cdf']],
                            target_occupancy_by_update=[float(p) for p in result['target_occupancy_by_update']]) for target,result in results.items()})
                endpoints[endpoint]=dict(starts=starts,N=n,exact_horizon_updates=4,numerical_horizons=[4,25,100,500],
                    revision_assay_sha256=_hash(revision),
                    attainable_divisible_mass_witness_sha256=source['attainable_divisible_mass_witness_sha256'],
                    stationary_distribution_approx=[float(p) for p in pi],parameters=revision['parameters'],mutation=revision['mutation'])
            cases[method][environment]=dict(endpoints=endpoints,finite_support_assay_sha256=case['finite_support_assay_sha256'],source_profile_sha256=case['source_profile_sha256'])
    return dict(schema='institutional-lab/institutional-transient/v1',cases=cases,
        whole_society_validated=False,calendar_time_calibrated=False,
        revision_assessment_sha256=_hash(upstream),assumptions=upstream['assumptions'],
        numeric_reporting='Exact four-update rational oracle with canonical diagnostic hashes; longer-horizon DP uses binary64 transition probabilities and arithmetic. Exact-oracle display approximations never feed exact calculations.',
        limitations=upstream['limitations']+[
            'Exact four-update audit and numerical 25/100/500-update scenarios are not months, mixing-time bounds, or empirically calibrated timing. Binary64 drift diagnostics are not rigorous error guarantees.',
            'All L/B/S/g/loss inputs are decision-date PV per adult-equivalent. Repeated strategy payoffs are not a repeated fiscal cash-flow charge.',
            'N counts strategy owners, not residents or source samples. External exit capacity is fixed and not jointly cleared.',
            'First-hit CDF includes time zero; original chain keeps mutating after hits. Occupancy is not cumulative success.',
            'Endpoint stress cases do not bound transient uncertainty or support causal institution rankings.'])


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
    print('Saved all twelve exact-audit and numerical finite-horizon stress assessments.')


if __name__=='__main__':main()
