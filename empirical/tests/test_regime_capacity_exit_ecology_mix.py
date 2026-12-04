from fractions import Fraction as F
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from validation.regime_capacity_exit_prospective import ecology_mix as mix


class EcologyMixTests(unittest.TestCase):
    def test_pinned_replay(self):
        expected = mix.SOURCE.with_name("ecology_mix_report.json").read_bytes()
        self.assertEqual((json.dumps(mix.replay(), indent=2, sort_keys=True) + "\n").encode(),
                         expected)

    def test_reject_unpinned_donor(self):
        with TemporaryDirectory() as directory:
            damaged = Path(directory) / "source"
            damaged.write_bytes(mix.SOURCE.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                mix.replay(damaged)

    def test_crossovers_and_joint_feasibility(self):
        regions = mix.replay()["regions"]
        self.assertEqual([r["bounds"][0] for r in regions if r["kind"] == "point"],
                         ["0", "13/29", "12/17", "5/6", "1"])
        self.assertFalse(any(r["all_strictly_positive"] for r in regions))
        self.assertEqual([r["bounds"] for r in regions if r["all_weakly_nonnegative"]],
                         [["1", "1"]])
        self.assertEqual(regions[-1]["zero"], ["resident_vote/founder_survivors"])

    def test_constant_ties_and_shared_decreasing_crossing(self):
        pairs = {"tie": (F(0), F(0)), "down": (F(1), F(-1)), "up": (F(-1), F(1))}
        regions = mix._regions(pairs)
        self.assertEqual(len(regions), 5)
        self.assertEqual(regions[1]["positive"], ["down"])
        self.assertEqual(regions[2]["zero"], ["tie", "down", "up"])
        self.assertEqual(regions[3]["positive"], ["up"])

    def test_primary_level_and_absolute_change_sign_invariance(self):
        score = mix.replay()
        for comp, by_cap in score["primary_relative_exit_effect_per_cap"].items():
            for endpoints in by_cap.values():
                self.assertTrue(all((F(x) > 0 if comp == "resident_vote" else F(x) < 0)
                                    for x in endpoints))
        self.assertEqual(score["primary_neo_exit_on_wide_minus_narrow"], ["-1/240", "-23/120"])
