"""Seed0 development-only retained graph/state witnesses, no heldout transitions."""
import sys,json,gzip,tempfile,copy,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));ROOT=next(candidate for parent in Path(__file__).resolve().parents for candidate in (parent,parent/'institutional_lab_v17') if (candidate/'institutional_lab/__init__.py').is_file() and (candidate/'validation/v17_mechanisms/common_fixture.py').is_file());sys.path.insert(0,str(ROOT))
import runner_retained as audit
from assay_receipt_recheck import recheck
from validation.v17_assay import state,branches
from validation.v17_mechanisms.common_fixture import make_world

class RetainedTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory(prefix='v17_seed0_audit_');cls.root=Path(cls.temp.name);world,_=make_world(seed=0,probability=.65,horizon=36,movement_fee_per_adult=0)
  for _ in range(12):world.step()
  cls.warmup=state.typed(world.__dict__);cls.globals=state.global_state();cls.paths=[]
  for kind,horizon,stream in [('planning',12,0),('planning',24,0),('evaluation',12,None)]:
   spec=dict(id=f'development_{kind}_{horizon}',kind=kind,horizon=horizon,stream=stream,rebate=1,divert=True)
   path=cls.root/spec['id'];context=dict(id='development_seed0_favorable_g0',seed=0,condition='favorable',site=0)
   branches.run_branch(world,context,spec,path,state.state_hash(world),'development_source_hash');cls.paths.append(path)
 @classmethod
 def tearDownClass(cls):cls.temp.cleanup()
 def test_exact_initial_and_endpoint_reconstruction(self):
  for path in self.paths:self.assertTrue(audit.audit_branch(path,self.warmup,self.globals,'development_source_hash',receipt_check=recheck)['provenance_and_state_reconciled'])
 def test_planning_horizon_prefix(self):
  rows=[]
  for path in self.paths[:2]:
   with gzip.open(path/'ticks.jsonl.gz','rt') as f:rows.append([json.loads(x) for x in f])
  self.assertEqual(rows[0],rows[1][:12]);self.assertEqual(audit.read(self.paths[0]/'initialization.json')['initial_state_hash'],audit.read(self.paths[1]/'initialization.json')['initial_state_hash'])
 def corrupt(self,filename,change):
  path=self.paths[0]/filename;original=path.read_bytes();data=audit.read(path);change(data)
  try:
   path.write_text(json.dumps(data))
   with self.assertRaises(RuntimeError):audit.audit_branch(self.paths[0],self.warmup,self.globals,'development_source_hash')
  finally:path.write_bytes(original)
 def test_planning_seed_corruption(self):self.corrupt('initialization.json',lambda d:d['planning_seeds'].__setitem__('rng',d['planning_seeds']['rng']+1))
 def test_actor_substitution_corruption(self):self.corrupt('initialization.json',lambda d:d['actors']['electorate'][0].pop())
 def test_completion_hash_corruption(self):self.corrupt('completion.json',lambda d:d.__setitem__('payoff_hash','bad'))
 def test_wrong_warmup_rejected(self):
  warmup=copy.deepcopy(self.warmup);audit.replace_raw(warmup,'seed',audit.typed_builtin(1))
  with self.assertRaisesRegex(RuntimeError,'snapshot hash'):audit.audit_branch(self.paths[0],warmup,self.globals,'development_source_hash')

if __name__=='__main__':unittest.main()
