from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.j2j_scope_shrinkage import assay


class J2JScopeShrinkageTests(unittest.TestCase):
    def test_curve_agrees_with_per_event_scores(self):
        points = [(5, 4, F(1, 2), F(3, 4)), (3, 1, F(2, 3), F(1, 3))]
        result = assay.curve(points)

        def score(w):
            return sum(
                ((1 - w) * pooled + w * local - y) ** 2
                for n, yes, pooled, local in points
                for y in [1] * yes + [0] * (n - yes)
            ) / 8

        for w in (F(0), F(1, 8), F(1, 2), F(1)):
            self.assertEqual(score(w) - score(F(0)),
                             w * (result["slope"] + w * result["curvature"]))

    def test_ties_and_partial_improvement(self):
        flat = assay.curve([(10, 5, F(1, 2), F(1, 2))])
        self.assertIsNone(flat["retrospective_minimizing_scope_weight"])
        self.assertEqual(flat["retrospective_minimum_delta"], 0)
        partial = assay.curve([(10, 6, F(1, 2), F(4, 5))])
        self.assertGreater(partial["full_scope_minus_pooled_brier"], 0)
        self.assertEqual(partial["retrospective_minimizing_scope_weight"], F(1, 3))
        self.assertEqual(partial["break_even_cutoff_before_clipping"], F(2, 3))
        self.assertEqual(partial["retrospective_minimum_delta"], F(-1, 100))
        self.assertFalse(assay.joint_window([partial, flat])["any_common_positive_weight"])

    def test_replays_and_reconciles_the_transport_failure(self):
        result = assay.build(assay.prior.read_source())
        self.assertEqual(json.loads(json.dumps(result, default=str)),
                         json.loads(Path(assay.__file__).with_name("report.json").read_text()))
        states = result["by_destination"]
        or_cross, wa_cross = (states[s]["partner_state"] for s in ("Oregon", "Washington"))
        for q in ("Q3", "Q4", "Q3-Q4"):
            a, b = (r["score_windows"][q] for r in (or_cross, wa_cross))
            self.assertGreater(a["slope"], 0)
            self.assertLess(b["slope"], 0)
            self.assertGreater(b["full_scope_minus_pooled_brier"], 0)
        cap = wa_cross["common_weight_across_quarters"]["strict_cap_before_unit_interval_clipping"]
        self.assertEqual(cap, wa_cross["score_windows"]["Q3"]["break_even_cutoff_before_clipping"])
        self.assertTrue(F(13, 100) < cap < F(14, 100))
        self.assertFalse(result["common_weight_across_destinations_and_quarters"]["partner_state"]
                         ["any_common_positive_weight"])
        self.assertTrue(result["common_weight_across_destinations_and_quarters"]["same_state"]
                        ["any_common_positive_weight"])
