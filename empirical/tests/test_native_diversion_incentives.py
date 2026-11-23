from pathlib import Path
import unittest

from validation.native_diversion_incentives.assay import evaluate, render


class NativeDiversionIncentivesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = evaluate()
        cls.cells = {(c['cap'],c['gate'],c['protected']):c for c in cls.result['cells']}

    def test_byte_replay_and_independent_signed_accounting(self):
        p = Path(__file__).parents[2]/'validation/native_diversion_incentives/report.json'
        self.assertEqual(p.read_text(),render(self.result)+'\n')
        self.assertEqual(len(self.cells),12)
        for c in self.cells.values():
            self.assertEqual(len(c['pairs']),8)
            for p in c['pairs']:
                m = p['delta']
                self.assertEqual(m['selected_net'],m['diversion']+m['title']+
                                 m['stipend']+m['rebate']-m['tax'])
                self.assertEqual(m['diversion'], p['request_first'][2])

    def test_cap_five_diversion_first_stage_and_mobility_feedback(self):
        closed, opened = [self.cells[5,gate,False]['aggregate'] for gate in (False,True)]
        self.assertEqual([d['diversion'] for d in (closed,opened)], [8,8])
        self.assertEqual([d['selected_net'] for d in (closed,opened)], [8,-22])
        self.assertEqual(opened['departures'],14)
        for gate in (False,True):
            self.assertFalse(any(self.cells[5,gate,True]['aggregate'].values()))

    def test_cap_six_shifts_marginal_loss_from_titles_to_rebates(self):
        a,b = [self.cells[6,False,p]['aggregate'] for p in (False,True)]
        for row in (a,b):
            self.assertEqual(row['diversion'],8)
        self.assertEqual((a['title'],a['focal_dividends'],a['focal_rebates'],a['selected_net']),
                         (-8,-32,0,0))
        self.assertEqual((b['title'],b['focal_dividends'],b['focal_rebates'],b['selected_net']),
                         (0,0,-8,4))
        for gate in (False,True):
            self.assertEqual(self.cells[7,gate,False]['aggregate'],self.cells[7,gate,True]['aggregate'])
