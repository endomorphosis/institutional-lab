import json
from pathlib import Path
import tempfile
import unittest

from empirical.fedramp_reuse_panel import report as m
from empirical.fedramp_reuse_panel import independent as sql


def doc(day, *rows):
    return {"metadata":{"export_timestamp":f"2026-12-{day:02d}T00:00:00Z",
                        "total_entries":len(rows)}, "data":{"atos":list(rows)}}


def row(uid="1", end="", active=True, reuse=True, product="P", agency="A"):
    return dict(uuid=uid, product_id=product, agency_id=agency,
                exp_date=end, is_active=active, is_reuse=reuse)


class FedrampPanelTests(unittest.TestCase):
    def test_expiry_equality_and_fixed_row_aging(self):
        r=row(end="2026-12-03T19:00:00-05:00")
        a,b = m.keyed(doc(4,r)),m.keyed(doc(5,r))
        x = m.compare(a,b)
        self.assertEqual(x["states"], {"at_or_after->earlier":1})
        self.assertEqual(x["unchanged_expiry_clock_crossings"], 1)
        self.assertEqual(x["rolled_old"]["clock_delta"], -1)
        self.assertEqual(x["rolled_old"]["registry_delta"], 0)

    def test_record_change_is_not_clock_crossing(self):
        a,b = m.keyed(doc(4,row(end="2026-12-06T00:00:00Z"))),m.keyed(doc(5,row(end="2026-12-04T00:00:00Z")))
        x = m.compare(a,b)
        self.assertEqual(x["states"], {"at_or_after->earlier":1})
        self.assertEqual(x["changed_fields"]["exp_date"], 1)
        self.assertEqual(x["unchanged_expiry_clock_crossings"], 0)
        self.assertEqual(x["rolled_old"]["clock_delta"], 0)
        self.assertEqual(x["rolled_old"]["registry_delta"], -1)

    def test_pair_witness_survives_earlier_row(self):
        a,b = [m.keyed(doc(d,row(end="2026-12-04T00:00:00Z"),
                                  row(uid="2",end="2026-12-05T00:00:00Z"))) for d in (4,5)]
        x=m.compare(a,b)
        self.assertEqual(x["unchanged_expiry_clock_crossings"],1)
        self.assertEqual(x["rolled_old"]["clock_delta"],0)
        self.assertEqual(x["timestamp_witness"]["shared"],1)

    def test_blank_and_added_removed_uuid(self):
        x=m.compare(m.keyed(doc(4,row(agency=""))),m.keyed(doc(5,row(uid="2",agency=""))))
        self.assertEqual(x["blank_agency_pair"],[1,1])
        self.assertEqual(x["qualifying_pair"]["shared"],1)
        self.assertEqual(x["uuid"]["shared"],0)
        self.assertEqual(x["states"],{"blank->absent":1,"absent->blank":1})
        self.assertEqual(x["timestamp_witness"]["new"],0)

    def test_invalid_inputs(self):
        for d in (doc(4,row(),row()),doc(4,row(active=1)),doc(4,row(end="2026-12-04"))):
            with self.assertRaises(ValueError):
                m.keyed(d)
        a=m.keyed(doc(4))
        with self.assertRaises(ValueError):
            m.compare(a,a)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            (p/"bad").write_text("{}")
            with self.assertRaises(ValueError):
                m.pinned(p,dict(local_name="bad",bytes=2,sha256="0"*64))

    def test_observed_endpoint_and_reconciliation(self):
        x=json.loads((m.HERE/"report.json").read_bytes())
        self.assertEqual(x["design_sha256"],m.DESIGN)
        for z in x["adjacent"]+[x["endpoints"]]:
            for k in ("uuid","qualifying_pair","timestamp_witness"):
                r=z[k]
                self.assertEqual((r["old"],r["new"]),
                                 (r["shared"]+r["removed"],r["shared"]+r["added"]))
            self.assertEqual(z["timestamp_witness"]["new"]-z["timestamp_witness"]["old"],
                             z["rolled_old"]["clock_delta"]+z["rolled_old"]["registry_delta"])
        z=x["endpoints"]
        self.assertEqual((z["qualifying_pair"]["old"],z["qualifying_pair"]["new"]),(2688,2690))
        self.assertEqual((z["rolled_old"]["clock_delta"],z["rolled_old"]["registry_delta"]),(-6,1))

    def test_raw_if_supplied(self):
        src = Path(__file__).resolve().parents[3]/"source"
        pins=json.loads((m.HERE/"sources.json").read_bytes())
        if not all((src/p["local_name"]).exists() for p in pins):
            self.skipTest("optional pinned FedRAMP panel unavailable")
        self.assertEqual(m.render(src),(m.HERE/"report.json").read_text(encoding="utf-8"))

        compiled = json.loads((m.HERE/"report.json").read_bytes())
        db, n = sql.load(src)
        try:
            ledger = [sql.compare(db,i,i+1) for i in range(n-1)] + [sql.compare(db,0,n-1)]
        finally:
            db.close()
        self.assertEqual(ledger, json.loads((m.HERE/"INDEPENDENT.txt").read_bytes()))

        def v(bridge):
            return [bridge[field] for field in ("old","new","added","removed","shared")]

        for p,q in zip(compiled["adjacent"] + [compiled["endpoints"]],ledger):
            self.assertEqual(p["states"], q["transitions"])
            self.assertEqual(list(p["changed_fields"][key] for key in m.FIELDS),
                             [q["changes"][key] for key in ("product","agency","active","reuse","expiry_raw")])
            self.assertEqual(p["unchanged_expiry_clock_crossings"],q["pure_unchanged_crossings"])
            self.assertEqual(p["blank_agency_pair"],q["blank_agency"])
            for pkey,qkey in (("uuid","uuids"),("qualifying_pair","pairs"),("timestamp_witness","witness")):
                self.assertEqual(v(p[pkey]),q[qkey])
            self.assertEqual(v(p["rolled_old"]["rolled_to_new"]),q["after_roll"])
            self.assertEqual([p["rolled_old"]["clock_delta"], p["rolled_old"]["registry_delta"]],q["signed"])
