from copy import deepcopy
import json
from pathlib import Path
import unittest

from empirical.chile_sae.waitlist import compute


CHOICES = [
    (1, 0, 70, 7, 1, 0),
    (2, 0, 70, 7, 1, 0),
    (2, 0, 70, 8, 2, 0),
    (3, 0, 75, 7, 1, 0),
    (3, 0, 70, 7, 2, 1),
    (4, 0, 75, 7, 1, 0),
    (5, 0, 75, 7, 1, 0),
    (6, 0, 75, 7, 1, 0),
]
RESULTS = [
    (1, 0, 70, 7, 3, None, None, None),
    (2, 0, 70, 7, 2, 70, 8, 1),
    (3, 0, 70, 7, 2, 75, 7, 1),
    (4, 0, None, None, 6, None, None, 6),
    (5, 0, None, None, 6, 75, 7, 3),
    (6, 0, 75, 7, 2, 80, 7, 1),
]


class ChileWaitlistTests(unittest.TestCase):
    def test_distinguishes_blank_from_observed_unassigned(self):
        got = compute(CHOICES, RESULTS)
        self.assertEqual((got["with_post_response"], got["without_post_response"]), (5, 1))
        rows = got["initial_to_post_observed"]
        self.assertEqual(rows["unassigned"]["unassigned"], 1)
        self.assertEqual(rows["unassigned"]["first"], 1)
        self.assertEqual(rows["first"]["unassigned"], 0)
        self.assertEqual(got["response_code_counts"]["3"]["not_recorded"], 1)
        self.assertEqual(got["response_code_counts"]["6"]["3"], 1)

    def test_exact_code_transitions(self):
        got = compute(CHOICES, RESULTS)
        rows = got["initial_to_post_observed"]
        self.assertEqual(rows["first"]["later"], 1)
        self.assertEqual(rows["first"]["destination_unlinked"], 1)
        self.assertEqual(rows["continuity_only"]["first"], 1)
        self.assertEqual((got["first_choice_gains"], got["first_choice_losses"]), (2, 2))
        self.assertEqual(got["first_choice_net_gain"], 0)
        self.assertEqual((got["changed_school_both_stages"], got["changed_program_both_stages"]), (2, 3))
        self.assertEqual(got["changed_program_or_placement_status"], 4)

    def test_invalid_pairs_fail_closed(self):
        for field, value in ((1, 1), (5, None), (7, 6), (7, None)):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                mutated = deepcopy(RESULTS)
                row = list(mutated[1])
                row[field] = value
                mutated[1] = tuple(row)
                compute(CHOICES, mutated)
        with self.assertRaises(ValueError):
            compute(CHOICES, RESULTS + RESULTS[:1])

    def test_retained_panel_reconciles(self):
        root = Path(__file__).resolve().parents[2] / "validation"
        earlier = json.loads((root / "chile_sae_first_choice/report.json").read_text())
        got = json.loads((root / "chile_sae_waitlist/report.json").read_text())
        self.assertEqual(got["initial_outcomes_all"], earlier["outcomes"])
        self.assertEqual(got["with_post_response"] + got["without_post_response"], got["applicants"])
        self.assertEqual(got["with_post_response"], 117409)
        self.assertEqual((got["first_choice_gains"], got["first_choice_losses"]), (5496, 6))
        self.assertEqual((got["destination_gains"], got["destination_losses"]), (3958, 0))
        self.assertEqual(got["changed_program_both_stages"], 7406)
        self.assertEqual(got["changed_program_or_placement_status"], 11364)
        self.assertEqual(got["response_code_counts"]["6"],
                         {"not_recorded": 0, "1": 2204, "3": 334, "5": 1420, "6": 30486})
