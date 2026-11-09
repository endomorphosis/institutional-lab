"""Exact asynchronous noisy best response in the asymmetric two-owner exit game."""
from fractions import Fraction as F
from math import lcm
import random
import re
from .shared_exit_game import evaluate_shared_exit
from .empirical_exit_game import _hash,_jsonable

PROFILES=('HH','HD','DH','DD')
MAX_BITS=512
MAX_UPDATES=100000


def _check(q):
    q=F(q)
    if max(abs(q.numerator).bit_length(),q.denominator.bit_length())>MAX_BITS:
        raise ValueError('revision rational bit budget exceeded')
    return q


def revision_model(residents, *, capacity, extraction_gains, epsilon=F(1,10)):
    if type(epsilon) not in (int,F):raise ValueError('epsilon requires exact integer or Fraction')
    epsilon=_check(epsilon)
    if not 0<epsilon<=1 or epsilon.denominator.bit_length()>32:
        raise ValueError('epsilon must be in (0,1] with at most 32-bit denominator')
    game=evaluate_shared_exit(residents,capacity=capacity,extraction_gains=extraction_gains)
    rows=[]
    for state in PROFILES:
        row=[F(0)]*4
        for owner in (0,1):
            best=game['best_responses'][str(owner)][state[1-owner]]
            for action in 'HD':
                chance=epsilon/2+((1-epsilon)/len(best) if action in best else 0)
                destination=action+state[1] if owner==0 else state[0]+action
                row[PROFILES.index(destination)]+=chance/2
        rows.append(tuple(map(_check,row)))
    # pi P=pi: first three coordinate equations and normalization.
    system=[[rows[j][i]-F(i==j) for j in range(4)]+[F(0)] for i in range(3)]
    system.append([F(1)]*5)
    for column in range(4):
        pivot=next((i for i in range(column,4) if system[i][column]),None)
        if pivot is None:raise ValueError('stationary system unexpectedly singular')
        system[column],system[pivot]=system[pivot],system[column]
        divisor=system[column][column];system[column]=[_check(x/divisor) for x in system[column]]
        for i in range(4):
            if i!=column:
                multiple=system[i][column]
                system[i]=[_check(a-multiple*b) for a,b in zip(system[i],system[column])]
    pi=tuple(row[-1] for row in system)
    if min(pi)<=0 or sum(pi)!=1 or any(sum(pi[j]*rows[j][i] for j in range(4))!=pi[i] for i in range(4)):
        raise ValueError('stationary identities failed')
    return _jsonable(dict(schema='institutional-lab/shared-exit-revision/v1',profiles=PROFILES,epsilon=epsilon,
        transition_matrix=rows,stationary=pi,stationary_mean_honor_fraction=sum(pi[i]*F(p.count('H'),2) for i,p in enumerate(PROFILES)),
        game_sha256=_hash(game),best_responses=game['best_responses'],pure_nash_profiles=game['pure_nash_profiles'],
        rule='One owner uniformly selected; epsilon explores uniformly H/D, otherwise exact best response with uniform ties; other owner unchanged.',
        uniqueness='Positive epsilon permits each single-owner flip and self loops, hence finite irreducible aperiodic chain.',
        limitations=['Noise and revision cadence are stipulated, not estimated. Update counts are not calendar time.',
            'Exact stationary law is conditional institutional policy revision, not empirical equilibrium, causal regime ranking or resident welfare.']))


def simulate_revision(model, *, initial_profile, updates, seed):
    """Exact rational row sampling; occupancy includes initial plus every update."""
    if type(initial_profile) is not str or initial_profile not in PROFILES:raise ValueError('valid initial profile required')
    if type(updates) is not int or not 0<=updates<=MAX_UPDATES:raise ValueError('updates must be integer in [0,100000]')
    if type(seed) is not int or not 0<=seed<2**64:raise ValueError('seed requires unsigned 64-bit integer')
    if type(model) is not dict or model.get('schema')!='institutional-lab/shared-exit-revision/v1' or model.get('profiles')!=list(PROFILES):raise ValueError('validated profile order required')
    raw=model.get('transition_matrix')
    if type(raw) not in (list,tuple) or len(raw)!=4:raise ValueError('four transition rows required')
    samplers=[]
    for origin,row in enumerate(raw):
        if type(row) not in (list,tuple) or len(row)!=4:raise ValueError('four transition entries required')
        probabilities=[]
        for token in row:
            if type(token) is not str or re.fullmatch(r'[0-9]{1,20}(?:/[0-9]{1,20})?',token) is None:raise ValueError('bounded rational transition strings required')
            try:q=F(token)
            except (ValueError,ZeroDivisionError) as error:raise ValueError('invalid rational probability') from error
            if q<0 or q>1 or q.denominator.bit_length()>64:raise ValueError('probability/denominator budget exceeded')
            probabilities.append(q)
        if any(probabilities[j]>0 and sum(a!=b for a,b in zip(PROFILES[origin],PROFILES[j]))>1 for j in range(4)):
            raise ValueError('asynchronous update cannot flip both owners')
        if sum(probabilities)!=1:raise ValueError('transition row must sum exactly to one')
        denominator=lcm(*(q.denominator for q in probabilities))
        if denominator.bit_length()>64:raise ValueError('row sampler denominator exceeds 64 bits')
        weights=[q.numerator*(denominator//q.denominator) for q in probabilities]
        samplers.append((denominator,weights))
    rng=random.Random(seed);state=PROFILES.index(initial_profile);counts=[0]*4;counts[state]=1
    for _ in range(updates):
        denominator,weights=samplers[state];draw=rng.randrange(denominator);cumulative=0
        for destination,weight in enumerate(weights):
            cumulative+=weight
            if draw<cumulative:state=destination;break
        counts[state]+=1
    return dict(initial_profile=initial_profile,updates=updates,seed=seed,occupancy_counts=counts,
        occupancy_denominator=updates+1,terminal_profile=PROFILES[state],model_sha256=_hash(model),
        interpretation='One seeded conditional path, not an empirical estimate or independent-sample confidence interval; includes initial state.')
