from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import unittest

from validation.diversion_cutoff_moments import assay


class DiversionCutoffMomentTests(unittest.TestCase):
    def test_endpoints_match_enumerated_vertex_candidates(self):
        result = assay.build(assay.SOURCE.read_bytes())
        scores = result["scores_by_cutoff"]
        values = []
        for support in combinations(range(1, 8), 3):
            # Match E[(H-j)(H-k)] on each of three candidate support points.
            weights = {}
            for i in support:
                j, k = (h for h in support if h != i)
                weights[i] = F(17 - 4*(j+k) + j*k, (i-j)*(i-k))
            if min(weights.values()) >= 0:
                values.append(sum(w * scores[h-1] for h, w in weights.items()))
        self.assertEqual((min(values), max(values)), (F(-42613, 200000), F(10591, 40000)))
        self.assertEqual([result[k]["expected_increment"] for k in ("lower", "upper")],
                         [min(values), max(values)])

    def test_bad_quadratic_wrong_moments_and_off_support_fail_closed(self):
        scores = [0] * 7
        with self.assertRaisesRegex(ValueError, "mass one"):
            assay.certificate(scores, (0, 0, 0), {4: F(1)}, lower=True)
        with self.assertRaisesRegex(ValueError, "seven retained"):
            assay.certificate(scores, (0, 0, 0), {8: F(1)}, lower=True)
        with self.assertRaisesRegex(ValueError, "pointwise"):
            assay.certificate(scores, (1, 0, 0), assay.LOW_WITNESS, lower=True)

    def test_receipt_replays_and_parent_is_pinned(self):
        data = assay.SOURCE.read_bytes()
        report = Path(assay.__file__).with_name("report.json")
        self.assertEqual(json.dumps(assay.build(data), default=str, indent=2, sort_keys=True) + "\n",
                         report.read_text())
        with self.assertRaisesRegex(ValueError, "pinned"):
            assay.build(data + b"\n")
