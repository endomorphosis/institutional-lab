from fractions import Fraction
from itertools import product
import json
import unittest

from institutional_lab.charge_enforcement_coverage import ChargeFrame, Dispositions
from validation.ccrb_charge_enforcement.assay import HERE, report


class ChargeEnforcementCoverageTests(unittest.TestCase):
    def test_exact_frozen_report(self):
        computed = json.loads(json.dumps(report()))
        self.assertEqual(computed, json.loads((HERE / "report.json").read_bytes()))

    def test_full_frame_is_not_service_or_resolved_denominator(self):
        out = report()
        row = out["all_recommendations"]
        self.assertEqual((row["total"], row["discipline"], row["no_discipline"], row["unresolved"]),
                         (650, 126, 40, 484))
        self.assertEqual(out["missing_service_and_outcome"], 23)
        self.assertEqual(out["known_service"], 627)
        self.assertEqual(Fraction(out["service_recorded_among_known"]), Fraction(541, 627))
        self.assertEqual(list(map(Fraction, out["service_bounds_on_full_frame"])),
                         [Fraction(541, 650), Fraction(564, 650)])
        self.assertEqual(list(map(Fraction, row["conditional_eventual_bounds"])),
                         [Fraction(126, 650), Fraction(610, 650)])

    def test_served_comparison_can_reverse_resolved_order(self):
        out = report()
        low, high = map(Fraction, out["known_route_eventual_gap_bounds"])
        self.assertEqual(low, Fraction(69, 541) - Fraction(57, 86))
        self.assertEqual(high, Fraction(530, 541) - Fraction(57, 86))
        self.assertEqual(Fraction(out["known_route_resolved_gap"]),
                         Fraction(69, 80) - Fraction(57, 86))
        self.assertLess(low, 0)
        self.assertGreater(high, 0)

    def test_independent_completions_attain_endpoints(self):
        frame = ChargeFrame(Dispositions(1, 1, 2), Dispositions(2, 1, 1), 2)
        gaps = [Fraction(1 + sum(a), 4) - Fraction(2 + b, 4)
                for a in product((0, 1), repeat=2) for b in (0, 1)]
        self.assertEqual(frame.known_route_gap_bounds, (min(gaps), max(gaps)))
        observed = frame.whole_frame
        results = [Fraction(3 + sum(b), 10) for b in product((0, 1), repeat=5)]
        self.assertEqual(observed.eventual_bounds, (min(results), max(results)))

    def test_no_resolved_not_force_zero(self):
        none = Dispositions(0, 0, 4)
        self.assertIsNone(none.resolved_share)
        self.assertEqual(none.eventual_bounds, (0, 1))
        self.assertEqual(Dispositions(0, 4, 0).eventual_bounds, (0, 0))

    def test_invalid_inputs(self):
        for bad in ((-1, 2, 2), (0, 0, 0), (1, 1, True), (1, 0.0, 2)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Dispositions(*bad)
        one = Dispositions(1, 0, 0)
        for args in ((one, one, -1), (one, one, True), (one, None, 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                ChargeFrame(*args)

    def test_descriptors_refuse_endpoint_window_and_censoring_substitutions(self):
        guards = report()["compatibility"]
        self.assertEqual({x["field"] for x in guards["service_is_not_discipline"]["findings"]},
                         {"cohort", "endpoint"})
        self.assertEqual({x["field"] for x in guards["resolved_is_not_full_frame"]["findings"]},
                         {"cohort", "followup"})
        self.assertEqual({x["field"] for x in guards["audit_snapshot_is_not_fixed_horizon"]["findings"]},
                         {"endpoint", "clock", "followup"})
        self.assertEqual(guards["reported_flags_match_their_own_description"]["status"],
                         "descriptive_match_only")
        self.assertEqual(guards["bounds_are_not_observations"]["status"], "not_published_observation")
        self.assertFalse(any(g["calibration_authorized"] for g in guards.values()))


if __name__ == "__main__":
    unittest.main()
