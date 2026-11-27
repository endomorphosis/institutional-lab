"""Audit the figure hierarchy independently of the retained CSV and assay."""

from fractions import Fraction as F
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.paired_reader_overlap.audit import SOURCE, audit, overlap


class TestPairedReaderOverlap(unittest.TestCase):
    def test_independent_source_reconstruction(self):
        # Fig. 2 branches, not its parent counts; cross-check against study totals.
        all_cases = [487118 - (27008 + 8810 + 3234 + 10970), 27008 + 8810, 3234 + 10970]
        screen = [0, 697, 3024 - 697]
        interval = [911 - (97 + 30 + 20 + 29), 97 + 30, 20 + 29]
        index_or_interval = [x+y for x, y in zip(screen, interval)]
        neither = [x-y for x, y in zip(all_cases, index_or_interval)]
        r = audit()
        for key, counts, excess in [
            ("all_index_cases", all_cases, 23551117212),
            ("index_screen_detected_only", screen, -485809),
            ("interval_diagnosis_only", interval, 127931),
            ("index_screen_or_interval_diagnosis", index_or_interval, 6306464),
            ("neither_recorded_index_nor_interval_diagnosis", neither, 19420531596),
        ]:
            a = r[key]
            z, o, b = counts
            n = z + o + b
            self.assertEqual(a["initial_flags_0_1_2"], counts)
            self.assertEqual(a["observed_both_fraction"], F(b, n))
            # Pool the two flags by drawing a uniformly random reader per case.
            p = sum(F(i*count, 2*n) for i, count in enumerate(counts))
            self.assertEqual(a["upper_endpoint_under_pooled_marginal_independence"], p*p)
            self.assertEqual(a["cross_multiplied_margin"], excess)
            self.assertEqual(a["upper_endpoint_rules_out_exact_independent_fit"], excess > 0)

    def test_every_hidden_marginal_split_stays_below_ceiling(self):
        for z, o, b in product(range(7), repeat=3):
            n = z + o + b
            if not n:
                continue
            result = overlap(z, o, b)
            for i in range(o+1):
                candidate = F(b+i, n) * F(b+o-i, n)
                self.assertLessEqual(
                    candidate, result["upper_endpoint_under_pooled_marginal_independence"]
                )

    def test_rejects_bad_counts_and_wrong_cohort(self):
        for args in ((0, 0, 0), (-1, 1, 1), (True, 1, 1), (1.0, 1, 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                overlap(*args)
        with TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "bad.csv"
            for old, new in (("437096", "392677"), ("97,30", "200000,30"), ("0,735", "0,-1")):
                fixture.write_text(SOURCE.read_text().replace(old, new), encoding="utf-8")
                with self.subTest(new=new), self.assertRaises(ValueError):
                    audit(fixture)
