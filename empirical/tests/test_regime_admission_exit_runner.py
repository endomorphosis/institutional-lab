"""Runner software controls; never construct an engine world here."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from validation.regime_admission_exit_prospective import execute, protocol


class AdmissionExitRunnerTest(unittest.TestCase):
    def test_journal_retains_separate_reasons_order_and_evidence(self):
        event = dict(tick=1, origin=0, destination=1, household=[4], accepted=False)
        rows = execute._journal([
            dict(event, event="migration_rejected", reason="admission:policy_capacity",
                 admission=dict(occupied=32, incoming=1, physical_capacity=36, admission_ceiling=32)),
            dict(event, event="migration_rejected", reason="no_strict_advantage"),
            dict(event, event="migration_rejected", reason="admission:capacity"),
            dict(event, event="migration_committed", accepted=True, destination=2, food_cost=1),
        ], 1)
        self.assertEqual(rows, [
            ["admission:policy_capacity", 0, 1, [4], [32, 1, 36, 32]],
            ["admission:capacity", 0, 1, [4], None],
            ["migration_committed", 0, 2, [4], 1],
        ])
        with self.assertRaisesRegex(ValueError, "tick or status"):
            execute._journal([dict(event, event="migration_committed", food_cost=1)], 1)

    def test_collection_calls_each_declared_key_once_and_checks_openings(self):
        design = protocol.load_design()
        called = []

        def fake(_, key):
            called.append(key)
            return "a" * 64, [[0, 0]], {"fake": True}

        trace = execute._collect(design, "b" * 64, fake)
        self.assertEqual(called, list(protocol.world_keys(design)))
        self.assertEqual([len(block["arms"]) for block in trace["blocks"]], [24] * 8)

        def diverge(_, key):
            return str(key[-1]), [[0, 0]], {}

        with self.assertRaisesRegex(ValueError, "mismatched normalized opening"):
            execute._collect(design, "b" * 64, diverge)

    def test_wrong_hash_and_failed_run_lock_block_engine(self):
        actual = sha256(Path(execute.__file__).read_bytes()).hexdigest()
        scorer = sha256(Path(execute.score.__file__).read_bytes()).hexdigest()
        with TemporaryDirectory() as path, patch.object(execute, "_collect") as collect:
            folder = Path(path)
            with patch.object(execute, "HERE", folder), patch.object(
                execute, "TARGET", folder / "execution_trace.json.gz"
            ):
                with self.assertRaisesRegex(ValueError, "reviewed runner"):
                    execute.run_once("0" * 64, scorer)
                collect.assert_not_called()
                collect.side_effect = RuntimeError("mock stopped")
                with self.assertRaisesRegex(RuntimeError, "mock stopped"):
                    execute.run_once(actual, scorer)
                self.assertTrue((folder / "execution.runlock").exists())
                with self.assertRaises(FileExistsError):
                    execute.run_once(actual, scorer)
                collect.assert_called_once()
