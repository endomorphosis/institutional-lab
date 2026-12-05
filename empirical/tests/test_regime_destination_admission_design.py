from collections import Counter
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from validation.regime_destination_admission_prospective import protocol


class DestinationAdmissionDesignTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.design = protocol.load_design()
        cls.keys = protocol.world_keys(cls.design)

    def test_engine_free_preflight(self):
        script = """import sys
from validation.regime_destination_admission_prospective import protocol as p
p.preflight()
assert 'institutional_lab.integrated_society' not in sys.modules
assert 'institutional_lab.migration_destination_admission' not in sys.modules
"""
        subprocess.run([sys.executable, "-c", script], cwd=protocol.base.ROOT, check=True)
        self.assertEqual(protocol.base._pretty(protocol.preflight()), protocol.PREFLIGHT.read_bytes())

    def test_cartesian_order_and_balance(self):
        self.assertEqual(len(self.keys), 384)
        self.assertEqual(len(set(self.keys)), 384)
        self.assertEqual(len({(e, s) for e, s, *_ in self.keys}), 8)
        self.assertEqual(self.keys[:2], (
            ("abundant", self.design["seeds"][0], tuple(self.design["roles"]), (32, 32, 32), False),
            ("abundant", self.design["seeds"][0], tuple(self.design["roles"]), (32, 32, 32), True),
        ))
        balance = Counter((env, seed, tuple(vector), gate, site, role)
                          for env, seed, place, vector, gate in self.keys
                          for site, role in enumerate(place))
        self.assertEqual(len(balance), 8 * 4 * 2 * 3 * 3)
        self.assertEqual(set(balance.values()), {2})
        self.assertEqual({sum(v) for v in protocol.VECTORS}, {96})
        self.assertEqual([sum(v[i] for v in protocol.VECTORS[1:]) for i in range(3)], [96] * 3)

    def test_opening_mask_retains_all_nontreatment_fields(self):
        def fixture(key):
            env, _, place, vector, gate = key
            opening = dict.fromkeys(protocol.OPENING_FIELDS, [])
            opening.update(
                config={**self.design["fixed_settings"], "environment": env, "group_capacity": 36,
                        "horizon": 8, "exit_enabled": gate},
                sites=[{"regime": role, "initial_regime": role, "bank": i + 10}
                       for i, role in enumerate(place)],
            )
            opening[protocol.VECTOR_FIELD] = list(vector)
            return opening

        key1, key2 = self.keys[0], self.keys[11]
        x, y = fixture(key1), fixture(key2)
        d = protocol.opening_digest(x, key1, self.design)
        self.assertEqual(d, protocol.opening_digest(y, key2, self.design))
        for field in ("groups", "rng", "people", "claims"):
            altered = deepcopy(y)
            altered[field] = [1]
            self.assertNotEqual(d, protocol.opening_digest(altered, key2, self.design))
        y["sites"][1]["bank"] += 1
        self.assertNotEqual(d, protocol.opening_digest(y, key2, self.design))
        for field, value in (("group_capacity", 32), ("exit_enabled", 1), ("conflict_enabled", True)):
            altered = fixture(key2)
            altered["config"][field] = value
            with self.assertRaises(ValueError):
                protocol.opening_digest(altered, key2, self.design)
        y[protocol.VECTOR_FIELD] = [30, 30, 36]  # Same sum, wrong assignment.
        with self.assertRaises(ValueError):
            protocol.opening_digest(y, key2, self.design)

    def test_altered_design_bytes_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "design.json"
            bad.write_bytes(protocol.DESIGN.read_bytes() + b"\n")
            with patch.object(protocol, "DESIGN", bad), self.assertRaisesRegex(ValueError, "pinned source"):
                protocol.load_design()

    def test_rotation_weights_are_exact(self):
        self.assertEqual(protocol.rotation_moderation([1, 1, 2, 2]), Fraction(2, 3))
        self.assertEqual(protocol.rotation_moderation([Fraction(1, 2)] * 4), 0)
        self.assertEqual(protocol.rotation_moderation([4, 5, 1, 2]), Fraction(-4, 3))
        for bad in ([1, 2, 3], [1, 2, True, 3], [1, 2, .3, 4]):
            with self.assertRaises(ValueError):
                protocol.rotation_moderation(bad)
