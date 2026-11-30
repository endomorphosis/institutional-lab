from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from empirical.qtax_quarter_end.reserve import (
    DC, EXTRACT, FILES, GEOS, STATES, US, build, export, load, required_reserve, workbook,
)


class QuarterEndReserveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(EXTRACT.read_text())
        cls.report = build(cls.data)

    def test_required_reserve_via_independent_balance_search(self):
        for r in product(range(3), repeat=4):
            for annual in range(8):
                observed = required_reserve(r, annual)
                def succeeds(opening_x4):
                    for cash in r:
                        opening_x4 += 4*cash-annual
                        if opening_x4 < 0:
                            return False
                    return True
                best = next(x for x in range(4*annual+1) if succeeds(x))
                self.assertEqual(observed["required_reserve_x4"], best)

    def test_zero_annual_shortfall_does_not_imply_zero_reserve(self):
        row = required_reserve([0, 0, 4, 4], 8)
        self.assertEqual(row["required_reserve_x4"], 16)
        self.assertEqual(row["terminal_gap_x4"], 0)
        self.assertEqual(row["binding_prefix_indices"], [2])

    def test_fixed_nominal_year_deficit_is_retained_in_opening_need(self):
        r = required_reserve([4, 4, 1, 1], 12)
        self.assertEqual(r["required_reserve_x4"], 8)
        self.assertEqual(r["terminal_gap_x4"], 8)

    def test_report_pool_matches_exact_local_prefixes(self):
        windows = self.report["windows"]
        self.assertEqual(len(windows), 5)
        for w in [*windows.values(), self.report["prior_year_comparator"]]:
            local = list(w["local"].values())
            self.assertEqual(len(local), len(STATES))
            self.assertEqual(w["pooled"]["net_prefixes_x4"], [sum(r["net_prefixes_x4"][i] for r in local)
                                                               for i in range(5)])
            need = sum(r["required_reserve_x4"] for r in local)
            self.assertEqual(w["separate_reserve_x4"], need)
            self.assertEqual(w["netting_reduction_x4"], need-w["pooled"]["required_reserve_x4"])
            self.assertGreaterEqual(w["netting_reduction_x4"], 0)

    def test_2024_q2_window_pooling_hides_local_needs(self):
        p = self.report["windows"]["2024-Q2"]
        self.assertEqual(p["pooled"]["required_reserve_x4"], 0)
        self.assertEqual(p["positive_reserve_states"], 13)
        self.assertEqual(F(p["separate_reserve_x4"], 4), F(50798129, 4))

    def test_extract_and_published_geography_reconciliation(self):
        self.assertEqual(export(self.data).encode(), EXTRACT.read_bytes())
        self.assertEqual(len(self.data), len(FILES)*len(GEOS))
        self.assertEqual(len(STATES), 50)
        self.assertNotIn(DC, STATES)
        self.assertNotIn(US, STATES)
        self.assertEqual(self.report["state_sum_minus_published_us"]["2024-Q3"], -16)
        with self.assertRaisesRegex(ValueError, "noncanonical"):
            load("\n".join(EXTRACT.read_text().splitlines()[:-1])+"\n")

    def test_reject_unpinned_workbook_and_invalid_amounts(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "fake.xlsx"
            p.write_bytes(b"unverified")
            with self.assertRaisesRegex(ValueError, "pinned"):
                workbook(p, "2024-Q1")
        for r, a in [([0, 0, 0], 1), ([0, 0, 0, -1], 1), ([0, 0, 0, False], 1),
                     ([0, 0, 0, 0], 1.5)]:
            with self.assertRaises(ValueError):
                required_reserve(r, a)

    def test_offline_report_replays_byte_for_byte(self):
        expected = (EXTRACT.parent / "report.json").read_bytes()
        self.assertEqual(expected, (json.dumps(self.report, sort_keys=True, indent=2)+"\n").encode())
        self.assertFalse(self.report["actual_reserves_estimated"])
        self.assertFalse(self.report["whole_society_validated"])
