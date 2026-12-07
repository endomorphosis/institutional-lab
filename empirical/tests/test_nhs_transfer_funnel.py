"""Historical source extraction plus fixed-cohort count envelopes."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/"empirical"/"nhs_transfer_funnel"
SPEC=importlib.util.spec_from_file_location("nhs_funnel_report",HERE/"report.py")
STUDY=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STUDY)


class TransferFunnelTests(unittest.TestCase):
    def test_exact_frozen_report(self):
        self.assertEqual(STUDY.build(),STUDY.read("report.json"))

    def test_raw_if_present(self):
        folder=ROOT.parent/"source"
        pins=STUDY.read("sources.json")
        if all((folder/p["local_name"]).exists() for p in pins.values()):
            self.assertEqual(STUDY.verify_sources(folder),2)
        else:
            self.assertTrue(all(len(p["sha256"])==64 and p["bytes"]>0 for p in pins.values()))

    def test_bad_pin_fails_closed(self):
        p=next(iter(STUDY.read("sources.json").values()))
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)
            (folder/p["local_name"]).write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError,"source pin mismatch"):
                STUDY.verify_sources(folder)

    def test_observed_gap(self):
        o=STUDY.build()["observed"]
        self.assertEqual(o["requests"]-o["accepted"],
                         o["capacity_not_identified"]+o["identified_not_accepted"])
        self.assertEqual((o["capacity_not_identified"],o["identified_not_accepted"]),(180,27))

    def test_target_cutoffs(self):
        s=STUDY.build()["synthetic"]
        self.assertEqual((s["half_request_target"],s["first_possible_capacity_only"],
                          s["first_possible_joint"]),(139,69,42))
        for row in s["cases"]:
            self.assertEqual(row["capacity_target"]["possible"],row["k"]>=69)
            self.assertEqual(row["joint_target"]["possible"],row["k"]>=42)
            self.assertFalse(row["capacity_target"]["guaranteed"])
            self.assertFalse(row["joint_target"]["guaranteed"])

    def test_invalid_bounds_fail(self):
        for args in [(10,4,5,0),(10,4,2,7),(10,4,2,-1),(10,4,2,True)]:
            with self.assertRaises(ValueError):
                STUDY.capacity_bounds(*args)

    def test_willingness_only_cannot_exceed_identified(self):
        self.assertEqual(STUDY.capacity_bounds(277,97,70,0,True),[70,97])
        self.assertFalse(STUDY.target_state([70,97],139)["possible"])

    def test_sources_not_linked_or_outcome_inferred(self):
        o=STUDY.read("observations.json")
        self.assertFalse(o["same_linked_cohort"])
        self.assertIsNone(o["uhnm"]["capacity_identified_count"])
        self.assertIsNone(o["nottinghamshire"]["offer_issue_count"])
        self.assertIsNone(o["nottinghamshire"]["completed_treatment_count"])
        self.assertEqual(o["uhnm"]["referred_by_dec1"],0)
