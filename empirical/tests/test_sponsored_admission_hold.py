from dataclasses import replace
from pathlib import Path
import unittest

from institutional_lab import household_boundary_ledger as boundary
from institutional_lab import sponsored_admission_hold as hold
from institutional_lab import sponsored_boundary_admission as sponsor
from validation.sponsored_admission_hold.assay import evaluate, render
from validation.sponsored_boundary_admission.assay import fixture


class SponsoredAdmissionHoldTests(unittest.TestCase):
    def make(self, *, additional_outside=False):
        ledger = fixture(4,5)
        if additional_outside:
            ledger = replace(ledger,
                             members=(*ledger.members,boundary.Member(3,None,4,True,4,episode='previous')),
                             committed=(*ledger.committed,'previous'))
        terms = sponsor.Terms(0,'origin_billed',3,1,(5,5,5),3)
        quote = sponsor.quote(ledger,event='admit',members=(0,1),destination=1,terms=terms)
        state = hold.reserve(ledger,quote,now=0,expires=2,sponsor_confirmed=True)
        return ledger,state

    def test_pinned_report_and_independent_exact_arithmetic(self):
        r = evaluate()
        path = Path(__file__).parents[2]/'validation/sponsored_admission_hold/report.json'
        self.assertEqual(path.read_text(),render(r)+'\n')
        self.assertEqual(len(r['cases']),24)
        for x in r['cases']:
            reserved,amount,tick = x['reserved'],x['competing_request'],x['action_tick']
            consumed = tick==1 and (reserved or amount<2)
            paid = 0 if reserved and amount==2 else amount
            origin_pays = x['mode']=='origin_billed'
            self.assertEqual(x['status'], 'consumed' if consumed else 'expired' if tick==2 else 'underfunded')
            self.assertEqual(x['sites'],[1,1] if consumed else [None,None])
            self.assertEqual(x['origin_cash'],9-((paid+3*consumed) if origin_pays else 0))
            self.assertEqual(x['host_cash'],10-(consumed if origin_pays else paid+4*consumed))
            self.assertEqual(x['movement_sink'],1+consumed)
            self.assertEqual(x['competing_sink'],paid)
            self.assertEqual(x['service_sink'],4*consumed)
            self.assertEqual(x['escrow'],0)

    def test_clock_expiry_refund_and_no_replay(self):
        ledger,s = self.make()
        self.assertEqual(s.ledger.members,ledger.members)
        accounts = dict(s.ledger.localized_accounts)
        self.assertEqual((accounts['bank:0'],accounts['bank:1']),(6,9))
        self.assertEqual(sum(v for k,v in accounts.items() if k.startswith(hold.ESCROW_PREFIX)),4)
        with self.assertRaisesRegex(ValueError,'clock'):
            hold.advance(s,s,tick=0)
        moved_time = hold.advance(s,s,tick=1)
        with self.assertRaisesRegex(ValueError,'stale'):
            hold.complete(moved_time,s,route_authorized=True)
        with self.assertRaisesRegex(ValueError,'separate confirmation'):
            hold.complete(moved_time,moved_time,route_authorized=False)
        expired = hold.advance(moved_time,moved_time,tick=2)
        self.assertEqual(expired.status,'expired')
        self.assertEqual(expired.ledger,ledger)
        with self.assertRaisesRegex(ValueError,'no active'):
            hold.complete(expired,expired,route_authorized=True)
        with self.assertRaisesRegex(ValueError,'reservation'):
            hold.reserve(ledger,s.admission,now=2,expires=2,sponsor_confirmed=True)

    def test_cash_is_held_but_seats_are_not(self):
        ledger,s = self.make(additional_outside=True)
        other = boundary.quote(s.ledger,event='another_admit',members=(3,),origin=None,destination=1)
        occupied = boundary.commit(s.ledger,s.ledger,other,route_authorized=True)
        changed = replace(s,ledger=occupied)
        with self.assertRaisesRegex(ValueError,'no capacity'):
            hold.complete(changed,changed,route_authorized=True)
        cancelled = hold.cancel(changed,changed,authorized=True)
        self.assertEqual(cancelled.status,'cancelled')
        self.assertEqual(cancelled.ledger.localized_accounts,ledger.localized_accounts)
        self.assertEqual(cancelled.ledger.members,occupied.members)
        with self.assertRaisesRegex(ValueError,'no active'):
            hold.cancel(cancelled,cancelled,authorized=True)

    def test_competing_draw_persists_across_cancellation_and_holds_are_not_nested(self):
        ledger,s = self.make()
        same_host = sponsor.quote(s.ledger,event='secondary',members=(0,1),destination=1,
                                   terms=sponsor.Terms(0,'destination_absorbs',3,1,(5,5,5),3))
        with self.assertRaisesRegex(ValueError,'only one active'):
            hold.reserve(s.ledger,same_host,now=0,expires=2,sponsor_confirmed=True)
        spent = hold.compete(s,s,site=0,amount=1,authorized=True)
        out = hold.cancel(spent,spent,authorized=True)
        balances = dict(out.ledger.localized_accounts)
        self.assertEqual((balances['bank:0'],balances[hold.COMPETING_SINK]),(8,1))
        self.assertEqual(out.ledger.members,ledger.members)

    def test_mismatched_earmark_cannot_be_refunded_or_consumed(self):
        _,s = self.make()
        a = tuple((k,v-1 if k.startswith(hold.ESCROW_PREFIX) else v)
                  for k,v in s.ledger.localized_accounts)
        bad = replace(s,ledger=replace(s.ledger,localized_accounts=a))
        with self.assertRaisesRegex(ValueError,'reserved balances'):
            hold.cancel(bad,bad,authorized=True)
        with self.assertRaisesRegex(ValueError,'reserved balances'):
            hold.complete(bad,bad,route_authorized=True)
        with self.assertRaisesRegex(ValueError,'reserved balances'):
            hold.advance(bad,bad,tick=1)
