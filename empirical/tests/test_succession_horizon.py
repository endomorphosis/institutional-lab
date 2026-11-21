import unittest

from validation.succession_horizon.assay import age_deadline
from validation.succession_horizon.independent_review import audit_report


class SuccessionHorizonTests(unittest.TestCase):
    def test_next_opening_recognizes_previous_tick_death(self):
        self.assertEqual(age_deadline(opening=24, age=23, cap=24), 25)
        self.assertEqual(age_deadline(opening=19, age=17, cap=24), 26)
        with self.assertRaises(ValueError):
            age_deadline(opening=19, age=24, cap=24)

    def test_horizon_receipt_aggregation(self):
        data = audit_report()
        self.assertEqual(data["pooled_ends"]["24"],
                         dict(rotation=43, child_priority=26, same_age_nonchild=38))
