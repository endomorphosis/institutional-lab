import json
from pathlib import Path
import unittest

from validation.succession_match_bounds.assay import contrast_bounds, summarize
from validation.succession_match_bounds.independent_review import check


class SuccessionMatchBoundsTests(unittest.TestCase):
    def test_binary_completion_and_replay_receipt(self):
        v = Path(__file__).resolve().parents[2] / "validation"
        r, old = [json.loads((v / f / "report.json").read_text()) for f in
                  ("succession_match_bounds", "succession_open_age_match")]
        check(r, old)
        self.assertEqual(summarize(r["rows"]), r)

    def test_counts_and_complete_support(self):
        self.assertEqual(contrast_bounds(5, 2, 0), [3, 3])
        self.assertEqual(contrast_bounds(0, 1, 2), [-3, -1])
        for bad in ((-1, 0, 1), (True, 0, 1), (0, 1.5, 0)):
            with self.assertRaises(ValueError):
                contrast_bounds(*bad)
