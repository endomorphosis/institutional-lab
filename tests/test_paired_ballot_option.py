"""Independent individual-subset checks of paired recall and option payoffs."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path
import unittest

from validation.paired_ballot_option import assay as a


def labeled_rosters(types, slots):
    electorate = [v for n, v in zip(types, [(0, 0), (0, 1), (1, 0), (1, 1)], strict=True)
                  for _ in range(n)]
    return [(sum(x for x, _ in picked), sum(y for _, y in picked))
            for picked in combinations(electorate, slots)]


class PairedBallotOptionTests(unittest.TestCase):
    def test_local_weights_match_labeled_subsets(self):
        for t in product(range(3), repeat=4):
            for k in range(sum(t) + 1):
                self.assertEqual(a.local_roster_weights(t, k), Counter(labeled_rosters(t, k)))

    def test_mixed_fixture_matches_all_labeled_rosters(self):
        ballots = labeled_rosters((3, 2, 2, 3), 5)
        pairs = Counter((c1+c2 >= 6, d1+d2 >= 6)
                        for (c1, d1), (c2, d2) in product(ballots, repeat=2))
        self.assertEqual(pairs, {(False, False): 30030, (False, True): 12348,
                                 (True, False): 12348, (True, True): 8778})
        row = a.build()["fixtures"]["mixed"]
        self.assertEqual(row["roster_informed_advantage"], F(pairs[0, 0]+pairs[1, 1]+4*pairs[1, 0], 63504))
        self.assertEqual(row["value_of_roster_information"], F(7, 18))

    def test_same_margins_attain_opposite_discordance_bounds(self):
        r = a.build()["fixtures"]
        for row in r.values():
            self.assertEqual(row["counted"], 26)
            self.assertEqual(row["submitted_remove_by_action"], [18, 18])
            self.assertEqual(row["removal_probability_by_action"], [F(503, 1512)] * 2)
            self.assertEqual(row["best_blind_advantage"], 1)
        self.assertEqual(r["persistent"]["joint_removal_probability"]["01"], 0)
        self.assertEqual(r["switching"]["joint_removal_probability"]["01"], F(503, 1512))
        self.assertEqual(r["switching"]["roster_informed_strict_diversion_probability"], F(1009, 1512))
        self.assertEqual(r["switching"]["roster_informed_advantage"], F(1259, 756))

    def test_quorum_and_tied_vote_do_not_remove(self):
        for ordinary_retain, quota in [(1, 2), (0, 3)]:
            row = a.evaluate([((0, 1, 0, 0), 1)], 0, ordinary_retain, quota, 1, 3)
            self.assertEqual(row["joint_removal_probability"]["00"], 1)

    def test_value_zero_at_payoff_tie_but_strict_frequency_not_one(self):
        row = a.evaluate([((0, 1, 0, 0), 1)], 0, 0, 1, 3, 3)
        self.assertEqual(row["roster_informed_strict_diversion_probability"], 0)
        self.assertEqual(row["roster_informed_indifference_probability"], 1)
        self.assertEqual(row["value_of_roster_information"], 0)

    def test_rejects_invalid_types_and_slots(self):
        for types, slots in [((1, 1, 1), 2), ((0, 0, -1, 0), 0),
                             ((0, False, 0, 1), 1), ((0, 0, 0, 1), 2)]:
            with self.subTest(types=types, slots=slots), self.assertRaises(ValueError):
                a.local_roster_weights(types, slots)

    def test_report_reproduces_exact_bytes(self):
        expected = Path(a.__file__).with_name("report.json").read_bytes()
        actual = json.dumps(a.build(), default=str, sort_keys=True, indent=2) + "\n"
        self.assertEqual(actual.encode(), expected)
