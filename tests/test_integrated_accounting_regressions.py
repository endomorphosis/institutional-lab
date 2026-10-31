"""Independent component regressions for integration review findings.

No historical fixtures or research runs. Component setup/control is explicit;
these tests are not substitutes for genuine endogenous trajectory witnesses.
"""
from copy import deepcopy
import unittest

from institutional_lab.integrated_society import build_integrated_world


class IntegratedAccountingRegressions(unittest.TestCase):
    def test_reserve_rounding_preserves_policy_recipient_set(self):
        w=build_integrated_world()
        # Pure allocation quote: an isolated balance override is not committed
        # spending or evidence of a conserved initialized trajectory.
        w.societies[1]['bank']=11
        allocation,reserve=w._allocations(1,'spend_universal',set())
        self.assertEqual(sum(allocation.values()),7)
        self.assertEqual(reserve,4)
        self.assertTrue(all(w.people[pid].society==1 for pid,n in allocation.items() if n))
        detected={p.pid for p in w.living(society=1) if p.pid%2}
        allocation,_=w._allocations(1,'spend_contributors',detected)
        self.assertTrue(all(w.people[pid].society==1 and pid not in detected
                            for pid,n in allocation.items() if n))

    def test_audit_single_survivor_cannot_immediately_reappoint(self):
        w=build_integrated_world()
        old=w.executives[0]
        self.assertIsNotNone(old)
        for p in list(w.living(society=0)):
            if p.pid!=old:w._kill(p,'unit_control')
        w.pending_removals[0]=dict(pid=old,effective_tick=1)
        w._apply_authority_transitions(1)
        self.assertIsNone(w.executives[0])
        w._choose_controller(0)
        self.assertIsNone(w.executives[0])
        w._choose_controller(0,force=True)
        self.assertIsNone(w.executives[0])
        event=next(e for e in w.mechanism_events if e['event']=='audit_removal')
        self.assertEqual(event['pid'],old)
        self.assertIsNone(event['new'])

    def test_original_actor_authorization_checked_at_real_settlement(self):
        w=build_integrated_world(private_tax_per_adult=2,distribution_cash_limit=10,
                                 exit_enabled=False,conflict_enabled=False,resistance_enabled=False)
        old=w.executives[0]
        w.set_actions([dict(divert=True),{},{}])
        w._choose_controller(0,force=True)  # Explicit office-transition unit control.
        self.assertNotEqual(w.executives[0],old)
        w.step()
        self.assertTrue(any(e['event']=='cash_settlement' and e['group']==0 and e['authorized_cash']>=2
                            for e in w.mechanism_events))
        self.assertFalse(any(e['event']=='executive_diversion' and e['group']==0
                             for e in w.mechanism_events))
        self.assertTrue(any(e['cause']=='explicit_private_tax' for e in w.adapter_ledger.events))
        w.check()

    def test_admission_never_capitalizes_future_private_production(self):
        w=build_integrated_world(movement_fee_per_adult=0)
        household=w.households(0)[0]
        before=deepcopy(w._accounts())
        rngs={k:v.getstate() for k,v in vars(w).items() if hasattr(v,'getstate')}
        # Destination has capable adults and biomass, but no present treasury.
        self.assertTrue(w.living(group=1,adult=True))
        self.assertGreater(w.groups[1]['biomass'],0)
        self.assertEqual(w.societies[1]['bank'],0)
        q=w.admission_quote(household,1)
        self.assertFalse(q['accepted'])
        self.assertEqual(q['reason'],'current_public_liquidity')
        self.assertEqual(before,w._accounts())
        self.assertEqual(rngs,{k:v.getstate() for k,v in vars(w).items() if hasattr(v,'getstate')})


if __name__=='__main__':unittest.main()
