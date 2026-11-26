import itertools
import unittest
from fractions import Fraction as F

from empirical.regional_tax_base.regional_exit_composition import ExposureClass, assay, report
from empirical.regional_tax_base.regional_exit_routing import assay as homogeneous

PARAMS = dict(pool_share="2/5", origin_weight="3/8", owner_value_per_capacity=1,
              nonfiscal_loss_per_move=0, gain=70)


class RegionalExitCompositionTests(unittest.TestCase):
    def test_same_route_count_opposite_incentives(self):
        r = report()
        mixed = r["fixed_67_outside"]["heterogeneous_all_flexible"]
        self.assertEqual(mixed["outside_allocation_lowest_then_highest_exposure"], ((50, 17), (17, 50)))
        self.assertEqual(mixed["outside_exposure_bounds"], (F("50.5"), F("83.5")))
        self.assertEqual(mixed["owner_continuation_loss_bounds"], (F("67.575"), F("72.525")))
        self.assertEqual(mixed["classification"], "routing_dependent")
        self.assertEqual(r["minimum_feasible_count_where_strict_restraint_possible"], 50)
        self.assertEqual(r["minimum_feasible_count_guaranteeing_strict_restraint"], 78)
        self.assertEqual(r["fixed_67_outside"]["high_exposure_30_inside_only"]["classification"],
                         "strict_deviation")
        self.assertEqual(r["fixed_67_outside"]["high_exposure_34_outside_only"]["classification"],
                         "strict_restraint")

    def test_equal_weights_reduce_to_homogeneous_model(self):
        whole = homogeneous(100, 50, 80, exposure_per_move=1, **PARAMS)
        results = [assay((ExposureClass(1, 0, 0, 100),), 50, 80, y, **PARAMS)
                   for y in range(50, 81)]
        self.assertEqual((results[0]["owner_continuation_loss_bounds"][0],
                          results[-1]["owner_continuation_loss_bounds"][1]),
                         whole["owner_continuation_loss_bounds"])
        self.assertEqual(min(r["observed_outside_moves"] for r in results
                             if r["classification"] == "strict_restraint"), 67)

    def test_individual_assignment_oracle(self):
        weights = (F(5, 2), F(1, 4), F(3, 2), F(1, 4))
        # Every named assignment checked; includes repeated weights, no room,
        # fully constrained routes, and both endpoint witnesses.
        for masks in itertools.product(((0,), (1,), (0, 1)), repeat=4):
            rows = tuple(ExposureClass(w, int(m == (0,)), int(m == (1,)), int(m == (0, 1)))
                         for w, m in zip(weights, masks))
            for b, c, y in itertools.product(range(5), repeat=3):
                feasible = [rs for rs in itertools.product(*masks)
                            if sum(rs) == y <= c and len(rs)-y <= b]
                if not feasible:
                    with self.assertRaises(ValueError):
                        assay(rows, b, c, y, **PARAMS)
                    continue
                exposure = {rs: sum(v * i for v, i in zip(weights, rs)) for rs in feasible}
                result = assay(rows, b, c, y, **PARAMS)
                books = result["outside_allocation_lowest_then_highest_exposure"]
                self.assertEqual(result["outside_exposure_bounds"], (min(exposure.values()), max(exposure.values())))
                self.assertEqual(tuple(exposure[book] for book in books), result["outside_exposure_bounds"])

    def test_input_and_empty_book_edges(self):
        self.assertEqual(assay((), 1, 1, 0, **PARAMS)["outside_exposure_bounds"], (0, 0))
        for row in (ExposureClass(-1, 0, 0, 1), ExposureClass(1, 0, -1, 1),
                    ExposureClass(1, 0, 0, True)):
            with self.assertRaises(ValueError):
                assay((row,), 1, 1, 1, **PARAMS)
