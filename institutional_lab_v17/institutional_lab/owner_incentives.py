"""Exact conditional two-action discipline game; no fitted empirical payoffs."""
from fractions import Fraction

def rational(value):
    if type(value) not in (int,Fraction):raise TypeError('exact int or Fraction required')
    return Fraction(value)

def probability(value):
    value=rational(value)
    if not 0<=value<=1:raise ValueError('probability outside [0,1]')
    return value

def discipline(g,p,C,delta,s,alpha,delta_value):
    """H weakly optimal iff g <= p*C + delta*s*alpha*delta_value.

    delta_value excludes independently counted claim survival s and immediate
    sanction p*C. Values are stipulated conditional payoffs, not engine outcomes.
    """
    g,C,delta_value=map(rational,(g,C,delta_value))
    p,delta,s,alpha=map(probability,(p,delta,s,alpha))
    if min(g,C,delta_value)<0:raise ValueError('nonnegative benefits/costs required')
    if delta==1:raise ValueError('discount must be below one')
    sanction=p*C;continuation=delta*s*alpha*delta_value;margin=sanction+continuation-g
    return dict(sanction=sanction,continuation=continuation,margin=margin,
                honest_weakly_optimal=margin>=0,honest_strictly_optimal=margin>0)

def permanent_loss(delta,s,alpha,eta,ell):
    """Private permanent-flow loss alpha*eta*ell*delta*s/(1-delta*s)."""
    delta,s,alpha,eta=map(probability,(delta,s,alpha,eta));ell=rational(ell)
    if ell<0 or delta*s>=1:raise ValueError('nonnegative loss and effective discount below one required')
    return alpha*eta*ell*delta*s/(1-delta*s)

def exit_feasible(origin_utility,destination_utility,moving_cost,liquid_resources,admitted,capacity,departure_allowed):
    """Exact one-resident outside-option check, not an equilibrium solver."""
    u,v,c,w=map(rational,(origin_utility,destination_utility,moving_cost,liquid_resources))
    if min(c,w)<0:raise ValueError('negative cost or liquidity')
    if any(type(x) is not bool for x in (admitted,capacity,departure_allowed)):raise TypeError('boolean constraints required')
    return admitted and capacity and departure_allowed and w>=c and v-c>u
