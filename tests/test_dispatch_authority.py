from hashlib import sha256
import json
from pathlib import Path
import unittest

from institutional_lab import dispatch_authority as model
from institutional_lab.protected_exit_fallback import canonical, profiles


class DispatchAuthorityTests(unittest.TestCase):
    def compare(self, *, tickets=(0, 2, 0, 2), authority="host", treasury=1, reserve=1,
                loss=5, gain=4):
        early, by = profiles(tickets, "protected", 0)
        late, ly = profiles(tickets, "protected", 1)
        self.assertEqual(by, ly)
        return model.policy_rows(early["standby_b"], late["standby_b"], authority=authority,
                                 treasury=treasury, reserve=reserve, on_call=3, z_loss=loss, host_gain=gain)

    def test_equal_cash_control_changes_extraction_sign(self):
        for authority, selected, margin, exits in (("origin", "late", 9, 6), ("host", "reserve", -1, 8)):
            policies, best = self.compare(authority=authority)
            self.assertEqual(best, (selected,))
            self.assertEqual(policies[selected]["origin_extraction_margin4"], margin)
            self.assertEqual(policies[selected]["exits4"], exits)
        m, _ = self.compare()
        self.assertEqual(m["reserve"]["host_increment4"], 4)
        self.assertEqual(m["late"]["routes4"][:3], m["reserve"]["routes4"][:3])

    def test_signed_loss_and_host_value_reverse_who_invests(self):
        self.assertEqual(self.compare(authority="origin", loss=-5, gain=1)[1], ("reserve",))
        self.assertEqual(self.compare(authority="host", loss=-5, gain=1)[1], ("late",))

    def test_positive_call_expected_payoff_does_not_fund_upfront_cost(self):
        for cash, choice in ((2, "late"), (3, "on_call")):
            policies, best = self.compare(tickets=(0,1,0,3), treasury=cash, reserve=2)
            self.assertEqual(best, (choice,))
            self.assertEqual(policies["on_call"]["controller_delta4"], 1)
            self.assertEqual(policies["on_call"]["cash_required"], 3)
            self.assertEqual(policies["on_call"]["affordable"], cash == 3)
            self.assertEqual(policies["reserve"]["controller_delta4"], -4)

    def test_both_kinds_of_ties_are_returned(self):
        self.assertEqual(self.compare(treasury=2, reserve=2)[1], ("late", "reserve"))
        self.assertEqual(self.compare(tickets=(0,4,0,0), treasury=3, reserve=3)[1], ("reserve", "on_call"))

    def test_no_release_control(self):
        p, b = self.compare(tickets=(0,0,0,4), treasury=3)
        self.assertEqual(b, ("late", "on_call"))
        self.assertEqual({row["z_extra4"] for row in p.values()}, {0})
        self.assertEqual(p["on_call"]["cost4"], 0)

    def test_invalid_budget_and_bad_physical_projection(self):
        for kwargs in ({"treasury":True}, {"reserve":0}, {"gain":-1}, {"treasury":-1}, {"authority":"both"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.compare(**kwargs)
        early, _ = profiles((0,2,0,2), "protected", 0)
        late, _ = profiles((0,2,0,2), "protected", 1)
        altered = early["standby_b"] | {"routes4": [3,0,0,0]}
        with self.assertRaises(ValueError):
            model.policy_rows(altered, late["standby_b"], authority="host", treasury=1, reserve=1,
                              on_call=3, z_loss=5, host_gain=4)

    def test_exact_grid_receipt_and_tie_counts(self):
        rows = list(model.grid())
        report = model.report(rows)
        path = Path(__file__).resolve().parents[1] / "validation/dispatch_authority/report.json"
        self.assertEqual(json.loads(json.dumps(report)), json.loads(path.read_bytes()))
        self.assertEqual(report["full_grid_sha256"], sha256((canonical(rows)+"\n").encode()).hexdigest())
        self.assertEqual(report["matched_cells_with_every_y_tie"], 1320)
        self.assertEqual(report["summary"]["matched_best_pairs"], 2218)
        self.assertTrue(any(r["y_choice"] == "direct_c" for r in rows))


if __name__ == "__main__":
    unittest.main()
