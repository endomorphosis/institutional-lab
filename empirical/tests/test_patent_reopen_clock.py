"""One historical authority and typed evidence/civil calendar controls."""
from datetime import date
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "empirical" / "patent_reopen_clock"
SPEC = importlib.util.spec_from_file_location("patent_reopen_clock_report", HERE / "report.py")
STUDY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STUDY)


class ReopenedPatentClockTests(unittest.TestCase):
    def test_exact_frozen_report(self):
        self.assertEqual(STUDY.build(), STUDY.read("report.json"))

    def test_source_pins_and_replay_when_supplied(self):
        pin = STUDY.read("sources.json")["final_decision_2010"]
        raw = ROOT.parent/"source"
        if (raw/pin["local_name"]).exists():
            self.assertEqual(STUDY.verify_source(raw),6)
        else:
            self.assertRegex(pin["sha256"],r"^[a-f0-9]{64}$")

    def test_source_mutation_fails_closed(self):
        pin = STUDY.read("sources.json")["final_decision_2010"]
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)
            (folder/pin["local_name"]).write_bytes(b"incorrect")
            with self.assertRaisesRegex(ValueError,"source pin mismatch"):
                STUDY.verify_source(folder)

    def test_calendar_days_separate_from_reported_claim(self):
        r=STUDY.build()["historical"]
        self.assertEqual(r["adjudicated"]["days"],30)
        self.assertEqual(r["printed_contention"]["printed_component_days"],872)
        self.assertEqual(r["first_fee_counterfactual"]["days"],852)
        self.assertEqual(r["fixed_120_counterfactual"]["days"],32)
        self.assertEqual(r["fresh_notice_counterfactual"]["days"],92)

    def test_source_abstention_not_zero(self):
        case=STUDY.read("observations.json")["events"]
        before=STUDY.bind(case,date(2007,9,26))
        self.assertIsNone(STUDY.elapsed(before,date(2008,2,26)))
        trigger=STUDY.bind(case,date(2007,9,27))
        self.assertEqual(STUDY.elapsed(trigger,date(2008,1,1))["days"],0)

    def test_valid_reply_does_not_make_later_reopen_eligible(self):
        case=STUDY.read("observations.json")["events"]
        case.append({"day":"2007-10-01","type":"reopen"})
        self.assertIsNone(STUDY.bind(case,date(2007,10,2)))

    def test_reject_same_day_order_and_duplicate_receipt(self):
        case=STUDY.read("observations.json")["events"]
        with self.assertRaisesRegex(ValueError,"strict date order"):
            STUDY.bind(case+[case[-1]],date(2008,2,26))
        with self.assertRaisesRegex(ValueError,"duplicate receipt"):
            STUDY.bind(case+[dict(case[1],day="2007-10-01")],date(2008,2,26))

    def test_month_end_clamping_by_calendar_month(self):
        self.assertEqual(STUDY.plus_months(date(2023,10,31),4),date(2024,2,29))
        self.assertEqual(STUDY.plus_months(date(2024,10,31),4),date(2025,2,28))
