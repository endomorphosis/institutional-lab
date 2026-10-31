"""Independent seed0-only clone/RNG witnesses. No comparative seed transitions."""
import sys,random,unittest
from pathlib import Path
from dataclasses import fields,is_dataclass,replace
from unittest.mock import patch
ROOT=next(candidate for parent in Path(__file__).resolve().parents for candidate in (parent,parent/'institutional_lab_v17') if (candidate/'institutional_lab/__init__.py').is_file() and (candidate/'validation/v17_mechanisms/common_fixture.py').is_file());sys.path.insert(0,str(ROOT))
from validation.v17_assay import state as s
from validation.v17_mechanisms.common_fixture import make_world

class RunnerStateTests(unittest.TestCase):
 def world(self):return make_world(seed=0,probability=.65,horizon=36,movement_fee_per_adult=0)[0]
 def test_exact_evaluation_clone_and_independent_steps(self):
  w=self.world();before=s.state_hash(w);a=s.clone_world(w);b=s.clone_world(w)
  self.assertEqual(s.typed(a.__dict__),s.typed(w.__dict__))
  for _ in range(3):
   a.step();b.step();self.assertEqual(s.state_hash(a),s.state_hash(b))
  self.assertEqual(s.state_hash(w),before)
 def test_planning_never_reads_evaluation_getstate(self):
  w=self.world();seeds=s.planning_seeds(0,0)
  with patch.object(random.Random,'getstate',side_effect=AssertionError('evaluation future accessed')):
   clone=s.clone_world(w,seeds)
  self.assertEqual({name:getattr(clone,name).getstate() for name in s.RNG_FIELDS},{name:random.Random(seeds[name]).getstate() for name in s.RNG_FIELDS})
 def test_planning_independent_of_evaluation_rng(self):
  w=self.world();a=s.clone_world(w,s.planning_seeds(0,1))
  for name in s.RNG_FIELDS:
   for _ in range(13):getattr(w,name).random()
  b=s.clone_world(w,s.planning_seeds(0,1));self.assertEqual(s.typed(a.__dict__),s.typed(b.__dict__))
  for _ in range(3):a.step();b.step();self.assertEqual(s.state_hash(a),s.state_hash(b))
 def test_streams_domain_separated(self):
  allseeds=[value for seed in (0,17001,17002) for stream in (0,1) for value in s.planning_seeds(seed,stream).values()]
  self.assertEqual(len(allseeds),len(set(allseeds)))
 def test_nested_extra_rng_rejected(self):
  w=self.world();w.extra={'nested':[random.Random(123)]}
  with self.assertRaisesRegex(RuntimeError,'stochastic'):s.clone_world(w,s.planning_seeds(0,0))
 def test_rng_alias_rejected(self):
  w=self.world();w.conflict_rng=w.rng
  with self.assertRaisesRegex(RuntimeError,'aliased'):s.clone_world(w,s.planning_seeds(0,0))
 def test_full_mutable_state_coverage(self):
  w=self.world();w.extra={'nested':[{'values':set((1,2))}]};a=s.clone_world(w);b=s.clone_world(w)
  a.extra['nested'][0]['values'].add(3);self.assertEqual(w.extra,b.extra);self.assertNotEqual(a.extra,w.extra)
  a.people[0].food+=1;self.assertNotEqual(a.people[0].food,w.people[0].food)
  a.claim_escrow[0][0]+=1;self.assertNotEqual(a.claim_escrow[0][0],w.claim_escrow[0][0])
 def test_settlement_and_audit_draw_no_rng(self):
  original=type(self.world())._settle_residuals
  for effective in (False,True):
   for divert in (False,True):
    w=self.world();w.mechanism_config=replace(w.mechanism_config,audit_effective=effective);w.mechanism_actions=[dict(rebate=0,divert=divert) for _ in range(3)];calls=[]
    def witnessed(world):
     before={k:getattr(world,k).getstate() for k in s.RNG_FIELDS};result=original(world)
     self.assertEqual(before,{k:getattr(world,k).getstate() for k in s.RNG_FIELDS});calls.append(True);return result
    with patch.object(type(w),'_settle_residuals',witnessed):w.step()
    self.assertEqual(len(calls),1)
    observations=[e for e in w.mechanism_events if e['event']=='diversion_observation']
    self.assertEqual(bool(observations),divert)
    self.assertTrue(all(e['observed']==effective for e in observations))
 def test_unfunded_settlement_no_rng(self):
  w=self.world();before={k:getattr(w,k).getstate() for k in s.RNG_FIELDS};w._settle_residuals()
  self.assertEqual(before,{k:getattr(w,k).getstate() for k in s.RNG_FIELDS})
  self.assertEqual(sum(e['event']=='settlement_skipped' for e in w.mechanism_events),3)
 def test_hidden_world_subclass_rejected(self):
  w=self.world()
  class HiddenWorld(type(w)):
   __slots__=('hidden',)
  bad=HiddenWorld.__new__(HiddenWorld);bad.__dict__.update(w.__dict__);bad.hidden=random.Random(21)
  with self.assertRaises((RuntimeError,TypeError)):s.clone_world(bad,s.planning_seeds(0,0))
 def test_hidden_slotted_dataclass_rejected(self):
  w=self.world()
  class Hidden(type(w.technology)):
   __slots__=('hidden',)
  bad=object.__new__(Hidden)
  for field in fields(w.technology):object.__setattr__(bad,field.name,getattr(w.technology,field.name))
  object.__setattr__(bad,'hidden',[random.Random(17)])
  with self.assertRaises((RuntimeError,TypeError)):s.typed(bad)
  self.assertFalse(s.deep_immutable(bad));w.technology=bad
  with self.assertRaises((RuntimeError,TypeError)):s.clone_world(w,s.planning_seeds(0,0))
 def test_hash_roundtrip_and_key_collision(self):
  import json
  obj={'actors':{2:{'value':s.F(1,4)},11:{'value':s.F(1)}}}
  serialized=json.loads(json.dumps(s.canonical_json(obj)));self.assertEqual(s.digest(obj),s.digest(serialized))
  with self.assertRaisesRegex(RuntimeError,'collision'):s.digest({1:'a','1':'b'})
 def test_fraction_subclass_rejected(self):
  class Hidden(s.F):pass
  value=Hidden(1,2);value.hidden=[]
  with self.assertRaises(TypeError):s.typed(value)

if __name__=='__main__':unittest.main()
