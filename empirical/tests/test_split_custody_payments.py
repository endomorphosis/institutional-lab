"""Small-state and longitudinal checks for the synthetic two-purpose ledger."""
from itertools import product
from pathlib import Path
import unittest

from validation.split_custody_payments import replay as r


class SplitCustodyPaymentsTest(unittest.TestCase):
    def test_retained_report_and_paired_outcomes(self):
        data = r.report()
        retained = Path(r.__file__).with_name("report.json")
        self.assertEqual(r.pretty(data), retained.read_text())
        p = data["scenarios"]
        for scenario, expected in {
            "funded_split": [(6, 9, 0), (4, 6, 5), (6, 6, 3)],
            "tight_split": [(4, 6, 0), (4, 6, 0), (6, 3, 1)],
            "channel_outage_at_split": [(6, 9, 0), (4, 6, 5), (4, 6, 5)],
            "unified_control": [(6, 9, 0)] * 3,
        }.items():
            got = [tuple(p[scenario][arm][k] for k in ("standing_paid", "discretionary_paid", "closing"))
                   for arm in r.POLICIES]
            self.assertEqual(got, expected)
        tight = p["tight_split"]
        self.assertEqual(tight["continuity_joint"]["closes"][2]["discretionary_status"], "unfunded")
        self.assertEqual(tight["joint_all"]["closes"][2]["discretionary_status"], "paid")

    def test_exhaustive_one_close_matches_priority_oracle(self):
        actors = (None, 0, 1)
        for b, o, c, a, due, req, live in product(range(5), actors, actors, (0, 1), range(3), range(4), (False, True)):
            h = r.Close(o, c, a, due, req, live)
            authorities = {
                "custodian_all": (a in (c,), a in (c,)),
                "joint_all": (a in (o,) and a in (c,), a in (o,) and a in (c,)),
                "continuity_joint": (live or o == c == a, o == c == a),
            }
            for arm, (standing_ok, discretion_ok) in authorities.items():
                possible = [(x, y) for x in {0, due} for y in {0, req}
                            if (standing_ok or x == 0) and (discretion_ok or y == 0) and x + y <= b]
                x, y = max(possible)  # Lexicographic whole-amount settlement.
                got = r.settle(arm, b, h)
                self.assertEqual((got["standing_paid"], got["discretionary_paid"], got["closing"]),
                                 (x, y, b - x - y))

    def test_relabeling_actors_preserves_all_settlement_amounts_and_statuses(self):
        for o, c, a in product((None, 0, 1), (None, 0, 1), (0, 1)):
            relabel = {None: None, 0: 8, 1: 4}
            for arm in r.POLICIES:
                left = r.settle(arm, 7, r.Close(o, c, a, 2, 3))
                right = r.settle(arm, 7, r.Close(relabel[o], relabel[c], relabel[a], 2, 3))
                keys = ("standing_paid", "standing_status", "discretionary_paid",
                        "discretionary_status", "closing")
                self.assertEqual(tuple(left[k] for k in keys), tuple(right[k] for k in keys))

    def test_vacant_roles_and_malformed_inputs(self):
        h = r.Close(None, None, 0, 2, 3)
        got = r.settle("continuity_joint", 8, h)
        self.assertEqual((got["standing_paid"], got["discretionary_status"]), (2, "not_authorized"))
        self.assertEqual(r.settle("joint_all", 8, h)["standing_status"], "not_authorized")
        for kwargs in (
            {"office": True}, {"custody": -1}, {"requester": None},
            {"standing_due": -3}, {"discretionary_request": 0.5}, {"standing_channel_live": 1},
        ):
            valid = dict(office=1, custody=2, requester=2, standing_due=2, discretionary_request=3)
            with self.assertRaises(ValueError):
                r.Close(**(valid | kwargs))
        for arm, opening in [("other", 2), ("joint_all", True), ("custodian_all", -2)]:
            with self.assertRaises(ValueError):
                r.run(arm, opening, ())
