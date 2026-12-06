import json
from itertools import product
import unittest

from empirical.uk_recall_signing import benchmark as b


class UKRecallSigningTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((b.HERE/"source_rows.json").read_bytes())
        self.cases = b.derive(self.rows)["cases"]

    def test_integer_threshold_and_report_discrepancy(self):
        self.assertEqual([b.threshold(n) for n in (0,1,10,11,79402,81123,81124)],
                         [0,1,1,2,7941,8113,8113])
        self.assertEqual(self.cases["Wellingborough"]["computed_minus_reported_threshold"],1)
        self.assertEqual(self.cases[b.RUTHERGLEN]["computed_minus_reported_threshold"],0)
        self.assertEqual(self.cases[b.RUTHERGLEN]["alternate_eligible_threshold_only"],8113)

    def test_known_postal_final_rejections_not_precount(self):
        w = self.cases["Wellingborough"]["channels"]
        self.assertEqual(w["postal_pre_count_excluded"],282)
        self.assertEqual(w["postal_valid_bounds"],[5208,5208])
        self.assertEqual(w["nonpostal_valid_bounds"],[5297,5297])
        self.assertEqual(w["endpoint_witnesses"],[{
            "postal_rejected":62,"postal_valid":5208,
            "nonpostal_rejected":20,"nonpostal_valid":5297}]*2)

    def test_unknown_channel_rejects_preserve_joint_endpoints(self):
        r = self.cases[b.RUTHERGLEN]["channels"]
        self.assertEqual(r["postal_pre_count_excluded"],62)
        self.assertEqual(r["postal_valid_bounds"],[6770,6807])
        self.assertEqual(r["nonpostal_valid_bounds"],[5089,5126])
        self.assertEqual(r["endpoint_witnesses"],[
            {"postal_rejected":37,"postal_valid":6770,"nonpostal_rejected":0,"nonpostal_valid":5126},
            {"postal_rejected":0,"postal_valid":6807,"nonpostal_rejected":37,"nonpostal_valid":5089}])

    def test_fixed_deletion_and_minimum_other_contributions(self):
        for case,minimum in (("Wellingborough",(2644,2733)),(b.RUTHERGLEN,(2987,1306))):
            c=self.cases[case]["channels"]
            self.assertEqual(c["fixed_deletion_either_channel_sufficient"],{"postal":False,"nonpostal":False})
            self.assertEqual(c["minimum_contribution_with_other_at_its_maximum"],
                             dict(zip(("postal","nonpostal"),minimum)))

    def test_register_correction_depends_on_signer_overlap(self):
        r=self.cases[b.RUTHERGLEN]["conditional_register_correction"]
        for key,value in {
            "register_after_removal":81002,"threshold":8101,
            "valid_signers_removed_bounds":[0,121],
            "remaining_valid_bounds":[11775,11896],"margin_bounds":[3674,3795],
        }.items():
            self.assertEqual(r[key],value)
        for endpoint in r["endpoint_witnesses"]:
            self.assertEqual(endpoint["valid_removed"]+endpoint["other_removed"],121)
            self.assertEqual(endpoint["valid_kept"]+endpoint["other_kept"],81002)

    def test_early_termination_not_scored(self):
        p=self.cases["Blackpool South"]
        self.assertEqual(p["observed"]["status"],"terminated_early_after_resignation")
        self.assertTrue(all(p[k] is None for k in ("outcome_classification","threshold","margin")))
        self.rows["Blackpool South"]["valid"]=0
        with self.assertRaises(ValueError):
            b.derive(self.rows)

    def test_channel_bounds_sharp_for_small_counts(self):
        for post,other in product(range(5), repeat=2):
            for rej in range(post+other+1):
                row=dict(valid=post+other-rej,final_rejected=rej,
                         postal_included=post,postal_returned=post,postal_final_rejected=None)
                possible=[post-x for x in range(rej+1) if x<=post and rej-x<=other]
                self.assertEqual(b.channels(row)["postal_valid_bounds"],[min(possible),max(possible)])

    def test_reject_inconsistent_inputs_and_freeze_report(self):
        for key,invalid in (("postal_final_rejected",83),("postal_returned",100),
                            ("alternate_eligible",True)):
            case=b.RUTHERGLEN if key=="alternate_eligible" else "Wellingborough"
            rows={k:v.copy() for k,v in self.rows.items()}
            rows[case][key]=invalid
            with self.assertRaises(ValueError):
                b.derive(rows)
        self.assertEqual((b.HERE/"report.json").read_text(),b.encode(b.derive(self.rows)))
