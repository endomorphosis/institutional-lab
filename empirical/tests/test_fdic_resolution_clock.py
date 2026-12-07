import csv
import io
import json
import unittest

from empirical.fdic_resolution_clock import replay as f


class FdicResolutionClockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pins=json.loads((f.HERE/"sources.json").read_bytes())
        cls.raw=f.verified(f.HERE/"bankfind.csv",pins["csv"])
        cls.bridges=json.loads((f.HERE/"bridges.json").read_bytes())
        cls.result=f.report(cls.raw,cls.bridges)

    def test_exact_frozen_replay(self):
        self.assertEqual(self.result,json.loads((f.HERE/"report.json").read_bytes()))

    def test_assistance_is_separate(self):
        r=self.result
        self.assertEqual(r["source_rows"],558)
        self.assertEqual(r["period"]["total"],[545,955997953])
        self.assertEqual(r["excluded_assistance"]["OBAM"],[13,1371125248])

    def test_weighted_bound(self):
        r=self.result["only_2023"]
        self.assertEqual(r["pa_shares"],["1","1"])
        self.assertEqual(r["known_bridge_pa"],[2,263990911])
        self.assertEqual(r["pa_same_day_share_upper"],["3/5","176619127/440610038"])

    def test_known_bridge_clocks(self):
        for r,vals in zip(self.result["bridge_clocks"],[(3,17,14),(0,8,8)]):
            self.assertEqual(tuple(r[k] for k in ("days_failure_to_bridge",
                "days_failure_to_private_agreement","days_bridge_to_private_agreement")),vals)

    def test_annual_partitions(self):
        annual=self.result["annual"]
        self.assertEqual(len(annual),18)
        for i in range(2):
            self.assertEqual(sum(r["total"][i] for r in annual.values()),
                             self.result["period"]["total"][i])
            self.assertEqual(self.result["without_2023"]["total"][i]
                             +self.result["only_2023"]["total"][i],
                             self.result["period"]["total"][i])
        self.assertEqual(annual["2022"]["pa_same_day_share_upper"],[None,None])

    def test_duplicate_and_unknown_rejected(self):
        raw=self.raw.splitlines(keepends=True)
        with self.assertRaises(ValueError):
            f.load_rows(raw[0]+raw[1]+raw[1])
        with self.assertRaises(ValueError):
            f.load_rows(raw[0]+raw[1].replace(b"OBAM",b"NEWCODE"))

    def test_malformed_weight_not_zero(self):
        row=next(csv.DictReader(io.StringIO(self.raw.decode())))
        row["QBFDEP"]=""
        buf=io.StringIO()
        out=csv.DictWriter(buf,fieldnames=f.SCHEMA)
        out.writeheader()
        out.writerow(row)
        with self.assertRaises(ValueError):
            f.load_rows(buf.getvalue().encode())

    def test_bad_clock_rejected(self):
        clocks={k:dict(v) for k,v in self.bridges.items()}
        clocks["10539"]["effective_private_agreement"]="2023-03-10"
        with self.assertRaises(ValueError):
            f.report(self.raw,clocks)
