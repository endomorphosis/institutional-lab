"""Exact noisy policy protocols using one fixed pre-exit payoff table."""
from fractions import Fraction as F
from itertools import product
from .shared_exit_game import _exact,RESULT_BITS

PROFILES=('HH','HD','DH','DD')
REVISION_RULES=('asynchronous','synchronous')
SWEEP_RULES=('sequential_random_order','sequential_01','sequential_10')
ALL_REVISION_RULES=REVISION_RULES+SWEEP_RULES


def revision_branches(payoffs, *, profile,epsilon,revision_rule):
    if type(profile) is not str or profile not in PROFILES:raise ValueError('valid pre-update profile required')
    if type(revision_rule) is not str or revision_rule not in ALL_REVISION_RULES:raise ValueError('declared revision rule required')
    if type(epsilon) not in (int,F):raise ValueError('exact epsilon required')
    epsilon=F(epsilon)
    if not 0<epsilon<=1 or epsilon.denominator.bit_length()>32:raise ValueError('epsilon in (0,1] with 32-bit denominator required')
    if type(payoffs) is not dict or set(payoffs)!=set(PROFILES):raise ValueError('all four exact payoff profiles required')
    converted={}
    for key,row in payoffs.items():
        if type(row) not in (list,tuple) or len(row)!=2:raise ValueError('two exact owner payoffs required')
        converted[key]=tuple(_exact(v,'policy utility',RESULT_BITS) for v in row)
    def action_probabilities(owner,current):
        choices=[a+current[1] if owner==0 else current[0]+a for a in 'HD']
        utilities=[converted[p][owner] for p in choices];best=max(utilities);ties=utilities.count(best)
        return tuple(epsilon/2+((1-epsilon)/ties if u==best else 0) for u in utilities)
    probabilities=[action_probabilities(owner,profile) for owner in (0,1)]
    result={p:F(0) for p in PROFILES}
    if revision_rule=='asynchronous':
        for owner in (0,1):
            for action,probability in zip('HD',probabilities[owner]):
                revised=action+profile[1] if owner==0 else profile[0]+action
                result[revised]+=probability/2
    elif revision_rule=='synchronous':
        for i,j in product(range(2),repeat=2):result['HD'[i]+'HD'[j]]=probabilities[0][i]*probabilities[1][j]
    else:
        orders=((0,1),(1,0)) if revision_rule=='sequential_random_order' else (((0,1),) if revision_rule=='sequential_01' else ((1,0),))
        for first,second in orders:
            for action,p in zip('HD',action_probabilities(first,profile)):
                intermediate=action+profile[1] if first==0 else profile[0]+action
                for action2,q in zip('HD',action_probabilities(second,intermediate)):
                    final=action2+intermediate[1] if second==0 else intermediate[0]+action2
                    result[final]+=p*q/len(orders)
    if sum(result.values())!=1:raise ValueError('revision probabilities fail normalization')
    return tuple((p,_exact(q,'revision probability',RESULT_BITS)) for p,q in result.items() if q)
