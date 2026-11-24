"""Audit endpoint transcription, sharp bounds, and denominator separation."""

from fractions import Fraction as Q
import unittest

from empirical.audit_monitoring.olken import (
    TABLE_4,
    TABLE_7,
    TABLE_8,
    ReductionBounds,
    reduction_bounds,
    report,
)


class AuditMonitoringTests(unittest.TestCase):
    def test_study_aggregates_are_distinct(self):
        roads = TABLE_4["road_major_items"]
        ancillary = TABLE_4["road_and_ancillary_major_items"]
        self.assertEqual((roads.n, roads.raw_reduction), (477, Q(85, 1000)))
        self.assertEqual((ancillary.n, ancillary.raw_reduction), (538, Q(92, 1000)))
        self.assertEqual(Q(ancillary.no_fe_effect_se_p[0]), -Q(91, 1000))
        self.assertEqual(roads.stratum_fe_effect_se_p, ("-.048", ".031", ".123"))
        self.assertEqual(ancillary.stratum_fe_effect_se_p, ("-.090", ".034", ".008"))
        self.assertEqual(TABLE_7, {"n_phase_ii_villages": 283, "any_finding_share_rounded": ".90"})
        self.assertEqual(TABLE_8["n_households"], 3386)
        self.assertIn("log(reported expenditure)", report()["outcome_scale"])

    def test_quarter_rate_not_identified_by_endpoints(self):
        total = Q(85, 1000)
        at_quarter = Q(1, 4)
        self.assertEqual(reduction_bounds(at_quarter, total), ReductionBounds(Q(0), total))
        self.assertEqual(reduction_bounds(at_quarter, total, shape="concave"),
                         ReductionBounds(Q(119, 6400), total))
        self.assertEqual(reduction_bounds(at_quarter, total, shape="convex"),
                         ReductionBounds(Q(0), Q(119, 6400)))

    def test_bounds_match_independent_slope_check(self):
        # Integer lattice includes the chord, plateaus and delayed response.
        for width in (2, 3, 4, 5):
            for position in range(1, width):
                p = Q(position, width)
                for total in (0, width, 2 * width):
                    admitted = {name: [] for name in ("monotone", "concave", "convex", "linear")}
                    for middle in range(total + 1):
                        left = Q(middle, position)
                        right = Q(total - middle, width - position)
                        admitted["monotone"].append(middle)
                        if left >= right:
                            admitted["concave"].append(middle)
                        if left <= right:
                            admitted["convex"].append(middle)
                        if left == right:
                            admitted["linear"].append(middle)
                    for shape, vals in admitted.items():
                        self.assertEqual(
                            reduction_bounds(p, total, low_rate=0, shape=shape),
                            ReductionBounds(Q(min(vals)), Q(max(vals))),
                        )

    def test_endpoints_and_validation(self):
        for shape in ("linear", "monotone", "convex", "concave"):
            self.assertEqual(reduction_bounds(Q(1, 25), 4, shape=shape), ReductionBounds(Q(0), Q(0)))
            self.assertEqual(reduction_bounds(1, 4, shape=shape), ReductionBounds(Q(4), Q(4)))
        with self.assertRaises(ValueError):
            reduction_bounds(0, 1)
        with self.assertRaises(ValueError):
            reduction_bounds(1, -1)
        with self.assertRaises(ValueError):
            reduction_bounds(1, 1, shape="flat")
        with self.assertRaises(ValueError):
            reduction_bounds(1, 1, low_rate=1)
        with self.assertRaises(TypeError):
            reduction_bounds(.5, 1)
