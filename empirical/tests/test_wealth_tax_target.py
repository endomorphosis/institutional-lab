from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from empirical.policy_exit.wealth_tax_target import (
    BRIDGES, POINT, REPORTED_SE, TARGET, assess, evaluate, synthetic_scale_example, verify_source,
)

COMPARE = 'compare_annual_outflow_coefficient'


class WealthTaxTargetTests(unittest.TestCase):
    def test_disallowed_use_not_rescued_by_exact_signature(self):
        for p in ('universal_exit_probability','resident_stock_elasticity','owner_loss',
                  'owner_discipline','feasible_exit','gross_revenue'):
            r=assess(TARGET,purpose=p,candidate_kind='study_comparison',coefficient=POINT)
            self.assertEqual(r['status'],'refuse')
            self.assertIsNone(r['candidate_minus_printed_point'])
            self.assertTrue(r['unsupported_purpose'])

    def test_dimension_mismatch(self):
        r=assess(replace(TARGET,outcome='resident stock',risk_set='movers',horizon='five years'),
                 purpose=COMPARE,candidate_kind='study_comparison')
        self.assertEqual(set(r['dimension_mismatches']),{'outcome','risk_set','horizon'})
        self.assertEqual(r['status'],'refuse')

    def test_simulation_needs_explicit_bridges(self):
        r=assess(TARGET,purpose=COMPARE,candidate_kind='simulation',coefficient=POINT)
        self.assertEqual(r['missing_simulation_bridges'],list(BRIDGES))
        self.assertEqual(r['status'],'refuse')
        m={field:'synthetic mapping for '+field for field in BRIDGES}
        r=assess(TARGET,purpose=COMPARE,candidate_kind='simulation',mappings=m,coefficient=F(-1,5))
        self.assertEqual(r['status'],'conditional_comparison_only')
        self.assertEqual(r['candidate_minus_printed_point'],dict(numerator=-4,denominator=125))
        for outcome in ('universal_exit_probability','institutional_feasibility','owner_loss','owner_discipline'):
            self.assertIsNone(r[outcome])
        m[BRIDGES[0]]=' '
        self.assertEqual(assess(TARGET,purpose=COMPARE,candidate_kind='simulation',mappings=m)['status'],'refuse')

    def test_same_slope_different_levels(self):
        ex=synthetic_scale_example()['alternatives']
        self.assertNotEqual(ex[0]['treated_before'],ex[1]['treated_before'])
        self.assertNotEqual(ex[0]['treated_after'],ex[1]['treated_after'])
        for a in ex:
            c=a['toy_wald_coefficient']
            self.assertEqual(F(c['numerator'],c['denominator']),POINT)

    def test_verify_bytes_and_retained_report(self):
        root=Path(__file__).resolve().parents[2]
        expected=json.loads((root/'validation/wealth_tax_exit_target/report.json').read_text())
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'mock.pdf'
            material=b'mock pinned source'
            path.write_bytes(material)
            with self.assertRaisesRegex(ValueError,'source PDF differs'):
                verify_source(path)
            with patch('empirical.policy_exit.wealth_tax_target.DIGEST',sha256(material).hexdigest()), \
                 patch('empirical.policy_exit.wealth_tax_target.BYTES',len(material)):
                self.assertEqual(verify_source(path)['bytes'],len(material))
                path.write_bytes(b'x'+material[1:])
                with self.assertRaisesRegex(ValueError,'source PDF differs'):
                    verify_source(path)
            with patch('empirical.policy_exit.wealth_tax_target.verify_source',return_value=expected['source']):
                self.assertEqual(json.loads(json.dumps(evaluate(path))),expected)
        self.assertEqual(REPORTED_SE,F(53,1000))
