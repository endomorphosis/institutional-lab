import json
from pathlib import Path
import unittest

from empirical.cmto_destination import phase_two


class CmtoPhaseTwoTests(unittest.TestCase):
    def test_arm_outcomes_and_separate_effects(self):
        r = phase_two.report()
        self.assertEqual(r["control_outcomes_per_thousand"], (125, 533, 342))
        arms = r["versus_phase_two_control"]
        expected = (
            ("incentivized_information", (214, 679, 107), (89, 235, 146), (64, 68)),
            ("reduced_services", (263, 560, 177), (138, 165, 27), (65, 72)),
            ("full_services", (533, 364, 103), (408, 239, -169), (69, 66)),
        )
        for name, outcomes, effects, se in expected:
            a = arms[name]
            self.assertEqual(a["outcomes_per_thousand"], outcomes)
            self.assertEqual(tuple(a["effects_per_thousand"][k] for k in ("high", "any", "other")), effects)
            self.assertEqual(a["published_effect_standard_errors_per_thousand"], dict(zip(("high", "any"), se)))
            self.assertEqual(effects[0] + effects[2], effects[1])
        self.assertEqual(r["full_services_phase_two_minus_phase_one_point_effects_per_thousand"],
                         {"high": 30, "any": 234})

    def test_endpoint_witnesses(self):
        r = phase_two.report()
        arms = r["versus_phase_two_control"]
        for name, a in arms.items():
            hi = a["outcomes_per_thousand"][0]
            lo = 66 if name == "full_services" else 0
            self.assertEqual(a["other_to_high_sharp_bounds"], (lo, hi))
            for t, n in zip(a["other_to_high_endpoint_witnesses"], (lo, hi)):
                self.assertTrue(all(x >= 0 for row in t for x in row))
                self.assertEqual(tuple(map(sum, t)), r["control_outcomes_per_thousand"])
                self.assertEqual(tuple(map(sum, zip(*t))), a["outcomes_per_thousand"])
                self.assertEqual(t[1][0], n)
        full = arms["full_services"]
        self.assertEqual(full["no_lease_to_high_sharp_bounds"], (0, 342))
        self.assertEqual(full["no_lease_to_any_sharp_bounds"], (239, 342))
        self.assertEqual(full["any_to_no_lease_sharp_bounds"], (0, 103))

    def test_joint_lower_frontier_all_integer_gains(self):
        for g in range(239, 343):
            t = phase_two.full_services_frontier(g)
            self.assertEqual(tuple(map(sum, t)), (125, 533, 342))
            self.assertEqual(tuple(map(sum, zip(*t))), (533, 364, 103))
            self.assertTrue(all(n >= 0 for row in t for n in row))
            self.assertEqual(sum(t[2][:2]), g)
            self.assertEqual(t[1][0] + g, 408)
        for g in (238, 343):
            with self.assertRaises(ValueError):
                phase_two.full_services_frontier(g)

    def test_byte_replay(self):
        expected = Path(phase_two.__file__).with_name("phase_two_report.json")
        self.assertEqual(expected.read_text(), json.dumps(phase_two.report(), indent=1, sort_keys=True) + "\n")
