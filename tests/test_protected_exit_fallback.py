import json
from pathlib import Path
import unittest

from institutional_lab.protected_exit_fallback import (
    ARMS, CHOICES, LEDGERS, TAPES, final_routes, margin4, paired_grid, profiles, report,
)


class ProtectedExitFallbackTests(unittest.TestCase):
    def test_only_one_completed_route_per_person_and_seat(self):
        for arm in ARMS:
            for choice in CHOICES:
                if arm == "exclusive" and choice == "standby_b":
                    continue
                for x, y in TAPES:
                    for lag in (0, 1, 200):
                        xb, yb, yc, zc = final_routes(x, y, arm, choice, lag)
                        self.assertEqual(xb, int(x))
                        self.assertLessEqual(yb + yc, int(y))
                        self.assertLessEqual(xb + yb, 1)
                        self.assertLessEqual(yc + zc, 1)

    def test_reservation_and_inclusive_reoffer(self):
        # Denial restores Y's fallback, but gives no Z reoffer.
        for lag in (0, 1):
            self.assertEqual(final_routes(True, True, "protected", "standby_b", lag), (1, 0, 1, 0))
            self.assertEqual(final_routes(True, True, "unprotected", "standby_b", lag), (1, 0, 0, 1))
            self.assertEqual(final_routes(False, False, "protected", "standby_b", lag), (0, 0, 0, 1))
        self.assertEqual(final_routes(False, True, "protected", "standby_b", 0), (0, 1, 0, 1))
        self.assertEqual(final_routes(False, True, "protected", "standby_b", 1), (0, 1, 0, 0))

    def test_no_y_and_no_b_vacancy_preserve_ties(self):
        _, at_zero = profiles((2, 0, 2, 0), "protected", 1)
        self.assertEqual(at_zero, CHOICES)
        _, no_b_vacancy = profiles((0, 0, 2, 2), "protected", 1)
        self.assertEqual(no_b_vacancy, ("direct_c", "standby_b"))
        _, unprotected = profiles((0, 0, 2, 2), "unprotected", 1)
        self.assertEqual(unprotected, ("direct_c",))

    def test_no_x_competition_retains_late_displacement(self):
        rows0, best0 = profiles((0, 4, 0, 0), "protected", 0)
        rows1, best1 = profiles((0, 4, 0, 0), "protected", 1)
        self.assertEqual(best0, best1)
        self.assertEqual(best0, ("standby_b",))
        self.assertEqual((rows0[best0[0]]["exits4"], rows1[best1[0]]["exits4"]), (8, 4))
        self.assertEqual((rows0[best0[0]]["y_score4"], rows1[best1[0]]["y_score4"]), (40, 40))

    def test_worked_fixtures_and_signed_loss(self):
        t = (0, 2, 0, 2)
        row_e = profiles(t, "exclusive", 0)[0]["direct_c"]
        row_u = profiles(t, "unprotected", 0)[0]["standby_b"]
        timely = profiles(t, "protected", 0)[0]["standby_b"]
        late = profiles(t, "protected", 1)[0]["standby_b"]
        rows = (row_e, row_u, timely, late)
        self.assertEqual([r["exits4"] for r in rows], [6, 8, 8, 6])
        self.assertEqual([r["y_score4"] for r in rows], [16, 20, 28, 28])
        self.assertEqual([margin4(r, (41, 6, 5)) for r in rows], [9, 1, -1, 9])
        self.assertEqual([margin4(r, (41, 6, -5)) for r in rows], [9, 41, 19, 9])

    def test_reoffer_changes_no_routes_other_than_z_at_same_standby(self):
        for r in paired_grid():
            t, lag = r["tickets"], r["lag"]
            u = r["arms"]["unprotected"][0]["standby_b"]
            p = r["arms"]["protected"][0]["standby_b"]
            self.assertEqual(p["routes4"][:2], u["routes4"][:2])
            self.assertEqual(p["routes4"][2], t[3])
            self.assertEqual(p["exits4"] - u["exits4"], -lag * t[1])
            for ledger in LEDGERS:
                z_loss = ledger[2]
                self.assertEqual(margin4(p, ledger) - margin4(u, ledger),
                                 (z_loss - 6) * t[3] + lag * z_loss * t[1])

    def test_full_grid_and_report_fixture(self):
        grid = paired_grid()
        self.assertEqual(len({(r["tickets"], r["lag"]) for r in grid}), 70)
        p = Path(__file__).resolve().parents[1] / "validation/protected_exit_fallback/report.json"
        self.assertEqual(json.loads(json.dumps(report(grid))), json.loads(p.read_bytes()))

    def test_reject_invalid_domains(self):
        for lag in (-1, True, 0.5):
            with self.assertRaises(ValueError):
                final_routes(True, True, "protected", "standby_b", lag)
        with self.assertRaises(ValueError):
            final_routes(True, True, "exclusive", "standby_b", 0)
        for tickets in ((2, 1, 2, -1), (True, 1, 1, 1), (1, 1, 1, 0), (4, 0, 0)):
            with self.assertRaises(ValueError):
                profiles(tickets, "protected", 0)
