"""Seed0-only independent prospective assay economic transition witnesses."""
import unittest
from dataclasses import replace
from fractions import Fraction as F
from validation.v17_mechanisms.common_fixture import make_world
from institutional_lab.claims_finance import executive_value,owner_value,claim_slot_value
class EconomicTransitionUnits(unittest.TestCase):
 def test_unfunded_governance_cannot_observe_remove_or_distribute(self):
  w,_=make_world(seed=0,horizon=2,audit_effective=True);old=w.executives[0];base=w._physical_controller
  def omit(world):
   p=base(world);return replace(p,governance=tuple(g for g in p.governance if g.group!=0))
  w._physical_controller=omit
  w.set_actions([dict(rebate=2,divert=i==0) for i in range(3)])
  w.step();w.check()
  self.assertFalse(w.governance_funded(0));self.assertNotIn(0,w.pending_removals)
  es=[e for e in w.mechanism_events if e.get('group')==0]
  self.assertTrue(any(e['event']=='settlement_skipped' and e['reason']=='unfunded_governance' for e in es))
  self.assertFalse(any(e['event'] in ('diversion_observation','executive_diversion','executive_stipend','resident_rebate','dividend') for e in es))
  w.set_actions([dict(rebate=0,divert=False) for _ in range(3)]);w.step()
  self.assertEqual(w.executives[0],old);self.assertTrue(w.people[old].alive)
 def test_rejected_governance_request_is_not_paid_detection(self):
  w,_=make_world(seed=0,horizon=1,audit_effective=True);base=w._physical_controller
  def reject(world):
   p=base(world);return replace(p,governance=tuple(replace(g,workers=(-999,)) if g.group==0 else g for g in p.governance))
  w._physical_controller=reject;w.set_actions([dict(rebate=0,divert=True) for _ in range(3)])
  w.step();w.check()
  self.assertTrue(any(e['event']=='governance_request' and not e['accepted'] for e in w.circular_events))
  self.assertFalse(any(w.governance_funded(i) for i in range(3)))
  self.assertEqual(w.outflows['governance_activity'],0);self.assertFalse(w.pending_removals)
  self.assertFalse(any(e['event']=='diversion_observation' for e in w.mechanism_events))
 def test_paid_effective_and_ineffective_service_have_identical_direct_costs(self):
  worlds=[]
  for effective in (True,False):
   w,_=make_world(seed=0,horizon=4,audit_effective=effective);old=w.executives[0]
   for tick in range(4):
    w.set_actions([dict(rebate=0,divert=(tick==0 and site==0)) for site in range(3)]);w.step();w.check()
   es=w.mechanism_events
   diversion=[e for e in es if e['event']=='executive_diversion']
   self.assertEqual([(e['tick'],e['pid'],e['amount']) for e in diversion],[(1,old,1)])
   observation=[e for e in es if e['event']=='diversion_observation'];self.assertEqual(observation[0]['observed'],effective)
   paid=[e for e in es if e.get('pid')==old and e['event'] in ('executive_stipend','executive_diversion')]
   manual=sum((F(19,20)**(e['tick']-1)*e['amount'] for e in paid),F())
   self.assertEqual(manual,executive_value(es,old,horizon=4))
   if effective:
    self.assertNotEqual(w.executives[0],old)
    self.assertFalse(any(e['event']=='executive_stipend' and e['pid']==old and e['tick']>=2 for e in es))
    self.assertTrue(w.people[old].alive)
   else:self.assertEqual(w.executives[0],old)
   for site in range(3):self.assertEqual(owner_value(es,group=site,horizon=4),sum(claim_slot_value(es,site,s,horizon=4) for s in range(4)))
   worlds.append(w)
  self.assertEqual([w.outflows['governance_activity'] for w in worlds],[24,24])
  for w in worlds:
   gov=[e for e in w.circular_events if e['event']=='governance_committed']
   self.assertEqual([(e['reserved_shifts'],e['food']) for e in gov],[(1,2)]*12)
if __name__=='__main__':unittest.main()
