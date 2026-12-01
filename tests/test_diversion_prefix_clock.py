"""Check exact discount/horizon classes against the original arm receipts."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest

from institutional_lab.discounted_diversion import SOURCE, evaluate
from validation.diversion_prefix_clock import assay


class DiversionPrefixClockTest(unittest.TestCase):
    def test_direct_receipt_sums_agree(self):
        payload = json.loads(SOURCE.read_bytes())
        cases = [x for x in payload["conditions"] if x["audit_effective"]]
        self.assertEqual(len(cases), 1)
        rows = cases[0]["fixed_executive_receipt_timelines"]
        full = assay.build(evaluate())
        for pair in full["illustrative_exact_prefix_values"]:
            d = Fraction(pair["discount"])
            for h, v in enumerate(pair["audited_exit_on"], 1):
                untreated, treated = (sum(Fraction(x["total"]) * d**i
                                          for i, x in enumerate(rows[j][:h])) for j in (1, 3))
                self.assertEqual(Fraction(v), treated - untreated)

    def test_third_only_negative_below_full_patience(self):
        coeff = assay.EXPECTED
        def sign(v):
            return (v > 0) - (v < 0)

        for denom in range(1, 28):
            for num in range(denom):
                x = Fraction(num, denom)
                gains = [sum(Fraction(c) * x**i for i, c in enumerate(coeff[:h]))
                         for h in range(1, 8)]
                self.assertEqual([sign(v) for v in gains],
                                 [1, 1, sign(denom**2-num*denom-num**2), 1, 1, 1, 1])

    def test_exact_bounds_and_boundary(self):
        report = assay.build(evaluate())
        a, b = map(Fraction, report["third_prefix_root"]["strict_rational_bracket"])
        self.assertLess(a*a + a, 1)
        self.assertGreater(b*b + b, 1)
        self.assertEqual(report["audited_exit_on_prefix_classes"]["prefix_1_to_7_at_full_patience"],
                         ["1", "0", "-1", "0", "1", "0", "0"])

    def test_rejects_relabelled_or_changed_cash(self):
        replay = evaluate()
        changed = deepcopy(replay)
        changed["conditions"][1]["exit_conditions"][1]["increment_coefficients"][-1] = 1
        with self.assertRaisesRegex(ValueError, "frozen coefficients"):
            assay.build(changed)
        changed = deepcopy(replay)
        changed["conditions"][1]["audit_effective"] = False
        with self.assertRaisesRegex(ValueError, "duplicate"):
            assay.build(changed)

    def test_byte_replay(self):
        path = Path(assay.__file__).with_name("report.json")
        self.assertEqual(assay.render(evaluate()), path.read_text())
