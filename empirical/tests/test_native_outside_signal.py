from pathlib import Path
import json
import unittest

from validation.native_outside_signal.assay import evaluate, score, shadow


class NativeOutsideSignalTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(tick=1,pid=0,group=0,executive=False,stock_change=-2,
                        scope="decision_before_migration")

    def test_disaggregation_does_not_mislabel_other_sites(self):
        a,b = dict(self.row,pid=1,executive=True,stock_change=1),dict(self.row,pid=2,group=1)
        _,result = score([self.row,a,b])
        self.assertEqual(result,{"all":-1,"nonexecutive":-2})

    def test_snapshot_guards(self):
        for rows in ([],[self.row,self.row],[dict(self.row,tick=2)],
                     [dict(self.row,group=3)],[dict(self.row,executive=True)],
                     [dict(self.row,stock_change=True)]):
            with self.assertRaises(ValueError):
                score(rows)

    def test_shadow_offer_and_capacity_are_separate(self):
        for slots in (0,1,2):
            a,b = shadow(0,slots),shadow(1,slots)
            self.assertEqual([len(x["willing"]) for x in (a,b)],[1,2])
            self.assertEqual([len(x["admitted"]) for x in (a,b)],[min(1,slots),min(2,slots)])
            self.assertEqual(b["spending"],len(b["admitted"]))

    def test_report_with_factual_integrated_parity(self):
        expected=Path(__file__).resolve().parents[2]/"validation/native_outside_signal/report.json"
        r=json.loads(json.dumps(evaluate(),sort_keys=True))
        self.assertEqual(r,json.loads(expected.read_text()))
        self.assertEqual(len(r["states"]),8)
        self.assertEqual(r["additional_shadow_events"]["all"]["2"],dict(willing=8,admitted=8))
        self.assertTrue(all(q["admitted"]==0 for q in r["additional_shadow_events"]["nonexecutive"].values()))
