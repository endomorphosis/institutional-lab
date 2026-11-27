import csv
import json
import sqlite3
import unittest
from fractions import Fraction as F
from pathlib import Path

from empirical.borrowit_ct.aggregation import displayed_label, report, reprice
from empirical.borrowit_ct.audit import load
from empirical.borrowit_ct.marginal import weights

DATA = Path(__file__).resolve().parents[1] / "borrowit_ct"


class BorrowITAggregationTests(unittest.TestCase):
    def test_independent_sql_for_all_labels(self):
        with (DATA / "fy2026.csv").open(newline="") as f:
            source = list(csv.DictReader(f))
        for mode in (False, True):
            with sqlite3.connect(":memory:") as db:
                db.execute("CREATE TABLE loan(name text, lent integer, borrowed integer)")
                db.executemany("INSERT INTO loan VALUES (?,?,?)", [
                    (r["town_library"], (5333 if mode and r["town_library"] ==
                                         "Waterbury - Silas Bronson Library" else int(r["lent"])),
                     int(r["borrowed"])) for r in source
                ])
                sql = db.execute("""
                    SELECT substr(name,1,instr(name,' - ')-1), count(*),
                           sum(lent), sum(lent-borrowed),
                           sum(max(0,lent-borrowed)), sum(max(0,borrowed-lent)),
                           max(0,sum(lent-borrowed))
                    FROM loan GROUP BY 1
                """).fetchall()
            nsum = sum(r[3] for r in sql)
            self.assertEqual(nsum, -25902 if mode else -31235)
            pre_total, post_total = sum(r[4] for r in sql), sum(r[6] for r in sql)
            calc = reprice(weights(load(), mode))
            self.assertEqual(len(calc), len(sql))
            exact_bonus_sum = F(0)
            all_base = F(0)
            for label, n, gross, signed, pre, deficit, post in sql:
                row = calc[label]
                self.assertEqual((row["library_rows"], row["signed_net"]), (n, signed))
                self.assertEqual((row["row_floor_bonus_weight"], row["group_floor_bonus_weight"]),
                                 (pre, post))
                self.assertEqual(row["weight_removed"], min(pre, deficit))
                delta = F(35181900*(pre*(pre_total-post_total) -
                                    (pre-post)*pre_total), pre_total*post_total)
                exact_bonus_sum += delta
                all_base += F(35181900*gross, sum(r[2] for r in sql))
                self.assertEqual(row["bonus_change_cents"], delta)
                self.assertEqual(row["base_change_cents"], 0)
            self.assertEqual(all_base, 35181900)
            self.assertEqual(exact_bonus_sum, 0)

    def test_witnesses_and_retained_report(self):
        r = report()
        self.assertEqual(r["library_rows"], 190)
        for mode in ("raw_gross_and_recomputed_net", "one_row_reconciliation_sensitivity"):
            m = r[mode]
            self.assertEqual((m["labels"], m["multi_row_labels"]), (165, 18))
            self.assertEqual((m["labels_losing_bonus"], m["labels_unchanged"],
                              m["labels_gaining_bonus"]), (7, 99, 59))
            self.assertEqual((m["row_floor_bonus_weight"], m["group_floor_bonus_weight"]),
                             (1074965, 1073116))
            self.assertEqual(m["base_changed_labels"], 0)
            self.assertEqual(m["bonus_pool_conservation_residual_cents"], 0)
            self.assertEqual(m["labels_with_weight_removed"]["Derby"]["weight_removed"], 513)
            d = m["example_no_weight_change"]["Darien"]
            self.assertEqual(d["weight_removed"], 0)
            self.assertGreater(d["bonus_change_cents"], 0)
            self.assertEqual(m["example_no_weight_change"]["Waterbury"]["bonus_change_cents"], 0)
        self.assertEqual((DATA / "aggregation_report.json").read_text(),
                         json.dumps(r, indent=2, sort_keys=True, default=str) + "\n")

    def test_label_boundary_and_empty_bonuses(self):
        self.assertEqual(displayed_label("Town - Branch - Subname"), "Town")
        for name in ("Town", " - Library", "Town - "):
            with self.assertRaises(ValueError):
                displayed_label(name)
        with self.assertRaises(ValueError):
            reprice({"Town - First": (10, 4), "Town - Second": (8, -5)})
