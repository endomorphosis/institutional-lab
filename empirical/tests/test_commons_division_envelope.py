from dataclasses import astuple
from itertools import product
import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.commons_division_envelope import replay
from institutional_lab.commons_division_envelope import margin_envelope


class DivisionEnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.report = replay.report()
        self.rows = self.report["documentary_rows"]

    def test_exact_five_divisions_and_fifteen_recorded_ballots(self):
        self.assertEqual([x["number"] for x in self.rows],list(range(310,315)))
        self.assertEqual(self.report["named_ordinary_cohort_ballots"],15)
        for row in self.rows:
            entries = row["tracked"]
            self.assertEqual([x["member_id"] for x in entries],[4993,4995,4994])
            self.assertEqual([x["side"] for x in entries],["no","no","aye"])

    def test_headcounts_and_named_list_lengths_are_distinct(self):
        self.assertEqual([(r["aye_names"],r["no_names"]) for r in self.rows],
                         [(295,204),(295,208),(292,205),(288,208),(290,206)])
        self.assertEqual([(r["official_ayes"],r["official_noes"]) for r in self.rows],
                         [(295,205),(297,209),(294,206),(291,209),(292,206)])
        self.assertEqual([(r["official_minus_named_ayes"],r["official_minus_named_noes"])
                          for r in self.report["conditional_arithmetic"]],[(0,1),(2,1),(2,1),(3,1),(2,0)])

    def test_exact_fixed_other_intervals(self):
        checks = self.report["conditional_arithmetic"]
        self.assertEqual([r["observed"] for r in checks],[90,88,88,82,86])
        self.assertEqual([r["without_cohort"] for r in checks],[91,89,89,83,87])
        self.assertEqual([(r["replacement_low"],r["replacement_high"]) for r in checks],
                         [(88,94),(86,92),(86,92),(80,86),(84,90)])
        self.assertTrue(all(r["strict_sign_preserved"] for r in checks))

    def test_small_negative_and_positive_margins_and_ties(self):
        self.assertEqual(astuple(margin_envelope(6,0,3,0)),(6,3,0,6))
        self.assertEqual(astuple(margin_envelope(5,0,3,0)),(5,2,-1,5))
        self.assertTrue(margin_envelope(0,7,0,3).fixed_other_sign)
        self.assertFalse(margin_envelope(0,6,0,3).fixed_other_sign)
        self.assertFalse(margin_envelope(3,3,0,0).fixed_other_sign)

    def test_finite_exact_replacement_envelope(self):
        for a,b,u,v in product(range(5),repeat=4):
            if u>a or v>b:
                continue
            reach = {(a-u)-(b-v)+sum(tape) for tape in product((-1,0,1),repeat=u+v)}
            terms = margin_envelope(a,b,u,v)
            self.assertEqual(reach,set(range(terms.replacement_low,terms.replacement_high+1)))
            self.assertIn(terms.without_cohort,reach)

    def test_invalid_cohort_and_snapshot_raises(self):
        for args in ((1,1,2,0), (1,1,0,2), (1,1,-1,1), (True,0,0,0), (1,1,0,0.5)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                margin_envelope(*args)
        with self.assertRaises(ValueError):
            replay.exact_projection({})
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"tampered"
            path.write_bytes(b"{}")
            with self.assertRaises(ValueError):
                replay.check_published_bytes(path,replay.pins()["projection"])

    def test_byte_exact_report(self):
        self.assertEqual((replay.HERE/"report.json").read_text(),
                         json.dumps(self.report,indent=2,sort_keys=True)+"\n")

    @unittest.skipUnless(os.environ.get("COMMONS_DIVISION_SOURCE_DIR"),"optional official original division JSON")
    def test_all_five_raw_primary_api_records(self):
        folder=Path(os.environ["COMMONS_DIVISION_SOURCE_DIR"])
        self.assertEqual(replay.check_originals(folder),self.rows)
        original = {key:(folder/f"{key}.json").read_bytes() for key in replay.IDs}
        for change in ("proxy","teller","double"):
            duplicate=original.copy()
            p=json.loads(duplicate[1618])
            member=next(x for x in p["Ayes"] if x["MemberId"]==4994)
            if change=="proxy":
                member["ProxyName"]="placeholder"
            elif change=="teller":
                p["Ayes"].remove(member)
                p["AyeTellers"].append(member)
            else:
                p["Noes"].append(member)
            duplicate[1618]=json.dumps(p).encode()
            with self.subTest(change=change), self.assertRaises(ValueError):
                replay.exact_projection(duplicate)
