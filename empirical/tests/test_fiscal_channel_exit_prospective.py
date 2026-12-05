"""Preflight and exact score arithmetic only; no world construction."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
import unittest

from validation.fiscal_channel_exit_prospective import protocol as p


def design():
    return json.loads((p.HERE / "design.json").read_bytes())


class FiscalChannelExitProspectiveTest(unittest.TestCase):
    def test_exact_preflight_and_balanced_focal_assignments(self):
        d = design()
        self.assertEqual(p.pretty(p.preflight(d)), (p.HERE / "preflight.json").read_text())
        keys = p.ordered_keys(d)
        self.assertEqual((len(keys), len(set(keys))), (576, 576))
        self.assertEqual(len({(e, n, x, s) for e, n, x, s, *_ in keys}), 72)
        c = Counter((e, n, s, x[s], *factors) for e, n, x, s, *factors in keys)
        self.assertEqual(len(c), 288)
        self.assertTrue(all(n == 2 for n in c.values()))

    def test_exact_contrast_sign_and_joint_parity(self):
        for a, b, c, d in product(range(3), repeat=4):
            f = {(False, False): a, (False, True): b, (True, False): c, (True, True): d}
            cells = {(j, s, e): (f[j, s] if e else 0, 3) for j, s, e in p.CELLS}
            self.assertEqual(p.score_cells(cells), Fraction(b + c - a - d, 3))
        # Same rail response under both signers is not a three-factor result.
        self.assertEqual(p.score_cells({(j,s,e): (int(s and e), 3) for j,s,e in p.CELLS}), 0)

    def test_bad_count_keys_roster_or_closed_movement_fail(self):
        base = {k: (0, 3) for k in p.CELLS}
        k = False, False, False
        for altered in ((1, 3), (0, 4), (0, 0), (True, 3), (4, 3)):
            with self.assertRaises(ValueError):
                p.score_cells({**base, k: altered})
        del base[k]
        with self.assertRaises(ValueError):
            p.score_cells(base)
        with self.assertRaises(ValueError):
            p.score_cells({**base, (0, False, False): (0, 3)})

    def test_design_tampering_is_detected(self):
        for field, val in (("seeds", [1, 2]), ("phase_tick", 5), ("focal_sites", [0, 0, 1])):
            with self.assertRaises(ValueError):
                p.preflight({**design(), field: val})
        bad = deepcopy(design())
        bad["gate"]["standing_food_units"] = 3
        with self.assertRaises(ValueError):
            p.preflight(bad)
        del bad
        bad = design()
        bad["pinned_inputs"]["institutional_lab/integrated_society.py"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "pinned input changed"):
            p.preflight(bad)
