from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.succession.retention import RetentionOffer
from validation.succession_retention.assay import evaluate


class SuccessionRetentionTests(unittest.TestCase):
    def test_engine_conditioned_fixture_and_reverse(self):
        report = evaluate()
        expected = Path(__file__).resolve().parents[2] / "validation/succession_retention/report.json"
        self.assertEqual(json.loads(json.dumps(report, default=str)), json.loads(expected.read_text()))
        self.assertEqual(report["conditional_engine_choices"], {"original":6,"priority":23})
        rows = report["scenarios"]
        self.assertTrue(rows["flips"]["choices"]["priority"]["stay"])
        self.assertFalse(rows["flips"]["choices"]["original"]["stay"])
        self.assertFalse(rows["office_is_a_burden"]["choices"]["priority"]["stay"])
        self.assertTrue(rows["office_is_a_burden"]["choices"]["original"]["stay"])

    def test_probability_and_tie_guard(self):
        with self.assertRaises(ValueError):
            RetentionOffer(F(5,4),2,3,4)
        self.assertTrue(RetentionOffer(F(1,4),2,3,4).stay(True))
        with self.assertRaises(ValueError):
            RetentionOffer(F(1,4),2,3,4).stay(1)
