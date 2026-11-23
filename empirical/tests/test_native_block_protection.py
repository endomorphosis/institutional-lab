from pathlib import Path
import unittest

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from validation.native_block_protection.assay import evaluate, render


class NativeBlockProtectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = evaluate()

    def test_matches_retained_experiment_and_ceiling_six_negative_control(self):
        ref = Path(__file__).parents[2]/'validation/native_block_protection/report.json'
        self.assertEqual(ref.read_text(), render(self.result)+'\n')
        for c in self.result['cells']:
            self.assertEqual(len(c['pairs']),8)
            if c['cap']==6:
                self.assertTrue(all(p['endpoints_equal'] and p['rows_equal'] for p in c['pairs']))
                self.assertFalse(any(c['aggregate_delta'].values()))
            if not c['gate']:
                self.assertTrue(all(p[k]['gross_moves']==0 for p in c['pairs']
                                    for k in ('rebate_first','block_first')))

    def test_native_settlement_window_and_subsequent_departure_result(self):
        c = next(c for c in self.result['cells'] if c['cap']==5 and c['gate'])
        pair = next(p for p in c['pairs'] if p['seed']==520 and p['env']=='abundant')
        a,b = (pair['witness'][key] for key in ('rebate_first','block_first'))
        self.assertEqual(a[0]['fiscal'],[5,1,1,0,0,0,3])
        self.assertEqual(b[0]['fiscal'],[5,1,0,4,0,0,0])
        self.assertEqual((a[0]['in_'],a[0]['out']),(b[0]['in_'],b[0]['out']))
        self.assertEqual((pair['delta']['departures'],pair['delta']['away']),(3,7))
        self.assertEqual((c['aggregate_delta']['rebate'],c['aggregate_delta']['claims'],
                          c['aggregate_delta']['departures'],c['aggregate_delta']['away']),
                         (-21,100,8,45))

    def test_protection_is_explicit_opt_in(self):
        w = IntegratedSocietyWorld(seed=520, config=IntegratedConfig())
        w.set_actions([{}, {}, {}])
        self.assertFalse(any('protect_claim_block' in a for a in w.mechanism_actions))
        with self.assertRaisesRegex(ValueError,'must be bool'):
            w.set_actions([{'protect_claim_block':1}, {}, {}])
        w.set_actions([{'protect_claim_block':True}, {}, {}])
        self.assertIs(w.mechanism_actions[0]['protect_claim_block'],True)
