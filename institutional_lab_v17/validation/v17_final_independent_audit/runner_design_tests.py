"""Static prospective matrix checks; never instantiates or steps a world."""
import sys,unittest,itertools
from pathlib import Path
from collections import Counter
ROOT=next(candidate for parent in Path(__file__).resolve().parents for candidate in (parent,parent/'institutional_lab_v17') if (candidate/'institutional_lab/__init__.py').is_file() and (candidate/'validation/v17_mechanisms/common_fixture.py').is_file());sys.path.insert(0,str(ROOT))
from validation.v17_assay import design as d

class DesignTests(unittest.TestCase):
 def test_complete_unique_graph_and_budget(self):
  contexts=d.contexts();joint=d.joint_cells();self.assertEqual(len(contexts),30);self.assertEqual(len(joint),60)
  allkeys=[];ticks=Counter();counts=Counter()
  for context in contexts:
   branches=d.branches(context);self.assertEqual(len(branches),30)
   actual={(b['kind'],b['horizon'],b['stream'],b['rebate'],b['divert']) for b in branches}
   expected={('planning',h,s,r,x) for h,s,r,x in itertools.product((12,24),(0,1),(0,1,2),(False,True))}|{('evaluation',12,None,r,x) for r,x in itertools.product((0,1,2),(False,True))}
   self.assertEqual(actual,expected)
   for b in branches:allkeys.append(context['id']+'/'+b['id']);ticks[b['kind']]+=b['horizon'];counts[b['kind']]+=1
  for j in joint:allkeys.append(j['id']);ticks['joint']+=j['horizon'];counts['joint']+=1
  self.assertEqual(len(allkeys),len(set(allkeys)));self.assertEqual(counts,dict(planning=720,evaluation=180,joint=60));self.assertEqual(ticks,dict(planning=12960,evaluation=2160,joint=720));self.assertEqual(sum(ticks.values()),d.BRANCH_TICKS);self.assertEqual(d.BRANCH_TICKS,15840);self.assertEqual(d.WARMUP_TICKS,24);self.assertEqual(d.WARMUP*len(d.SEEDS),24)
 def test_exact_cells_and_pairing(self):
  self.assertEqual(d.SEEDS,(17001,17002));self.assertEqual(d.PROBABILITY,.65)
  expected={ 'favorable':(True,True,72,0),'blocked_exit':(False,True,72,0),'ineffective_audit':(True,False,72,0),'natural_capacity':(True,True,None,0),'fee1':(True,True,72,1)}
  self.assertEqual(set(d.CONDITIONS),set(expected))
  for name,values in expected.items():self.assertEqual(d.CONDITIONS[name],dict(zip(('exit_enabled','audit_effective','global_birth_ceiling','movement_fee_per_adult'),values)))
  self.assertEqual({(c['seed'],c['condition'],c['site']) for c in d.contexts()},set(itertools.product(d.SEEDS,expected,range(3))))
 def test_joint_six_permutations_no_slot_selection(self):
  expected=set(itertools.permutations(('owner','resident','slot0')))
  for seed,condition in itertools.product(d.SEEDS,d.CONDITIONS):
   cells=[c for c in d.joint_cells() if c['seed']==seed and c['condition']==condition]
   self.assertEqual({tuple(c['permutation']) for c in cells},expected);self.assertEqual(len(cells),6);self.assertTrue(all(c['horizon']==12 for c in cells))

if __name__=='__main__':unittest.main()
