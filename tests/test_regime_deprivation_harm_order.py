from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.regime_deprivation_prospective import harm_order as audit


MODULE = [sys.executable, "-m", "validation.regime_deprivation_prospective.harm_order"]
COORDS = ("death", "streak", "either", "both")
ORIGINS = ("neo_monarchy", "resident_vote", "hereditary")


def direct_counts():
    """Use the individual receipt strings, not the matrix receipt or reduction."""
    raw = json.loads(audit.SOURCE.read_bytes())
    out = defaultdict(Counter)
    for block in raw["blocks"]:
        env, seed = block["environment"], block["seed"]
        for arm in block["arms"]:
            mode = "on" if arm["exit_enabled"] else "off"
            for (_, site), meals, alive in zip(block["founders"], arm["meals"], arm["alive"], strict=True):
                death = alive == "0"
                streak = any(x == y == "0" for x, y in zip(meals, meals[1:]))
                role = arm["placement"][site]
                for key, present in zip(COORDS, (death, streak, death or streak, death and streak), strict=True):
                    for scope in ("pooled", env, (env, seed)):
                        out[scope][role, mode, key] += present
    return out


class RegimeDeprivationHarmOrderTest(unittest.TestCase):
    def test_all_origin_counts_and_changes_from_raw_founder_records(self):
        out = direct_counts()
        report = audit.replay()
        for scope, counts in out.items():
            if isinstance(scope, tuple):
                continue
            got = report["scopes"][scope]["origin_counts"]
            for role in ORIGINS:
                for mode in ("off", "on"):
                    self.assertEqual(got[role][mode], {k: counts[role, mode, k] for k in COORDS})
                self.assertEqual(got[role]["exit_on_minus_off"],
                                 {k: counts[role, "on", k]-counts[role, "off", k] for k in COORDS})

    def test_every_block_and_scope_contrast_from_raw_founder_records(self):
        report = audit.replay()
        expected = direct_counts()
        scopes = {key: (item["founder_pairs_per_origin"], item["neo_minus_comparator"])
                  for key, item in report["scopes"].items()}
        for row in report["ecology_seed_block_contrasts"]:
            scopes[row["environment"], row["seed"]] = (60, row["neo_minus_comparator"])
        self.assertEqual(scopes.keys(), expected.keys())
        for scope, (n, comparisons) in scopes.items():
            raw = expected[scope]
            for other, item in comparisons.items():
                gaps = {k: raw["neo_monarchy", "on", k]-raw["neo_monarchy", "off", k]
                        - raw[other, "on", k]+raw[other, "off", k] for k in COORDS}
                self.assertEqual(item["difference_of_changes_counts"], gaps)
                self.assertEqual(item["difference_of_changes_rates"],
                                 {k: str(Fraction(v, n)) for k, v in gaps.items()})
                self.assertEqual(gaps["death"] + gaps["streak"], gaps["either"] + gaps["both"])

    def test_report_direction_and_block_heterogeneity(self):
        report = audit.replay()
        for row in report["scopes"].values():
            comparisons = row["neo_minus_comparator"]
            self.assertEqual(comparisons["resident_vote"]["coordinate_orientation"], audit.ORIENTATIONS[1])
            self.assertEqual(comparisons["hereditary"]["coordinate_orientation"], "mixed")
        self.assertEqual(report["ecology_seed_block_orientation_counts"]["resident_vote"],
                         dict(zip(audit.ORIENTATIONS, (0, 9, 3, 4), strict=True)))
        self.assertEqual(report["ecology_seed_block_orientation_counts"]["hereditary"],
                         dict(zip(audit.ORIENTATIONS, (0, 6, 4, 6), strict=True)))

    def test_weak_direction_exact_ties_and_identity_tampering(self):
        for vec, direction in (
            ((0, 0, 0, 0), audit.ORIENTATIONS[0]),
            ((-1, 0, -1, 0), audit.ORIENTATIONS[1]),
            ((0, 1, 1, 0), audit.ORIENTATIONS[2]),
            ((-2, 3, 0, 1), audit.ORIENTATIONS[3]),
        ):
            self.assertEqual(audit.coordinate_orientation(dict(zip(COORDS, vec, strict=True))), direction)
        with self.assertRaisesRegex(ValueError, "inclusion-exclusion"):
            audit.coordinate_orientation(dict(zip(COORDS, (-2, -2, -3, 0), strict=True)))
        with self.assertRaisesRegex(ValueError, "integer"):
            audit.coordinate_orientation(dict(zip(COORDS, (False, 0, 0, 0), strict=True)))

    def test_byte_pinned_input_fails_on_parsed_equivalent_mutation_and_blocks_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tampered.json"
            path.write_bytes(audit.SOURCE.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "trace SHA256 mismatch"):
                audit.replay(path)
            out = subprocess.run(MODULE + ["--output", str(audit.SOURCE)], capture_output=True, check=False)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn(b"refusing to overwrite an existing file", out.stderr)
            self.assertEqual(sha256(audit.SOURCE.read_bytes()).hexdigest(), audit.SOURCE_SHA256)

    def test_engine_free_cli_complete_byte_replay(self):
        expected = audit.SOURCE.with_name("harm_order_report.json").read_bytes()
        self.assertEqual(subprocess.check_output(MODULE), expected)
        guard = (
            "import sys;"
            "from validation.regime_deprivation_prospective.harm_order import replay;"
            "replay();assert not any(k.startswith('institutional_lab.') for k in sys.modules)"
        )
        subprocess.run([sys.executable, "-c", guard], check=True)
