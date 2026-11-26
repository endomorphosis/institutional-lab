import itertools
import json
import unittest
from fractions import Fraction
from pathlib import Path

from empirical.voucher_portability import recurring


class RecurringVoucherPortabilityTest(unittest.TestCase):
    def test_same_move_allocation_and_gross_cash(self):
        design = recurring.report()["synthetic_matched_move"]
        billed, absorbed, mixed = (design[k] for k in
                                   ("all_billed", "all_absorbed", "first_two_billed"))
        self.assertEqual(design["completed_moves_each"], 1)
        self.assertEqual(billed["host_hap_cents"], 265000)
        self.assertEqual(billed["host_net_cents"], 0)
        self.assertEqual(absorbed["host_net_cents"], 265000)
        self.assertEqual(billed["gross_agency_outflow_cents"], 530000)
        self.assertEqual(mixed["host_net_cents"], 90000)
        self.assertEqual({x["combined_net_cents"] for x in (billed, absorbed, mixed)}, {265000})

    def test_exhaustive_short_streams(self):
        schedule = list(itertools.product(range(4), (False, True)))
        for n in range(5):
            for periods in itertools.product(schedule, repeat=n):
                s = recurring.settle(iter(periods))
                self.assertEqual(s.host_net, sum(c for c, bills in periods if not bills))
                self.assertEqual(s.combined_net, sum(c for c, _ in periods))
                self.assertEqual(s.gross_outflow - s.combined_net, s.origin_reimbursement)

    def test_reject_invalid_settlements(self):
        for item in [(-1, False), (True, False), (1.0, True), (1, 1), (2, None)]:
            with self.subTest(item=item), self.assertRaises(ValueError):
                recurring.settle([(1, False), item])

    def test_audit_denominators(self):
        data = recurring.audit_benchmark()
        self.assertEqual(data["combined"], {"unit_months": 10874, "hap_dollars": 6044047})
        self.assertEqual(Fraction(data["billed_fraction_of_combined"]["unit_months"]), Fraction(1821, 10874))
        self.assertEqual(Fraction(data["billed_fraction_of_combined"]["hap"]), Fraction(1817992, 6044047))
        ratio = Fraction(1817992, 1821) / Fraction(4226055, 9053)
        self.assertEqual(Fraction(data["billed_to_non_port_out_ratio"]["hap_per_unit_month"]), ratio)
        self.assertTrue(Fraction(213, 100) < ratio < Fraction(214, 100))

    def test_checked_in_report(self):
        path = Path(recurring.__file__).with_name("report.json")
        self.assertEqual(path.read_text(), json.dumps(recurring.report(), indent=1, sort_keys=True) + "\n")
