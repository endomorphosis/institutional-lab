import json
import unittest
from fractions import Fraction as F
from pathlib import Path

from validation.reciprocal_service_persistence.assay import pact_values, report


def discounted_occupancy(a, d, c, b, initial_donor, periods=100):
    """Advance a distribution of roles, independently of the linear-system solver."""
    mass, dt, value = initial_donor, F(1), F(0)
    for _ in range(periods):
        value += dt * (b*(1-mass) - c*mass)
        donor_to_recipient = mass*(1-a)
        recipient_to_donor = (1-mass)*(1-a)
        mass += recipient_to_donor - donor_to_recipient
        dt *= d
    return mass, value, max(c, b)*dt/(1-d)


class ReciprocalServicePersistenceTests(unittest.TestCase):
    def test_independent_discounted_occupancy(self):
        for a in (F(0), F(1, 2), F(7, 10), F(3, 4), F(9, 10), F(1)):
            for d in (F(0), F(1, 5), F(1, 2), F(4, 5)):
                for c, b in ((3800, 19000), (5, 0), (5, 5), (F(9, 2), F(13, 2))):
                    with self.subTest(a=a, d=d, c=c, b=b):
                        r = pact_values(a, d, cost=c, benefit=b)
                        for start, label in ((F(1), "donor"), (F(0), "recipient")):
                            _, partial, bound = discounted_occupancy(a, d, c, b, start)
                            v = r[f"conditional_{label}_value_if_honored"]
                            self.assertLessEqual(abs(v-partial), bound)
                            self.assertLess(bound, F(1, 10**4))
                        mass, partial, bound = discounted_occupancy(a, d, c, b, F(1, 2))
                        self.assertEqual(mass, F(1, 2))
                        self.assertEqual(r["stationary_donor_probability"], F(1, 2))
                        c, b = F(c), F(b)
                        self.assertEqual(r["stationary_payoff_per_host_per_period_if_honored"],
                                         (b-c)/2)
                        self.assertLessEqual(abs((b-c)/(2*(1-d))-partial), bound)

    def test_exact_role_persistence_witnesses(self):
        r = report()
        self.assertEqual(r["transfer_units_each_period"], 38)
        self.assertEqual((r["donor_resource_cost"], r["recipient_avoided_overload_loss"]),
                         (3800, 19000))
        for label, value in (("alternate", 7600), ("independent", 3800), ("indifferent", 0),
                             ("persistent", -3800), ("permanent_assignment", -7600)):
            row = r["cases_at_half_discount"][label]
            self.assertEqual(row["conditional_donor_value_if_honored"], value)
            self.assertEqual(row["donor_prefers_honor_strictly"], value > 0)
            self.assertEqual(row["donor_indifferent"], value == 0)
            self.assertEqual(row["stationary_payoff_per_host_per_period_if_honored"], 7600)
        for a in (F(749, 1000), F(3, 4), F(751, 1000)):
            self.assertEqual(pact_values(a, F(1, 2))["donor_prefers_honor_strictly"], a < F(3, 4))
        path = Path(__file__).resolve().parents[2] / "validation/reciprocal_service_persistence/report.json"
        self.assertEqual(path.read_text(), json.dumps(r, indent=2, sort_keys=True, default=str) + "\n")

    def test_exact_domains(self):
        for a, d, kw in ((F(-1, 2), 0, {}), (2, 0, {}), (1, 1, {}), (1, -1, {}),
                         (True, 0, {}), (0.5, F(1, 2), {}), (1, "0", {}),
                         (1, 0, {"cost": 0}), (0, 0, {"benefit": -1}),
                         (0, 0, {"cost": 3800.0})):
            with self.subTest(a=a, d=d, kw=kw), self.assertRaises(ValueError):
                pact_values(a, d, **kw)
