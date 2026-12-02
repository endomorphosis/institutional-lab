import json
from fractions import Fraction
from itertools import combinations_with_replacement, permutations
from pathlib import Path
import unittest

from validation.regime_founder_joint_transition import assay


class FounderJointTransitionTests(unittest.TestCase):
    def test_exact_extrema_for_all_three_record_rosters(self):
        flags = ((0, 0), (0, 1), (1, 0), (1, 1))
        rosters = list(combinations_with_replacement(range(4), 3))
        for off in rosters:
            for on in rosters:
                score = {k: [] for k in assay.EVENTS}
                for candidate in set(permutations(on)):
                    tally = dict.fromkeys(score, 0)
                    for i, j in zip(off, candidate, strict=True):
                        delta = [b - a for a, b in zip(flags[i], flags[j], strict=True)]
                        k = ("unchanged" if not any(delta) else "worsened" if min(delta) >= 0
                             else "improved" if max(delta) <= 0 else "opposed")
                        tally[k] += 1
                    for k, value in tally.items():
                        score[k].append(value)
                for k, event in assay.EVENTS.items():
                    a = [off.count(i) for i in range(4)]
                    b = [on.count(j) for j in range(4)]
                    self.assertEqual(assay.most_hits(a, b, event), max(score[k]))
                    self.assertEqual(3 - assay.most_hits(a, b, assay.ALL - event), min(score[k]))

    def test_strict_worsening_cannot_treat_tradeoffs_as_losses(self):
        matrix = [[0, 0, 0, 0], [0, 0, 10, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        self.assertEqual(assay.cell(matrix, assay.EVENTS["worsened"]),
                         dict(founders=10, matched=0, minimum=0, maximum=0))
        self.assertEqual(assay.cell(matrix, assay.EVENTS["opposed"]),
                         dict(founders=10, matched=10, minimum=10, maximum=10))

    def test_receipt_and_pinned_evidence(self):
        source = assay.prior.SOURCE.read_bytes()
        result = json.loads(json.dumps(assay.build(source), default=str))
        report = Path(assay.__file__).with_name("report.json")
        self.assertEqual(result, json.loads(report.read_text()))
        self.assertEqual(result["matched_pairs"], 48)
        self.assertEqual(result["new_worlds"], 0)
        self.assertIs(result["empirical_evidence"], False)
        self.assertEqual(result["counts"]["equal_ecology_mix"]["neo_monarchy"]["worsened"]["matched"], 86)
        for s in result["neo_minus_comparator"].values():
            for rival in s.values():
                for row in rival.values():
                    gap, lo, hi = (Fraction(row[k]) for k in (
                        "matched_gap", "minimum_without_matching", "maximum_without_matching"))
                    self.assertLessEqual(lo, gap)
                    self.assertLessEqual(gap, hi)
        with self.assertRaisesRegex(ValueError, "pinned"):
            assay.build(source + b"\n")
