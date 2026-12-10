import os
from pathlib import Path
import tempfile
import unittest

from empirical.nhs_rtt_episode import replay as fixture
from institutional_lab.nhs_rtt_episode import Event, elapsed, replay, view


class NhsRttEpisodeTests(unittest.TestCase):
    def setUp(self):
        self.trigger = fixture.TRIGGERS[1]

    def test_exact_frozen(self):
        built = fixture.build()
        self.assertEqual(len(built["cases"]), 34)
        self.assertEqual(fixture.canonical(built), (fixture.HERE / "report.json").read_bytes())

    def test_documented_miss_removes_open_clock_but_not_initial_cohort(self):
        a = replay(fixture.fixture(fixture.MODES[0], self.trigger, (165, 180)), 132)
        b = replay(fixture.B, 132)
        self.assertIsNone(a.clock_start)
        self.assertEqual(a.nullified_periods, ((0, 130),))
        r = view((a, b), 132)
        self.assertEqual(r["share_n_over_d"], [1, 1])
        self.assertEqual(r["initial_referrals_untreated"], 2)
        self.assertIsNone(view((a,), 132)["share_n_over_d"])

    def test_patient_and_clinician_restarts_do_not_require_slot(self):
        for trigger in fixture.TRIGGERS[1:]:
            a = replay(fixture.fixture(fixture.MODES[0], trigger, None), 140)
            self.assertEqual(a.clock_start, 135)
            self.assertIsNone(a.appointment)

    def test_held_clinical_endpoints_do_not_change(self):
        a, b = [fixture.fixture(k, self.trigger, (165, 180)) for k in fixture.MODES[:2]]
        self.assertEqual(elapsed(replay(a, 180)), {
            "initial_to_attendance_days": 165, "initial_to_treatment_days": 180,
            "reported_completed_treatment_days": 45})
        self.assertEqual(elapsed(replay(b, 180))["reported_completed_treatment_days"], 180)
        self.assertEqual(elapsed(replay(a, 165))["initial_to_treatment_days"], None)
        control = replay(fixture.B, 140)
        self.assertEqual(view((replay(a, 140), control), 140)["share_n_over_d"], [2, 2])
        self.assertEqual(view((replay(b, 140), control), 140)["share_n_over_d"], [1, 2])

    def test_cancellation_and_not_demonstrated_are_not_clock_stops(self):
        for mode in fixture.MODES[1:]:
            a = replay(fixture.fixture(mode, self.trigger, None), 140)
            self.assertEqual(a.clock_start, 0)
            self.assertFalse(a.nullified_periods)

    def test_later_miss_without_discharge_keeps_clock(self):
        ev = (Event(0, "refer"), Event(5, "book", 10), Event(10, "attend"),
              Event(20, "book", 30), Event(30, "later_miss_no_discharge"))
        self.assertEqual(replay(ev, 31).clock_start, 0)

    def test_exact_126_day_boundary(self):
        ev = (Event(0, "refer"),)
        self.assertEqual(view((replay(ev, 126),), 126)["share_n_over_d"], [1, 1])
        self.assertEqual(view((replay(ev, 127),), 127)["share_n_over_d"], [0, 1])

    def test_invalid_event_order_and_no_implicit_new_period(self):
        with self.assertRaisesRegex(ValueError, "chronological"):
            replay((Event(2, "refer"), Event(1, "book", 6)), 8)
        bad = fixture.fixture(fixture.MODES[0], None, None) + (Event(160, "book", 165),)
        with self.assertRaisesRegex(ValueError, "no open reporting clock"):
            replay(bad, 165)

    def test_source_pin_rejects_bad_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "rtt-v50.pdf").write_bytes(b"not the official source")
            with self.assertRaisesRegex(ValueError, "source bytes differ"):
                fixture.read_source(base)

    @unittest.skipUnless(os.environ.get("NHS_RTT_EPISODE_SOURCE_DIR"), "source original not provided")
    def test_exact_official_pdf(self):
        fixture.read_source(Path(os.environ["NHS_RTT_EPISODE_SOURCE_DIR"]))


if __name__ == "__main__":
    unittest.main()
