"""Checks for the published-table risk-set and unique-chain benchmark."""
from fractions import Fraction
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from empirical.gujarat_risk_sets import replay

DIR = replay.HERE


class GujaratRiskSetsTest(unittest.TestCase):
    def setUp(self):
        self.table = json.loads(replay.TABLE.read_text())

    def test_exact_published_replay(self):
        self.assertEqual(replay.build(self.table),json.loads((DIR/"report.json").read_text()))

    def test_rounding_half_boundaries(self):
        self.assertNotIn(1,replay.rounded(2000,0))
        self.assertIn(1,replay.rounded(2000,1))
        self.assertNotIn(3,replay.rounded(2000,1))
        self.assertIn(2000,replay.rounded(2000,1000))

    def test_all_compatible_counts_reverse_both_denominators(self):
        data = replay.build(self.table)
        first, late = data["rounds"][0], data["rounds"][3]
        self.assertEqual(first["possible_action_counts"],38)
        self.assertEqual(first["punish_count"],[160,167])
        self.assertEqual(late["punish_count"],[23,23])
        self.assertGreater(Fraction(late["survivor_share"][0]),Fraction(first["survivor_share"][1]))
        self.assertLess(Fraction(late["original_share"][1]),Fraction(first["original_share"][0]))

    def test_shared_and_distinct_event_witnesses(self):
        rows = self.table["rounds"]
        choices = list(map(replay.action_counts,rows))
        self.assertEqual(replay.witness(rows,choices,False),160)
        self.assertEqual(replay.witness(rows,choices,True),279)

    def test_reject_inconsistent_round_flow_and_pdf_pin(self):
        with self.assertRaises(ValueError):
            replay.action_counts(dict(n=127,tenths=[213,55,181,551],next=58))
        self.table["rounds"][0]["next"] -= 1
        with self.assertRaises(ValueError):
            replay.build(self.table)
        with tempfile.TemporaryDirectory() as d:
            bogus = Path(d)/"article.pdf"
            bogus.write_bytes(b"not the article")
            with self.assertRaisesRegex(ValueError,"checksum"):
                replay.read_pdf(bogus,self.table)

    def test_exact_author_pdf_if_available(self):
        article = DIR.parent.parent.parent/"author-table.pdf"
        if not article.is_file() or shutil.which("pdftotext") is None:
            self.skipTest("supply the pinned author-table.pdf beside the checkout")
        replay.read_pdf(article,self.table)
