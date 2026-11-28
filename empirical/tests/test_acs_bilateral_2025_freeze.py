from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import unittest

from validation.acs_bilateral_2024 import assay as bilateral
from validation.acs_bilateral_2025_freeze import assay


class BilateralFreezeTests(unittest.TestCase):
    def test_training_only_packet_and_all_frozen_rows(self):
        packet = assay.packet()
        rows = assay.frozen_rows()
        self.assertEqual(packet["status"], "frozen_not_scored")
        self.assertTrue(packet["2025_point_margins_previously_seen"])
        self.assertEqual(packet, json.loads(Path(assay.__file__).with_name("freeze.json").read_bytes()))
        self.assertEqual(sha256(assay.canonical(rows)).hexdigest(), packet["forecast_triple_sha256"])
        self.assertEqual(len(assay.canonical(rows)), 80_629)
        self.assertEqual([(i, j) for i, j, *_ in rows],
                         [(i, j) for i in sorted(bilateral.CODES)
                          for j in sorted(bilateral.CODES) if i != j])
        for i in bilateral.CODES:
            self.assertEqual([sum(row[k] for row in rows if row[0] == i) for k in (2, 3, 4)],
                             [15_000_000] * 3)
        for _, _, p, q, blend in rows:
            self.assertGreaterEqual(min(p, q, blend), 0)
            self.assertEqual(p % 15, 0)
            self.assertEqual(q % 15, 0)
            self.assertEqual(15 * blend, 14 * p + q)

    def test_exhaustive_joint_score_on_a_synthetic_mask(self):
        states = "ABC"
        grid = {(i, j): None for i in states for j in states}
        out, inc = dict(zip(states, (6, 7, 8))), dict(zip(states, (8, 6, 7)))
        pairs = [(i, j) for i in states for j in states if i != j]
        p = dict(zip(pairs, (7, 3, 4, 6, 8, 2)))
        q = dict(zip(pairs, (3, 7, 4, 6, 1, 9)))
        forecasts = assay.combine(p, q)
        scale = 150
        actual = assay.score_frame(grid, out, inc, forecasts, scale)

        def row_score(distribution, i, counts):
            return sum(
                Fraction(counts[i, d], out[i])
                * sum((Fraction(distribution[i, j], scale) - (j == d)) ** 2
                      for j in states if j != i)
                for d in states if d != i
            )

        for first, second in assay.COMPARISONS:
            all_rows = []
            for t in range(7):
                counts = dict(zip(pairs, (t, 6-t, 6-t, 1+t, 2+t, 6-t)))
                all_rows.append({i: row_score(forecasts[first], i, counts)
                                 - row_score(forecasts[second], i, counts) for i in states})
            expected = {
                "mover_pooled": [sum(r[i] * Fraction(out[i], 21) for i in states) for r in all_rows],
                "equal_origin_joint": [sum(r.values()) / 3 for r in all_rows],
            }
            result = actual[f"{first}_minus_{second}"]
            for k, vals in expected.items():
                self.assertEqual(result[k]["lo_hi"], [str(min(vals)), str(max(vals))])
            for i in states:
                vals = [row[i] for row in all_rows]
                self.assertEqual(result["per_origin_diagnostic"][i]["lo_hi"],
                                 [str(min(vals)), str(max(vals))])

        # Numeric zero is fixed, not another free route. A positive diagonal is invalid.
        grid["A", "B"] = (0, 0)
        one = assay.score_frame(grid, out, inc, forecasts, scale)
        for result in one.values():
            for k in ("mover_pooled", "equal_origin_joint"):
                self.assertEqual(len(set(result[k]["lo_hi"])), 1)
        grid["A", "A"] = (1, 1)
        with self.assertRaisesRegex(ValueError, "invalid endpoint frame"):
            assay.score_frame(grid, out, inc, forecasts, scale)

    def test_2024_replay_is_development_only(self):
        source = bilateral.load_normalized(bilateral.ROOT / "routes.csv")
        grid = bilateral.read_grid(source)
        margins, _ = bilateral.published_margins()
        out, inc = ({i: m[k] for i, m in margins.items()} for k in ("outbound", "inbound"))
        rows = assay.frozen_rows()
        forecasts = {name: {(i, j): values[k] for i, j, *values in rows}
                     for k, name in enumerate(("persistence", "pooled", "blend"))}
        results = assay.score_frame(grid, out, inc, forecasts, assay.SCALE)
        control = results["persistence_minus_pooled"]
        published = json.loads((bilateral.ROOT.parent / "acs_bilateral_origin_balance"
                                / "report.json").read_bytes())
        self.assertEqual(control["mover_pooled"]["lo_hi"], published["mover_pooled"])
        self.assertEqual(control["equal_origin_joint"]["lo_hi"], published["equal_origin_joint"])
        for k in ("mover_pooled", "equal_origin_joint"):
            result = results["blend_minus_persistence"][k]
            self.assertEqual(result["verdict"], "first_strictly_better")
            lo, hi = map(Fraction, result["lo_hi"])
            self.assertLess(Fraction("-0.0002"), lo)
            self.assertLess(hi, Fraction("-0.0001"))

    def test_verdict_keeps_zero_endpoints_separate_from_strict_wins(self):
        self.assertEqual(assay.verdict((-2, -1)), "first_strictly_better")
        self.assertEqual(assay.verdict((1, 2)), "second_strictly_better")
        self.assertEqual(assay.verdict((0, 0)), "exact_tie")
        for bounds in ((-2, 0), (0, 2), (-2, 2)):
            self.assertEqual(assay.verdict(bounds), "no_strict_winner_across_all_completions")
