"""Verify sharp bounds, admissible inputs and deterministic replay."""
from fractions import Fraction
import json
import unittest

from empirical.civil_docket import burden


class CivilDocketBurdenTest(unittest.TestCase):
    def test_integer_set_against_fraction_search(self):
        for aged in (1, 3, 8):
            for k in (1, 2, 10, 62, 63, 180, 330, 500, 667, 999, 1000):
                lo = Fraction(2 * k - 1, 2000)
                hi = Fraction(2 * k + 1, 2000)
                candidates = [n for n in range(aged, 2000 * aged + 1)
                              if lo <= Fraction(aged, n) <= hi]
                if candidates:
                    start, stop = burden.docket_bounds(aged, k)
                    self.assertEqual(list(range(start, stop + 1)), candidates)
                else:
                    with self.assertRaisesRegex(ValueError, "no integer"):
                        burden.docket_bounds(aged, k)

    def test_rejects_undefined_and_invalid_bands(self):
        for row in ((0, 0), (1, 0), (1, 1001), (None, 4), (1, None),
                    (True, 63), (1, True), (1, 63.0), (-1, 63)):
            with self.subTest(row=row), self.assertRaises(ValueError):
                burden.docket_bounds(*row)

    def test_pooled_extrema_attained_on_small_dockets(self):
        rows = [{burden.N: 1, burden.A: 62}, {burden.N: 2, burden.A: 25}]
        # 1/16 displays 6.2 under the closed band, and 2/n admits multiple n.
        x = burden.summarize(rows)
        eligible = [[n for n in range(r[burden.N], 100)
                     if abs(Fraction(1000 * r[burden.N], n) - r[burden.A]) <= Fraction(1, 2)]
                    for r in rows]
        shares = [Fraction(3, a + b) for a in eligible[0] for b in eligible[1]]
        self.assertEqual(x["aged_share"], [min(shares), max(shares)])

    def test_observed_reversals_and_rounded_ambiguity(self):
        result = burden.build(json.loads((burden.HERE / "observations.json").read_text()))
        change = result["changes"]
        all_rows = change["all_covered_districts"]
        self.assertEqual(all_rows["aged_count_change"], 1488)
        self.assertEqual(all_rows["aged_share_direction"], "decrease")
        self.assertEqual(change["First"]["mean_displayed_district_share_direction"], "decrease")
        self.assertEqual(change["First"]["aged_share_direction"], "increase")
        self.assertEqual(change["Second"]["aged_share_direction"], "not_strictly_ordered")
        self.assertEqual(result["levels"]["2025"]["all_covered_districts"]["eligible_pending_bounds"],
                         [410537, 413818])
        self.assertEqual(result["levels"]["2026"]["all_covered_districts"]["eligible_pending_bounds"],
                         [470698, 475603])

    def test_report_reproduces_byte_for_byte(self):
        source = json.loads((burden.HERE / "observations.json").read_text())
        self.assertEqual(burden.render(source), (burden.HERE / "burden_report.json").read_text())
