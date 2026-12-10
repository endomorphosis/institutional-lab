from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
import unittest

from institutional_lab.lcff_aid_vintages import (
    BASE, District, P12, csv_rows, exact_unit, json_text, parse_workbook, read_csv, report,
)


class LcffAidVintageTest(unittest.TestCase):
    def setUp(self):
        self.coverage = json.loads((BASE/"coverage.json").read_text())
        self.rows = {cycle:read_csv(BASE/(cycle+".csv")) for cycle in P12}

    def test_exact_published_projections_and_report(self):
        for c,h in zip(P12, ("dee431a31aa002d205c7219266bc2a50519bcb31dd97ab0252a87c0bdf36c8db",
                             "da1445017d77c3876e0340a1bfaedd2a99f90e5e7da5cdc80a34aebba3538a7a"),strict=True):
            raw = (BASE/(c+".csv")).read_bytes()
            self.assertEqual(sha256(raw).hexdigest(), h)
            self.assertEqual(csv_rows(self.rows[c]).encode(), raw)
        self.assertEqual(json_text(report(self.rows,self.coverage)).encode(), (BASE/"report.json").read_bytes())

    def test_sign_counts_include_zeros_and_msa_not_net(self):
        r=report(self.rows,self.coverage)
        self.assertEqual((r["matched"],r["ada_net"]["up/down"],r["entitlement_net"]["up/down"]), (936,184,208))
        for field in ("ada_net","entitlement_net"):
            self.assertEqual(sum(r[field].values()),936)
            self.assertGreater(r[field]["same/same"],0)
        self.assertEqual(r["counts"], {"ada_up_entitlement_up_net_down":158,"certified_msa_changed":32})
        self.assertEqual(r["residual_rows"],[])

    def test_anchor_reconciles_using_offsets_not_receipts(self):
        row=report(self.rows,self.coverage)["worked_case"]
        self.assertEqual(row["cds"],"10621660000000")
        self.assertEqual((row["p1_row"],row["p2_row"]),(203,146))
        d=row["changes"]
        self.assertEqual((d["ada100"],d["entitlement"],d["net"]),(676,109166,-119396437))
        self.assertEqual(d["net"],d["entitlement"]-d["local"]-d["epa"]+d["floor_lift"])

    def test_floor_residual_unmatched_and_name_change_remain_visible(self):
        a=District("01234560000000",10,"A",1200,100,70,40,0,9)
        b=District(a.cds,20,"Renamed",1200,100,70,39,3,111)
        extra=District("02234560000000",30,"B",1200,100,70,39,0,0)
        r=report({"P-1":{a.cds:a},"P-2":{b.cds:b,extra.cds:extra}}, {})
        self.assertEqual(r["matched"],1)
        self.assertEqual(r["only"]["P-2"],[extra.cds])
        self.assertEqual(r["name_changes"], [(a.cds,"A","Renamed")])
        self.assertEqual(r["ada_net"]["same/up"],1)
        self.assertEqual(r["residual_rows"], [{"cycle":"P-2","cds":b.cds,"state_aid_residual":3}])

    def test_fractional_ada_and_absence_are_distinct(self):
        self.assertEqual(exact_unit("62034.629999999997",100),6203463)
        self.assertEqual(exact_unit("0",100),0)
        for v in ("","N/A","NaN","-1","1.2345"):
            with self.subTest(v=v), self.assertRaises(ValueError):
                exact_unit(v,100)

    def test_duplicate_and_wrong_raw_receipt_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"altered"
            body=(BASE/"P-1.csv").read_text()
            p.write_text(body+body.splitlines()[1]+"\n")
            with self.assertRaisesRegex(ValueError,"duplicate"):
                read_csv(p)
            with self.assertRaisesRegex(ValueError,"pinned"):
                parse_workbook(p,json.loads((BASE/"source.json").read_text()))

    @unittest.skipUnless(os.environ.get("CA_LCFF_WORKBOOK"),"optional official workbook replay")
    def test_pinned_workbook_replays_both_certifications(self):
        a,c=parse_workbook(Path(os.environ["CA_LCFF_WORKBOOK"]),json.loads((BASE/"source.json").read_text()))
        self.assertEqual(a,self.rows)
        self.assertEqual(c,self.coverage)
