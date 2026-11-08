"""Verified-source, synthetic closed-cohort Monte Carlo demonstration."""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
from institutional_lab.empirical_labor import fit_transitions
from institutional_lab.empirical_labor_cohort import simulate_cohort,endpoint_moments
from .evaluate import ROOT,TRAIN,load_rows
from .fetch_sources import verify_sources

INITIAL=(600,50,350)
SEEDS=tuple(range(100))
HORIZON=12


def demonstration(rows):
    fit=fit_transitions([r for r in rows if r['month'] in TRAIN])
    training=[r['month'] for r in rows if r['month'] in TRAIN]
    if tuple(training)!=TRAIN:raise ValueError('complete chronological Jan2022-Dec2023 training required')
    moments=endpoint_moments(INITIAL,fit['matrix'],HORIZON)
    runs=[simulate_cohort(INITIAL,fit['matrix'],HORIZON,seed=seed) for seed in SEEDS]
    finals=[run['final'] for run in runs]
    mean=tuple(statistics.mean(row[j] for row in finals) for j in range(3))
    covariance=tuple(tuple(sum((row[j]-mean[j])*(row[k]-mean[k]) for row in finals)/(len(finals)-1)
                           for k in range(3)) for j in range(3))
    return dict(schema='institutional-lab/finite-labor-cohort-demo/v1',training_months=TRAIN,
        initial_synthetic_counts=INITIAL,horizon_months=HORIZON,fit=fit,analytic_endpoint=moments,
        runs=[dict(seed=run['seed'],final=run['final']) for run in runs],first_seed_trace=runs[0],
        monte_carlo_mean=mean,monte_carlo_sample_covariance=covariance,
        mean_minus_analytic=tuple(mean[j]-moments['mean'][j] for j in range(3)),
        conditional_mean_standard_error=tuple((moments['covariance'][j][j]/len(SEEDS))**.5 for j in range(3)),
        limitations=['Counts are explicit synthetic E/U/N adults, not sampled CPS respondents or matched ACS/age cohorts.',
            'Fixed fitted probabilities omit parameter, survey, vintage, structural and scope uncertainty.',
            'Independent local RNG runs are a conditional simulation design, not independent empirical evidence or a holdout.',
            'Monte Carlo standard errors describe simulator averages, not population confidence intervals or predictive validity.',
            'No automatic integration with society demographics, household weights or employment universes.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        manifest=verify_sources();path=ROOT/'sources/monthly.csv';result=demonstration(load_rows(path))
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_manifest']=manifest;result['source_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'analytic_mean':result['analytic_endpoint']['mean'],'monte_carlo_mean':result['monte_carlo_mean']}))


if __name__=='__main__':main()
