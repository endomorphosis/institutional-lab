import unittest
from dataclasses import asdict
from unittest.mock import patch
from institutional_lab import full_stress_experiments as f

class FullStressTests(unittest.TestCase):
    def test_design(self):
        self.assertEqual(len(f.design()),54)
        self.assertEqual(len({c['condition_id'] for c in f.design()}),54)
        self.assertEqual(len(f.SEEDS),8)
        for cell in f.design():
            c=f.config(cell);d=asdict(c)
            self.assertTrue(all(v for k,v in d.items() if k.endswith('_enabled')))
            self.assertTrue(all(v==cell['mutation'] for k,v in d.items() if k.endswith('_mutation')))
            self.assertEqual((c.maximum_age,c.maturity,c.bond_reserve_food),(24,4,0))
            self.assertEqual(c.reproductive_roles,'complementary')
            self.assertEqual(c.signal_linkage,'recombining')
            self.assertEqual(c.initial_minerals,12)
    def test_smoke_determinism_and_actual_time(self):
        # Smoke seeds deliberately excluded from full study; short test only.
        with patch.object(f,'HORIZON',2):
            a=f.run_world((f.design()[0],77));b=f.run_world((f.design()[0],77))
        self.assertEqual(a,b)
        self.assertEqual(a['actual_ticks'],2)
        self.assertEqual(a['stopped_reason'],'horizon_censored')
        self.assertEqual(len(a['history']),3)
        self.assertEqual(a['ledger']['balance'],0)
        self.assertEqual(a['observed']['mineral_ledger']['balance'],0)
    def test_empty_design_rejected(self):
        with self.assertRaises(RuntimeError):f.summarize([])
