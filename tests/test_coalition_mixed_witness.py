from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from institutional_lab import coalition_mixed_witness as witness


MODULE = [sys.executable, "-m", "institutional_lab.coalition_mixed_witness"]
REPORT = Path("validation/coalition_mixed_witness/report.json")


class CoalitionMixedWitnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = witness.replay()
        cls.table = cls.report["shared_full_terminal_table_unplayed_ticks_1_to_3"]

    def test_full_terminal_table_and_all_pure_profiles(self):
        payoffs = [[(0, 0), (-4, 2), (2, 0)],
                   [(-7, 5), (-7, 2), (-3, -3)],
                   [(-3, 0), (-3, -3), (-1, 0)]]
        labels = [["incumbent", "lawful", "capture"], ["lawful", "lawful", "incumbent"],
                  ["incumbent", "incumbent", "capture"]]
        for i, j in product(range(3), repeat=2):
            cell = self.table[i][j]
            self.assertEqual(cell["actor_payoffs"], payoffs[i][j])
            self.assertEqual(cell["administrative_controller_label"], labels[i][j])
            self.assertEqual(cell["synthetic_operation_debit"], 3*((i != 0)+(j != 0)))
            row_improves = any(payoffs[k][j][0] > payoffs[i][j][0] for k in range(3))
            col_improves = any(payoffs[i][k][1] > payoffs[i][j][1] for k in range(3))
            self.assertTrue(row_improves or col_improves)

    def test_indifference_roots_and_equal_payoff_columns_have_distinct_outcomes(self):
        family = self.report["independent_mixed_family"]
        self.assertEqual(family["row_stand_minus_strictly_dominated_order_by_column"], (7, 3, 5))
        self.assertEqual(family["row_stand_minus_capture_affine_in_column_order_mass_q"], (3, -4))
        self.assertEqual(family["column_order_minus_either_alternative_affine_in_row_stand_mass_p"], (-3, 5))
        self.assertEqual((family["row_stand_mass_p"], family["column_order_mass_q"]), (Q(3, 5), Q(3, 4)))
        for i in (0, 2):
            self.assertEqual(self.table[i][0]["actor_payoffs"][1], self.table[i][2]["actor_payoffs"][1])
            self.assertNotEqual(self.table[i][0]["administrative_controller_label"],
                                self.table[i][2]["administrative_controller_label"])

    def test_full_payoffs_regrets_and_terminal_probabilities_over_rational_family(self):
        for z in (Q(i, 40) for i in range(11)):
            row = witness.family_at(self.table, z)
            self.assertEqual(row["all_pure_action_expected_payoffs"],
                             ((-3+2*z, -7+4*z, -3+2*z), (0, 0, 0)))
            self.assertEqual(row["expected_actor_payoffs"], (-3+2*z, 0))
            self.assertEqual(row["unilateral_regret"], (0, 0))
            self.assertEqual(row["product_weighted_administrative_outcome_probabilities"],
                             {"lawful": Q(9, 20), "capture": z, "incumbent": Q(11, 20)-z})
            self.assertEqual(row["expected_synthetic_operation_debit"], Q(69, 20)+3*z)

    def test_non_equilibrium_and_invalid_probability_controls(self):
        off_path = witness.evaluate_profile(self.table, (1, 0, 0), (0, 1, 0))
        self.assertEqual(off_path["unilateral_regret"], (1, 0))
        for z in (Q(-1, 8), Q(3, 8), 0.125, False):
            with self.assertRaises(ValueError):
                witness.family_at(self.table, z)
        with self.assertRaisesRegex(ValueError, "nonnegative probabilities"):
            witness.evaluate_profile(self.table, (Q(1), 0, 0), (Q(1), Q(-1), Q(1)))

    def test_frozen_zero_debits_and_fourth_tick_control(self):
        self.assertEqual(self.report["frozen_rounds_verified"], [
            {"tick": i, "archived_continuation": "unplayed_no_pure_solution",
             "archived_selected_operation_debit": 0} for i in (1, 2, 3)
        ])
        final = self.report["archived_tick_4_not_a_mixed_replay"]
        self.assertEqual(final["archived_selected_operation_debit"], 3)
        self.assertEqual(final["recorded_pure_equilibria"], 1)
        archive = json.loads(witness.SOURCE.read_bytes())
        changed = deepcopy(archive)
        row = next(c for c in changed["cases"] if c["case"] == "no_pure")["rows"][0]
        event = next(e for e in row["events"] if e["event"] == "executive_enforcement" and e["group"] == 0)
        event["operation_spent"] = 1
        with self.assertRaisesRegex(ValueError, "record mismatch"):
            witness.audit(changed)

    def test_exact_source_pin_and_report_cli_replay(self):
        raw = witness.SOURCE.read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), witness.SOURCE_SHA256)
        self.assertEqual(subprocess.check_output(MODULE), REPORT.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tampered.json"
            path.write_bytes(raw + b"\n")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                witness.replay(path)
            result = subprocess.run(MODULE + ["--output", str(path)], capture_output=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"refusing to overwrite", result.stderr)
