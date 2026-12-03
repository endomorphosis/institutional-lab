import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from institutional_lab.korea_appointment_observer import (
    INPUT, as_of, initiation_thresholds, observe, replay, verify_sources,
)


def data():
    return json.loads(INPUT.read_text(encoding="utf-8"))


class KoreaAppointmentObserverTest(unittest.TestCase):
    def test_ruling_and_prior_appointments_do_not_book_subject_appointment(self):
        events = data()["events"]
        before = as_of(events, "2024-12-25")
        self.assertFalse(before["assembly_election_observed"])
        elected = as_of(events, "2024-12-26")
        self.assertTrue(elected["assembly_election_observed"])
        other = as_of(events, "2025-01-01")
        self.assertTrue(other["other_elected_candidate_appointments_observed"])
        self.assertFalse(other["ma_appointment_act_report_observed"])
        ruling = as_of(events, "2025-02-27")
        self.assertTrue(ruling["omission_competence_ruling_observed"])
        self.assertFalse(ruling["direct_seating_or_immediate_appointment_awarded_in_omission_case"])
        self.assertFalse(ruling["ma_appointment_act_report_observed"])
        self.assertFalse(ruling["ma_taking_office_in_court_history_observed"])

    def test_restoration_and_two_appointment_endpoints_remain_separate(self):
        events = data()["events"]
        before = as_of(events, "2025-03-23")
        self.assertEqual(before["last_acting_officer_named_by_observed_transition"], "Choi Sang-mok")
        restored = as_of(events, "2025-03-24")
        self.assertTrue(restored["han_restoration_observed"])
        self.assertEqual(restored["last_acting_officer_named_by_observed_transition"], "Han Duck-soo")
        self.assertFalse(restored["ma_appointment_act_report_observed"])
        appointment = as_of(events, "2025-04-08")
        self.assertTrue(appointment["ma_appointment_act_report_observed"])
        self.assertFalse(appointment["ma_taking_office_in_court_history_observed"])
        entry = as_of(events, "2025-04-09")
        self.assertTrue(entry["ma_taking_office_in_court_history_observed"])
        self.assertNotIn("legal_effective_date", entry)

    def test_exact_date_clocks_and_split(self):
        result = observe(data())
        self.assertEqual(result["elapsed_korean_calendar_days"], {
            "ruling_to_executive_appointment_act_report": 40,
            "ruling_to_court_history_taking_office": 41,
            "assembly_election_to_executive_appointment_act_report": 103,
            "assembly_election_to_court_history_taking_office": 104,
            "ruling_to_han_restoration": 25,
            "han_restoration_to_executive_appointment_act_report": 15,
        })

    def test_initiation_thresholds_not_court_removal_and_boundary_rounding(self):
        row = observe(data())["han_impeachment_initiation_threshold_comparison"]
        self.assertEqual(row["recorded_votes_cast"], 192)
        self.assertEqual(row["reference_seat_denominator"], 300)
        self.assertEqual(row["applied_ordinary_majority"], {"threshold": 151, "met": True})
        self.assertEqual(row["presidential_two_thirds_not_applied"], {"threshold": 200, "met": False})
        self.assertFalse(initiation_thresholds(150, 151, 300)["applied_ordinary_majority"]["met"])
        self.assertEqual(initiation_thresholds(3, 3, 5)["presidential_two_thirds_not_applied"],
                         {"threshold": 4, "met": False})
        with self.assertRaises(ValueError):
            initiation_thresholds(193, 192, 300)

    def test_malformed_role_or_transcript_or_date_refused(self):
        edits = [
            (0, "source", "appointment.pdf"),
            (3, "date", "2025-02-27T13:00:00"),
            (4, "date", "2025-02-26"),
            (5, "kind", "court_history_entry"),
        ]
        for index, name, value in edits:
            d = data()
            d["events"][index][name] = value
            with self.subTest(index=index, name=name), self.assertRaises(ValueError):
                observe(d)
        d = data()
        d["events"][3]["detail"]["status_declaration_or_immediate_appointment_request"] = "granted"
        with self.assertRaisesRegex(ValueError, "inadmissible relief"):
            observe(d)
        d = data()
        d["events"][4]["detail"]["court_positions"]["uphold_removal"] = True
        with self.assertRaisesRegex(ValueError, "court positions"):
            observe(d)

    def test_pin_and_deterministic_retained_report(self):
        with TemporaryDirectory() as root:
            (Path(root)/"omission.pdf").write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "pinned source bytes mismatch"):
                verify_sources(root)
            changed = Path(root)/"events.json"
            changed.write_bytes(INPUT.read_bytes().replace(b"2025-04-08", b"2025-04-07", 1))
            with self.assertRaisesRegex(ValueError, "transcription SHA256"):
                replay(changed)
        encoded = json.dumps(replay(), indent=2, sort_keys=True) + "\n"
        self.assertEqual(encoded, INPUT.with_name("report.json").read_text(encoding="utf-8"))
