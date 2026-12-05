"""Exact checks for fixed age-one survival and existing clock receipts."""
from fractions import Fraction as F
import gzip
from itertools import product
import unittest

from empirical.succession import successor_persistent_claim_risk as r


class PersistentClaimRiskTest(unittest.TestCase):
    def test_exact_survival_via_cumulative_failure_masses(self):
        for scale, low, mean in product(range(2, 9), range(8), range(8)):
            if not 0 <= low <= mean < scale:
                continue
            a, p = F(low, scale), F(mean, scale)
            w, redraw, fixed = r.survival_vectors(p, a, 9)
            self.assertEqual(redraw[1], p)
            for age in range(9):
                self.assertEqual(1 - redraw[age], sum((1 - p) * p**j for j in range(age)))
                self.assertEqual(1 - fixed[age], sum(w * (1 - a) * a**j for j in range(age)))
                self.assertGreaterEqual(fixed[age], redraw[age])
                if low < mean and age > 1:
                    self.assertGreater(fixed[age], redraw[age])

    def test_report_replays_exact_frontier(self):
        report = r.report()
        p = r.prior.prior.HERE / "successor_persistent_claim_risk_report.json.gz"
        self.assertEqual(gzip.decompress(p.read_bytes()), r.pretty(report).encode("utf-8"))
        self.assertEqual(report["shared_age_one_survival"], F(199, 200))
        b = report["cases"]["same_or_next_year"]
        self.assertEqual(b["accession_reigns"], 716)
        self.assertEqual(b["latest_tested_strict_delay"]["catch_up_if_still_eligible"],
                         {"199/200": 1, "99/100": 1, "39/40": 2, "19/20": 2, "9/10": 3})
        self.assertEqual(set(b["latest_tested_strict_delay"]["forfeit_before_collection"].values()), {0})
        for v in report["cases"]["same_year"]["latest_tested_strict_delay"].values():
            self.assertEqual(set(v.values()), {None})

    def test_invalid_inputs(self):
        for args in [(1, F(3, 4), 2), (F(3, 4), F(4, 5), 2), (0.9, 0, 3), (0, 0, True)]:
            with self.assertRaises(ValueError):
                r.survival_vectors(*args)
        with self.assertRaises(ValueError):
            r._value((0, -1), (1, 1))
