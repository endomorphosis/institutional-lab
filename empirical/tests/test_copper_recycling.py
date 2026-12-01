"""Offline USGS row accounting and exact circular-kernel fixture checks."""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.copper_recycling import assay as a


class CopperRecyclingTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(a.SOURCE.read_bytes())

    def test_frozen_report_bytes(self):
        actual = json.dumps(a.report(self.rows), default=str, sort_keys=True, indent=2) + "\n"
        self.assertEqual(actual.encode(), Path(a.__file__).with_name("report.json").read_bytes())

    def test_2004_trade_stock_and_distinct_domestic_rows(self):
        r = a.historic_accounts(self.rows["historic"])
        self.assertEqual(r["domestic_generation_recovered_share"], F(772, 1920))
        self.assertEqual(r["exported_share_of_actual_old_scrap_supply"], F(633, 855))
        self.assertEqual(r["figure_domestic_sector_sum"], 221)
        self.assertEqual(r["equation_consumed_minus_figure_sector_sum"], 9)
        self.assertEqual(r["usgs_old_scrap_efficiency"], F(863, 2003))
        self.assertEqual(r["residuals"], dict(
            generated_minus_recovered_and_unrecovered=-2,
            reported_theoretical_minus_component_sum=-3,
            reported_actual_minus_recovered_imports_and_draw=0,
            reported_actual_minus_export_and_domestic_sector_sum=1,
        ))

    def test_manufacturing_and_trade_do_not_change_historic_generation_ratio(self):
        h = self.rows["historic"]
        base = a.historic_accounts(h)
        h["new_scrap_generated_and_consumed"] = 999
        self.assertEqual(a.historic_accounts(h), base)
        h["old_scrap_exports"] -= 10
        changed = a.historic_accounts(h)
        self.assertEqual(changed["domestic_generation_recovered_share"],
                         base["domestic_generation_recovered_share"])
        self.assertEqual(changed["usgs_old_scrap_efficiency"], F(853, 2003))

    def test_2025_uses_refined_trade_and_stock_increase(self):
        m = self.rows["modern"]
        r = a.modern_accounts(m)
        self.assertEqual(r["scrap_share_of_reconstructed_supply"], F(920, 2973))
        self.assertEqual(r["manufacturing_share_of_scrap_derived_output"], F(760, 920))
        self.assertEqual(r["apparent_reported_minus_reconstructed"], -13)
        m["refined_stock_end_current_year_estimate"] = 123
        self.assertEqual(a.modern_accounts(m)["scrap_share_of_reconstructed_supply"], F(920, 3300))

    def test_rejects_bad_units_denominator_or_count(self):
        for section, key, value in [("", "unit", "tons of scrap"),
                                    ("historic", "old_generated", 0),
                                    ("historic", "old_scrap_imports", True),
                                    ("modern", "refined_exports_estimate", 10000)]:
            rows = deepcopy(self.rows)
            (rows[section] if section else rows)[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                a.report(rows)

    def test_equal_returns_hide_stages_and_resource_bills(self):
        for c, p, expected in [(F(2, 5), F(1), (40, 60, 0, 41)),
                               (F(4, 5), F(1, 2), (80, 20, 40, 81))]:
            with self.subTest(collection=c, processing=p):
                r = a.kernel_receipt(c, p)
                collected, missed, residue, bill = expected
                self.assertEqual(r, dict(retired=100, collected=collected, processed=collected,
                                         not_collected=missed, returned_refined=40, processing_loss=residue,
                                         energy_used=bill, labor_used=bill))
                self.assertEqual(r["retired"], r["not_collected"]+r["returned_refined"]+r["processing_loss"])
