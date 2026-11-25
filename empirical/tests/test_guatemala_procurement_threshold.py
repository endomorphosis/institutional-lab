from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

from empirical.guatemala_procurement_threshold import replay as r


class GuatemalaProcurementThresholdTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path(r.__file__).with_name("report.json").read_text())

    def test_boundaries_do_not_conflate_exact_and_below(self):
        self.assertIsNone(r.side(87999, 90000, 2000))
        self.assertEqual(r.side(88000, 90000, 2000), "below")
        self.assertEqual(r.side(90000, 90000, 2000), "exact")
        self.assertEqual(r.side(92000, 90000, 2000), "above")
        self.assertIsNone(r.side(92001, 90000, 2000))

    def test_author_capacity_split_uses_era_and_strict_inequality(self):
        for year, cutoff in ((2015, ".2081"), (2016, ".3901")):
            self.assertEqual(r.capacity_group(year, cutoff), "low")
        self.assertEqual(r.capacity_group(2015, ".3"), "high")
        self.assertEqual(r.capacity_group(2016, ".3"), "low")
        self.assertEqual(r.capacity_group(2016, ""), "missing")

    def test_archive_counts_use_winner_rows_not_all_bids(self):
        years = self.data["connections_by_year"].values()
        totals = {
            group: tuple(sum(y[group][column] for y in years) for column in range(3))
            for group in r.GROUPS
        }
        self.assertEqual(totals["connected"], (32501, 21331, 13356))
        self.assertEqual(totals["not_connected"], (64526, 33292, 19522))
        self.assertEqual(sum(x[0] for x in totals.values()), self.data["bid_rows"])
        self.assertEqual(sum(x[1] for x in totals.values()), self.data["winning_bid_rows"])
        self.assertEqual(sum(self.data["winning_rows_by_reported_winner_count"].values()), 54623)

    def test_three_independent_slices_reconcile_at_threshold(self):
        modes = self.data["nearby_centers_width_2000_by_mode"]["90000"]
        years = self.data["threshold_90000_width_2000_by_year"]
        groups = self.data["threshold_90000_by_capacity_connection"]["2000"]
        self.assertEqual(modes["direct_purchase"], [5510, 280, 1])
        counts = [5520, 283, 16]
        for table in (modes.values(), years.values(), [v for g in groups.values() for v in g.values()]):
            self.assertEqual([sum(row[i] for row in table) for i in range(3)], counts)
        diagnostics = self.data["threshold_90000_width_2000_diagnostics"]
        self.assertEqual(Fraction(diagnostics["direct_purchase_fraction_of_below"]), Fraction(5510, 5520))
        self.assertEqual(Fraction(diagnostics["post_2015_fraction_of_below"]), Fraction(5436, 5520))

    def test_no_group_is_immune_to_asymmetry(self):
        for groups in self.data["threshold_90000_by_capacity_connection"].values():
            for conn in groups.values():
                for below, exact, above in conn.values():
                    self.assertGreater(below, 10 * above)
                    self.assertGreater(exact, 0)

    def test_wrong_input_fails_digest_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.tab"
            path.write_bytes(b"truncated")
            with self.assertRaisesRegex(ValueError, "export SHA-256"):
                r.report(path)
