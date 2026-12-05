import unittest
from fractions import Fraction

from validation.regime_admission_exit_prospective import founder_paths as paths, score


class AdmissionFounderPathsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (paths.HERE / "execution_trace.json.gz").read_bytes()
        cls.result = paths.assess(cls.raw)

    def test_pinned_receipt(self):
        self.assertEqual(score.base._pretty(self.result), (paths.HERE / "founder_paths.json").read_bytes())
        self.assertEqual(self.result["validated_cells"], 192)
        self.assertEqual(self.result["exit_off_matched_pairs"], 48)

    def test_destinations_decompose_distinct_movers(self):
        scopes = [self.result["pooled"], *self.result["by_ecology"].values()]
        for scope in scopes:
            for row in scope["by_comparator"].values():
                counts = row["change_in_counts"]
                self.assertEqual(counts["distinct_founder_movers"], sum(counts[k] for k in paths.PARTS))
                for key, value in row["change_per_opening_founder"].items():
                    self.assertEqual(Fraction(value), Fraction(counts[key], scope["founders_per_regime_ceiling_exit_arm"]))
        pooled = self.result["pooled"]["by_comparator"]
        contrast_keys = ("distinct_founder_movers", *paths.PARTS)
        self.assertEqual([pooled["resident_vote"]["change_in_counts"][k] for k in contrast_keys], [10, 5, -1, 6])
        self.assertEqual([pooled["hereditary"]["change_in_counts"][k] for k in contrast_keys], [7, 9, 0, -2])
        abundant_vote = self.result["by_ecology"]["abundant"]["by_comparator"]["resident_vote"]["change_in_counts"]
        self.assertEqual((abundant_vote["distinct_founder_movers"], abundant_vote["moved_alive_away"]), (3, 0))

    def test_exit_off_has_no_movements(self):
        for arm in self.result["pooled"]["arms"]:
            if not arm["exit_enabled"]:
                self.assertEqual(arm["nonfounder_crossings"], 0)
                for c in arm["by_opening_regime"].values():
                    self.assertEqual(c["founder_crossings"], 0)
                    self.assertEqual(c["alive_never_moved"] + c["dead_never_moved"], c["founders"])

    def test_archive_bytes_are_strictly_pinned(self):
        with self.assertRaisesRegex(ValueError, "exact retained"):
            paths.assess(self.raw + b"\0")

    def test_crossing_path_tracks_return_but_rejects_wrong_origin(self):
        arm = {"ticks": [
            ["22", "11", [[score.COMMIT, 0, 1, [4, 7, 88], 1]], 1],
            ["11", "10", [[score.COMMIT, 1, 0, [4], 1]], 1],
        ]}
        ref = {"origins": [{"founders": 2, "distinct_founder_movers": 2, "founder_survivors": 1}],
               "world_movement": {"person_crossings": 4}}
        (c,), other = paths._world_paths(arm, {4: 0, 7: 0}, ref)
        self.assertEqual((c["moved_alive_home"], c["moved_dead"], c["ever_returned_home"],
                          c["founder_crossings_beyond_first"], other), (1, 1, 1, 1, 1))
        arm["ticks"][1][2][0][1] = 2
        with self.assertRaisesRegex(ValueError, "breaks journal continuity"):
            paths._world_paths(arm, {4: 0, 7: 0}, ref)
