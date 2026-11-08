"""Opt-in finite integer CPS-core cohort, conditional on a fixed transition matrix."""
import math
import random
from .empirical_labor import STATES, validate_matrix

MAX_HORIZON = 1200
MAX_PERSON_MONTHS = 2_000_000
MAX_POPULATION = 2_000_000
MAX_SEED = 2**64-1


def _inputs(counts,matrix,horizon_months):
    if not isinstance(counts,(list,tuple)) or len(counts)!=3 or any(type(v) is not int or v<0 for v in counts):
        raise ValueError('three nonnegative integer E/U/N counts required')
    if sum(counts)>MAX_POPULATION:raise ValueError('cohort population exceeds bounded work policy')
    if type(horizon_months) is not int or not 0<=horizon_months<=MAX_HORIZON:
        raise ValueError('horizon_months must be integer in [0,1200]')
    if sum(counts)*horizon_months>MAX_PERSON_MONTHS:
        raise ValueError('person-month work budget exceeded')
    supplied=validate_matrix(matrix)
    if any(v>1 for row in supplied for v in row):raise ValueError('individual transition probabilities must not exceed one')
    # Existing matrix validator tolerates 1e-12 row-sum roundoff. Explicitly
    # map those accepted rows to probabilities, shared by simulation/moments.
    normalized=tuple(tuple(v/math.fsum(row) for v in row) for row in supplied)
    effective=[]
    for row in normalized:
        first=row[0];second=min(1.,math.fsum(row[:2]))
        effective.append((first,second-first,1.-second))
    effective=tuple(effective)
    return tuple(counts),supplied,effective


def simulate_cohort(counts,matrix,horizon_months,*,seed):
    """Bounded synchronous categorical draws, with no global RNG or person state."""
    if type(seed) is not int or not 0<=seed<=MAX_SEED:
        raise ValueError('seed must be integer in [0,2**64-1]')
    initial,supplied,effective=_inputs(counts,matrix,horizon_months)
    rng=random.Random(seed);current=initial;months=[]
    for month in range(1,horizon_months+1):
        flows=[]
        for n,row in zip(current,effective):
            destinations=[0,0,0];first=row[0];second=math.fsum(row[:2])
            for _ in range(n):
                draw=rng.random()
                destinations[0 if draw<first else 1 if draw<second else 2]+=1
            flows.append(tuple(destinations))
        final=tuple(sum(row[j] for row in flows) for j in range(3))
        months.append(dict(month=month,initial=current,core_flows=tuple(flows),final=final,
                           conservation_residual=sum(final)-sum(initial)))
        current=final
    return dict(schema='institutional-lab/finite-labor-cohort/v1',states=STATES,
                initial=initial,final=current,seed=seed,horizon_months=horizon_months,
                supplied_matrix=supplied,effective_matrix=effective,months=months,
                row_roundoff_policy='accepted row-sum normalization, then canonical cumulative-threshold interval widths (p0, cut1-p0, 1-cut1); sampler and moments share these applied probabilities',
                rng='Python random.Random(seed), one categorical draw per resident per month; replay tied to this algorithm/runtime',
                scope='synthetic closed cohort conditional on fixed core probabilities, not population or survey sampling uncertainty')


def endpoint_moments(counts,matrix,horizon_months):
    """Analytic fixed-initial-count moments; formula exact, evaluated in floats."""
    initial,supplied,effective=_inputs(counts,matrix,horizon_months)
    q=((1.,0.,0.),(0.,1.,0.),(0.,0.,1.))
    max_power_row_drift=0.
    for _ in range(horizon_months):
        product=tuple(tuple(math.fsum(row[k]*effective[k][j] for k in range(3)) for j in range(3)) for row in q)
        normalized=[]
        for row in product:
            total=math.fsum(row);drift=abs(total-1.)
            max_power_row_drift=max(max_power_row_drift,drift)
            if total<=0 or drift>1e-12:raise ValueError('probability power row drift exceeds numerical tolerance')
            normalized.append(tuple(value/total for value in row))
        q=tuple(normalized)
    mean=tuple(math.fsum(n*row[j] for n,row in zip(initial,q)) for j in range(3))
    # Graph-Laplacian form: diagonal=sum pairwise weights, offdiag=-weight.
    # This avoids catastrophic cancellation q-q*q near absorbing endpoints,
    # and is PSD for nonnegative probabilities without clipping a covariance.
    pairwise=[[0.]*3 for _ in range(3)]
    for j in range(3):
        for k in range(j+1,3):
            weight=math.fsum(n*row[j]*row[k] for n,row in zip(initial,q))
            pairwise[j][k]=pairwise[k][j]=weight
    covariance=tuple(tuple(math.fsum(pairwise[j]) if j==k else -pairwise[j][k]
                           for k in range(3)) for j in range(3))
    mean_residual=math.fsum(mean)-sum(initial)
    covariance_residual=tuple(math.fsum(row) for row in covariance)
    if abs(mean_residual)>1e-10*max(1,sum(initial)) or any(abs(v)>1e-10*max(1,sum(initial)) for v in covariance_residual):
        raise ValueError('endpoint moment conservation drift exceeds tolerance')
    return dict(initial=initial,horizon_months=horizon_months,supplied_matrix=supplied,
                effective_matrix=effective,origin_endpoint_probabilities=q,mean=mean,covariance=covariance,
                numerical_diagnostics=dict(max_power_row_drift_before_normalization=max_power_row_drift,
                    mean_total_residual=mean_residual,covariance_row_sum_residual=covariance_residual,
                    policy='normalize each probability-power row within1e-12; covariance is nonnegative pair-weight graph Laplacian, not clipped'),
                formula='sum_i n_i * (diag(q_i) - q_i q_i^T), q_i=e_i P^h; fixed initial counts',
                interpretation='conditional independent-person Markov simulator moments, not empirical confidence intervals')
