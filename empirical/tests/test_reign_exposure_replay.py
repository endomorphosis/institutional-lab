import csv
import sqlite3
import unittest
from fractions import Fraction as F
from itertools import product

from empirical.succession.reign_exposure_replay import durations, replay, report
from empirical.succession.ruler_records import ROOT, Record


def record(reign, first, last, accession, printed, terminal):
    return Record(1, reign, reign, first, last, accession, printed, terminal, 0, 0, 0, 0, 0)


class ReignExposureReplayTests(unittest.TestCase):
    def test_bounds_against_every_synthetic_completion(self):
        rows = [record(1, 100, 100, 100, 102, 0), record(2, 101, 102, 101, 102, 1),
                record(3, 104, 105, 103, 105, 1), record(4, 106, 107, 106, 109, 0)]
        self.assertEqual(durations(rows, 4), ([1, 2, 2], [4, 2, 4], [3, 2, 4]))
        q = F(2, 3)
        for cap in range(1, 6):
            lo, hi, printed = durations(rows, cap)
            actual, naive, means = [], [], []

            def loss(h):
                return F(17)+5*sum(q**t for t in range(1, h))

            for ds in product(*(range(a, b+1) for a, b in zip(lo, hi))):
                m = F(sum(ds), len(ds))
                a = m.numerator//m.denominator
                means.append(m)
                actual.append(sum(map(loss, ds))/len(ds))
                naive.append((a+1-m)*loss(a)+(m-a)*loss(a+1))
            out = replay(rows, cap, q, 17, 5, 24)
            for key, xs in (("mean_horizon_bounds", means), ("exposure_loss_bounds", actual),
                            ("mean_only_loss_bounds", naive)):
                self.assertEqual(out[key], [min(xs), max(xs)])
            self.assertEqual(out["printed_end_sensitivity"]["expected_loss"],
                             sum(map(loss, printed))/len(printed))
            edge = replay(rows, cap, 1, 17, 5, 24)
            self.assertEqual(edge["exposure_loss_bounds"], edge["mean_only_loss_bounds"])

    def test_archival_replay_against_independent_sql_survival_counts(self):
        r = report()
        self.assertEqual((r["all_records"], r["late_entry_exclusions"]), (723, 7))
        b, g = r["first_public_gap"], r["stationary_public_tail"]
        with sqlite3.connect(":memory:") as c, (ROOT/"reigns.csv").open() as f:
            c.execute("CREATE TABLE reigns(first INT, last INT, accession INT, printed INT, ended INT)")
            c.executemany("INSERT INTO reigns VALUES(?,?,?,?,?)",
                          ((x["first"], x["last"], x["accession"], x["printed_end"], x["terminal_observed"])
                           for x in csv.DictReader(f)))
            n = c.execute("SELECT COUNT(*) FROM reigns WHERE first=accession").fetchone()[0]
            self.assertEqual(n, 716)
            for cap in (45, 89):
                counts = c.execute("""
                  WITH RECURSIVE time(t) AS (SELECT 1 UNION ALL SELECT t+1 FROM time WHERE t+1 < ?)
                  SELECT t, SUM(last-accession+1 > t),
                    SUM(last-accession+1 > t OR ended=0), SUM(printed-accession+1 > t)
                  FROM time CROSS JOIN reigns WHERE first=accession GROUP BY t ORDER BY t
                """, (cap,)).fetchall()
                for q, out in r["cases"][str(cap)].items():
                    expect = [b+g*sum(F(row[j], n)*F(q)**row[0] for row in counts) for j in (1, 2, 3)]
                    self.assertEqual(out["exposure_loss_bounds"], expect[:2])
                    self.assertEqual(out["printed_end_sensitivity"]["expected_loss"], expect[2])
                    self.assertEqual(out["mean_horizon_bounds"],
                                     [1+F(sum(row[j] for row in counts), n) for j in (1, 2)])
        case = r["cases"]["45"]["0.99"]
        self.assertEqual(case["decision_with_duration_distribution"], "strict_deviation_for_all_completions")
        self.assertEqual(case["decision_with_mean_only"], "strict_restraint_for_all_completions")
        self.assertEqual(r["cases"]["89"]["0.99"]["decision_with_duration_distribution"],
                         "no_uniform_strict_decision")
        self.assertEqual([round(x, 2) for x in case["exposure_loss_bounds"]],
                         [F("1543645.79"), F("1582658.76")])
        self.assertEqual([round(x, 2) for x in case["mean_only_loss_bounds"]],
                         [F("1601431.71"), F("1642495.55")])

    def test_validation(self):
        with self.assertRaises(ValueError):
            durations([], 1)
        with self.assertRaises(ValueError):
            durations([record(1, 10, 10, 10, 11, 1)], 10)
        with self.assertRaises(ValueError):
            durations([record(1, 10, 10, 10, 10, 1)], True)
