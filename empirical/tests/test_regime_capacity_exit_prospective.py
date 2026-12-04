from copy import deepcopy
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.regime_capacity_exit_prospective import protocol

ROLES = ("neo_monarchy", "resident_vote", "hereditary")


def synthetic(contrast=True):
    """Fabricated, internally-consistent future shape, never a world execution."""
    design = json.loads(protocol.DESIGN.read_bytes())
    cells = []
    for env, seed, place, cap, gate in product(
            ("abundant", "constrained"), design["seeds"], permutations(ROLES), (32, 36), (False, True)):
        meals = dict.fromkeys(ROLES, 40 + (5 if env == "abundant" else 0))
        if gate and cap == 36 and contrast:
            meals = {r: meals[r] + delta for r, delta in zip(ROLES, (20, 40, 0), strict=True)}
        block_digest = sha256(f"{env}:{seed}".encode()).hexdigest()
        cells.append({
            "environment": env, "seed": seed, "placement": list(place),
            "group_capacity": cap, "exit_enabled": gate,
            "opening_sha256": block_digest,
            "opening_founders": [[i, i // 10] for i in range(30)],
            "closing_rng_sha256": "1" * 64, "native_trace_sha256": "2" * 64,
            "origins": [
                {"site": site, "founders": 10, "founder_survivors": 6,
                 "founder_meal_units": meals[role], "distinct_founder_movers": int(gate)}
                for site, role in enumerate(place)
            ],
            "world_movement": {
                "household_commits": int(gate), "person_crossings": 3 * gate,
                "transport_food_units": int(gate), "capacity_rejected_requests": int(gate and cap == 32),
            },
        })
    return dict(schema=protocol.RESULT, design_sha256=protocol.DESIGN_SHA256, cells=cells)


class CapacityExitProspectiveTest(unittest.TestCase):
    def test_preflight_seed_oracle_counts_no_engine_and_byte_replay(self):
        report = protocol.preflight()
        seeds = [int(sha256(f"institutional-lab/shared-capacity-exit/v1:{i}".encode())
                     .hexdigest()[:8], 16) for i in range(4)]
        self.assertEqual(seeds, [2016796655, 3989543499, 917851552, 2608293601])
        self.assertEqual(report["seeds"], seeds)
        self.assertEqual((report["planned_worlds"], report["planned_blocks"],
                          report["worlds_per_ecology_seed_block"]), (192, 8, 24))
        self.assertFalse(report["fixed_settings"]["conflict_enabled"])
        for prior in report["checked_reference_seeds"].values():
            self.assertFalse(set(seeds).intersection(prior))
        cmd = [sys.executable, "-m", "validation.regime_capacity_exit_prospective.protocol", "preflight"]
        view = subprocess.run(cmd, cwd=protocol.ROOT, check=True, capture_output=True).stdout
        self.assertEqual(view, protocol.PREFLIGHT.read_bytes())
        code = ("import sys; from validation.regime_capacity_exit_prospective.protocol import preflight; "
                "preflight(); assert not any(n.startswith('institutional_lab') for n in sys.modules)")
        subprocess.run([sys.executable, "-c", code], cwd=protocol.ROOT, check=True)

    def test_opening_projection_only_excludes_assigned_fields(self):
        initial = dict.fromkeys(protocol.OPENING_FIELDS, [])
        initial["config"] = {"group_capacity": 32, "exit_enabled": False, "conflict_enabled": False}
        initial["sites"] = [{"regime": r, "initial_regime": r, "food": i} for i, r in enumerate(ROLES)]
        changed = deepcopy(initial)
        changed["config"].update(group_capacity=36, exit_enabled=True)
        changed["sites"][0].update(regime="test", initial_regime="test")
        self.assertEqual(protocol.opening_digest(initial), protocol.opening_digest(changed))
        changed["sites"][0]["food"] = 8
        self.assertNotEqual(protocol.opening_digest(initial), protocol.opening_digest(changed))
        del changed["config"]["exit_enabled"]
        with self.assertRaisesRegex(ValueError, "assigned opening"):
            protocol.opening_digest(changed)

    def test_exact_signed_comparators_and_absolute_endpoint_totals(self):
        score = protocol.score(synthetic())
        self.assertEqual(score["validated_cells"], 192)
        self.assertEqual(score["pooled"]["opening_founders_per_origin_per_capacity_exit_arm"], 480)
        by_comp = score["pooled"]["per_comparator"]
        for role, exact, sign in (("resident_vote", "-2", "negative"), ("hereditary", "2", "positive")):
            result = by_comp[role]["primary_founder_meal_units"]
            self.assertEqual(result["capacity36_minus_capacity32"], {"exact": exact, "sign": sign})
            self.assertEqual(result["neo_minus_comparator_exit_effect_by_capacity"]["32"],
                             {"exact": "0", "sign": "tie"})
        self.assertEqual(by_comp["resident_vote"]["secondary"]["founder_survivors"]["capacity36_minus_capacity32"],
                         {"exact": "0", "sign": "tie"})
        for panel in score["by_ecology_seed_block"]:
            self.assertEqual(panel["opening_founders_per_origin_per_capacity_exit_arm"], 60)
        arm32 = next(a for a in score["pooled"]["absolute_arms"] if a["exit_enabled"] and a["group_capacity"] == 32)
        self.assertEqual(arm32["native_world_movement_totals"], {
            "household_commits": 48, "person_crossings": 144, "transport_food_units": 48,
            "capacity_rejected_requests": 48,
        })
        null = protocol.score(synthetic(False))
        for row in null["pooled"]["per_comparator"].values():
            self.assertEqual(row["primary_founder_meal_units"]["capacity36_minus_capacity32"],
                             {"exact": "0", "sign": "tie"})

    def test_score_cli_duplicate_json_rejected_and_no_output_overwrite(self):
        cmd = [sys.executable, "-m", "validation.regime_capacity_exit_prospective.protocol", "score"]
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp) / "synthetic.json"
            src.write_text(json.dumps(synthetic()))
            result = subprocess.run(cmd + [str(src)], cwd=protocol.ROOT, check=True, capture_output=True)
            self.assertEqual(json.loads(result.stdout), protocol.score(synthetic()))
            fail = subprocess.run(cmd + [str(src), "--output", str(src)], cwd=protocol.ROOT, capture_output=True)
            self.assertNotEqual(fail.returncode, 0)
            self.assertEqual(json.loads(src.read_bytes()), synthetic())
        for bad in (b'{"schema": 1, "schema": 2}', b'{"value": NaN}'):
            with self.assertRaises(ValueError):
                protocol.parse(bad)

    def test_rejects_missing_duplicate_wrong_key_and_opening_mismatch(self):
        examples = (
            (lambda r: r["cells"].pop(), "number of cells"),
            (lambda r: r["cells"].__setitem__(1, r["cells"][0]), "repeated cell key"),
            (lambda r: r["cells"][1].__setitem__("exit_enabled", 1), "wrong types"),
            (lambda r: r["cells"][1].__setitem__("opening_sha256", "f" * 64), "opening digest or roster"),
            (lambda r: r["cells"][1]["opening_founders"][-1].__setitem__(0, 31), "opening digest or roster"),
        )
        for mutate, error in examples:
            r = synthetic()
            mutate(r)
            with self.assertRaisesRegex(ValueError, error):
                protocol.score(r)

    def test_rejects_count_bounds_and_exit_off_log_including_rejections(self):
        bad_origin = (("founder_meal_units", 161), ("founder_survivors", 11), ("distinct_founder_movers", True))
        for key, value in bad_origin:
            r = synthetic()
            r["cells"][0]["origins"][0][key] = value
            with self.assertRaisesRegex(ValueError, "integer bounds"):
                protocol.score(r)
        for key in protocol.MOVEMENT:
            r = synthetic()
            r["cells"][0]["world_movement"][key] = 1
            with self.assertRaisesRegex(ValueError, "exit-off move"):
                protocol.score(r)
        r = synthetic()
        r["cells"][1]["world_movement"]["person_crossings"] = 2
        with self.assertRaisesRegex(ValueError, "movement accounting"):
            protocol.score(r)


if __name__ == "__main__":
    unittest.main()
