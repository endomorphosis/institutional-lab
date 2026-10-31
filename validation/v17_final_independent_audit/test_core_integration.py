"""Independent v17 units/seed0 neutral checks only, no political assay."""
import unittest,pickle
from copy import deepcopy
from fractions import Fraction as F
from institutional_lab.institutional_mechanisms import institutional_world
from institutional_lab.circular_recruitment import CircularRecruitmentWorld
from institutional_lab.claims_finance import owner_value,claim_slot_value
from validation.v17_mechanisms.common_fixture import make_world

def snapshot(w):
    d=dict(vars(w));d['technology']=repr(w.technology)
    return pickle.dumps(d)

class IndependentCore(unittest.TestCase):
    def test_disabled_actual_old_class_complete_rng_parity(self):
        a=CircularRecruitmentWorld(seed=0);b=institutional_world(seed=0,mechanisms_enabled=False)
        self.assertIs(type(b),CircularRecruitmentWorld)
        for _ in range(5):
            self.assertEqual(snapshot(a),snapshot(b));a.step();b.step()
    def test_seed0_neutral_24_tick_exact_physical_and_individual_ledgers(self):
        w,_=make_world(seed=0,horizon=24)
        for _ in range(24):
            initial_food={pid:p.food for pid,p in w.people.items()};oldids=set(w.people)
            inv=w.inventory();growth=w.growth_total;out=sum(w.outflows.values());start=len(w.reproductive_events)
            w.step()
            self.assertEqual(w.inventory()-inv+sum(w.outflows.values())-out,w.growth_total-growth)
            self.assertEqual(w.inventory(),sum(g['biomass'] for g in w.groups)+sum(s['bank'] for s in w.societies)+sum(p.food for p in w.people.values())+sum(sum(x.values()) for x in w.claim_escrow))
            flows=[f for f in w._personal_flows if f['tick']==w.tick]
            for pid,p in w.people.items():self.assertEqual(initial_food.get(pid,0)+sum(f['credit']-f['debit'] for f in flows if f['pid']==pid),p.food)
            births=[e for e in w.reproductive_events[start:] if e['event']=='birth']
            self.assertEqual(set(w.people)-oldids,{e['pid'] for e in births})
            self.assertLessEqual(len(w.living()),72)
            gross=sum(e['amount'] for e in w.reproductive_events if e['event']=='harvest')
            discretionary=sum(e['budget_allocated'] for e in w.mechanism_events if e['event']=='residual_settlement')
            self.assertEqual(sum(w.operating_budgets),gross-sum(w.outflows.values())-discretionary)
            self.assertFalse(any(e['event']=='harvest' and e['pid'] in w.circular_reserved for e in w.reproductive_events[start:]))
            for book in w.claim_books:self.assertEqual(sum(s.fraction for s in book.slots),1)
            for state in w.resource_states:self.assertEqual(sum(getattr(state,k) for k in ('virgin','extracted','refined','scrap','dispersed','inaccessible'))+sum(e.mass for e in state.equipment),6)
            before=snapshot(w);w.report();self.assertEqual(before,snapshot(w))
    def test_enabled_identical_policy_relabel_full_state_parity(self):
        a,_=make_world(seed=0,horizon=6);b,_=make_world(seed=0,horizon=6)
        labels=('neo_monarchy','hereditary','resident_vote')
        for society,label in zip(b.societies,labels):
            society['regime']=label;society['initial_regime']=label
        def normalized(w):
            d=deepcopy({k:v for k,v in vars(w).items() if k!='technology'})
            d['technology']=repr(w.technology)
            for society in d['societies']:
                society['regime']='label';society['initial_regime']='label'
            for row in d.get('rows',[]):
                if 'regimes' in row:row['regimes']=['label']*3
            return pickle.dumps(d)
        for _ in range(6):
            self.assertEqual(normalized(a),normalized(b));a.step();b.step()
        self.assertEqual(normalized(a),normalized(b))

    def test_funded_diversion_removes_role_next_tick_not_person(self):
        w,_=make_world(seed=0,horizon=2);old=w.executives[0]
        w.set_actions([dict(rebate=0,divert=(i==0)) for i in range(3)])
        w.step();self.assertEqual(w.executives[0],old)
        self.assertEqual(w.pending_removals[0],dict(pid=old,effective_tick=2))
        w.set_actions([dict(rebate=0,divert=False) for _ in range(3)]);w.step()
        self.assertNotEqual(w.executives[0],old);self.assertTrue(w.people[old].alive)
        self.assertEqual(w.people[old].nutrition,2)
        q,_=make_world(seed=0,horizon=1);only=q.executives[0]
        for person in q.living(group=0,adult=True):
            if person.pid!=only:person.hunger=2
        q.pending_removals[0]=dict(pid=only,effective_tick=1)
        before={pid:(p.alive,p.food) for pid,p in q.people.items()}
        q._apply_executive_transitions(1)
        self.assertIsNone(q.executives[0]);self.assertEqual(before,{pid:(p.alive,p.food) for pid,p in q.people.items()})

    def test_failed_birth_lottery_retains_real_grant_no_forced_birth(self):
        w,_=make_world(seed=0,probability=0,horizon=1)
        # Synthetic liquidity fixture: transfer existing private stock to bank.
        for p in w.living():w.societies[p.society]['bank']+=p.food;p.food=0
        w.check();initial=len(w.people);w.step()
        rows=[e for e in w.mechanism_events if e['event']=='birth_allowance_reconciled']
        self.assertTrue(rows);self.assertGreater(sum(e['amount'] for e in rows),0)
        self.assertEqual(len(w.people),initial)
        self.assertTrue(all(not e['birth_occurred'] and e['retained_personal_grant']==e['amount'] for e in rows))
        self.assertEqual(w.outflows['reproduction'],0)
    def test_actual_receipts_not_personal_wrapper_doublecount(self):
        w,_=make_world(seed=0,horizon=2);w.step();w.step()
        self.assertTrue(any(e['event']=='dividend' for e in w.mechanism_events))
        canonical=[e for e in w.mechanism_events if e['event'] in ('dividend','claim_escrow_release','claimant_cost')]
        self.assertEqual(owner_value(w.mechanism_events,horizon=2),owner_value(canonical,horizon=2))
    def test_real_multiissuer_multislot_owner_financing(self):
        w,_=make_world(seed=0,horizon=1)
        # Record an actual private-to-process debit to issuer1 only. Synthetic
        # merged-claim fixture alters beneficiaries, never fractions or food.
        from dataclasses import replace
        from institutional_lab.claims_finance import ClaimBook
        payer=w.claim_books[0].slots[0].beneficiary
        b=w.claim_books[1];w.claim_books[1]=ClaimBook(1,tuple(replace(s,beneficiary=payer) if s.slot_id in (0,1) else s for s in b.slots))
        w.people[payer].food-=2;w.outflows['circular_process']+=2
        w._pflow(payer,'opening_industry',debit=2,group=1)
        rows=w.mechanism_events
        self.assertEqual(owner_value(rows,horizon=1,first_tick=0,group=0),0)
        self.assertEqual(owner_value(rows,horizon=1,first_tick=0,group=1),-2)
        self.assertEqual(claim_slot_value(rows,1,0,horizon=1,first_tick=0),-1)
        self.assertEqual(claim_slot_value(rows,1,1,horizon=1,first_tick=0),-1)
        w.people[payer].food-=1;w.outflows['migration']+=1
        w._pflow(payer,'migration_cost',debit=1,origin=0,destination=1)
        self.assertEqual(owner_value(rows,horizon=1,first_tick=0,group=1),-2)

if __name__=='__main__':unittest.main()
