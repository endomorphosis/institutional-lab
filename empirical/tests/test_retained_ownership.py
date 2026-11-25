from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from validation.retained_ownership import assay as a
from validation.shared_receipt_stake.assay import evaluate as office_only


class RetainedOwnershipTest(unittest.TestCase):
    def test_continuation_claims_reconcile_on_four_degenerate_paths(self):
        for rho, removed, released, capacity in product(
            (F(0), F("1/4"), F(1)), (0, 1), (0, 1), ((0, 0), (1, 0), (1, 1))
        ):
            res = a.evaluate(rho, removed, released, removed * released, capacity)
            shift = 2 * sum(capacity) * released
            expected_owner = (4 - shift) * (rho if removed else 1)
            self.assertEqual(res["incumbent_retained_receipts"], expected_owner)
            self.assertEqual(res["successor_receipts"], 4 - shift - expected_owner)
            self.assertEqual(res["source_receipt_shift"], shift)

    def test_no_retention_replays_previous_extension(self):
        for capacity in ((0, 0), (1, 0), (1, 1)):
            for j in (F(0), F("1/5"), F("2/5")):
                old = office_only("2/5", "2/5", j, capacity)
                new = a.evaluate(0, "2/5", "2/5", j, capacity)
                self.assertEqual(new["incumbent_loss"], old["incumbent_total_loss"])
                self.assertEqual(new["source_receipt_shift"], old["source_receipt_shift"])

    def test_fixed_events_affine_and_sharp_integer_grid(self):
        for i in range(17):
            rho = F(i, 16)
            allj = []
            for j_l, j_f in product(range(2), range(9)):
                jl, jf = F(j_l, 20), F(j_f, 20)
                p = a.pairing(rho, jl, jf)
                independent_formula = F("11/10") - (1 - rho) * (F("7/5") - 4 * (jf - jl))
                self.assertEqual(p["split_advantage"], independent_formula)
                for row in (p["lawful"], p["fragmented"]):
                    self.assertEqual(sum(row[k] for k in (
                        "incumbent_retained_receipts", "successor_receipts", "source_receipt_shift")), 4)
                allj.append(independent_formula)
            self.assertEqual([min(allj), max(allj)], a.advantage_row(rho)["sharp_bounds"])

    def test_distinct_thresholds_and_full_title(self):
        self.assertEqual(a.advantage_row("3/14")["disjoint"], 0)
        self.assertEqual(a.advantage_row("1/4")["disjoint"], F("1/20"))
        self.assertEqual(a.advantage_row("1/4")["sharp_bounds"][0], F("-1/10"))
        self.assertEqual(a.advantage_row("5/16")["sharp_bounds"][0], 0)
        self.assertEqual(a.advantage_row(1)["sharp_bounds"], [F("11/10")] * 2)
        self.assertEqual(a.advantage_row("1/4")["coincident"], F("11/10"))

    def test_retention_does_not_have_a_single_direction_for_every_coupling(self):
        extreme = lambda rho: a.pairing(rho, 0, a.FRAGMENTED)["split_advantage"]
        self.assertLess(extreme(1), extreme(0))
        self.assertGreater(a.advantage_row(1)["disjoint"], a.advantage_row(0)["disjoint"])

    def test_invalid_and_report_reproduction(self):
        with self.assertRaises(ValueError):
            a.evaluate("5/4", 1, 0, 0)
        path = Path(a.__file__).with_name("report.json")
        self.assertEqual(path.read_text(), json.dumps(a.report(), default=str, indent=2, sort_keys=True) + "\n")
