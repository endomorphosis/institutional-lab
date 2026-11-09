"""Short exact strategy-update occupancy and first-hit probabilities."""
from fractions import Fraction as F
from .institutional_first_passage import first_passage, _check

MAX_HORIZON = 4


def transient_assessment(rows, *, start, target, horizon):
    """Return final occupancy and first-hit CDF, counting time zero as a hit.

    Original chain continues after reaching target. Only the auxiliary first-hit
    chain is made absorbing; its target occupancy equals P(tau_target <= h).
    """
    if type(horizon) is not int or not 0 <= horizon <= MAX_HORIZON:
        raise ValueError('horizon requires a nonboolean integer in [0,4]')
    # Shared strict row/irreducibility/bit validation; no modifications to caller.
    first_passage(rows)
    n=len(rows)
    if type(start) is not int or type(target) is not int or not 0<=start<n or not 0<=target<n:
        raise ValueError('start and target require bounded nonboolean integers')
    rows=tuple(tuple(F(x) for x in row) for row in rows)
    occupancy=tuple(F(i==start) for i in range(n));absorbing=occupancy
    hit=[absorbing[target]];endpoint=[occupancy[target]]

    def advance(distribution, absorb):
        result=[F(0)]*n
        for i,mass in enumerate(distribution):
            if absorb and i==target:
                result[i]=_check(result[i]+mass)
            else:
                for j in range(max(0,i-1),min(n-1,i+1)+1):
                    result[j]=_check(result[j]+_check(mass*rows[i][j-i+1]))
        return tuple(result)

    for _ in range(horizon):
        occupancy=advance(occupancy,False);absorbing=advance(absorbing,True)
        hit.append(absorbing[target]);endpoint.append(occupancy[target])
    return dict(start=start,target=target,horizon_updates=horizon,
                final_distribution=occupancy,first_hit_cdf=tuple(hit),
                target_occupancy_by_update=tuple(endpoint),
                ever_hit_by_horizon=hit[-1],target_occupancy_at_horizon=endpoint[-1])


def numerical_transient(rows, *, start, target, horizons=(25,100,500)):
    """Bounded binary64 DP; diagnostics are observed drift, not error guarantees."""
    import math
    first_passage(rows)
    n=len(rows)
    if type(start) is not int or type(target) is not int or not 0<=start<n or not 0<=target<n:
        raise ValueError('start and target require bounded nonboolean integers')
    if type(horizons) not in (tuple,list) or not horizons or len(horizons)>20:
        raise ValueError('requires 1..20 selected horizons')
    if any(type(h) is not int or not 0<=h<=1000 for h in horizons) or list(horizons)!=sorted(set(horizons)):
        raise ValueError('horizons must be strictly increasing integers in [0,1000]')
    if any(x>0 and float(x)==0 for row in rows for x in row):
        raise ValueError('positive transition probability underflows binary64')
    rows=tuple(tuple(float(x) for x in row) for row in rows)
    occupancy=tuple(float(i==start) for i in range(n));absorbing=occupancy
    records={};max_drift=0.;min_probability=0.;max_probability=1.;max_cdf_decrease=0.
    previous=absorbing[target]
    def advance(distribution,absorb):
        result=[]
        for j in range(n):
            terms=[]
            for i in range(max(0,j-1),min(n-1,j+1)+1):
                if absorb and i==target:
                    if j==target:terms.append(distribution[i])
                else:terms.append(distribution[i]*rows[i][j-i+1])
            result.append(math.fsum(terms))
        return tuple(result)
    for step in range(horizons[-1]+1):
        if step:
            occupancy=advance(occupancy,False);absorbing=advance(absorbing,True)
        for distribution in (occupancy,absorbing):
            max_drift=max(max_drift,abs(math.fsum(distribution)-1))
            min_probability=min(min_probability,min(distribution));max_probability=max(max_probability,max(distribution))
        max_cdf_decrease=max(max_cdf_decrease,previous-absorbing[target]);previous=absorbing[target]
        if step in horizons:
            records[step]=dict(final_distribution=occupancy,ever_hit_by_horizon=absorbing[target],target_occupancy_at_horizon=occupancy[target])
    if not all(math.isfinite(v) for d in (occupancy,absorbing) for v in d):raise ValueError('nonfinite numerical result')
    return dict(records=records,diagnostics=dict(max_probability_mass_residual=max_drift,
        minimum_probability=min_probability,maximum_probability=max_probability,
        maximum_first_hit_cdf_decrease=max_cdf_decrease,
        policy='binary64 with fsum; no clipping or renormalization; diagnostics are not guaranteed error bounds'))
