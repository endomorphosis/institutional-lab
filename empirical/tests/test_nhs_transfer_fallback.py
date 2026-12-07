"""Empirical source pins and synthetic fallback/choice invariants."""
from fractions import Fraction as Q
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/"empirical"/"nhs_transfer_fallback"
SPEC=importlib.util.spec_from_file_location("nhs_transfer_report",HERE/"report.py")
STUDY=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STUDY)


class TransferFallbackTests(unittest.TestCase):
    def test_exact_frozen_report(self):
        import json
        self.assertEqual(json.loads(json.dumps(STUDY.build(),default=str)),STUDY.read("report.json"))

    def test_source_pins_when_present(self):
        source=ROOT.parent/"source"
        pins=STUDY.read("sources.json")
        if all((source/p["local_name"]).exists() for p in pins.values()):
            self.assertEqual(STUDY.verify_sources(source),3)
        else:
            self.assertTrue(all(len(p["sha256"])==64 for p in pins.values()))

    def test_changed_source_fails_closed(self):
        p=next(iter(STUDY.read("sources.json").values()))
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)
            (folder/p["local_name"]).write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError,"source pin mismatch"):
                STUDY.verify_sources(folder)

    def test_retention_weakly_improves_gain_requests_and_improving_moves(self):
        for case in STUDY.cases():
            p,r=STUDY.compare(case).values()
            self.assertGreaterEqual(p["realized_gain"],r["realized_gain"])
            self.assertGreaterEqual(p["improving_moves"],r["improving_moves"])
            self.assertGreaterEqual(p["requests"],r["requests"])

    def test_both_move_directions_and_nonbeneficial_transfer(self):
        p,r=STUDY.compare((1,1,3,0,8,1)).values()
        self.assertEqual((p["moves"],r["moves"]),(Q(1,4),Q(1,2)))
        self.assertEqual(p["improving_moves"],r["improving_moves"])
        p,r=STUDY.compare((1,1,3,Q(1,2),8,1)).values()
        self.assertEqual((p["moves"],r["moves"]),(Q(1,4),0))

    def test_ties_do_not_generate_moves(self):
        r=STUDY.policy(1,1,0,2,8,1)
        self.assertFalse(r["requests"])
        self.assertEqual(r["potential_gain"],0)
        a=STUDY.policy(2,2,1,0,8,1)
        self.assertEqual(a["moves"],Q(1,2))

    def test_no_spurious_transfer_at_no_offer(self):
        self.assertEqual(STUDY.policy(0,0,3,0,8,1)["moves"],0)
        self.assertRaises(ValueError,STUDY.policy,4,1,3,0,8,1)

    def test_aggregate_records_are_not_linked(self):
        o=STUDY.read("observations.json")
        self.assertFalse(o["cross_source"]["linked_cohort"])
        self.assertFalse(o["uhn"]["linked_transfer_count_reported_in_selected_row"])
        self.assertFalse(o["hny"]["channel_counts_reported_in_selected_passage"])
