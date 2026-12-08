from fractions import Fraction as F
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from validation.appeal_review_priority.assay import potential_masses, render
from validation.appeal_review_priority.independent import check

REPORT = Path(__file__).resolve().parents[1] / "validation/appeal_review_priority/report.json.gz"


class AppealReviewPriorityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(gzip.decompress(REPORT.read_bytes()))

    def get_row(self, **filters):
        keys = dict(p_a="1/2", joint_rule="independent", b_deadline=0,
                    late_tie="exit", r_a="6", r_b="6", loss="5", gain="6")
        keys.update(filters)
        rows = [r for r in self.payload["rows"] if all(r[k] == v for k, v in keys.items())]
        self.assertEqual(len(rows), 1)
        return rows[0]

    def test_exact_reproducibility_and_tick_replay(self):
        self.assertEqual(render(), gzip.decompress(REPORT.read_bytes()))
        self.assertEqual(check(REPORT), 576)

    def test_equal_remedy_count_can_reverse_extraction(self):
        q = self.get_row()
        b, a = q["b_first"], q["a_first"]
        self.assertEqual((b["remedies"], a["remedies"]), ("1/2", "1/2"))
        self.assertEqual((b["action"], a["action"]), ("restrain", "extract"))
        self.assertEqual((b["margin"], a["margin"]), ("-2", "1/2"))
        self.assertEqual((b["b_remedy"], a["b_remedy"]), ("1/2", "0"))
        self.assertEqual((b["a_exit"], a["a_exit"]), ("1", "1/2"))
        self.assertTrue(all(not e["b_attempt"] for e in a["events"]))

    def test_expiry_tie_and_joint_tail_are_distinct(self):
        for which, tail in (("low", "0"), ("independent", "1/4"), ("high", "1/2")):
            q = self.get_row(joint_rule=which, late_tie="wait", r_a="2", r_b="2", gain="3")
            b, a = q["b_first"], q["a_first"]
            self.assertEqual((b["margin"], a["margin"]), ("1", "-1/2"))
            self.assertEqual((b["both_no_relief"], a["both_no_relief"]), (tail, "0"))
            self.assertEqual((b["a_exit"], a["a_exit"]), ("0", "1/2"))

    def test_one_more_tick_restores_b_opportunity(self):
        q = self.get_row(b_deadline=1)
        b, a = q["b_first"], q["a_first"]
        self.assertEqual(a["b_remedy"], b["b_remedy"])
        self.assertEqual(a["remedies"], "1")
        self.assertTrue(all(e["b_attempt"] for e in a["events"]))

    def test_invalid_joint_input_is_rejected(self):
        self.assertEqual(potential_masses(F(1, 2), F(1, 2), 0), (0, F(1, 2), F(1, 2), 0))
        for args in ((-1, 0, 0), (F(1, 2), F(1, 2), F(3, 4)), (1, 1, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                potential_masses(*args)

    def test_oracle_rejects_a_mutated_branch(self):
        payload = json.loads(gzip.decompress(REPORT.read_bytes()))
        payload["rows"][0]["a_first"]["events"][0]["a_exit"] = False
        with TemporaryDirectory() as tmp:
            corrupted = Path(tmp) / "report.gz"
            corrupted.write_bytes(gzip.compress(json.dumps(payload).encode(), mtime=0))
            with self.assertRaisesRegex(ValueError, "literal chronology"):
                check(corrupted)
