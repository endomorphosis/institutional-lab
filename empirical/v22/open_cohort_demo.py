"""Verified-core synthetic open labor cohort; not observed gross scope flows."""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
from institutional_lab.empirical_labor import fit_transitions
from institutional_lab.empirical_labor_open_cohort import simulate_open_cohort,open_endpoint_moments
from .evaluate import ROOT,TRAIN,load_rows
from .fetch_sources import verify_sources

INITIAL=(600,50,350)
EXITS=(.01,.02,.01)
ARRIVALS=((5,1,2),)*12
SEEDS=tuple(range(100))


def demonstration(rows):
    training=[r for r in rows if r['month'] in TRAIN]
    if tuple(r['month'] for r in training)!=TRAIN:raise ValueError('complete chronological Jan2022-Dec2023 training required')
    fit=fit_transitions(training)
    kwargs=dict(exit_probabilities=EXITS,arrivals=ARRIVALS,horizon_months=12)
    moments=open_endpoint_moments(INITIAL,fit['matrix'],**kwargs)
    runs=[simulate_open_cohort(INITIAL,fit['matrix'],**kwargs,seed=seed) for seed in SEEDS]
    return dict(schema='institutional-lab/open-finite-labor-cohort-demo/v1',training_months=TRAIN,fit=fit,
        initial_synthetic_counts=INITIAL,assumed_exit_probabilities=EXITS,assumed_end_month_arrivals=ARRIVALS,
        analytic_endpoint=moments,runs=[dict(seed=r['seed'],final=r['final'],cumulative_exits=r['cumulative_exits']) for r in runs],
        first_seed_trace=runs[0],monte_carlo_mean=tuple(statistics.mean(r['final'][j] for r in runs) for j in range(3)),
        monte_carlo_mean_exits=statistics.mean(r['cumulative_exits'] for r in runs),
        limitations=['Core probabilities use verified retained CPS flows; gross exit probabilities and deterministic arrivals are explicit synthetic assumptions.',
            'Outside is absorbing cumulative departures; no returning-person identity or BLS signed O-control conversion.',
            'Conditional simulation precision is not survey, parameter or empirical uncertainty; no holdout, causal effect or whole-society validation.',
            'No automatic population-age, ACS household or society coupling.'])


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
    print(json.dumps({'analytic_active_mean':result['analytic_endpoint']['active_mean'],
                      'analytic_exits':result['analytic_endpoint']['expected_cumulative_exits'],
                      'monte_carlo_mean':result['monte_carlo_mean']}))


if __name__=='__main__':main()
