"""Independent exact arithmetic audit of the v0.10 analytical/runtime boundary.

This does not prove full Python-to-Lean refinement. Float flooring is explicitly
compared with the exact rational decimal value specified by Fraction(str(config_value)).
"""
from fractions import Fraction
from itertools import product
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from institutional_lab.reproductive_ecology import ReproductiveConfig, ReproductiveWorld
from institutional_lab.reproductive_ecology_experiments import classify_two_strategy_game, resident_advantage

ROOT=Path(__file__).resolve().parents[1]
counts={}
for values in product((Fraction(-2),Fraction(-1,2),Fraction(0),Fraction(2,3),Fraction(2)),repeat=4):
    a,b,c,d=values
    matrix=[[a,b],[c,d]]
    got=classify_two_strategy_game(matrix)
    for resident in (0,1):
        other=1-resident
        rr,mr,rm,mm=matrix[resident][resident],matrix[other][resident],matrix[resident][other],matrix[other][other]
        first,second=rr-mr,rm-mm
        expected=first>0 or first==0 and second>0
        assert got['pure_ess'][resident]==expected
        for epsilon in (Fraction(1,100),Fraction(1,10),Fraction(1,4),Fraction(1,2),Fraction(3,4),Fraction(99,100)):
            resident_payoff=(1-epsilon)*rr+epsilon*rm
            mutant_payoff=(1-epsilon)*mr+epsilon*mm
            assert resident_advantage(matrix,resident,epsilon)==resident_payoff-mutant_payoff
            counts['exact_mixture_checks']=counts.get('exact_mixture_checks',0)+1
        counts['ordered_ESS_checks']=counts.get('ordered_ESS_checks',0)+1
    # Independent interior solution uses mutant-frequency coordinates from Lean.
    first,second=a-c,b-d
    den=second-first
    mutant=(-first/den) if den else None
    inside=mutant is not None and 0<mutant<1
    assert got['interior_frequency_strategy_zero']==(str(1-mutant) if inside else None)
    assert got['interior_ess']==bool(inside and first<0 and second>0)
    assert got['neutral_everywhere']==(first==0 and second==0)
    counts['interior_checks']=counts.get('interior_checks',0)+1

# Resource-restraint game, independently constructed from the stated mechanisms.
for b,c,g,p,k in product(range(5),repeat=5):
    matrix=[[2*b-c,b-c-k],[b+g-p,g]]
    got=classify_two_strategy_game(matrix)
    assert got['pure_ess'][0]==(b+p>c+g)
    if b+p<c+g: assert got['strict_first_order_invasion'][0]
    if b+p==c+g: assert not got['pure_ess'][0]
    counts['restraint_threshold_checks']=counts.get('restraint_threshold_checks',0)+1

float_differences=[]
for fraction in (0.,.1,.125,.2,.25,.3,.5,1.):
    world=ReproductiveWorld(config=ReproductiveConfig(renewable_regrowth_fraction=fraction))
    for stock,headroom,rate in product(range(31),range(0,16,3),range(0,16,3)):
        capacity=stock+headroom
        world.groups[0].update(biomass=stock,capacity=capacity,growth=rate)
        actual=world.renewable_growth(0)
        exact=min(rate,capacity-stock,(stock*Fraction(str(fraction))).numerator//(stock*Fraction(str(fraction))).denominator)
        assert 0<=actual<=rate and stock+actual<=capacity
        if stock==0 or stock==capacity: assert actual==0
        if actual!=exact:
            float_differences.append(dict(fraction=fraction,stock=stock,capacity=capacity,rate=rate,actual=actual,exact_decimal_rational_floor=exact))
        assert actual==exact
        counts['runtime_regrowth_checks']=counts.get('runtime_regrowth_checks',0)+1
for stock,reserve,request in product(range(21),repeat=3):
    actual=min(max(0,stock-reserve),request)
    assert 0<=actual<=stock
    assert stock-actual>=min(stock,reserve)
    counts['protected_harvest_checks']=counts.get('protected_harvest_checks',0)+1

result=dict(schema='institutional-lab/v10-formal-semantics/v1',counts=counts,
    floating_boundary_discrepancies=len(float_differences),floating_boundary_examples=float_differences[:8],
    source_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in (
        'institutional_lab/reproductive_ecology.py','institutional_lab/reproductive_ecology_experiments.py',
        'lean/ReproductiveEcology.lean','validation/v10_formal_semantics.py')},
    interpretation='Exact payoff classifier and mixture formula verified; bounded renewable/harvest invariants verified. Decimal rational regrowth floor agrees with the runtime. Not whole-program refinement.')
print(json.dumps(result,indent=2,sort_keys=True))
