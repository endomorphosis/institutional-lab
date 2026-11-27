import csv
import sqlite3
import unittest
from fractions import Fraction as F
from itertools import product

from empirical.succession.natural_ends import ROOT as TERMINALS
from empirical.succession.ruler_records import ROOT as REIGNS, Record
from empirical.succession.successor_clock import clock, payoff, report


def record(p, i, accession, last, ended):
    return Record(p, i, i, accession, last, accession, last+int(not ended), ended, 0, 0, 0, 0, 0)


class SuccessorClockTests(unittest.TestCase):
    def test_overlap_censoring_and_unlinked_completion(self):
        r = (record(1, 1, 100, 101, 1), record(1, 2, 101, 102, 1),
             record(2, 1, 100, 100, 1), record(2, 2, 101, 101, 0),
             record(3, 1, 100, 100, 1))
        kin = {(1, 1): 1, (1, 2): 0, (2, 1): 1, (3, 1): 1}
        cap, q = 4, F(1, 2)
        c = clock(r, kin, cap, q, 10, 5, 12, allow_next_year=True)
        self.assertEqual(c["counts"], {"eligible": 3, "same_year": 1, "next_year": 1,
                                       "linked_terminal_observed": 1, "unlinked": 1})
        cost = lambda h: F(10)+5*sum(q**t for t in range(1, h))
        for rho in (F(0), F(1, 2), F(1)):
            vals = []
            for censored, missing in product(range(1, 5), range(1, 5)):
                # A linked next-year successor contributes its own bins, while
                # sharing the boundary calendar year adds only new years.
                vals.append((2*cost(2)+2*cost(1)+cost(censored)
                             +rho*(cost(3)-cost(2)+cost(min(cap, 1+censored))-cost(1)
                                   +cost(missing)-cost(1)))/5)
            # The replay's own-horizon upper lets the unfinished row
            # outlast observed timing at cap, and also reaches the cap
            # for its linked predecessor. Both extrema are attainable.
            self.assertEqual(payoff(c, rho, 12)["cost_bounds"], [min(vals), max(vals)])
        strict = clock(r, kin, cap, q, 10, 5, 12)
        self.assertEqual(strict["counts"]["unlinked"], 2)
        self.assertLess(strict["additional_cost_per_unit_retention_bounds"][0],
                        c["additional_cost_per_unit_retention_bounds"][0])

    def test_archival_extension_independent_sql_period_counts(self):
        result = report()
        g = result["stationary_public_tail"]
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE rr(p INT,i INT,a INT,f INT,z INT,e INT,PRIMARY KEY(p,i))")
            db.execute("CREATE TABLE term(p INT,i INT,k INT,PRIMARY KEY(p,i))")
            with (REIGNS/"reigns.csv").open() as f:
                db.executemany("INSERT INTO rr VALUES(?,?,?,?,?,?)",
                               ((r["polity"], r["reign"], r["accession"], r["first"],
                                 r["last"], r["terminal_observed"]) for r in csv.DictReader(f)))
            with (TERMINALS/"terminal_codes.csv").open() as f:
                db.executemany("INSERT INTO term VALUES(?,?,?)",
                               ((r["polity"], r["reign"], r["successor_close_family"])
                                for r in csv.DictReader(f)))
            n = db.execute("SELECT COUNT(*) FROM rr WHERE a=f").fetchone()[0]
            self.assertEqual(n, 716)
            for key, case in result["cases"].items():
                cap, setting = key.split("_bins_at_")
                discount, *criterion = setting.split("_")
                c = int(cap)
                max_gap = int("next" in criterion)
                query = """
                    WITH RECURSIVE periods(t) AS (
                      SELECT 1 UNION ALL SELECT t+1 FROM periods WHERE t+1 < ?
                    ), linked AS (
                      SELECT old.a AS start, old.z AS last, new.z AS nextlast, new.e AS nextended
                      FROM rr old JOIN term k ON k.p=old.p AND k.i=old.i AND k.k=1
                      LEFT JOIN rr new ON new.p=old.p AND new.i=old.i+1
                        AND new.a BETWEEN old.z AND old.z+? AND new.a=new.f
                      WHERE old.a=old.f
                    )
                    SELECT t, SUM(start+t <= nextlast),
                        SUM(nextlast IS NULL OR nextended=0 OR start+t <= nextlast)
                    FROM periods CROSS JOIN linked WHERE start+t>last GROUP BY t
                """
                rows = db.execute(query, (c, max_gap)).fetchall()
                q = F(discount)
                bounds = [g*sum(q**t*n_active for t, n_active in ((r[0], r[j]) for r in rows))/n
                          for j in (1, 2)]
                self.assertEqual(bounds, case["additional_cost_per_unit_retention_bounds"])
                self.assertLessEqual(bounds[1], case["full_remainder_slope_for_comparison"])
        main = result["cases"]["45_bins_at_.99_same_or_next_year"]
        self.assertEqual(main["counts"], {"eligible": 444, "same_year": 428, "next_year": 10,
                                          "linked_terminal_observed": 428, "unlinked": 6})
        self.assertEqual(main["outcomes"][".07"], "no_uniform_strict_decision")
        self.assertEqual(main["outcomes"][".12"], "strict_restraint_for_all_completions")
