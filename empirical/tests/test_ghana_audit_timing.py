from fractions import Fraction
import json
from pathlib import Path
import unittest

from empirical.ghana_audit_timing import replay


class GhanaAuditTimingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pinned = json.loads(Path(replay.__file__).with_name("report.json").read_text())

    def test_published_rounded_list_estimates(self):
        for wave, expected in zip(replay.WAVES, ((.4394, .5989), (.2100, .1989), (.3886, .1923))):
            for arm, target in zip(replay.ARMS, expected):
                row = self.pinned["waves"][wave][arm]
                m = [Fraction(row[key]["sum"], row[key]["n"]) for key in ("list0", "list1")]
                self.assertEqual(Fraction(row["estimate"]), m[1] - m[0])
                self.assertEqual(round(float(m[1] - m[0]), 4), target)

    def test_exact_contrasts_and_units(self):
        wave = self.pinned["waves"]
        gaps = [
            Fraction(wave[w]["gas"]["estimate"]) - Fraction(wave[w]["control"]["estimate"])
            for w in replay.WAVES
        ]
        early, late, overall, comparison = replay.contrasts(gaps)
        self.assertEqual(early + late, overall)
        self.assertEqual(early - late, comparison)
        self.assertEqual(overall, Fraction(-149351897491, 419809104000))
        observed = self.pinned["difference_in_differences"]
        for key, value in zip(replay.CONTRASTS, (early, late, overall, comparison)):
            self.assertEqual(Fraction(observed[key]["exact"]), value)
            self.assertEqual(observed[key]["percentage_points"], round(float(value) * 100, 8))

    def test_control_is_not_a_constant_offset(self):
        wave = self.pinned["waves"]
        control = [Fraction(wave[w]["control"]["estimate"]) for w in replay.WAVES]
        gas = [Fraction(wave[w]["gas"]["estimate"]) for w in replay.WAVES]
        self.assertLess(control[1], control[0])
        self.assertGreater(control[2], control[1])
        self.assertLess(gas[1] - gas[0], Fraction(-39, 100))
        self.assertLess(abs(gas[2] - gas[1]), Fraction(1, 100))
        self.assertGreater(abs(replay.contrasts([g - c for c, g in zip(control, gas)])[1]),
                           Fraction(18, 100))

    def test_paired_resampling_preserves_exact_invariance(self):
        # Repeated waves with identical triplet compositions give identically
        # zero contrasts only when the same clusters are drawn together.
        clusters = tuple(((1, 1), (1, 1), (1, 1), (1, i % 2)) for i in replay.TRIPLETS)
        history = (clusters,) * 3
        point = (Fraction(0),) * 4
        paired = replay.bootstrap(history, point, paired=True, draws=100)
        unpaired = replay.bootstrap(history, point, paired=False, draws=100)
        self.assertEqual(paired["baseline_to_endline"]["se"], 0)
        self.assertGreater(unpaired["baseline_to_endline"]["se"], 0)
        self.assertEqual(unpaired, replay.bootstrap(history, point, paired=False, draws=100))

    def test_duplicate_triplets_contribute_multiplicity(self):
        first = ((2, 7), (3, 12), (1, 3), (2, 8))
        second = ((1, 2), (2, 6), (3, 6), (3, 12))
        self.assertEqual(replay.totals([first, second], (0, 0, 1)),
                         ((5, 16), (8, 30), (5, 12), (7, 28)))

    def test_wrong_source_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "export SHA-256"):
            replay.load_export(b"not the replication data")

    def test_archived_intervals_do_not_establish_relative_timing(self):
        boot = self.pinned["bootstrap"]
        for design in ("independent_wave_samples", "same_triplet_sample_all_waves"):
            self.assertEqual(set(boot[design]), set(replay.CONTRASTS))
            for key, inference in boot[design].items():
                interval = inference["normal_95_interval"]
                self.assertLess(interval[0], 0)
                self.assertGreater(interval[1], 0)
                point = self.pinned["difference_in_differences"][key]["percentage_points"] / 100
                self.assertAlmostEqual(sum(interval) / 2, point, places=7)


if __name__ == "__main__":
    unittest.main()
