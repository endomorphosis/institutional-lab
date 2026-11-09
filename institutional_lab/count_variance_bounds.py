"""Sharp one-coordinate count variance bounds with explicit Bernoulli couplings."""
from fractions import Fraction as F
from itertools import accumulate
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable


def _validate(probabilities):
    if type(probabilities) not in (list,tuple) or len(probabilities)>100:
        raise ValueError('at most 100 exact probabilities required')
    values=tuple(_exact(p,'probability',32) for p in probabilities)
    if any(p<0 or p>1 for p in values):raise ValueError('probabilities must lie in [0,1]')
    return values


def _couplings(probabilities):
    p=_validate(probabilities);cumulative=(F(0),)+tuple(accumulate(p))
    # Shift a unit-spaced lattice across contiguous segments of lengths p_i.
    cuts=sorted({F(0),F(1)}|{x-x.numerator//x.denominator for x in cumulative})
    low=[]
    for a,b in zip(cuts,cuts[1:]):
        u=(a+b)/2
        floors=[(x-u).numerator//(x-u).denominator for x in cumulative]
        low.append((tuple(floors[i+1]-floors[i] for i in range(len(p))),b-a))
    cuts=sorted({F(0),F(1)}|set(p));high=[]
    for a,b in zip(cuts,cuts[1:]):
        u=(a+b)/2;high.append((tuple(int(u<v) for v in p),b-a))
    return p,tuple(low),tuple(high)


def count_variance_bounds(probabilities):
    p,low,high=_couplings(probabilities);mean=sum(p,F(0));fraction=mean-mean.numerator//mean.denominator
    lower=fraction*(1-fraction)
    upper=sum((min(a,b)-a*b for a in p for b in p),F(0))
    def audit(witness,target):
        if sum(w for _,w in witness)!=1:raise ValueError('witness normalization failed')
        if any(any(v not in (0,1) for v in pattern) for pattern,_ in witness):raise ValueError('non-Bernoulli witness')
        if any(sum((w*pattern[i] for pattern,w in witness),F(0))!=v for i,v in enumerate(p)):
            raise ValueError('witness marginal mismatch')
        law={}
        for pattern,w in witness:law[sum(pattern)]=law.get(sum(pattern),F(0))+w
        variance=sum((w*(count-mean)**2 for count,w in law.items()),F(0))
        if variance!=target:raise ValueError('witness does not attain bound')
        return [dict(count=count,probability=w) for count,w in sorted(law.items())]
    return _jsonable(dict(schema='institutional-lab/count-variance-bounds/v1',n=len(p),probabilities=p,expected_count=mean,
        minimum_variance=lower,maximum_variance=upper,
        independent_variance=sum((v*(1-v) for v in p),F(0)),
        minimum_count_law=audit(low,lower),maximum_count_law=audit(high,upper),
        limitations=['Sharp for one Bernoulli count with the supplied fixed marginal probabilities and unrestricted dependence.',
                     'Different category minima need not be jointly attainable. This is not a covariance-matrix bound or a multi-step exit forecast.',
                     'Analytical construction with exact Python witness checks, not a Lean proof or empirical uncertainty estimate.']))
