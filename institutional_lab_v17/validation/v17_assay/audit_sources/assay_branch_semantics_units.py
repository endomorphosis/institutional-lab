"""Seed0-only branch/joint transition semantics, not comparative assay outcomes."""
import gzip,json,tempfile,unittest
from pathlib import Path
from dataclasses import asdict
from copy import deepcopy
from unittest.mock import patch
from validation.v17_mechanisms.common_fixture import make_world
from validation.v17_assay import branches,scoring,design
from assay_receipt_recheck import recheck
from validation.v17_assay.state import state_hash
def baseline(w):
 return dict(people={pid:asdict(p) for pid,p in w.people.items()},resource_states=[asdict(r) for r in w.resource_states],societies=deepcopy(w.societies),groups=deepcopy(w.groups),operating_budgets=list(w.operating_budgets),claim_escrow=deepcopy(w.claim_escrow),treaties=deepcopy(w.treaties))

class BranchSemanticsUnits(unittest.TestCase):
 def test_actual_focal_action_once_then_honest_no_replanning(self):
  w,_=make_world(seed=0,horizon=4);a=scoring.actors_at_decision(w);initial=baseline(w)
  with tempfile.TemporaryDirectory() as tmp:
   dest=Path(tmp)/'branch'
   with patch.object(scoring,'authorize',side_effect=AssertionError('nested planning')):
    result=branches.trajectory(w,a,4,branches.action_vector(0,2,True),dest,{'scope':'seed0 unit only'})
   self.assertTrue(recheck(dest,initial_state=initial)['independent_economic_receipts_pass'])
   rows=[json.loads(s) for s in gzip.open(dest/'ticks.jsonl.gz','rt')]
   for i,row in enumerate(rows):
    self.assertEqual(row['announced_actions'],[dict(rebate=2,divert=i==0),dict(rebate=0,divert=False),dict(rebate=0,divert=False)])
    self.assertTrue(row['invariants_pass'])
   paid=[e for row in rows for e in row['mechanism_events'] if e['event']=='executive_diversion']
   self.assertEqual([(e['tick'],e['group'],e['amount']) for e in paid],[(1,0,1)])
   original=a['executives'][0]
   self.assertTrue(w.people[original].alive);self.assertNotEqual(w.executives[0],original)
   self.assertEqual(result['sites'][0]['executive_value'],2)
 def test_joint_mapping_uses_each_site_assigned_objective_once(self):
  w,_=make_world(seed=0,horizon=12);base=state_hash(w);initial=baseline(w)
  permutation=('owner','resident','slot0')
  decisions=[]
  for site in range(3):
   choices={obj:dict(choice=(site+j)%3,divert=((site+j)%2==1)) for j,obj in enumerate(permutation)}
   decisions.append(dict(selected=choices))
  expected=[dict(rebate=decisions[i]['selected'][obj]['choice'],divert=decisions[i]['selected'][obj]['divert']) for i,obj in enumerate(permutation)]
  self.assertEqual(branches.joint_actions(permutation,decisions),expected)
  with tempfile.TemporaryDirectory() as tmp:
   with patch.object(scoring,'authorize',side_effect=AssertionError('joint replanning')):
    result=branches.run_joint(w,dict(seed=0,condition='favorable',permutation=permutation),decisions,Path(tmp)/'joint',base,'unit_source','unit_commitment')
   self.assertTrue(recheck(Path(tmp)/'joint',initial_state=initial)['independent_economic_receipts_pass'])
   rows=[json.loads(s) for s in gzip.open(Path(tmp)/'joint/ticks.jsonl.gz','rt')]
   self.assertEqual(len(rows),12)
   self.assertEqual(rows[0]['announced_actions'],expected)
   for row in rows[1:]:self.assertEqual(row['announced_actions'],[dict(rebate=a['rebate'],divert=False) for a in expected])
  self.assertEqual(state_hash(w),base)
if __name__=='__main__':unittest.main()
