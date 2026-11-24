from itertools import product
import unittest

from validation.joint_rental_fit.assay import Household, Vacancy, assay, fit_audit


def enumerate_options(households, units, mode):
    """Brute-force all partial injections, without building or using a flow graph."""
    loss_by_count = {}
    for allocation in product(range(-1, len(units)), repeat=len(households)):
        picked = [i for i in allocation if i != -1]
        if len(picked) != len(set(picked)):
            continue
        if any(
            (mode != "price_only" and units[i].size < household.minimum_size)
            or (mode != "size_only" and units[i].rent > household.rent_limit)
            for household, i in zip(households, allocation) if i >= 0
        ):
            continue
        loss = sum(h.owner_loss for h, i in zip(households, allocation) if i >= 0)
        loss_by_count.setdefault(len(picked), []).append(loss)
    return [(min(loss_by_count[k]), max(loss_by_count[k])) for k in sorted(loss_by_count)]


class JointRentalFitTest(unittest.TestCase):
    def test_projection_gap_from_only_changing_price_size_pairing(self):
        result = assay()
        x = result["rent_crossed_against_size"]
        y = result["rent_aligned_with_need"]
        self.assertEqual(x["households"], y["households"])
        self.assertEqual(x["gain"], y["gain"])
        for field in ("name", "size", "rent"):
            self.assertEqual(sorted(u[field] for u in x["vacancies"]),
                             sorted(u[field] for u in y["vacancies"]))
        for mode in ("size_only", "price_only"):
            self.assertEqual([r["flows"][mode]["maximum_exit_count"] for r in (x, y)], [3, 3])
        self.assertEqual([r["flows"]["joint"]["maximum_exit_count"] for r in (x, y)], [2, 3])
        self.assertEqual([x["projection_overstatement"], y["projection_overstatement"]], [1, 0])
        self.assertEqual([
            r["extraction_margin_at_each_attainable_count"][-1] for r in (x, y)
        ], [
            {"household_exits": 2, "min_extraction_margin": 1, "max_extraction_margin": 1},
            {"household_exits": 3, "min_extraction_margin": -3, "max_extraction_margin": -3},
        ])
        self.assertEqual(y["extraction_margin_at_each_attainable_count"][2],
                         {"household_exits": 2, "min_extraction_margin": -1, "max_extraction_margin": 1})

    def test_exhaustive_size_price_incidence_and_signed_frontiers(self):
        profiles = tuple(product((0, 1), (0, 1)))
        gain = 2
        for hp in product(profiles, repeat=2):
            households = tuple(Household(f"h{i}", s, b, (-2, 3)[i]) for i, (s, b) in enumerate(hp))
            for vp in product(profiles, repeat=3):
                units = tuple(Vacancy(f"u{i}", s, p) for i, (s, p) in enumerate(vp))
                r = fit_audit(households, units, gain=gain)
                for mode, cert in r["flows"].items():
                    witness = enumerate_options(households, units, mode)
                    reference = [(p["minimum"]["loss"], p["maximum"]["loss"])
                                 for p in cert["frontier"]]
                    self.assertEqual(reference, witness)
                    self.assertEqual(cert["maximum_exit_count"], len(witness) - 1)
                    if mode == "joint":
                        self.assertEqual([
                            (row["min_extraction_margin"], row["max_extraction_margin"])
                            for row in r["extraction_margin_at_each_attainable_count"]
                        ], [(gain - hi, gain - lo) for lo, hi in witness])
                self.assertGreaterEqual(r["projection_overstatement"], 0)

    def test_input_order_and_empty_cohort(self):
        hs = (Household("h2", 1, 1, 0), Household("h1", 0, 2, 3))
        us = (Vacancy("u2", 1, 1), Vacancy("u1", 0, 2))
        self.assertEqual(fit_audit(hs, us, gain=3),
                         fit_audit(reversed(hs), reversed(us), gain=3))
        self.assertEqual(fit_audit((), us, gain=4)["extraction_margin_at_each_attainable_count"],
                         [{"household_exits": 0, "min_extraction_margin": 4, "max_extraction_margin": 4}])

    def test_reject_distinct_disallowed_inputs(self):
        h, v = Household("h", 0, 4, -2), Vacancy("v", 0, 4)
        for hs, us, gain in (
            ([h, h], [v], 1), ([h], [v, v], 1), ([h], [], 1), ([h], [v], True),
            ([Household("h", 0, 4, False)], [v], 1),
            ([Household("h", 0, -1, 2)], [v], 1),
            ([h], [Vacancy("v", 1.0, 4)], 1),
        ):
            with self.assertRaises(ValueError):
                fit_audit(hs, us, gain=gain)
