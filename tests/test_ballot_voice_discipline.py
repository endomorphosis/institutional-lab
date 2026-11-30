from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path
import unittest

from institutional_lab.ballot_voice_discipline import evaluate
from validation.ballot_voice_discipline.assay import build


def arm(y, n, a, b):
    return dict(ordinary_remove=y, ordinary_retain=n, provisional=dict(a=a, b=b))


def study(c, d, quorum=0, **options):
    return evaluate(c, d, eligible_electorate=30, counted_quorum=quorum,
                    private_diversion_gain=options.get("gain", 1),
                    office_value_lost_on_removal=options.get("loss", 3))


class BallotVoiceDisciplineTests(unittest.TestCase):
    def test_exact_null_against_independent_named_ballot_enumeration(self):
        # Count unordered anonymous group subsets by enumerating individual ballots.
        def draw(n, s, c):
            return [sum(i < s for i in subset) for subset in combinations(range(n), c)]
        for r1, r2 in product(range(4), range(5)):
            a, b = (3, r1, 1), (4, r2, 3)
            d = arm(2, 1, a, b)
            result = study(d, d)["arms"]["diversion"]
            local = [x+y for x, y in product(draw(*a), draw(*b))]
            pooled = draw(7, r1+r2, 4)
            for label, sample in (("stratified", local), ("pooled", pooled)):
                outcome = result[label]
                self.assertEqual(outcome["provisional_remove_votes"], [min(sample), max(sample)])
                outcomes = [2*(2+x) > 7 for x in sample]
                self.assertEqual(outcome["uniform_counted_subset_removal_probability"],
                                 str(F(sum(outcomes), len(outcomes))))
                self.assertEqual(outcome["removal_possible"], any(outcomes))
                self.assertEqual(outcome["removal_guaranteed"], all(outcomes))

    def test_same_pooled_totals_identify_opposite_local_incentives(self):
        p = build()["panels"]
        a, b = p["aligned_slots"], p["unaligned_slots"]
        self.assertEqual(a["incentives"]["pooled"], b["incentives"]["pooled"])
        self.assertEqual(a["incentives"]["stratified"]["diversion_gain_bounds"], ["-2", "-2"])
        self.assertEqual(b["incentives"]["stratified"]["diversion_gain_bounds"], ["1", "1"])
        self.assertTrue(a["incentives"]["stratified"]["strict_deterrence_for_all_assignments"])
        self.assertTrue(b["incentives"]["stratified"]["strict_diversion_incentive_for_all_assignments"])

    def test_false_removal_does_not_create_differential_sanction(self):
        p = build()["panels"]["equally_removed_even_if_compliant"]
        for a in p["arms"].values():
            self.assertTrue(a["stratified"]["removal_guaranteed"])
        self.assertEqual(p["incentives"]["stratified"]["removal_probability_difference_bounds"], [0, 0])
        self.assertEqual(p["incentives"]["stratified"]["uniform_subset_diversion_gain"], "1")

    def test_tie_and_quorum_are_distinct_from_adjudication(self):
        d = arm(2, 2, (4, 2, 2), (0, 0, 0))
        outcome = study(d, d, quorum=6)["arms"]["diversion"]
        self.assertTrue(outcome["quorum_met"])
        self.assertEqual(outcome["stratified"]["uniform_counted_subset_removal_probability"], "1/6")
        self.assertFalse(study(d, d, quorum=7)["arms"]["diversion"]["stratified"]["removal_possible"])
        z = arm(0, 0, (0, 0, 0), (0, 0, 0))
        self.assertFalse(study(z, z)["arms"]["diversion"]["stratified"]["removal_possible"])

    def test_negative_differential_can_reward_diversion(self):
        c = arm(4, 0, (2, 0, 0), (0, 0, 0))
        d = arm(0, 4, (2, 0, 0), (0, 0, 0))
        r = study(c, d)["incentives"]["stratified"]
        self.assertEqual(r["removal_probability_difference_bounds"], [-1, -1])
        self.assertEqual(r["diversion_gain_bounds"], ["4", "4"])

    def test_fixed_turnout_and_capacity_are_checked(self):
        base = arm(4, 0, (2, 1, 1), (0, 0, 0))
        for d in [arm(4, 0, (2, 1, 2), (0, 0, 0)),
                  arm(5, 0, (2, 1, 1), (0, 0, 0)),
                  arm(4, 0, (2, 1, 1), (1, 0, 0)),
                  arm(4, 0, (2, 3, 1), (0, 0, 0)),
                  arm(4, 0, (2, 1, False), (0, 0, 0))]:
            with self.assertRaises(ValueError):
                study(base, d)
        with self.assertRaises(ValueError):
            study(base, base, loss=-1)
        with self.assertRaises(ValueError):
            study(base, base, gain=0.5)
        with self.assertRaises(ValueError):
            evaluate(base, base, eligible_electorate=5, counted_quorum=0,
                     private_diversion_gain=1, office_value_lost_on_removal=1)

    def test_retained_report_exact_replay(self):
        target = Path("validation/ballot_voice_discipline/report.json")
        self.assertEqual(target.read_text(), json.dumps(build(), indent=2, sort_keys=True)+"\n")
