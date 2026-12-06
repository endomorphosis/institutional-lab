import csv
from io import StringIO
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from empirical.parcoursup_offer_clock import benchmark as b


def stream(rows):
    out = StringIO()
    w = csv.writer(out, delimiter=";")
    w.writerow((*b.NUM, "session", "cod_aff_form", "select_form"))
    w.writerows(rows)
    out.seek(0)
    return out


class ParcoursupOfferClockTest(unittest.TestCase):
    def test_published_invariants(self):
        r = json.loads((b.HERE/"report.json").read_text())
        self.assertEqual(r["profile"]["rows"], 14252)
        self.assertEqual(r["profile"]["skipped"], 0)
        self.assertEqual(r["profile"]["sessions"], {"2025": 14252})
        a = r["groups"]["all"]
        self.assertEqual(a["offers"], 4140259)
        self.assertEqual(a["acceptances"], 660752)
        self.assertEqual(a["bins"], [255337, 215468, 119256, 70691])
        self.assertEqual(a["pc_early"]["per_formation"], [25175, 56658])
        self.assertEqual(a["pp_late"]["per_formation"], [37692, 69175])
        self.assertEqual(a["pc_early"]["pooled"], [0, 58174])

    def test_exhaustive_small_intersection_tables(self):
        for cells in product(range(4), repeat=4):
            k, a, b_only, neither = cells
            total, left, right = sum(cells), k+a, k+b_only
            lo, hi = b.overlap(total, left, right)
            self.assertLessEqual(lo, k)
            self.assertLessEqual(k, hi)
            for x in range(lo, hi+1):
                self.assertGreaterEqual(min(x, left-x, right-x, total-left-right+x), 0)

    def test_candidate_offer_scope_and_disjoint_unknown_mass(self):
        a = b.summary([(10, 4, 1, 2, 3, 3, 1)])
        self.assertEqual(a["bins"], [1, 1, 1, 1])
        self.assertEqual(a["cutoffs"]["pre_main_end"]["among_accepted"], "3/4")
        self.assertEqual(a["cutoffs"]["pre_main_end"]["all_offer_count"], [3, 9])
        self.assertEqual(a["cutoffs"]["opening"]["among_all_offers"], ["1/10", "7/10"])

    def test_formation_controls_pooling(self):
        a = b.summary([(2, 2, 0, 0, 2, 0, 2), (2, 2, 0, 0, 0, 2, 0)])
        self.assertEqual(a["pc_early"], dict(per_formation=[2,2], pooled=[0,2]))
        self.assertEqual(a["pp_late"], dict(per_formation=[2,2], pooled=[0,2]))

    def test_nonexhaustive_phase_is_reported_without_reclassification(self):
        a = b.summary([(8, 4, 1, 2, 3, 2, 1)])
        self.assertEqual(a["phase_residual"], 1)
        self.assertEqual(a["phase_residual_rows"], 1)
        self.assertEqual(a["pc_early"]["per_formation"], [0, 1])

    def test_missing_and_key_reconciliation(self):
        profile, groups = b.read_rows(stream([(4, 2, 0, 1, 1, 1, 1, 2025, "A", ""),
                                              (4, "", 0, 1, 1, 1, 1, 2025, "A", "A"),
                                              (0, 0, 0, 0, 0, 0, 0, 2025, "", "B")]))
        self.assertEqual((profile["included"], profile["skipped"]), (2, 1))
        self.assertEqual((profile["blank_keys"], profile["duplicate_keys"]), (1, 1))
        self.assertEqual(profile["missing"]["acc_tot"], 1)
        self.assertIn("(missing)", groups)
        zero = b.summary(groups["B"])["cutoffs"]["opening"]
        self.assertIsNone(zero["among_accepted"])
        self.assertEqual(zero["among_all_offers"], [None, None])

    def test_invalid_non_nested_inconsistent_and_numeric(self):
        for vals in ((3, 2, 1, 0, 1, 1, 1), (2, 3, 1, 1, 1, 1, 1),
                     (2, 1, "1.0", 1, 1, 1, 0), (3, 2, 0, 1, 1, 0, 3), (3, 2, 0, 1, 1, 1, 2)):
            with self.subTest(vals=vals), self.assertRaises(ValueError):
                b.read_rows(stream([(*vals, 2025, "A", "g")]))

    def test_changed_source_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"parcoursup2025.csv"
            p.write_text("changed")
            with self.assertRaisesRegex(ValueError, "raw source mismatch"):
                b.build_report(Path(td))
