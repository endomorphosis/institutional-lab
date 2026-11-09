"""Run-level conditional Monte Carlo summaries, never resident/month replication."""
from fractions import Fraction as F
from math import sqrt,isfinite
from .cohort_labor_exit import simulate_cohort
from .empirical_exit_game import _hash,_jsonable
from .shared_exit_game import _exact

MAX_RUNS=32
WORK_BUDGET=20000
RESULT_BITS=12000
OUTCOMES=('owner0_fiscal_total','owner1_fiscal_total','destination_occupancy','owner0_departures','owner1_departures','aggregate_fiscal_total')
CONFIG_KEYS={'labor_matrix','net_rewards','discount','initial_horizon','destination_capacity','gains_per_resident','ticks','epsilon','initial_profile'}


def summarize_vectors(vectors):
    """Exact sample estimators; callers must supply genuine independent run units."""
    if type(vectors) not in (list,tuple) or not 2<=len(vectors)<=MAX_RUNS:raise ValueError('2 to 32 run vectors required')
    rows=[]
    def bound(v):return _exact(v,'sample moment',RESULT_BITS)
    for row in vectors:
        if type(row) not in (list,tuple) or len(row)!=len(OUTCOMES):raise ValueError('six exact outcomes per run required')
        rows.append(tuple(bound(v) for v in row))
    n=len(rows);mean=tuple(bound(sum((r[j] for r in rows),F(0))/n) for j in range(6));cov=[[F(0)]*6 for _ in range(6)]
    for i in range(6):
        for j in range(i,6):
            cov[i][j]=cov[j][i]=bound(bound(sum((bound((r[i]-mean[i])*(r[j]-mean[j])) for r in rows),F(0)))/(n-1))
    variances=[cov[i][i]/n for i in range(6)]
    try:
        displays=[float(v) for v in variances]
        if any(v>0 and display==0 for v,display in zip(variances,displays)):raise ValueError('positive variance underflows MCSE display')
        mcse=[sqrt(v) for v in displays]
    except (OverflowError,ValueError) as error:raise ValueError('MCSE display outside finite range') from error
    if not all(isfinite(x) for x in mcse):raise ValueError('nonfinite MCSE display')
    return dict(run_count=n,outcome_order=OUTCOMES,mean=mean,unbiased_sample_covariance=cov,mcse=mcse)


def _ensemble_engine(residents, *, seeds,configuration,simulator=None):
    if simulator is None:simulator=simulate_cohort
    if type(seeds) not in (list,tuple) or not 2<=len(seeds)<=MAX_RUNS or any(type(s) is not int or not 0<=s<2**64 for s in seeds) or len(set(seeds))!=len(seeds):raise ValueError('2 to 32 unique unsigned 64-bit seeds required')
    if type(configuration) is not dict or set(configuration)!=CONFIG_KEYS:raise ValueError('one complete exact configuration required, without seed or residents')
    if type(residents) not in (list,tuple) or type(configuration['ticks']) is not int:raise ValueError('resident sequence and integer ticks required')
    if len(seeds)*max(1,len(residents))*max(1,configuration['ticks'])>WORK_BUDGET:raise ValueError('ensemble work budget exceeded')
    runs=[];vectors=[];common=None
    for seed in sorted(seeds):
        result=simulator(residents,seed=seed,**configuration)
        normalized={k:v for k,v in result['inputs'].items() if k!='seed'}
        if common is None:common=normalized
        elif normalized!=common:raise ValueError('mixed run configurations rejected')
        cash=tuple(map(F,result['discounted_total']));departures=tuple(sum(r['owner']==i for r in result['departed_residents']) for i in (0,1))
        vector=cash+(sum(departures),)+departures+(sum(cash),)
        vectors.append(vector);runs.append(dict(seed=seed,outcomes=vector,trajectory_sha256=_hash(result)))
    summary=summarize_vectors(vectors)
    return _jsonable(dict(schema='institutional-lab/cohort-ensemble/v1',configuration=common,configuration_sha256=_hash(common),runs=runs,summary=summary,
        interpretation=['Run is the independent replication unit; residents and opportunities are not pooled as independent observations.',
            'MCSE is sqrt(unbiased sample variance / number of runs), conditional on independent identically configured simulator runs. Distinct seeds do not prove stochastic independence.',
            'Exact rational sample statistics do not make sample means exact population expectations. Binary64 square roots are display-only.',
            'No empirical parameter uncertainty, normal approximation guarantee, confidence interval, causal contrast or welfare ranking.',
            'Shared seeds across capacity scenarios do not create matched causal trajectories; random draw consumption changes with departures.'],whole_society_validated=False,calendar_time_calibrated=False))


def run_ensemble(residents, *, seeds,configuration):
    return _ensemble_engine(residents,seeds=seeds,configuration=configuration)
