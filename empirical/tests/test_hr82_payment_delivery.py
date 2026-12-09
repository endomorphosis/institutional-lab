from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.hr82_payment_delivery.replay import (
    HERE, comparable_counts, elapsed, lexical_replay, read, report
)


class HR82PaymentDeliveryTests(unittest.TestCase):
    def test_exact_published_report(self):
        actual = (json.dumps(report(), indent=2, sort_keys=True) + "\n").encode()
        self.assertEqual((HERE / "report.json").read_bytes(), actual)

    def test_route_and_distinct_clocks(self):
        x = report()
        self.assertEqual(x["house_roll"], 456)
        self.assertEqual(x["route"], "same_measure_house_suspension_not_own_discharge")
        self.assertEqual(x["record"]["first_applicable_benefit_month"], "2024-01")
        self.assertEqual(x["elapsed_civil_days"], {
            "house_to_senate": 38, "senate_to_enactment": 16, "house_to_enactment": 54,
            "enactment_to_launch": 51, "enactment_to_paid_report": 58,
            "enactment_to_sent_milestone": 183, "house_to_paid_report": 112,
            "house_to_sent_milestone": 237, "launch_to_paid_report": 7,
            "paid_report_to_sent_milestone": 125, "sent_to_followup": 3,
        })
        self.assertFalse(x["individual_receipt_identified"])
        with self.assertRaises(ValueError):
            elapsed("2024-01", "2025-01-05")

    def test_unit_and_link_guard(self):
        actual = report()["record"]
        a, b = actual["retroactive_people_paid"], actual["dispatch_milestone"]
        self.assertFalse(comparable_counts(a, b))
        self.assertFalse(comparable_counts(a, a))
        a = dict(a, linked_frame="known")
        self.assertTrue(comparable_counts(a, a))
        self.assertFalse(comparable_counts(a, dict(b, linked_frame="known")))
        self.assertFalse(comparable_counts(a, dict(a, linked_frame="another")))

    def test_shifting_house_identity_or_reverse_dates_fails(self):
        for key, value in (("measure", "H.R.5863"), ("petition", 11),
                           ("house_passage", "2024-11-13"),
                           ("enactment", "2024-12-19")):
            altered = deepcopy(read("observed.json"))
            altered[key] = value
            with self.assertRaises(ValueError):
                report(altered)

    def test_changed_source_fails(self):
        with tempfile.TemporaryDirectory() as td:
            for name in read("sources.json"):
                Path(td, name).write_bytes(b"fixture is not original")
            with self.assertRaisesRegex(ValueError, "source byte mismatch"):
                lexical_replay(td)

    @unittest.skipUnless(os.environ.get("HR82_PAYMENT_DELIVERY_SOURCE_DIR"), "source originals not provided")
    def test_original_sources(self):
        self.assertEqual(lexical_replay(os.environ["HR82_PAYMENT_DELIVERY_SOURCE_DIR"]), 5)
