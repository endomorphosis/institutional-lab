"""Explicit open integer-cohort scenarios; gross flows are not BLS O controls."""
import math
import random
from .empirical_labor import STATES
from .empirical_labor_cohort import _inputs, MAX_PERSON_MONTHS, MAX_POPULATION, MAX_HORIZON, MAX_SEED


def _scenario(counts,matrix,exit_probabilities,arrivals):
    initial,supplied,core=_inputs(counts,matrix,0)
    if not isinstance(exit_probabilities,(list,tuple)) or len(exit_probabilities)!=3:
        raise ValueError('three origin-specific exit probabilities required')
    for value in exit_probabilities:
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not 0<=value<=1:
            raise ValueError('exit probabilities must be finite numbers in [0,1]')
    if not isinstance(arrivals,(list,tuple)) or len(arrivals)>MAX_HORIZON:
        raise ValueError('explicit arrival schedule of at most1200 months required')
    schedule=[];possible=sum(initial);work=0
    for row in arrivals:
        if not isinstance(row,(list,tuple)) or len(row)!=3 or any(type(v) is not int or v<0 for v in row):
            raise ValueError('every arrival month requires three nonnegative integer counts')
        work+=possible;possible+=sum(row)
        if possible>MAX_POPULATION or work>MAX_PERSON_MONTHS:
            raise ValueError('possible cohort/person-month work budget exceeded')
        schedule.append(tuple(row))
    transition=[]
    for row,exit_probability in zip(core,exit_probabilities):
        retention=1.-exit_probability
        cuts=[retention*row[0],retention*min(1.,math.fsum(row[:2])),retention]
        transition.append((cuts[0],cuts[1]-cuts[0],cuts[2]-cuts[1],1-cuts[2]))
    transition.append((0.,0.,0.,1.))
    return initial,supplied,core,tuple(transition),tuple(schedule),work


def simulate_open_cohort(counts,matrix,*,exit_probabilities,arrivals,horizon_months,seed):
    """Outside exits occur before core transitions, arrivals at month end."""
    if type(horizon_months) is not int or not 0<=horizon_months<=MAX_HORIZON:
        raise ValueError('horizon_months must be integer in [0,1200]')
    if not isinstance(arrivals,(list,tuple)) or len(arrivals)!=horizon_months:
        raise ValueError('arrival schedule length must equal horizon_months')
    if type(seed) is not int or not 0<=seed<=MAX_SEED:raise ValueError('invalid bounded integer seed')
    initial,supplied,core,transition,schedule,work=_scenario(counts,matrix,exit_probabilities,arrivals)
    rng=random.Random(seed);current=initial;months=[];outside=0;entered=0
    for month,incoming in enumerate(schedule,1):
        flows=[];exits=[]
        for n,row in zip(current,transition[:3]):
            bins=[0]*4;cuts=(row[0],math.fsum(row[:2]),math.fsum(row[:3]))
            for _ in range(n):
                draw=rng.random();index=0 if draw<cuts[0] else 1 if draw<cuts[1] else 2 if draw<cuts[2] else 3
                bins[index]+=1
            flows.append(tuple(bins[:3]));exits.append(bins[3])
        final=tuple(sum(row[j] for row in flows)+incoming[j] for j in range(3))
        outside+=sum(exits);entered+=sum(incoming)
        months.append(dict(month=month,initial=current,core_flows=tuple(flows),exits_by_origin=tuple(exits),
            arrivals=incoming,final=final,cumulative_arrivals=entered,cumulative_exits=outside,
            accounting_residual=sum(final)-sum(initial)-entered+outside))
        current=final
    return dict(schema='institutional-lab/open-finite-labor-cohort/v1',states=STATES,
        initial=initial,final=current,seed=seed,horizon_months=horizon_months,
        supplied_core_matrix=supplied,effective_core_matrix=core,augmented_transition=transition,
        supplied_exit_probabilities=tuple(exit_probabilities),arrivals=schedule,
        probability_policy='canonical cumulative thresholds at retention*p0, retention*(p0+p1), retention; interval widths reported as augmented probabilities',
        cumulative_arrivals=entered,cumulative_exits=outside,months=months,
        maximum_person_month_work=work,
        interpretation='Explicit synthetic gross exit/arrival scenario; not BLS signed scope controls or observed migration',
        timing='exits before surviving core transition; arrivals at month end have no same-month transition')


def open_endpoint_moments(counts,matrix,*,exit_probabilities,arrivals,horizon_months):
    """O(horizon) augmented moments using a nonnegative probability Gram matrix.

    G=sum_g n_g q_g q_g^T for independent deterministic-size entry cohorts.
    Propagate G by T^T G T, then add deterministic arrivals to its diagonal.
    Its row sums are mean counts. Offdiagonal G gives covariance pair weights.
    """
    if type(horizon_months) is not int or not 0<=horizon_months<=MAX_HORIZON:
        raise ValueError('horizon_months must be integer in [0,1200]')
    if not isinstance(arrivals,(list,tuple)) or len(arrivals)!=horizon_months:
        raise ValueError('arrival schedule length must equal horizon_months')
    initial,supplied,core,transition,schedule,work=_scenario(counts,matrix,exit_probabilities,arrivals)
    gram=[[float(initial[i]) if i==j and i<3 else 0. for j in range(4)] for i in range(4)]
    total=sum(initial);entered=0;history=[];max_drift=0.
    def summarize():
        mean=tuple(math.fsum(row) for row in gram)
        covariance=tuple(tuple(math.fsum(gram[j][k] for k in range(4) if k!=j) if j==k else -gram[j][k]
                               for k in range(4)) for j in range(4))
        return mean,covariance
    for month,incoming in enumerate(schedule,1):
        next_gram=[[0.]*4 for _ in range(4)]
        for j in range(4):
            for k in range(j,4):
                value=math.fsum(gram[a][b]*transition[a][j]*transition[b][k] for a in range(4) for b in range(4))
                next_gram[j][k]=next_gram[k][j]=value
        for j in range(3):next_gram[j][j]+=incoming[j]
        total+=sum(incoming);entered+=sum(incoming)
        computed=math.fsum(v for row in next_gram for v in row)
        drift=abs(computed-total);max_drift=max(max_drift,drift)
        if drift>1e-12*max(1,total):raise ValueError('augmented moment normalization drift exceeds tolerance')
        if total:
            factor=total/computed
            next_gram=[[v*factor for v in row] for row in next_gram]
        gram=next_gram;mean,covariance=summarize()
        active_total=math.fsum(mean[:3])
        history.append(dict(month=month,active_mean=mean[:3],outside_mean=mean[3],
            active_covariance=tuple(row[:3] for row in covariance[:3]),
            expected_ledger_residual=active_total-sum(initial)-entered+mean[3]))
    mean,covariance=summarize()
    return dict(initial=initial,horizon_months=horizon_months,augmented_states=STATES+('outside',),
        supplied_core_matrix=supplied,effective_core_matrix=core,supplied_exit_probabilities=tuple(exit_probabilities),
        arrivals=schedule,
        probability_policy='canonical cumulative thresholds at retention*p0, retention*(p0+p1), retention; interval widths reported as augmented probabilities',
        augmented_transition=transition,augmented_mean=mean,augmented_covariance=covariance,
        active_mean=mean[:3],active_covariance=tuple(row[:3] for row in covariance[:3]),
        expected_cumulative_exits=mean[3],cumulative_arrivals=entered,months=history,
        maximum_person_month_work=work,max_gram_total_drift_before_normalization=max_drift,
        numerical_policy='nonnegative symmetric Gram propagation; total renormalized within1e-12 relative tolerance; graph-Laplacian covariance, no negative-variance clipping',
        interpretation='analytic conditional fixed-input independent-cohort moments, floating-point evaluation; not empirical uncertainty')
