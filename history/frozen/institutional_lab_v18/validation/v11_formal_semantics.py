"""Independent exact-rational interpretation audit; not a whole-kernel proof."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from institutional_lab.viability_baselines import viability_gate,food_demand,budget_margin
ROOT=Path(__file__).resolve().parents[1]
counts={}
q=10
for f,s,a,j,adults in product(range(0,21),range(0,11),range(0,11),(0,1,5,20),(0,1,5,20)):
    next_j=F(f*adults,q); next_a=F(s*j+a*adults,q)
    drift=s*next_j+q*next_a-(s*j+q*adults)
    gap=s*f+q*a-q*q
    assert drift==F(gap*adults,q)
    assert (gap>0)==(s*f>q*(q-a))
    if adults>0: assert (drift>0)==(gap>0) and (drift<0)==(gap<0)
    counts['two_stage_cases']=counts.get('two_stage_cases',0)+1
for n,b,d,i,e in product(range(6),repeat=5):
    end=n+b-d+i-e
    assert (end>=n)==(b+i>=d+e)
    counts['replacement_cases']=counts.get('replacement_cases',0)+1
for initial,harvest,need in product(range(21),repeat=3):
    assert (initial+harvest-need>=0)==(need<=initial+harvest)
    counts['food_budget_cases']=counts.get('food_budget_cases',0)+1
matrix=((0,1,1),(0,0,4),(0,4,0))
for mutant in (1,2):
    assert matrix[0][0]==matrix[mutant][0] and matrix[0][mutant]>matrix[mutant][mutant]
for denominator in range(2,102):
    epsilon=F(1,denominator)
    pop=(1-epsilon,epsilon/2,epsilon/2)
    resident=sum(matrix[0][j]*pop[j] for j in range(3))
    mixed=sum((matrix[1][j]+matrix[2][j])*pop[j]/2 for j in range(3))
    assert mixed>resident
    counts['mixed_mutant_counterexamples']=counts.get('mixed_mutant_counterexamples',0)+1
for ga,gb,wa,wb in product(range(1,6),range(1,6),range(6),range(6)):
    if wa+wb: assert wa*ga+wb*gb>0
    counts['strict_mixture_cases']=counts.get('strict_mixture_cases',0)+1
# Synthetic screen-predicate fixture, not an engine-generated trajectory.
# Total inventory 200 = biomass 100 + total food 100; 10 food is in escrow.
start=dict(tick=0,population=16,adults=6,matured=0,adult_deaths=0,
    biomass=[100],group_populations=[16],group_growth=[0],group_harvest=[0],growth=0,harvest=0,inventory=200,
    food_inventory=90,food_by_society=[90,0,0],total_food_inventory=100,site_populations=[16,0,0])
mid=dict(start,tick=12,group_growth=[50],group_harvest=[50],growth=50,harvest=50)
end=dict(start,tick=24,population=12,matured=6,adult_deaths=6,group_populations=[12],site_populations=[12,0,0],
    group_growth=[100],group_harvest=[100],growth=100,harvest=100)
gate=viability_gate([start,mid,end])
assert gate['passed'] and gate['metrics']['population_end']<gate['metrics']['population_start']
assert gate['metrics']['occupied_group_resource_balance']==0
assert gate['metrics']['occupied_society_food_change_24']==0
assert gate['metrics']['global_total_food_change_24']==0
assert gate['metrics']['unavailable_food_inventory_end']==10
counts['runtime_passing_screen_population_decline_counterexample']=1
for n,actions,bonds,births in product(range(6),repeat=4):
    expected=2*n+actions+2*bonds+4*births
    assert food_demand(n,actions,bonds,births)==expected
    assert budget_margin(10,n,actions,bonds,births,net_imports=3)==13-expected
    counts['runtime_budget_cases']=counts.get('runtime_budget_cases',0)+1
files=('lean/ViableInvasion.lean','lean/ViableInvasionRegression.lean','institutional_lab/viability_baselines.py','validation/v11_formal_semantics.py')
print(json.dumps(dict(passed=True,counts=counts,total=sum(counts.values()),
    sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},
    limits=['Two-stage matrix is fixed-coefficient analytical approximation, not fitted simulator transition matrix',
      'No claim of asymptotic ESS, empirical human calibration or whole-program refinement']),indent=2))
