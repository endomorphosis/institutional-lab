import itertools
import json
from pathlib import Path
import tempfile
import unittest

from institutional_lab.coalition_common_selector import OUTCOMES, _minimum_edits_by_total, replay


class CoalitionCommonSelectorTest(unittest.TestCase):
    def test_pinned_report_is_reproducible(self):
        expected = Path("validation/coalition_common_selector/report.json").read_text()
        self.assertEqual(json.dumps(replay(), indent=2, sort_keys=True) + "\n", expected)

    def test_counts_can_hide_disagreement(self):
        result = replay()
        self.assertEqual((result["included_rounds"], result["decision_key_groups"]), (10, 9))
        self.assertEqual(result["excluded_due_rounds_without_pure_support"], 3)
        matched, = result["repeated_key_groups"]
        self.assertEqual([r["selected"] for r in matched["rows"]], ["incumbent", "lawful"])
        self.assertFalse(matched["selected_outcomes_agree"])
        self.assertEqual(result["selected_round_counts"], (3, 2, 5))
        self.assertEqual(result["minimum_changed_outcomes"], 1)
        self.assertEqual(result["minimum_changed_outcomes_preserving_selected_counts"], 2)
        self.assertEqual([r["counts"] for r in result["common_selector_attainable_count_vectors_and_edits"]],
                         result["rowwise_attainable_count_vectors"])

    def test_weighted_group_dp_against_exhaustive_menu_choices(self):
        # Mixed group sizes, overlap in reachable vectors, and a duplicate
        # observed outcome. Check min-cost collision handling against enumeration.
        groups = [
            (("lawful", "capture"), ("lawful", "capture", "lawful")),
            (("capture", "incumbent"), ("incumbent",)),
            (("lawful", "capture"), ("capture", "capture", "capture")),
            (("incumbent",), ("incumbent", "incumbent")),
        ]
        expected = {}
        for choice in itertools.product(*(menu for menu, _ in groups)):
            flat = [c for c, (_, observed) in zip(choice, groups) for _ in observed]
            recorded = [k for _, observed in groups for k in observed]
            vector = tuple(flat.count(outcome) for outcome in OUTCOMES)
            cost = sum(a != b for a, b in zip(flat, recorded))
            expected[vector] = min(expected.get(vector, cost), cost)
        self.assertEqual(_minimum_edits_by_total(groups), expected)

    def test_matching_can_remove_pooled_count_vectors_in_general(self):
        menu = ("lawful", "incumbent")
        self.assertNotIn((1, 0, 1), _minimum_edits_by_total([(menu, menu)]))
        self.assertIn((1, 0, 1), _minimum_edits_by_total([(menu, (k,)) for k in menu]))

    def test_refuses_changed_source_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            data = Path(d) / "modified.json"
            data.write_text("{}")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                replay(data)
