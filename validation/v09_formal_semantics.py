"""Independent rational enumerations; does not import simulator or Lean definitions."""
from fractions import Fraction as F
from itertools import product
from math import prod
from random import Random
import json

counts = {}
# Rational p + (1-p) product, versus scaled integer implementation of the theorem.
n = 0
for d in range(1, 5):
    for p, e, h, r, s, m in product(range(d+1), repeat=6):
        expected = F(p,d)+(1-F(p,d))*prod(F(x,d) for x in (e,h,r,s,m))
        numerator = p*d**5+(d-p)*e*h*r*s*m
        assert expected == F(numerator,d**6)
        assert 0 <= expected <= 1 and expected >= F(p,d)
        if e == 0 or h == 0 or r == 0:
            assert expected == F(p,d)
        n += 1
counts['five_factor_probability_cases'] = n

n=0
for d in range(1,21):
    for error,p in product(range(d+1),repeat=2):
        g=F(1,2)*F(2,3)*F(3,4)*F(4,5)
        same=F(p,d)+(1-F(p,d))*g*(1-F(error,d))
        other=F(p,d)+(1-F(p,d))*g*F(error,d)
        assert same-other==(1-F(p,d))*g*(1-2*F(error,d))
        if p<d: assert (same>other)==(2*error<d)
        n+=1
counts['recognition_error_cases']=n

rng=Random(901731)
n=5000
for _ in range(n):
    d=rng.randrange(1,40); e=rng.randrange(d+1); err=rng.randrange(d+1)
    a=rng.randrange(-d,d+1); b=rng.randrange(21); c=rng.randrange(8); rc=rng.randrange(8)
    rational = F(e,d)*(b*F(a,d)*(1-2*F(err,d))-c-rc)
    num=e*(b*a*(d-2*err)-d*d*(c+rc))
    assert rational==F(num,d**3)
    if e>0:
        assert (rational>0)==(d*d*(c+rc)<b*a*(d-2*err))
        assert (rational<0)==(b*a*(d-2*err)<d*d*(c+rc))
    else: assert rational==0
counts['conditional_payoff_cases']=n

n=0
for both,marker,help_,neither in product(range(4),repeat=4):
    N=both+marker+help_+neither
    if N==0: continue
    d=N*N
    a=both*neither-marker*help_
    for t in range(min(both,neither)+1):
        after=(both-t)*(neither-t)-(marker+t)*(help_+t)
        assert after==a-t*N
        for err in (0,d//4,d//2,d):
            e=d;b=8;c=1;rc=2
            before=F(e,d)*(b*F(a,d)*(1-2*F(err,d))-c-rc)
            post=F(e,d)*(b*F(after,d)*(1-2*F(err,d))-c-rc)
            assert before-post==F(e*b*(d-2*err)*t*N,d**3)
            if 2*err<=d: assert post<=before
            n+=1
counts['exchange_payoff_cases']=n

n=0
for weights in product(range(4),repeat=3):
    for scores in product((-1,0,1),repeat=3):
        total=sum(weights); yes=sum(w for w,s in zip(weights,scores) if s>0)
        by_definition=bool(total and 2*yes>total)
        independent=(total>0 and F(yes,total)>F(1,2)) if total else False
        assert independent==by_definition
        assert bool(total and 2*(yes+0)>total)==by_definition
        n+=1
counts['franchise_cases']=n

n=0
for d in range(1,11):
    for pj,pa,inc in product(range(d+1),range(d+1),range(-3,4)):
        def personal_utility(B):
            # selective/expressive benefits, costs and both sanctions are held fixed
            join=F(pj,d)*B+2+3-4-5
            abstain=F(pa,d)*B-1
            return join-abstain
        assert personal_utility(10+inc)-personal_utility(10)==F((pj-pa)*inc,d)
        if pj==pa: assert personal_utility(10+inc)==personal_utility(10)
        n+=1
counts['resistance_pivotality_cases']=n

n=0
for d in range(1,11):
    for old,new,b,c in product(range(d+1),range(d+1),range(5),range(4)):
        value=(F(old,d)-F(new,d))*b-c
        assert value==F((old-new)*b-d*c,d)
        assert (value>0)==(d*c<(old-new)*b)
        if old<=new and c>0: assert value<0
        n+=1
counts['paid_defense_cases']=n

print(json.dumps({'status':'passed','arithmetic':'fractions.Fraction exact rationals','seed_for_conditional_payoff_cases':901731,'cases':counts,'total_cases':sum(counts.values()),'scope':'Independent finite samples of stated mathematical equations, not simulator refinement or exhaustive unbounded proofs.'},indent=2))
