import copy
from fractions import Fraction
from hashlib import sha256
import itertools
import json
import subprocess
import sys
import unittest

from validation.regime_deprivation_robustness.assay import SOURCE, blocks, build, crossing, envelope


class DeprivationRobustnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = SOURCE.read_bytes()
        cls.parent = json.loads(raw)
        cls.digest = sha256(raw).hexdigest()
        cls.result = build(cls.parent, cls.digest)["comparisons"]

    def test_byte_replay_and_source_digest(self):
        path = SOURCE.parent.parent / "regime_deprivation_robustness" / "report.json"
        expected = path.read_bytes()
        self.assertEqual(json.loads(expected)["parent_report_sha256"], self.digest)
        self.assertEqual(subprocess.check_output(
            [sys.executable, "-m", "validation.regime_deprivation_robustness.assay"]), expected)

    def test_full_panel_comparators_are_separate(self):
        self.assertEqual(self.result["resident_vote"]["full_weight_square"], {
            "minimum": "-11/120", "maximum": "-1/16", "classification": "strictly_less_harm",
        })
        self.assertEqual(self.result["hereditary"]["full_weight_square"], {
            "minimum": "-1/16", "maximum": "7/120", "classification": "direction_depends_on_weights",
        })

    def test_exact_hereditary_ties(self):
        ties = self.result["hereditary"]["ties_at_selected_constrained_weights"]
        self.assertEqual([ties[p]["unique_death_weight_tie"] for p in ("0", "1/2", "1")],
                         ["1/4", "5/11", "14/29"])

    def test_seed_omissions_and_worst_vote_case(self):
        vote, hereditary = (self.result[r]["paired_seed_block_deletions"]
                            for r in ("resident_vote", "hereditary"))
        expected = set(itertools.product(range(880, 884), repeat=2))
        for rows, label in ((vote, "strictly_less_harm"),
                            (hereditary, "direction_depends_on_weights")):
            self.assertEqual(len(rows), 16)
            self.assertEqual({(r["omitted_abundant_seed"], r["omitted_constrained_seed"])
                              for r in rows}, expected)
            self.assertEqual({r["classification"] for r in rows}, {label})
        self.assertEqual(max(Fraction(r["maximum"]) for r in vote), Fraction(-1, 45))

    def test_boundary_ties_not_counted_as_strict(self):
        for corners, boundary, label in (
            (((0, 1), (0, 1)), "1", "weakly_more_harm"),
            (((-1, 0), (-1, 0)), "0", "weakly_less_harm"),
        ):
            self.assertEqual(crossing(corners, Fraction(1, 2))["unique_death_weight_tie"], boundary)
            self.assertEqual(envelope(corners)["classification"], label)
        self.assertTrue(crossing(((0, 0), (0, 0)), Fraction(1, 2))["all_death_weights_tie"])
        self.assertIsNone(crossing(((1, 1), (1, 1)), Fraction(1, 2))["unique_death_weight_tie"])

    def test_missing_duplicate_or_invalid_parent_rejected(self):
        for change in ("missing", "duplicate", "bad_count", "wrong_status"):
            with self.subTest(change=change):
                source = copy.deepcopy(self.parent)
                if change == "missing":
                    source["pairs"].pop()
                elif change == "duplicate":
                    source["pairs"].append(source["pairs"][0])
                elif change == "bad_count":
                    source["pairs"][0]["matrix_by_origin"]["neo_monarchy"][0][0] = -1
                else:
                    source["status_order"].reverse()
                with self.assertRaises(ValueError):
                    blocks(source)


if __name__ == "__main__":
    unittest.main()
