"""Replay the one retained panel; do not construct or rerun any world."""
import gzip
from hashlib import sha256
from pathlib import Path
import unittest

from validation.regime_destination_admission_prospective import score


HERE = Path(score.__file__).parent
TRACE_SHA = "42a3819f284efbc9563a9135f9766ead55b29abde468d326fc51334042266caa"
REPORT_SHA = "27d0d75a25069ed0cac4d7e9eea6ed97e1ca3f30939f47ab649df5e6cb0eea08"
RUNNER_SHA = "55f3f8d47d97f8e51490f904079d68cd617cc6ae5e80732e69c8ec60a6e819f4"
SCORER_SHA = "4cba048b511226d89cb70a266c0c13f534bc33f6e65e8d25b1a3151e42fe74f0"


class DestinationAdmissionResultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        trace = (HERE / "execution_trace.json.gz").read_bytes()
        cls.raw_report = (HERE / "score_report.json.gz").read_bytes()
        cls.archive_sha = sha256(trace).hexdigest()
        cls.report = score.score_trace(trace, RUNNER_SHA, SCORER_SHA)

    def test_pinned_execution_receipts_and_complete_score(self):
        self.assertEqual(self.archive_sha, TRACE_SHA)
        self.assertEqual(sha256(self.raw_report).hexdigest(), REPORT_SHA)
        self.assertEqual(sha256((HERE / "execute.py").read_bytes()).hexdigest(), RUNNER_SHA)
        self.assertEqual(sha256((HERE / "score.py").read_bytes()).hexdigest(), SCORER_SHA)
        self.assertEqual(gzip.decompress(self.raw_report), score.base._pretty(self.report))
        self.assertEqual(self.report["validated_cells"], 384)
        self.assertEqual(self.report["negative_control"]["exit_off_uniform_to_rotation_pairs"], 144)
        worlds = self.report["by_ecology_seed_block"]
        self.assertEqual(len(worlds), 8)
        for scope, n in [(self.report["pooled"], 480),
                         *((x, 240) for x in self.report["by_ecology"].values()),
                         *((x, 60) for x in worlds)]:
            self.assertEqual(scope["opening_founders_per_regime_per_vector_exit_arm"], n)
            self.assertEqual(len(scope["absolute_arms"]), 8)

    def test_exact_pooled_effects_and_mover_partitions(self):
        pooled = self.report["pooled"]
        for role, exact in (("resident_vote", "-13/720"), ("hereditary", "-31/1440")):
            primary = pooled["per_comparator"][role][score.PRIMARY]
            self.assertEqual(primary["mean_rotations_minus_uniform"]["exact"], exact)
            self.assertTrue(all(row["effect"]["sign"] == "positive"
                                for row in primary["neo_minus_comparator_exit_effect_by_vector"]))
        roles = ("neo_monarchy", "resident_vote", "hereditary")
        away_counts = [(150, 132, 126), (137, 127, 126), (145, 138, 134), (147, 136, 128)]
        for arm, expected in zip(pooled["absolute_arms"][1::2], away_counts, strict=True):
            outcomes = arm["founder_totals_by_opening_regime"]
            self.assertEqual(tuple(outcomes[r][score.PRIMARY] for r in roles), expected)
            for row in outcomes.values():
                self.assertEqual(row["distinct_founder_movers"],
                                 sum(row[m] for m in (score.PRIMARY, "moved_alive_home", "moved_dead")))
