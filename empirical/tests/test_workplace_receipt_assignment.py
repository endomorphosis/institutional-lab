from itertools import product
from random import Random
import unittest

from empirical.workplace_receipts.assignment import Person, TAGS, identify, witness
from empirical.workplace_receipts.overlap import Design, bounds


class ReceiptAssignmentTest(unittest.TestCase):
    def assert_witness(self, roster, result, h, w, gain):
        labels = result["labels"]
        self.assertEqual(set(labels), {p.key for p in roster})
        total, counts = 0, [0, 0, 0]
        for person in roster:
            tag = labels[person.key]
            self.assertIn(tag, person.allowed)
            no_home = tag in ("home", "both")
            no_work = tag in ("work", "both")
            counts[0] += no_home
            counts[1] += no_work
            counts[2] += no_home and no_work
            opening = person.residence + person.workplace - person.credit
            closing = ((0 if no_home else person.residence)
                       + (0 if no_work else person.workplace)
                       - (person.credit if not no_home and not no_work else 0))
            total += opening-closing
        self.assertEqual(counts, [h, w, result["both"]])
        self.assertEqual((result["loss"], result["extraction_margin"]), (total, gain-total))
        return total

    def test_against_independent_labeled_rosters(self):
        rng = Random(70721)
        for n in range(6):
            for _ in range(10):
                roster = []
                for i in range(n):
                    r, s = rng.randrange(5), rng.randrange(5)
                    c = rng.randrange(min(r, s)+1)
                    allowed = tuple(x for x in TAGS if rng.randrange(3)) or ("neither",)
                    roster.append(Person(str(i), r, s, c, allowed))
                roster = tuple(roster)
                results = {}
                for tags in product(*(p.allowed for p in roster)):
                    h = sum(tag in ("home", "both") for tag in tags)
                    w = sum(tag in ("work", "both") for tag in tags)
                    k = tags.count("both")
                    receipts_before = sum(p.residence+p.workplace-p.credit for p in roster)
                    receipts_after = sum(
                        (p.residence+p.workplace-p.credit if tag == "neither"
                         else p.workplace if tag == "home"
                         else p.residence if tag == "work" else 0)
                        for p, tag in zip(roster, tags, strict=True))
                    results.setdefault((h, w), []).append((k, receipts_before-receipts_after))
                for h, w in product(range(n+1), repeat=2):
                    overall = results.get((h, w), [])
                    for k in (None, *range(max(0, h+w-n), min(h, w)+1)):
                        expected = [(b,v) for b,v in overall if k is None or k == b]
                        actual = identify(roster,h,w,4,both=k)
                        self.assertEqual(actual["feasible_overlaps"], sorted({b for b,_ in expected}))
                        if not expected:
                            self.assertIsNone(actual["loss_interval"])
                            self.assertIsNone(actual["extraction_margin_interval"])
                            self.assertIsNone(actual["minimum_loss"])
                            continue
                        lo, hi = min(v for _,v in expected), max(v for _,v in expected)
                        self.assertEqual(actual["loss_interval"], [lo, hi])
                        self.assertEqual(actual["extraction_margin_interval"], [4-hi, 4-lo])
                        for key, v in (("minimum_loss",lo), ("maximum_loss",hi)):
                            row = actual[key]
                            self.assertIn((row["both"],row["loss"]), expected)
                            self.assertEqual(self.assert_witness(roster,row,h,w,4), v)

    def test_matches_homogeneous_closed_form(self):
        for n in range(6):
            roster = tuple(Person(str(i), 3, 5, 2) for i in range(n))
            for h, w in product(range(n+1), repeat=2):
                oracle = bounds(Design(n,h,w,3,5,2,8))
                actual = identify(roster,h,w,8)
                self.assertEqual(actual["extraction_margin_interval"], oracle["extraction_margin_interval"])

    def test_fixed_counts_sign_and_overstatement(self):
        rows = witness()
        self.assertEqual(rows["independent_maximum_relaxation"], 16)
        self.assertEqual(rows["unrestricted"]["loss_interval"], [0,9])
        self.assertEqual(rows["unrestricted"]["extraction_margin_interval"], [-4,5])
        restricted = rows["A_cannot_lose_either_link_under_extraction"]
        self.assertEqual(restricted["loss_interval"], [0,2])
        self.assertEqual(restricted["extraction_margin_interval"], [3,5])
        people = (Person("q", 9,9,1), Person("a", 2,1,1), Person("c",1,2,1))
        self.assertEqual(identify(people,1,1,5,both=0), identify(tuple(reversed(people)),1,1,5,both=0))

    def test_invalid_and_infeasible(self):
        for fields in (("", 2, 3), ("x", True, 4), ("x", 1, 1, 2),
                       ("x", 2, 3, 0, ("illegal",)), ("x", 1, 1, 0, ("both","both"))):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                Person(*fields)
        p = Person("q", 1, 1, 0, ("both",))
        with self.assertRaises(ValueError):
            identify((p,p), 1,1,1)
        with self.assertRaises(ValueError):
            identify((p,), 1,1,1,both=0)
        with self.assertRaises(ValueError):
            identify((p,), 0,1,True)
        self.assertEqual(identify((p,), 0,1,1)["feasible_overlaps"], [])
        self.assertIsNone(identify((p,), 0,1,1)["maximum_loss"])


if __name__ == "__main__":
    unittest.main()
