import json
from pathlib import Path
import unittest

from empirical.policy_exit.wealth_tax_timing_assay import evaluate, scenario


class TimingAssayTest(unittest.TestCase):
    def test_receipt(self):
        root = Path(__file__).resolve().parents[2]
        report = root / 'validation/wealth_tax_timing_assay/report.json'
        self.assertEqual(report.read_text(), json.dumps(evaluate(), indent=2, sort_keys=True) + '\n')

    def test_reconstructs_flows_and_receipts_without_allocator_or_discounts(self):
        result = evaluate()
        early, late = (result['scenarios'][phase] for phase in ('early', 'late'))
        self.assertEqual(early['final_sites'], late['final_sites'])
        for row, phase, losses, net in ((early, 1, [4, 2], -3), (late, 2, [0, 2], 1)):
            self.assertEqual(row['gross_annual_outflow'], ['sensitive1'])
            self.assertEqual([len(record['moves']) for record in row['ledger']],
                             [int(t == phase) for t in (1, 2)])
            self.assertEqual([x['discounted_loss'] for x in row['receipts']],
                             [dict(numerator=n, denominator=1) for n in losses])
            self.assertEqual(row['origin_discounted_receipt_loss'],
                             dict(numerator=sum(losses), denominator=1))
            self.assertEqual(row['extraction_minus_restraint'], dict(numerator=net, denominator=1))
            self.assertEqual(row['weak_restraint'], net <= 0)

    def test_phase_validation(self):
        for phase in (None, True, 1.0, 0, 3):
            with self.assertRaises(ValueError):
                scenario(phase)
