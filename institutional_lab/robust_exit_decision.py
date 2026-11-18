"""Sharp finite-row total-variation bounds and binary pure-action minimax-regret decisions."""
from fractions import Fraction as F


def exact(x):
    if type(x) not in (int,F) or max(F(x).numerator.bit_length(),F(x).denominator.bit_length())>256:
        raise ValueError('Require bounded exact int/Fraction inputs')
    return F(x)


def value_bounds(probabilities, receipts, radius):
    p=tuple(map(exact,probabilities));r=tuple(map(exact,receipts));radius=exact(radius)
    if not 1<=len(p)<=32 or len(p)!=len(r) or min(p)<0 or sum(p)!=1 or not 0<=radius<=1:
        raise ValueError('Require a finite probability row, matching receipts and radius in [0,1]')
    def extreme(maximize):
        rewards=r if maximize else tuple(-x for x in r)
        order=sorted(range(len(p)),key=lambda i:(rewards[i],i))
        q=list(p);budget=radius;hi=order[-1]
        # All useful transferred mass can go to a highest-receipt state.
        for lo in order:
            if rewards[lo]==rewards[hi]:break
            moved=min(q[lo],1-q[hi],budget)
            q[lo]-=moved;q[hi]+=moved;budget-=moved
            if budget==0:break
        return sum(a*b for a,b in zip(q,r)),tuple(q)
    lower,low_row=extreme(False);upper,high_row=extreme(True)
    return dict(lower=lower,upper=upper,lower_witness=low_row,upper_witness=high_row)


def decision(lower,upper,gain):
    lower,upper,gain=map(exact,(lower,upper,gain))
    if lower>upper:raise ValueError('Ordered value bounds required')
    retain=max(F(0),gain-lower);extract=max(F(0),upper-gain)
    action='retain' if retain<=extract else 'extract'
    # A tie at the lower bound is retain everywhere; at the upper bound,
    # some values prefer extract while the upper endpoint retains.
    consensus='retain' if gain<=lower else ('extract' if gain>upper else 'ambiguous')
    return dict(action=action,consensus=consensus,retain_worst_regret=retain,
                extract_worst_regret=extract,worst_regret=min(retain,extract))
