import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.political_horizons.gubernatorial_limits import SHA256, fit_raw, source_bytes


class GubernatorialLimitsTests(unittest.TestCase):
    def test_pinned_source_rejects_substitute(self):
        with TemporaryDirectory() as tmp:
            wrong = Path(tmp) / "wrong.dta"
            wrong.write_bytes(b"not the original binary")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                source_bytes(wrong)

    def test_cluster_sum_and_finite_sample_scaling(self):
        import numpy as np
        # Group-level residual scores reinforce one another within state.
        x = np.ones((4, 1))
        y = np.array([2., 4., 6., 8.])
        groups = np.array(["A", "A", "B", "B"])
        b, hc1, cr1 = fit_raw(y, x, groups)
        self.assertAlmostEqual(b[0], 5)
        self.assertAlmostEqual(hc1[0, 0], 5 / 3)
        self.assertAlmostEqual(cr1[0, 0], 4)

    def test_rank_deficiency_rejected(self):
        import numpy as np
        with self.assertRaisesRegex(ValueError, "unidentified"):
            fit_raw(np.arange(4.), np.ones((4, 2)), np.array(["A", "A", "B", "B"]))

    def test_receipt_records_cohorts_and_distinct_uncertainty(self):
        p = (Path(__file__).resolve().parents[1] /
             "political_horizons/gubernatorial_limits_report.json")
        evidence = json.loads(p.read_text())
        self.assertEqual(evidence["source_sha256"], SHA256)
        t4, t5 = (evidence["tables"][k] for k in ("4", "5"))
        tax = t4["tax_log_per_capita"]
        self.assertEqual((tax["n"], tax["n_states"]), (686, 14))
        self.assertGreater(tax["estimates"]["firsttermeligible"]["state_cr1_se"],
                           2 * tax["estimates"]["firsttermeligible"]["hc1_se"])
        lower, upper = tax["leave_one_state_out"]["secondtermlameduck"]
        self.assertLess(lower, 0)
        self.assertGreater(upper, 0)
        bond = t5["borrowing_cost_bps"]
        self.assertEqual((bond["n"], bond["n_states"]), (344, 16))
        self.assertAlmostEqual(bond["estimates"]["secondtermlameduck"]["coefficient"], 12.21, 2)
