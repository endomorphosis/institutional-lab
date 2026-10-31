"""Independent exact-arithmetic checks of Resistance.lean's interpretation.
Not a simulator refinement, statistical calibration or causal validation.
"""
from fractions import Fraction
from itertools import product
import json
import random

rng = random.Random(8082026)
for _ in range(10000):
    q = rng.randint(1, 100)
    pj, pa = rng.randint(0, q), rng.randint(0, q)
    b = rng.randint(-100, 100)
    c, sj, sa = [rng.randint(0, 100) for _ in range(3)]
    selective, expressive = rng.randint(-20, 20), rng.randint(-20, 20)
    actual_join = Fraction(pj, q)*b + selective + expressive - c - sj
    actual_abstain = Fraction(pa, q)*b - sa
    numerator = (pj-pa)*b + q*(selective+expressive-c-(sj-sa))
    assert actual_join-actual_abstain == Fraction(numerator, q)
    assert (actual_join > actual_abstain) == (q*(c+sj-sa) < (pj-pa)*b+q*(selective+expressive))
    common = rng.randint(0, 30)
    assert numerator == (pj-pa)*b + q*(selective+expressive-c-((sj+common)-(sa+common)))
    new_sj = sj+rng.randint(0, 30)
    new_numerator = (pj-pa)*b+q*(selective+expressive-c-(new_sj-sa))
    assert new_numerator <= numerator

profiles = list(product((False, True), repeat=3))
def payoff(profile, i, threshold, benefits, costs):
    return (benefits[i] if sum(profile) >= threshold else 0)-(costs[i] if profile[i] else 0)
def change(profile, i, action):
    return tuple(action if j == i else profile[j] for j in range(3))
def nash(profile, threshold, benefits, costs):
    return all(payoff(change(profile, i, action), i, threshold, benefits, costs) <= payoff(profile, i, threshold, benefits, costs)
               for i in range(3) for action in (False, True))
def coalition_improves(before, after, threshold, benefits, costs):
    members = [i for i in range(3) if before[i] != after[i]]
    return bool(members) and all(payoff(after, i, threshold, benefits, costs) > payoff(before, i, threshold, benefits, costs) for i in members)
empty, pair, full = (False,False,False), (True,True,False), (True,True,True)
assert nash(empty,2,[6]*3,[2]*3)
assert coalition_improves(empty,pair,2,[6]*3,[2]*3)
assert nash(pair,2,[6]*3,[2]*3)
assert not nash(full,2,[6]*3,[2]*3)
assert sum(payoff(pair,i,2,[8,1,1],[1,3,3]) for i in range(3)) > 0
assert not coalition_improves(empty,pair,2,[8,1,1],[1,3,3])
threshold_profiles = 0
for threshold, benefit, cost in product(range(5),range(7),range(5)):
    benefits, costs = [benefit]*3, [cost]*3
    for profile in profiles:
        threshold_profiles += 1
        for i in range(3):
            if profile[i] and sum(profile)>=threshold and sum(change(profile,i,False))>=threshold and cost>0:
                assert payoff(profile,i,threshold,benefits,costs) < payoff(change(profile,i,False),i,threshold,benefits,costs)
    assert nash(empty,threshold,benefits,costs) == all(
        payoff(change(empty,i,True),i,threshold,benefits,costs)-payoff(empty,i,threshold,benefits,costs) <= 0 for i in range(3))

for _ in range(10000):
    r,u,e = [rng.randint(0, 100) for _ in range(3)]
    extraction = rng.randint(0,r)
    fine = rng.randint(0,r-extraction)
    participation = rng.randint(0,r-extraction-fine)
    wages = rng.randint(0,u+extraction+fine)
    operations = rng.randint(0,e+wages)
    after = r-extraction-fine-participation, u+extraction+fine-wages, e+wages-operations
    assert min(after)>=0
    assert sum(after)==r+u+e-operations-participation

print(json.dumps({'status':'passed','seed':8082026,'exact_fraction_participation_cases':10000,
                  'threshold_profiles':threshold_profiles,'feasible_resource_ledgers':10000,
                  'scope':'abstract formal interpretation; not simulator refinement'},indent=2))
