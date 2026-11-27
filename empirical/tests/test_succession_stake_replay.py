import csv
import sqlite3
import unittest
from fractions import Fraction as F
from itertools import product

from empirical.succession.natural_ends import ROOT as TERMINALS
from empirical.succession.ruler_records import ROOT as REIGNS, Record
from empirical.succession.succession_stake_replay import assess, replay, report


def record(i, last, ended):
    return Record(1, i, i, 100, last, 100, last+int(not ended), ended, 0, 0, 0, 0, 0)


class SuccessionStakeReplayTests(unittest.TestCase):
    def test_joint_sharp_bounds_exhaustively(self):
        rows = [record(1, 102, 1), record(2, 101, 1), record(3, 101, 0), record(4, 100, 0)]
        cap = 5
        d = F(4, 5)
        case = replay(rows, {(1, 1): 1, (1, 2): 0}, cap, d, 10, 7, 21)

        def loss(h):
            return F(10)+7*sum(d**t for t in range(1, h))

        for x in (F(0), F(1, 3), F(1)):
            vals = []
            for h, j, k, v in product(range(2, 6), range(1, 6), (0, 1), (0, 1)):
                amount = sum(loss(s)+x*f*(loss(cap)-loss(s))
                             for s, f in ((3, 1), (2, 0), (h, k), (j, v))) / 4
                vals.append(amount)
            self.assertEqual(assess(case, x, 21)["cost_bounds"], [min(vals), max(vals)])
        th = case["retention_thresholds_if_positive_slope"]
        for k, j in (("strict_deviation_below", 1), ("strict_restraint_above", 0)):
            if 0 <= th[k] <= 1:
                self.assertEqual(assess(case, th[k], 21)["cost_bounds"][j], 21)

    def test_historical_results_use_joint_sql_tail_counts(self):
        result = report()
        b, g = result["first_public_gap"], result["stationary_public_tail"]
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE reign(p,i,a,z,eligible,ended)")
            db.execute("CREATE TABLE terminal(p,i,k,PRIMARY KEY(p,i))")
            with (REIGNS/"reigns.csv").open() as f:
                db.executemany("INSERT INTO reign VALUES (?,?,?,?,?,?)",
                               ((int(r["polity"]), int(r["reign"]), int(r["accession"]), int(r["last"]),
                                 int(r["accession"] == r["first"]), int(r["terminal_observed"]))
                                for r in csv.DictReader(f)))
            with (TERMINALS/"terminal_codes.csv").open() as f:
                db.executemany("INSERT INTO terminal VALUES (?,?,?)",
                               ((int(r["polity"]), int(r["reign"]), int(r["successor_close_family"]))
                                for r in csv.DictReader(f)))
            for key, case in result["cases"].items():
                cap, ds = key.split("_bins_at_")
                discount = F(ds)
                n, seen, close = db.execute("""
                    SELECT COUNT(*), SUM(ended), SUM(k) FROM reign LEFT JOIN terminal USING(p,i)
                    WHERE eligible=1""").fetchone()
                self.assertEqual((n, seen, close), (716, 702, 482))
                counts = db.execute("""
                    WITH RECURSIVE t(j) AS (SELECT 1 UNION ALL SELECT j+1 FROM t WHERE j+1<?)
                    SELECT j, SUM(z-a>=j), SUM(z-a>=j OR ended=0),
                        SUM(k=1 AND z-a<j), SUM(ended=1 AND z-a<j)
                    FROM t CROSS JOIN reign LEFT JOIN terminal USING(p,i)
                    WHERE eligible=1 GROUP BY j ORDER BY j""", (int(cap),)).fetchall()
                total = lambda i: g*sum(discount**row[0]*row[i] for row in counts)
                self.assertEqual([b+total(1)/n, b+total(2)/n], case["cost_without_retention"])
                self.assertEqual(total(3)/n, case["additional_cost_per_unit_retention"])
                self.assertEqual(case["observed_terminal_only"], {
                    "paired_remaining_loss": total(3)/seen,
                    "remaining_loss_if_independent": close*total(4)/seen**2,
                })
        ref = result["cases"]["45_bins_at_.99"]
        self.assertEqual(ref["outcomes_by_retention"]["0"], "strict_deviation_for_all_completions")
        self.assertEqual(ref["outcomes_by_retention"]["0.04"], "no_uniform_strict_decision")
        self.assertEqual(ref["outcomes_by_retention"]["0.07"], "strict_restraint_for_all_completions")
        self.assertEqual(result["cases"]["45_bins_at_.95"]["outcomes_by_retention"]["1"],
                         "strict_deviation_for_all_completions")

    def test_zero_slope_and_invalid_inputs(self):
        rows = [record(1, 100, 0)]
        c = replay(rows, {}, 1, ".99", 10, 5, 10)
        self.assertEqual(c["additional_cost_per_unit_retention"], 0)
        self.assertIsNone(c["retention_thresholds_if_positive_slope"]["strict_restraint_above"])
        self.assertEqual(assess(c, 1, 10)["outcome"], "tie_for_all_completions")
        with self.assertRaises(ValueError):
            replay(rows, {(1, 1): 1}, 1, ".99", 10, 5, 10)
        with self.assertRaises(ValueError):
            assess(c, "1.01", 10)
