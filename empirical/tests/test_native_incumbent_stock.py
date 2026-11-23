from pathlib import Path
import json
import unittest

from validation.native_incumbent_stock.assay import evaluate, net_for, render


class NativeIncumbentStockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = evaluate()
        cls.cells = {(c['cap'], c['gate'], c['protected']): c for c in cls.report['cells']}

    def test_repeatable_matched_panel_and_prior_cash_measure(self):
        root = Path(__file__).parents[2] / 'validation'
        self.assertEqual((root/'native_incumbent_stock/report.json').read_text(),
                         render(self.report)+'\n')
        prior = json.loads((root/'native_diversion_incentives/report.json').read_text())
        self.assertEqual(len(self.cells), 12)
        for key, c in self.cells.items():
            old, = [x for x in prior['cells'] if (x['cap'],x['gate'],x['protected']) == key]
            self.assertEqual(len(c['pairs']), 8)
            self.assertEqual(sum(c['other_adapter_delta_by_cause'].values()), c['aggregate'][1])
            for a, b in zip(c['pairs'], old['pairs'], strict=True):
                self.assertEqual((a['env'], a['seed'], a['pid'], a['opening'], a['delta'][0]),
                                 (b['env'], b['seed'], b['actor'], b['opening'], b['delta']['selected_net']))
                for arm in ('no', 'request'):
                    focal, other, nonmeal, meals, end, alive = a[arm]
                    self.assertEqual(end, a['opening_food'] + focal + other + nonmeal - meals)
                    self.assertGreaterEqual(meals, 0)
                    self.assertGreaterEqual(end, 0)
                    if not alive:
                        self.assertEqual(end, 0)

    def test_fiscal_sign_does_not_imply_terminal_stock_sign(self):
        for gate, expected in ((False,[8,0,-1,0,7,0]), (True,[-22,40,42,2,58,0])):
            self.assertEqual(self.cells[5, gate, False]['aggregate'], expected)
            for p in self.cells[5, gate, True]['pairs']:
                self.assertEqual(p['delta'], [0]*6)
        self.assertEqual(self.cells[5, True, False]['other_adapter_delta_by_cause'],
                         {'explicit_private_tax': 36, 'migration_cost': 4})
        rows = self.cells[5, True, False]['pairs']
        self.assertEqual(sum(p['delta'][0]<0 and p['delta'][4]>0 for p in rows), 5)
        self.assertTrue(all(not p['delta'][-1] for c in self.cells.values() for p in c['pairs']))

    def test_all_signed_transfers_include_nonfocal_sources_and_sinks(self):
        events = [dict(source=s,destination=d,amount=n) for s,d,n in
                  [('bank:0','person:1',5), ('bank:2','person:1',3), ('person:1','sink:migration',2),
                   ('bank:1','person:11',9), ('escrow:1:3','person:1',4), ('person:1','bank:2',1)]]
        self.assertEqual(net_for(events,1), 9)
        self.assertEqual(net_for(events,11), 9)
        self.assertEqual(net_for(events,2), 0)
