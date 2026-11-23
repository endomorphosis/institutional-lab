import json
from pathlib import Path
import unittest

from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.multilevel import REGIMES
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_claim_receipts.assay import evaluate, render
from validation.native_diversion_exit.assay import OnsetWorld


def native(request):
    w = OnsetWorld(seed=520, regimes=REGIMES, config=IntegratedConfig(
        **dict(SETUP, environment='abundant', audit_effective=False,
               exit_enabled=True, distribution_cash_limit=5)))
    w.requested = request
    return w


class NativeClaimReceiptsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = evaluate()

    def test_pinned_panel_and_payment_categories(self):
        p = Path(__file__).resolve().parents[2] / 'validation/native_claim_receipts/report.json'
        self.assertEqual(p.read_text(), render(self.data) + '\n')
        self.assertEqual(json.loads(p.read_text()), self.data)
        a, b, c = self.data['caps']
        self.assertEqual([x['limit'] for x in (a,b,c)], [4,5,8])
        self.assertEqual(sum(x['moves'] for x in a['arms']), 504)
        self.assertEqual(a['results']['departed_holder'],
                         dict(opportunities=707, paying=0, units=0, below_block=607, unfunded=100))
        self.assertEqual([x['results']['departed_holder']['paying'] for x in (b,c)], [472,485])
        for cap in (a,b,c):
            self.assertEqual(len(cap['arms']), 16)
            for r in cap['results'].values():
                self.assertEqual(r['opportunities'], r['paying'] + r['below_block'] + r['unfunded'])

    def test_independent_native_payment_after_departure(self):
        w = native(False)
        w.step()
        after_out = w.people[0]
        self.assertEqual(after_out.group, 2)
        self.assertTrue(any(e['event']=='migration_committed' and e['origin']==0
                            and 0 in e['household'] for e in w.mechanism_events))
        start = len(w.adapter_ledger.events)
        w.step()
        receipts = [j for j in w.adapter_ledger.events[start:]
                    if j['cause']=='cash_dividend' and j['source']=='bank:0'
                    and j['destination']=='person:0']
        self.assertEqual([(r['tick'], r['slot_id'], r['amount']) for r in receipts], [(2,0,1)])

    def test_matched_opening_one_senior_unit_blocks_four_units_of_dividends(self):
        a, b = native(False), native(True)
        for w in (a,b):
            w.step()
        self.assertEqual(a.onset_pre_sha, b.onset_pre_sha)

        def amounts(w):
            return {cause: sum(j['amount'] for j in w.adapter_ledger.events
                               if j['tick']==1 and j['source']=='bank:0' and j['cause']==cause)
                    for cause in ('executive_stipend','executive_diversion','cash_dividend')}

        self.assertEqual(list(amounts(a).values()), [1,0,4])
        self.assertEqual(list(amounts(b).values()), [1,1,0])
        close = [next(e for e in w.mechanism_events if e['event']=='cash_settlement'
                      and e['group']==0 and e['tick']==1) for w in (a,b)]
        self.assertEqual([(e['authorized_cash'], e['spent'], e['remainder']) for e in close],
                         [(5,5,0),(5,2,3)])
