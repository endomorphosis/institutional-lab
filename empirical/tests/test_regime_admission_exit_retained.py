"""Replay the retained scientific panel without launching worlds."""

from pathlib import Path
import unittest

from validation.regime_admission_exit_prospective import score


class AdmissionExitRetainedTest(unittest.TestCase):
    def test_exact_retained_archive_score_and_runner_digest(self):
        folder = Path(score.__file__).resolve().parent
        raw = (folder / "execution_trace.json.gz").read_bytes()
        sha = "be8f2dedd739e8648e6cc0ece37dfd4a0548a941d99a4ca6468c881fc7e9598e"
        replay = score.score_trace(raw, expected_runner_sha256=sha)
        self.assertEqual(score.base._pretty(replay), (folder / "execution_score.json").read_bytes())
        self.assertEqual(replay["negative_control"]["exit_off_matched_ceiling_pairs"], 48)
