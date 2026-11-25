import itertools
import json
from pathlib import Path
import unittest

from empirical.cmto_destination import replay


class CmtoDestinationTests(unittest.TestCase):
    def check_witness(self, table, rows, cols):
        self.assertEqual(tuple(map(sum, table)), tuple(rows))
        self.assertEqual(tuple(map(sum, zip(*table))), tuple(cols))
        self.assertTrue(all(x >= 0 for row in table for x in row))

    def test_source_and_sharp_ranges(self):
        r = replay.report()["per_thousand"]
        self.assertEqual((r["control"], r["treatment"]), ((154, 714, 132), (532, 341, 127)))
        self.assertEqual((r["high_opportunity_difference"], r["any_voucher_lease_difference"]),
                         (378, 5))
        self.assertEqual(r["other_to_high_sharp_bounds"], (246, 532))
        self.assertEqual(r["other_to_high_rounding_only_lower_floor"], "489/2")
        self.assertEqual(r["no_lease_to_any_bounds"], (5, 132))
        self.assertEqual(r["any_to_no_lease_bounds"], (0, 127))
        for k, n in zip(("lower", "upper"), (246, 532)):
            t = r[f"other_to_high_{k}_witness"]
            self.check_witness(t, r["control"], r["treatment"])
            self.assertEqual(t[1][0], n)

    def test_all_cells_against_small_exhaustive_joint_tables(self):
        realized = {}
        for entries in itertools.product(range(3), repeat=6):
            t = (entries[:3], entries[3:])
            rows, cols = tuple(map(sum, t)), tuple(map(sum, zip(*t)))
            if sum(rows) > 2:
                continue
            for i, j in itertools.product(range(2), range(3)):
                realized.setdefault((rows, cols, i, j), set()).add(t[i][j])
        for (rows, cols, i, j), observed in realized.items():
            lo, hi = replay.bounds(rows[i], cols[j], sum(rows))
            self.assertEqual(observed, set(range(lo, hi + 1)))
            for n in observed:
                t = replay.joint_witness(rows, cols, i, j, n)
                self.check_witness(t, rows, cols)
                self.assertEqual(t[i][j], n)

    def test_zero_and_invalid(self):
        self.assertEqual(replay.joint_witness((0,), (0, 0), 0, 1, 0), [[0, 0]])
        self.assertEqual(replay.joint_witness((3, 0), (3, 0, 0), 0, 0, 3), [[3, 0, 0], [0, 0, 0]])
        for args in (((3,), (2,), 0, 0, 0), ((1,), (1,), -1, 0, 1),
                     ((2, 1), (1, 2), 0, 1, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                replay.joint_witness(*args)

    def test_checked_in_replay(self):
        path = Path(replay.__file__).with_name("report.json")
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(replay.report())))
