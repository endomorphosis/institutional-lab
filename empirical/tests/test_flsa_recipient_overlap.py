from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.flsa_recipient_overlap import benchmark as assay


SNAPSHOT = Path(assay.__file__).with_name("report.json")
MODULE = [sys.executable, "-m", "empirical.flsa_recipient_overlap.benchmark"]


class FlsaRecipientOverlapTest(unittest.TestCase):
    def test_common_pair_bounds_exhaustive_small_universes(self):
        for n in range(5):
            observed = defaultdict(set)
            for masks in product(range(4), repeat=n):
                a = sum(bool(m & 1) for m in masks)
                b = sum(bool(m & 2) for m in masks)
                observed[a, b].add(masks.count(3))
            for a, b in product(range(n+1), repeat=2):
                lo, hi = assay.pair_bounds(n, a, b)
                self.assertEqual(observed[a, b], set(range(lo, hi+1)))
        self.assertIsNone(assay.pair_bounds(1, 1, 2))

    def test_exhaustive_union_integer_bounds_and_every_witness_against_enumeration(self):
        for n in range(5):
            observed = defaultdict(set)
            # Each individual is in a nonempty set of categories, independently.
            for homogenous_labels in product(range(1, 16), repeat=n):
                sizes = tuple(sum(bool(label & (1 << j)) for label in homogenous_labels) for j in range(4))
                observed[sizes].add(sum(label & 3 == 3 for label in homogenous_labels))
            for sizes in product(range(n+1), repeat=4):
                answer = assay.exhaustive_bounds(n, *sizes)["interval"]
                if not observed[sizes]:
                    self.assertIsNone(answer)
                    continue
                allowed = set(range(answer[0], answer[1]+1))
                self.assertEqual(observed[sizes], allowed)
                for k in allowed:
                    atoms = {int(key): v for key, v in assay.exhaustive_witness(n, *sizes, k).items()}
                    self.assertNotIn(0, atoms)
                    self.assertEqual(sum(atoms.values()), n)
                    self.assertEqual(tuple(sum(v for label, v in atoms.items() if label & (1 << j))
                                           for j in range(4)), sizes)
                    self.assertEqual(sum(v for label, v in atoms.items() if label & 3 == 3), k)

    def test_not_evaluable_is_not_impossible_or_observed_zero(self):
        self.assertEqual(assay.exhaustive_bounds(9, 4, 3, 1, None)["status"], "not_evaluated_missing_tip_count")
        self.assertEqual(assay.exhaustive_bounds(9, 4, 3, 1, 0)["status"], "infeasible_exhaustive_union")
        self.assertEqual(assay.exhaustive_bounds(9, 4, 3, 10, 0)["status"],
                         "infeasible_category_exceeds_assumed_total")
        self.assertEqual(assay.exhaustive_bounds(9, 4, 3, 1, 3)["interval"], [0, 2])
        for bad in (-1, False, 1.0):
            with self.assertRaises(ValueError):
                assay.exhaustive_bounds(9, bad, 3, 1, 0)

    def test_snapshot_margins_and_dollars_have_separate_meanings(self):
        report = json.loads(SNAPSHOT.read_bytes())
        self.assertEqual(len(report["fiscal_years"]), 13)
        rows = report["fiscal_years"]
        for year, common, exhaustive in (("2025", [6565, 41812], [6565, 20361]),
                                          ("2024", [0, 21543], [0, 7996])):
            c = rows[year]["conditional_minimum_wage_overtime_intersection"]
            self.assertEqual(c["common_deduplicated_total_non_exhaustive"]["interval"], common)
            self.assertEqual(c["four_reported_categories_exhaust_assumed_total"]["interval"], exhaustive)
        fy25 = rows["2025"]["conditional_minimum_wage_overtime_intersection"]
        self.assertEqual(fy25["common_deduplicated_total_non_exhaustive"]
                         ["distinct_minimum_wage_or_overtime_interval"], [110551, 145798])
        self.assertEqual(fy25["four_reported_categories_exhaust_assumed_total"]
                         ["distinct_minimum_wage_or_overtime_interval"], [132002, 145798])
        self.assertIsNone(rows["2018"]["conditional_minimum_wage_overtime_intersection"]
                          ["four_reported_categories_exhaust_assumed_total"]
                          ["distinct_minimum_wage_or_overtime_interval"])
        self.assertIsNone(rows["2018"]["employee_counts_as_published"]["tip_related"])
        self.assertEqual(rows["2018"]["dollar_accounting"]["amount_cents_as_published"]["tip_related"], 0)
        self.assertEqual(rows["2025"]["dollar_accounting"]["published_total_minus_four_category_sum_cents"], 0)
        self.assertEqual(rows["2024"]["dollar_accounting"]["published_total_minus_four_category_sum_cents"], -150100)
        self.assertEqual(rows["2022"]["dollar_accounting"]["published_total_minus_four_category_sum_cents"], -51)
        self.assertEqual(len(report["audit_counts"]["nonzero_dollar_residual_years"]), 7)

    def test_exact_money_counts_and_approved_source_formatting_exceptions(self):
        self.assertEqual(assay._typed_value("dollars", "retaliation", 2022, " 199398.88 "), 19939888)
        self.assertEqual(assay._typed_value("employee_counts", "minimum_wage", 2022, "$26,642 "), 26642)
        self.assertIsNone(assay._typed_value("employee_counts", "tip_related", 2013, " -  "))
        with self.assertRaisesRegex(ValueError, "unexpected currency"):
            assay._typed_value("employee_counts", "minimum_wage", 2023, "$31,150")
        with self.assertRaisesRegex(ValueError, "cannot contain decimals"):
            assay._typed_value("employee_counts", "tip_related", 2025, "1.25")

    def test_pins_and_deterministic_cli_replay_through_publisher_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "flsa.csv"
            path.write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError, "source byte pin mismatch"):
                assay.build(path)
            with patch.object(assay, "MANIFEST", path), self.assertRaisesRegex(ValueError, "source byte pin mismatch"):
                assay.build(path)
            refused = subprocess.run(MODULE + [str(path), "--output", str(path)], capture_output=True, check=False)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn(b"refusing to overwrite", refused.stderr)
            self.assertEqual(path.read_bytes(), b"unexpected")
        # The source is intentionally not tracked; replay it opportunistically when supplied.
        source = SNAPSHOT.parents[3] / "source" / "flsa.csv"
        if source.is_file():
            self.assertEqual(subprocess.check_output(MODULE + [str(source)]), SNAPSHOT.read_bytes())
