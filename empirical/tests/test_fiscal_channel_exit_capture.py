"""Native-hook controls at a different seed and population; no planned arms."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from validation.fiscal_channel_exit_prospective import capture as c, execute as e
from validation.fiscal_channel_exit_prospective.protocol import REGIMES

KEY = ("abundant", 1701, REGIMES)
CFG = c.IntegratedConfig(**dict(
    c.SETTINGS, environment=KEY[0], founders_per_group=4, group_capacity=18, horizon=4,
    conflict_enabled=False, resistance_enabled=False, reproductive_enabled=True,
    endogenous_enforcement=False, exit_enabled=False))


class FundedHookControl(c.CaptureWorld):
    """Test-only conserved opening and fixed scores, not evidence or planned state."""

    def _migration_phase(self):
        if self.tick == 4:
            for site in range(3):
                bank = self.societies[site]
                amount = max(0, 20 - bank["bank"])
                bank["bank"] += amount
                self.groups[site]["biomass"] -= amount
                for p in self.living(group=site):
                    amount = max(0, 8 - p.food)
                    p.food += amount
                    self.groups[site]["biomass"] -= amount
            self.check()
        return super()._migration_phase()

    def migration_score(self, site, category):
        return {"score": Fraction(site == 1)}


class CaptureTest(unittest.TestCase):
    def test_real_native_hook_and_closed_baseline_invariance(self):
        emitted = []
        capture = c.CaptureWorld(base_key=KEY, config=CFG, emit=lambda k, row: emitted.append((k, row)))
        plain = c.IntegratedSocietyWorld(seed=KEY[1], config=CFG, regimes=KEY[2])
        for tick in range(1, 5):
            plain.step()
            capture.step()
            self.assertEqual(capture.report(), plain.report())
            self.assertEqual(c._rng_states(capture), c._rng_states(plain))
            self.assertEqual(len(emitted), 0 if tick < 4 else 25)
        self.assertTrue(capture.capture_complete)
        self.assertEqual(emitted[0][0], "opening")
        self.assertEqual(len({r["opening_sha256"] for _, r in emitted[1:]}), 1)
        for _, arm in emitted[1:]:
            self.assertEqual(arm["closing_rng_sha256"], emitted[0][1]["opening_rng_sha256"])
            self.assertEqual(arm["observation_sha256"], emitted[0][1]["observation_sha256"])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            capture._migration_phase()

    def test_intentionally_funded_native_commit_and_transfer_capture(self):
        emitted = []
        world = FundedHookControl(base_key=KEY, config=CFG, emit=lambda k, row: emitted.append((k, row)))
        for _ in range(4):
            world.step()
        opening = emitted[0][1]
        arms = {row["key"][3:]: row for _, row in emitted[1:]}
        off = arms[0, False, True, False]
        on = arms[0, False, True, True]
        self.assertEqual(off["journal"], on["journal"])
        self.assertEqual([r["paid"] for r in on["requests"]], [2, 0])
        self.assertEqual(on["closing_banks"][0], opening["banks"][0] - 2)
        self.assertGreater(on["transport_food"], 0)
        self.assertEqual(off["transport_food"], 0)
        moves = [r for r in on["native_events"] if r["event"] == "migration_committed"]
        self.assertTrue(any(r["origin"] == 0 and r["destination"] == 1 for r in moves))
        self.assertEqual(sum(r["food_cost"] for r in moves), on["transport_food"])

    def test_readonly_cli_and_missing_activation_never_import_capture(self):
        module = e.__name__
        result = subprocess.run([sys.executable, "-m", module, "--check"], cwd=e.ROOT,
                                capture_output=True, text=True, check=True)
        self.assertIs(json.loads(result.stdout)["activation_file_present"], e.ACTIVATION.is_file())
        with TemporaryDirectory() as temp, patch.object(e, "ACTIVATION", Path(temp) / "missing.json"), \
                patch.object(e, "_claim", side_effect=AssertionError("should not claim")):
            with self.assertRaisesRegex(ValueError, "no published activation"):
                e.execute("1" * 40)

    def test_activation_rejects_non_main_and_unreviewed_hashes(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            activation = root / "activation.json"
            sha = "a" * 40
            parent = "b" * 40
            manifest = dict(schema=e.SCHEMA, design_sha256=e.DESIGN_SHA, reviewed_commit=parent,
                            independent_review="fixture receipt", sha256={}, durable_parent=temp)
            activation.write_text(json.dumps(manifest))
            with patch.object(e, "ACTIVATION", activation), patch.object(e, "ROOT", root):
                with patch.object(e, "_git", side_effect=[sha, "", "c" * 40 + "\trefs/heads/main"]):
                    with self.assertRaisesRegex(ValueError, "public main"):
                        e._verify_activation(sha)
                exact_main = sha + "\trefs/heads/main"
                with patch.object(e, "_git", side_effect=[sha, "", exact_main, parent, "M\tcontrol.py"]):
                    with self.assertRaisesRegex(ValueError, "only add the manifest"):
                        e._verify_activation(sha)
                with patch.object(e, "_git", side_effect=[sha, "", exact_main, parent, "A\tactivation.json"]):
                    with self.assertRaisesRegex(ValueError, "hash changed"):
                        e._verify_activation(sha)

    def test_failed_scoring_keeps_one_shot_evidence(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            def simulated_failure(_design, record):
                record("opening", {"manufactured": True})
                return {"manufactured": True}
            with patch.object(e, "_verify_activation", return_value=({"fixture": True}, root)), \
                    patch.object(c, "_produce", side_effect=simulated_failure) as produce, \
                    patch.object(e, "score_trace", side_effect=ValueError("bad receipt")):
                with self.assertRaisesRegex(ValueError, "bad receipt"):
                    e.execute("a" * 40)
                with self.assertRaises(FileExistsError):
                    e.execute("a" * 40)
                produce.assert_called_once()
            run, = root.iterdir()
            self.assertEqual({p.name for p in run.iterdir()}, {"STARTED.json", "captured.jsonl", "trace.json"})

    def test_one_shot_marker_and_non_replacement_on_write_failure(self):
        with TemporaryDirectory() as temp:
            parent = Path(temp)
            path = e._claim(parent, {"receipt": "fixture"}, "1" * 40)
            first = (path / "STARTED.json").read_bytes()
            with self.assertRaises(FileExistsError):
                e._claim(parent, {"receipt": "replacement"}, "2" * 40)
            self.assertEqual((path / "STARTED.json").read_bytes(), first)
            second = parent / "fresh"
            second.mkdir()
            with patch.object(e, "_exclusive", side_effect=OSError("interruption")):
                with self.assertRaisesRegex(OSError, "interruption"):
                    e._claim(second, {}, "1" * 40)
            with self.assertRaises(FileExistsError):
                e._claim(second, {}, "1" * 40)


if __name__ == "__main__":
    unittest.main()
