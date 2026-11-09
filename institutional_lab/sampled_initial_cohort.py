"""Conditional multinomial initial composition plus a separate dynamic RNG stream."""
from fractions import Fraction as F
from random import Random
from .cohort_labor_exit import _draw,simulate_cohort
from .lottery_cohort import simulate_lottery_cohort
from .source_margin_cohort import construct_cohorts
from .cohort_ensemble import summarize_vectors,CONFIG_KEYS
from .shared_exit_game import _exact
from .empirical_exit_game import _hash,_jsonable

MAX_WORK=20000


def _shares(shares,n):
    if type(n) is not int or n not in (20,40,100):raise ValueError('resolution 20, 40 or 100 required')
    if type(shares) not in (tuple,list) or len(shares)!=3:raise ValueError('three exact E/U/N shares required')
    result=tuple(_exact(p,'initial share',32) for p in shares)
    if min(result)<0 or sum(result)!=1:raise ValueError('normalized nonnegative shares required')
    return result


def initial_count_moments(shares, *, n):
    shares=_shares(shares,n)
    return _jsonable(dict(n=n,shares=shares,mean=[n*p for p in shares],
        covariance=[[n*(shares[i]*(1-shares[i]) if i==j else -shares[i]*shares[j]) for j in range(3)] for i in range(3)],
        probability_state_absent=[(1-p)**n for p in shares],
        interpretation='Exact multinomial count law conditional on stipulated stock shares and independent initial categorical draws, not empirical posterior uncertainty.'))


def sample_initial_counts(shares, *, n,seed):
    shares=_shares(shares,n)
    if type(seed) is not int or not 0<=seed<2**64:raise ValueError('unsigned 64-bit initialization seed required')
    rng=Random(seed);counts=[0,0,0]
    for _ in range(n):counts[_draw(rng,tuple(enumerate(shares)))]+=1
    if sum(counts)!=n:raise ValueError('count conservation failure')
    return tuple(counts)


def sampled_ensemble(shares, *, n,seed_pairs,ownership,admission_rule,configuration):
    shares=_shares(shares,n)
    if type(ownership) is not str or ownership not in ('balanced','assortative'):raise ValueError('declared ownership scenario required')
    if type(admission_rule) is not str or admission_rule not in ('priority','uniform_lottery'):raise ValueError('declared admission rule required')
    if type(seed_pairs) not in (list,tuple) or not 2<=len(seed_pairs)<=32:raise ValueError('2 to 32 seed pairs required')
    if any(type(pair) not in (list,tuple) or len(pair)!=2 or any(type(s) is not int or not 0<=s<2**64 for s in pair) for pair in seed_pairs):raise ValueError('bounded initialization/dynamics seed pairs required')
    seed_pairs=[tuple(pair) for pair in seed_pairs]
    if len({p[0] for p in seed_pairs})!=len(seed_pairs) or len({p[1] for p in seed_pairs})!=len(seed_pairs):raise ValueError('distinct initialization seeds and distinct dynamics seeds required')
    if {p[0] for p in seed_pairs}&{p[1] for p in seed_pairs}:raise ValueError('initialization and dynamics seed sets must be disjoint')
    if type(configuration) is not dict or set(configuration)!=CONFIG_KEYS or type(configuration['ticks']) is not int:raise ValueError('complete bounded dynamic configuration required')
    if len(seed_pairs)*n*(1+max(1,configuration['ticks']))>MAX_WORK:raise ValueError('initialization plus dynamics work budget exceeded')
    simulator=simulate_cohort if admission_rule=='priority' else simulate_lottery_cohort
    runs=[];vectors=[];count_vectors=[];fixed=None
    for initialization_seed,dynamics_seed in sorted(seed_pairs):
        counts=sample_initial_counts(shares,n=n,seed=initialization_seed);construction=construct_cohorts(counts,n=n)
        if tuple(construction['integer_state_counts'])!=counts:raise ValueError('sampled counts changed during ownership assignment')
        roster=construction['cases'][ownership]['residents'];trajectory=simulator(roster,seed=dynamics_seed,**configuration)
        normalized={k:v for k,v in trajectory['inputs'].items() if k not in ('seed','residents')}
        if fixed is None:fixed=normalized
        elif fixed!=normalized:raise ValueError('mixed dynamic configuration')
        cash=tuple(map(F,trajectory['discounted_total']));departures=tuple(sum(r['owner']==i for r in trajectory['departed_residents']) for i in (0,1));vector=cash+(sum(departures),)+departures+(sum(cash),)
        vectors.append(vector);count_vectors.append(counts+(0,0,0))
        runs.append(dict(initialization_seed=initialization_seed,dynamics_seed=dynamics_seed,initial_counts=counts,owner_by_state_counts=construction['cases'][ownership]['owner_by_state_counts'],
            roster_sha256=_hash(roster),trajectory_sha256=_hash(trajectory),outcomes=vector))
    count_summary=summarize_vectors(count_vectors)
    inputs=dict(shares=shares,n=n,ownership=ownership,admission_rule=admission_rule,dynamic_configuration=fixed)
    return _jsonable(dict(schema='institutional-lab/sampled-initial-cohort-ensemble/v1',generative_configuration=inputs,generative_configuration_sha256=_hash(inputs),runs=runs,
        summary=summarize_vectors(vectors),initial_count_sample_summary=dict(mean=count_summary['mean'][:3],unbiased_sample_covariance=[row[:3] for row in count_summary['unbiased_sample_covariance'][:3]],mcse=count_summary['mcse'][:3]),
        exact_initial_count_moments=initial_count_moments(shares,n=n),
        limitations=['One run draws one initial composition and one dynamic path. No within-roster pseudo-replication or nested independence claim.',
            'Separate local initialization and dynamics RNGs with declared seed pairs; unique pseudorandom seeds do not prove independence.',
            'Initial counts follow a stipulated multinomial law from fixed source stock shares, not empirical sampling/posterior uncertainty.',
            'Conditional on counts, ownership and priorities use the existing deterministic synthetic conventions; no observed joint distribution is inferred.',
            'Run-level MCSE concerns combined initialization/path Monte Carlo precision only. Shared seeds across scenarios are not matched causal contrasts.'],whole_society_validated=False,calendar_time_calibrated=False))
