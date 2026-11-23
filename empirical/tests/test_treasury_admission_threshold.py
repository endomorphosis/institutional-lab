import json
from pathlib import Path
import unittest

from validation.treasury_exit_readiness.threshold_audit import evaluate, probe


class TreasuryAdmissionThresholdTests(unittest.TestCase):
    def test_fixed_threshold_and_quote_boundary(self):
        counts = probe(1, 'abundant', ticks=12)
        self.assertGreater(counts['opening_site_flips'], 0)
        self.assertGreater(counts['matched_route_flips'], 0)
        self.assertGreater(counts['commits'], 0)
        self.assertEqual(counts['deficit_covered'] + counts['paid_above_buffer'], counts['paid'])

    def test_full_trace_reproduction(self):
        path = Path(__file__).resolve().parents[2] / 'validation/treasury_exit_readiness/threshold_report.json'
        report = evaluate()
        self.assertEqual(report, json.loads(path.read_text()))
        self.assertEqual(report['counts']['matched_route_flips'], 23)


if __name__ == '__main__':
    unittest.main()
