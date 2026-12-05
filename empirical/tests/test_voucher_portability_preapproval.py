from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.voucher_portability import preapproval as p


class VoucherPortabilityPreapprovalTest(unittest.TestCase):
    def test_complete_and_partial_cases_match_independent_predicates(self):
        for state in product((False, True, None), repeat=3):
            with self.subTest(state=state):
                expected = ("absent" if any(x is False for x in state) else
                            "present" if all(x is True for x in state) else "unresolved")
                self.assertEqual(p.funding_ground(*state), expected)

    def test_cents_boundary_and_missing_comparison(self):
        self.assertFalse(p.hap_increase(80000, 80000))
        self.assertTrue(p.hap_increase(80000, 80001))
        self.assertFalse(p.hap_increase(80000, 79999))
        self.assertIsNone(p.hap_increase(None, 79999))
        for bad in (-1, True, 80000.0, "80000"):
            with self.assertRaises(ValueError):
                p.hap_increase(bad, None)
        for bad in (0, 1, "false"):
            with self.assertRaises(ValueError):
                p.funding_ground(bad, True, True)

    def test_hold_route_fixed_and_do_not_impute_unknown(self):
        report = p.evaluate()
        billed, absorbed = report["synthetic_controls"][:2]
        for k in ("current_hap_cents", "proposed_hap_cents", "hap_rises", "origin_shortfall"):
            self.assertEqual(billed[k], absorbed[k])
        self.assertEqual([r["funding_ground"] for r in report["synthetic_controls"]],
                         ["present", "absent", "absent", "absent", "unresolved", "absent"])
        self.assertEqual(report["partial_state_counts"], {"present": 1, "absent": 19, "unresolved": 7})

    def test_no_silent_repin(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "redding-portability.html").write_text("replacement")
            with self.assertRaisesRegex(ValueError, "snapshot changed"):
                p.verify_sources(folder)

    def test_reproduce_pinned_policy_snapshots_when_supplied(self):
        folder = p.HERE.parents[2] / "source"
        required = ("redding-portability.html", "ecfr-982-354.html", "ecfr-982-355.html")
        if not any((folder / file).exists() for file in required):
            self.skipTest("provide all three pinned HTML source snapshots in ../source")
        self.assertEqual(p.verify_sources(folder), 3)


if __name__ == "__main__":
    unittest.main()
