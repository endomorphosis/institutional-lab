"""Reproducible seeded adversarial migration audit; run from project root."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from copy import deepcopy
from random import Random
from test_mobility import fixture
from institutional_lab.evolution import Allocation
from institutional_lab.mobility import Migration,migrate_and_step
from institutional_lab.kernel import Order,Infeasible
rng=Random(741); ok=bad=0
for i in range(2000):
 s=fixture(food=rng.randrange(31),material=rng.randrange(10),labor=rng.randrange(16)); before=deepcopy(s)
 moves=[Migration(p,'B' if s.residence[p]=='A' else 'A',food=rng.randrange(8),material=rng.randrange(5),food_cost=rng.randrange(3),labor_cost=rng.randrange(3)) for p in ('a','b','c') if rng.randrange(2)]
 alloc={p:Allocation(rng.randrange(3),rng.randrange(2)) for p in ('a','b','c')}
 orders=[Order(x,'mine',rng.randrange(6)) for x in ('A','B')]
 try:
  migrate_and_step(s,moves,orders,alloc,capacity={'A':rng.randrange(5),'B':rng.randrange(5)})
  s.world.check(); assert s.world.transit_food==s.world.transit_material==0; assert s.world.tick==s.population.tick==1; ok+=1
 except (Infeasible,ValueError):
  assert s.world.state()==before.world.state(); assert s.population.individuals==before.population.individuals; assert s.residence==before.residence; assert s.population._rng.getstate()==before.population._rng.getstate(); bad+=1
print({'accepted':ok,'rejected_atomic':bad})
