"""Check the published native receipt without running any world."""
from hashlib import sha256
from pathlib import Path
import unittest

from validation.regime_capacity_exit_prospective import execute, protocol


class CapacityExitRetainedReceiptTests(unittest.TestCase):
    def test_exact_archive_replay(self):
        source = Path(execute.__file__).parent
        trace = (source / "execution_trace.json.gz").read_bytes()
        self.assertEqual(
            sha256(trace).hexdigest(),
            "00b912e057cb7c3b963f88922eb9f22b6b33e1fbe27d042119552d0f873fc2b2",
        )
        score = execute.score_trace(trace)
        self.assertEqual(protocol._pretty(score), (source / "execution_score.json").read_bytes())
        self.assertEqual(score["frozen_score"]["validated_cells"], 192)
