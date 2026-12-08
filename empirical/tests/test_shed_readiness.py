from collections import Counter
import json
from pathlib import Path
import unittest

from empirical.shed_readiness import report


class ShedReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=Path(__file__).resolve().parents[2]
        cls.pinned=cls.root/'empirical/shed_readiness/report.json'
        cls.data=json.loads(cls.pinned.read_bytes())

    def test_exact_official_source_replay(self):
        old,new=(self.root.parent/f'source/shed{year}.zip' for year in (2024,2025))
        if not old.is_file() or not new.is_file():
            self.skipTest('exact official SHED archive pair not installed')
        self.assertEqual(self.pinned.read_text(),report.encode(report.build(report.link(old,new))))

    def test_middle_band_is_ambiguous_only_at_400(self):
        self.assertEqual(report.classify(1,400),(0,1))
        self.assertEqual(report.classify(1,500),(0,))
        self.assertEqual(report.classify(2,500),(1,))

    def test_privacy_policy_suppresses_entire_frame(self):
        data=[(a,b,1,True,False) for a in range(3) for b in range(3) for _ in range(20)]
        self.assertEqual(report.describe(data[1:]),{'suppressed':True})
        self.assertEqual(set(report.describe(data)),{'n','thresholds'})

    def test_joint_transition_bounds_not_marginal_switch(self):
        v=Counter({(0,2):2,(2,0):2,(1,1):1,(2,2):5})
        a,b=[report.statistics(10,v,s) for s in (400,500)]
        self.assertEqual(b['net'],[0,0])
        self.assertEqual(b['switch'],[4000,4000])
        self.assertEqual(a['switch'],[4000,5000])
        self.assertEqual(a['both'],[5000,6000])
        self.assertEqual(a['unlinked_both'],[4000,8000])

    def test_routing_validation_for_labels_and_flags(self):
        with self.assertRaises(ValueError):
            report.band('$4,000 and over',report.OLD)
        with self.assertRaises(ValueError):
            report.imputed('2')

    def test_primary_and_sensitivity_markers(self):
        f=self.data['frames']
        self.assertEqual((self.data['panel_n'],f['same_form']['n']), (4419,2210))
        a=f['same_form']['thresholds']
        self.assertEqual(a['500']['switch'],[1249,1249])
        self.assertEqual(a['400']['net'],[-1204,1321])
        self.assertGreater(f['pooled_forms']['thresholds']['500']['net'][0],0)
        self.assertLess(f['same_form_no_imputation']['thresholds']['500']['net'][1],0)
