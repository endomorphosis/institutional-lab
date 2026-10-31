"""Explicit development intervention for multi-spell actor semantics, not an assay."""
import unittest
from validation.v17_mechanisms.common_fixture import make_world
from validation.v18_assay.policies import actions_at

class ReappointmentControl(unittest.TestCase):
    def test_repeated_original_identity_resumes_after_explicit_reappointment(self):
        w,_=make_world(probability=0,audit_effective=False)
        original=w.executives[0]
        profile=tuple((0,w.executives[i],'repeated' if i==0 else 'honest',False)
                      for i in range(3))
        w.set_actions(actions_at(profile,1));w.step()
        self.assertTrue(any(e['event']=='executive_diversion' and e['tick']==1
                            and e['pid']==original for e in w.mechanism_events))
        # Unit intervention forces the spell boundary; no new world resources.
        w.pending_removals[0]=dict(pid=original,effective_tick=2)
        w.set_actions(actions_at(profile,2));w.step()
        self.assertNotEqual(w.executives[0],original)
        self.assertFalse(any(e['event']=='executive_diversion' and e['tick']==2
                             and e['group']==0 for e in w.mechanism_events))
        self.assertTrue(w.people[original].alive)
        self.assertEqual(w.people[original].group,0)
        w.executives[0]=original  # Explicit test reappointment, not model election.
        w.set_actions(actions_at(profile,3));w.step();w.check()
        self.assertTrue(any(e['event']=='executive_diversion' and e['tick']==3
                            and e['pid']==original for e in w.mechanism_events))

if __name__=='__main__':unittest.main()
