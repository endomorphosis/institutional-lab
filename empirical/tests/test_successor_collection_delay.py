from fractions import Fraction as F
import json
import unittest

from empirical.succession import successor_collection_delay as assay


class SuccessorCollectionDelayTests(unittest.TestCase):
    def test_paid_bins_and_catch_up_use_collection_discount(self):
        h = {(2, 1): 1, (3, 2): 1, (4, 3): 1}
        self.assertEqual(assay.delayed_exposure(h, 0, F(1, 2)), (F(7, 16), 0, 1))
        self.assertEqual(assay.delayed_exposure(h, 1, F(1, 2)), (F(3, 16), F(1, 8), 1))
        self.assertEqual(assay.delayed_exposure(h, 2, F(1, 2)), (F(1, 16), F(1, 8), 1))

    def test_window_ending_before_collection_never_pays_arrears(self):
        self.assertEqual(assay.delayed_exposure({(2, 1): 2}, 1, F(1)), (0, 0, 0))
        self.assertEqual(assay.delayed_exposure({(2, 1): 2, (3, 2): 1}, 1, F(1)), (1, 1, 1))

    def test_rejects_bad_delay_discount_and_histogram(self):
        for delay, q, hist in ((-1, F(1), {}), (1, F(0), {}), (1, F(3, 2), {}),
                               (0, F(1), {(0, 2): 1}), (0, F(1), {(1, 1): -1})):
            with self.subTest(delay=delay, q=q, hist=hist), self.assertRaises(ValueError):
                assay.delayed_exposure(hist, delay, q)

    def test_pinned_report_replays_and_paired_increment_reconciles(self):
        path = assay.prior.HERE / "successor_collection_delay_report.json"
        tracked = json.loads(path.read_text())
        self.assertEqual(json.loads(json.dumps(assay.report(), default=str)), tracked)
        for case in tracked["cases"].values():
            for row in case["delays"].values():
                a, b = (list(map(F, row["policies"][k]["loss_minus_gain_bounds"])) for k in assay.MODES)
                self.assertEqual([y-x for x, y in zip(a, b, strict=True)],
                                 list(map(F, row["paired_catch_up_increment"])))
