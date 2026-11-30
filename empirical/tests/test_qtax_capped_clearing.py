from itertools import product
import json
from pathlib import Path
import unittest

from empirical.qtax_quarter_end.clearing import build, least_reserve
from empirical.qtax_quarter_end.reserve import EXTRACT, load


class CappedClearingTests(unittest.TestCase):
    def test_against_small_independent_cash_state_search(self):
        # Exhaust all integer opening allocations and same-quarter net flows.
        def brute(a, b, d_a, d_b, cap):
            for total in range(4*(d_a+d_b)+1):
                states = {(x, total-x) for x in range(total+1)}
                for r_a, r_b in zip(a, b):
                    new = set()
                    for x, y in states:
                        for send in range(-cap, cap+1):
                            left = x+4*r_a-d_a-send
                            right = y+4*r_b-d_b+send
                            if min(left, right) >= 0:
                                new.add((left, right))
                    states = new
                if states:
                    return total
            raise AssertionError("all obligations can be prefunded")
        for a0, b0, d, cap in product(range(2), repeat=4):
            a, b = [a0, b0, a0, b0], [b0, a0, 1-a0, 1-b0]
            expected = brute(a, b, d+1, 1, cap)
            out = least_reserve(dict(a=a,b=b), dict(a=d+1,b=1), dict(a=cap,b=cap))
            self.assertEqual(out["required_reserve_x4"], expected)

    def test_no_borrowing_against_later_collection(self):
        r = least_reserve({"a": [0,0,0,4]}, {"a": 4}, {"a": 10})
        self.assertEqual(r["required_reserve_x4"], 12)

    def test_both_gross_caps_bind(self):
        case = dict(a=[0,4,0,0], b=[4,0,0,0])
        d = dict(a=4,b=4)
        self.assertEqual(least_reserve(case,d,dict(a=1,b=4))["required_reserve_x4"], 3)
        self.assertEqual(least_reserve(case,d,dict(a=4,b=1))["required_reserve_x4"], 3)
        self.assertEqual(least_reserve(case,d,dict(a=4,b=4))["required_reserve_x4"], 0)

    def test_zero_due_needs_no_opening_or_cut(self):
        r = least_reserve({"A": [5,0,1,1]}, {"A": 0}, {"A": 0})
        self.assertIsNone(r["previous_quantum_cut"])
        self.assertEqual(r["required_reserve_x4"], 0)
        self.assertEqual(r["ledgers"]["A"]["quarters_x4"][-1]["end"], 28)

    def test_reject_unmatched_unbounded_or_inexact(self):
        r = {"A": [0]*4}
        with self.assertRaises(ValueError):
            least_reserve(r, {"A": 1}, {"B": 1})
        for n in (-1, False, 1.5, 10**15+1):
            with self.assertRaises(ValueError):
                least_reserve(r, {"A": 1}, {"A": n})
        with self.assertRaises(ValueError):
            least_reserve({"A": [10**12+1, 0, 0, 0]}, {"A": 1}, {"A": 1})

    def test_cut_strictly_below_due_at_previous_quantum(self):
        r = least_reserve({"x": [0,3,0,1],"y":[4,0,0,0]}, {"x":4,"y":4}, {"x":2,"y":2})
        cut = r["previous_quantum_cut"]
        self.assertEqual(cut["opening_x4"], r["required_reserve_x4"]-1)
        self.assertIn("source", cut["source_side"])
        self.assertNotIn("sink", cut["source_side"])
        self.assertLess(cut["capacity_x4"], r["obligations_x4"])

    def test_all_windows_nest_and_match_their_frictionless_limits(self):
        p = json.loads(Path("empirical/qtax_quarter_end/clearing_report.json").read_text())
        self.assertEqual(len(p["windows"]), 5)
        for w in p["windows"].values():
            r = w["panels"]
            values = [v["required_reserve_x4"] for v in r]
            self.assertEqual(values, sorted(values, reverse=True))
            self.assertEqual(values[0], r[0]["separate_reserve_x4"])
            self.assertEqual(values[-1], w["pooled_reserve_x4"])

    def test_retained_report_bytes(self):
        p = Path("empirical/qtax_quarter_end/clearing_report.json").read_text()
        self.assertEqual(p, json.dumps(build(load(EXTRACT.read_text())), indent=2, sort_keys=True)+"\n")
