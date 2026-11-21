import json
from pathlib import Path
import unittest

from validation.succession_open_age_match.assay import summarize
from validation.succession_open_age_match.independent_review import check


class SuccessionOpenAgeMatchTests(unittest.TestCase):
    def test_receipt_common_support_and_fixed_follow_up(self):
        root = Path(__file__).resolve().parents[2] / "validation"
        current, old = [json.loads((root / folder / "report.json").read_text()) for folder in
                        ("succession_open_age_match", "succession_tenure_exposure")]
        check(current, old)
        self.assertEqual(current, summarize(current["rows"]))

    def test_empty_matches_do_not_enable_substitution(self):
        rows = [dict(seed=s, alternatives=[], branch=None) for s in range(100, 116)]
        self.assertEqual(summarize(rows)["supported"], [])
        self.assertEqual(summarize(rows)["unsupported"], 16)
