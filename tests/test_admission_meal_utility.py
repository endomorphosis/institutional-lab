import unittest
from collections import Counter
from fractions import Fraction
from itertools import product

from validation.regime_admission_exit_prospective import score, welfare_sensitivity as utility


class AdmissionMealUtilityTest(unittest.TestCase):
    def test_pinned_reduction_and_sharp_endpoints(self):
        retained = utility.HERE / "welfare_sensitivity.json"
        analysis = utility.assess((utility.HERE / "execution_trace.json.gz").read_bytes())
        self.assertEqual(score.base._pretty(analysis), retained.read_bytes())
        self.assertEqual(analysis["support_max"], 16)
        for name, scope in [("pooled", analysis["pooled"]), *analysis["by_ecology"].items()]:
            self.assertEqual(scope["founders_per_regime_ceiling_exit_arm"],
                             480 if name == "pooled" else 240)
            for row in scope["per_comparator"].values():
                caps = {int(k): Fraction(v) for k, v in row["by_cap"].items()}
                self.assertEqual(list(sorted(caps)), list(range(1, 17)))
                self.assertEqual(row["lower_caps"], [k for k in range(1, 17) if caps[k] == min(caps.values())])
                self.assertEqual(row["upper_caps"], [k for k in range(1, 17) if caps[k] == max(caps.values())])
        pooled = analysis["pooled"]["per_comparator"]
        vote, hereditary = pooled["resident_vote"], pooled["hereditary"]
        self.assertEqual((vote["lower"], vote["upper"], vote["upper_caps"]), ("-1/192", "0", list(range(1, 9))))
        self.assertEqual((hereditary["lower"], hereditary["upper"]), ("-1/1080", "7/1800"))

    def test_different_archive_is_rejected(self):
        data = (utility.HERE / "execution_trace.json.gz").read_bytes()
        with self.assertRaisesRegex(ValueError, "exact retained"):
            utility.assess(data + b"\0")

    def test_positive_linear_gain_can_reverse_at_low_cap(self):
        counts = {key: Counter({0: 1, 1: 1}) for key in product([32, 36], [False, True], ["n", "c"])}
        counts[36, True, "n"] = Counter({0: 1, 4: 1})
        counts[36, True, "c"] = Counter({1: 2})
        result = utility._curves(counts, "n", "c", 32, 36, 2, 4)
        self.assertEqual(result["by_cap"], {"1": "-1/2", "2": "0", "3": "1/6", "4": "1/4"})


if __name__ == "__main__":
    unittest.main()
