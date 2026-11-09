"""Exact asynchronous/synchronous noisy responses to one fixed pre-update profile."""
from fractions import Fraction as F
from itertools import product
from .shared_exit_game import _exact,RESULT_BITS

PROFILES=('HH','HD','DH','DD')
REVISION_RULES=('asynchronous','synchronous')


def revision_branches(payoffs, *, profile,epsilon,revision_rule):
    if type(profile) is not str or profile not in PROFILES:raise ValueError('valid pre-update profile required')
    if type(revision_rule) is not str or revision_rule not in REVISION_RULES:raise ValueError('declared revision rule required')
    if type(epsilon) not in (int,F):raise ValueError('exact epsilon required')
    epsilon=F(epsilon)
    if not 0<epsilon<=1 or epsilon.denominator.bit_length()>32:raise ValueError('epsilon in (0,1] with 32-bit denominator required')
    if type(payoffs) is not dict or set(payoffs)!=set(PROFILES):raise ValueError('all four exact payoff profiles required')
    converted={}
    for key,row in payoffs.items():
        if type(row) not in (list,tuple) or len(row)!=2:raise ValueError('two exact owner payoffs required')
        converted[key]=tuple(_exact(v,'policy utility',RESULT_BITS) for v in row)
    probabilities=[]
    for owner in (0,1):
        choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD']
        utilities=[converted[p][owner] for p in choices];best=max(utilities);ties=utilities.count(best)
        probabilities.append(tuple(epsilon/2+((1-epsilon)/ties if u==best else 0) for u in utilities))
    result={p:F(0) for p in PROFILES}
    if revision_rule=='asynchronous':
        for owner in (0,1):
            for action,probability in zip('HD',probabilities[owner]):
                revised=action+profile[1] if owner==0 else profile[0]+action
                result[revised]+=probability/2
    else:
        for i,j in product(range(2),repeat=2):result['HD'[i]+'HD'[j]]=probabilities[0][i]*probabilities[1][j]
    if sum(result.values())!=1:raise ValueError('revision probabilities fail normalization')
    return tuple((p,_exact(q,'revision probability',RESULT_BITS)) for p,q in result.items() if q)
