import csv
import sqlite3
import unittest
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F

from empirical.borrowit_ct.audit import ROOT, report, rounded_cent


class BorrowItCtAuditTests(unittest.TestCase):
    def test_independent_sql_counters_and_decimal_award_checks(self):
        with (ROOT/"fy2026.csv").open() as f, sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE q(id INT,l INT,b INT,n INT,base INT,bonus INT,whole INT)")
            db.executemany("INSERT INTO q VALUES(?,?,?,?,?,?,?)",
                           ((r["source_text_line"], r["lent"], r["borrowed"], r["net_loans"],
                             r["base_cents"], r["bonus_cents"], r["expected_whole_dollars"])
                            for r in csv.DictReader(f)))
            self.assertEqual(db.execute("""
                SELECT COUNT(*),SUM(l),SUM(b),SUM(n),SUM(n>0),SUM(MAX(0,n)),
                       SUM(base),SUM(bonus),SUM(whole),SUM(CASE WHEN n>0 THEN whole ELSE 0 END)
                FROM q""").fetchone(), (190,2626241,2657476,-25902,71,1074965,
                                        35181894,35181908,703638,619443))
            self.assertEqual(db.execute("SELECT id,b+n,l FROM q WHERE l-b<>n").fetchall(),
                             [(181,5333,0)])
            rows = db.execute("SELECT CASE WHEN l-b<>n THEN b+n ELSE l END,MAX(0,n),base,bonus "
                              "FROM q ORDER BY id").fetchall()
        gross = sum(row[0] for row in rows)
        net = sum(row[1] for row in rows)
        for l,n,base,bonus in rows:
            expected = lambda w,den: (Decimal(w)*35181900/den).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP)
            self.assertEqual((base,bonus), (expected(l,gross),expected(n,net)))
        result = report()
        self.assertEqual(result["award_ledger"]["gross_formula_matching_rows_under_sensitivity"], 190)
        self.assertEqual(result["award_ledger"]["raw_gross_formula_nonmatching_rows"], 171)

    def test_aggregate_concentrations_and_single_row_inverse(self):
        r = report()
        c = r["fixed_budget_comparison"]
        self.assertEqual(c["published_top5_share"], F(158208,703638))
        self.assertEqual(c["published_share_for_positive_net_rows"], F(619443,703638))
        self.assertLess(c["gross_only_descriptive_top5_share_under_sensitivity"],
                        c["published_top5_share"])
        self.assertEqual([x for x in range(5200,5500)
                          if rounded_cent(F(35181900*x,2626241+x))==71298], [5333])
