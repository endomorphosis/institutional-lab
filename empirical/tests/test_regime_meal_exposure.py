import unittest

from validation.regime_meal_exposure.assay import components, ExposureObserver


def counts(available, opened, reached, units):
    return dict(possible=available, opening=opened, reached=reached, units=units)


class MealExposureTests(unittest.TestCase):
    def test_symmetric_terms_and_nested_denominators(self):
        out = components(counts(30, 26, 24, 36), counts(30, 24, 18, 36), 2)
        self.assertEqual((out["change_units_per_world"], out["reach_component_per_world"],
                          out["intake_component_per_world"]), ("0", "-21/4", "21/4"))
        self.assertEqual((out["on"]["not_alive_at_opening"], out["on"]["opened_but_missed_phase"]),
                         (6, 6))

    def test_empty_attendance_undefined_but_known_total(self):
        out = components(counts(10, 5, 0, 0), counts(10, 9, 9, 6), 2)
        self.assertEqual(out["change_units_per_world"], "3")
        self.assertIsNone(out["off"]["units_per_reached"])
        self.assertIsNone(out["reach_component_per_world"])

    def test_impossible_counts_or_different_denominators_fail(self):
        valid = counts(10, 8, 8, 8)
        for row in (counts(11, 10, 9, 8), counts(10, 8, 9, 8), counts(10, 8, 8, 17)):
            with self.assertRaises(ValueError):
                components(valid, row, 1)

    def test_founder_phase_is_not_a_closing_roster_denominator(self):
        obs = ExposureObserver()
        obs.rows = [({1, 2, 3}, {1: 0, 2: 2, 3: 2}),
                    ({1, 3}, {1: 1}), ({1, 7}, {7: 2})]
        roles = ["neo_monarchy", "resident_vote", "hereditary"]
        cell = dict(founders=[[i, i-1] for i in (1, 2, 3)], placement=roles,
                    sites=[dict(initial_regime=role, founder_meals=m)
                           for role, m in zip(roles, (1, 2, 2))])
        read = obs.finish(cell)
        self.assertEqual(read["all_founders"], counts(9, 6, 4, 5))
        self.assertEqual(read["neo_monarchy"], counts(3, 3, 2, 1))
