from dataclasses import replace
from itertools import product
from pathlib import Path
import unittest

from institutional_lab import sponsored_boundary_admission as s
from validation.sponsored_boundary_admission.assay import evaluate, fixture, render


class SponsoredBoundaryTests(unittest.TestCase):
    def test_exact_factorial_and_independent_flow_oracle(self):
        report = evaluate()
        path = Path(__file__).parents[2]/'validation/sponsored_boundary_admission/report.json'
        self.assertEqual(path.read_text(),render(report)+'\n')
        self.assertEqual(len(report['cells']),64)
        for r in report['cells']:
            o,h = r['origin_headroom'],r['host_headroom']
            bill = r['mode']=='origin_billed'
            feasible = (o>=3 and h>=1) if bill else h>=4
            goes = feasible and r['capacity'] and r['sponsor_confirmed']
            self.assertEqual(r['outcome']=='committed',goes)
            self.assertEqual(r['member_sites'], [1,1] if goes else [None,None])
            self.assertEqual(r['movement_sink'], 1+goes)
            self.assertEqual(r['household_food'], 6-goes)
            self.assertEqual(r['bank_origin'], 5+o-3*int(goes and bill))
            self.assertEqual(r['bank_host'], 5+h-int(goes)*(1 if bill else 4))
            self.assertEqual(r['service_sink'],4*goes)

    def test_all_small_budgets_and_assignments(self):
        for o,h,cost,intake,mode in product(range(6),range(6),range(1,4),range(3),s.MODES):
            state = fixture(o,h)
            terms = s.Terms(0,mode,cost,intake,(5,5,5),3)
            # Independently enumerate whole integer debit allocations. Origin
            # cannot fund the intake and partial subsidy splits are not allowed.
            allocations = [(x,y) for x,y in product(range(o+1),range(h+1))
                           if x+y==cost+intake and
                           (x==cost if mode=='origin_billed' else x==0)]
            args = dict(event='back',members=(0,1),destination=1,terms=terms)
            if not allocations:
                with self.assertRaisesRegex(ValueError,'underfunded'):
                    s.quote(state,**args)
            else:
                (x,y), = allocations
                q=s.quote(state,**args)
                after=s.commit(state,state,q,route_authorized=True,sponsor_confirmed=True)
                a=dict(after.localized_accounts)
                self.assertEqual((a['bank:0'],a['bank:1'],a[s.SERVICE_SINK]),(5+o-x,5+h-y,cost+intake))
                self.assertEqual(after.titles,state.titles)
                self.assertEqual(after.offices,state.offices)

    def test_stale_ledger_duplicate_event_and_forged_debits(self):
        state = fixture(3,4)
        terms = s.Terms(0,'destination_absorbs',3,1,(5,5,5),3)
        q = s.quote(state,event='back',members=(0,1),destination=1,terms=terms)
        args = dict(route_authorized=True,sponsor_confirmed=True)
        later = replace(state,localized_accounts=(('bank:0',8),('bank:1',8),('bank:2',5)))
        with self.assertRaisesRegex(ValueError,'stale'):
            s.commit(later,state,q,**args)
        with self.assertRaisesRegex(ValueError,'underfunded'):
            s.commit(later,later,q,**args)
        with self.assertRaisesRegex(ValueError,'do not match'):
            s.commit(state,state,replace(q,issuer_debits=((0,3),(1,1))),**args)
        with self.assertRaisesRegex(ValueError,'separate confirmation'):
            s.commit(state,state,q,route_authorized=False,sponsor_confirmed=True)
        new = s.commit(state,state,q,**args)
        with self.assertRaisesRegex(ValueError,'invalid boundary crossing'):
            s.commit(new,new,q,**args)
