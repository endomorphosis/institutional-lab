from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.ui_claim_week_coupling import carryover as model


class ClaimCarryoverTest(unittest.TestCase):
    def test_queue_and_terminal_capacity_against_suffix_oracle(self):
        dates = ("a", "b", "c")
        for arrivals in product(range(4), repeat=3):
            for cap in range(4):
                expect = [max([0] + [sum(arrivals[j:i]) - (i-j)*cap for j in range(i)])
                          for i in range(1, len(arrivals) + 1)]
                self.assertEqual(model.queue(arrivals, cap), expect)
            minimum = next(cap for cap in range(4) if model.queue(arrivals, cap)[-1] == 0)
            self.assertEqual(model._terminal_floor(arrivals, dates)["slots_per_week"], minimum)

    def test_illustrative_partitions_never_beat_pool_on_aggregate(self):
        for a in product(range(3), repeat=3):
            for b in product(range(3), repeat=3):
                combined = tuple(x + y for x, y in zip(a, b, strict=True))
                pooled = model.queue(combined, 2)
                for split in range(3):
                    self.assertTrue(all(p <= x+y for p, x, y in zip(
                        pooled, model.queue(a, split), model.queue(b, 2-split), strict=True)))

    def test_reject_invalid_inputs_and_donor(self):
        for arrivals, cap in [([-1], 10), ([True], 10), ([1], -1), ([1], 1.0)]:
            with self.assertRaises(ValueError):
                model.queue(arrivals, cap)
        with TemporaryDirectory() as directory:
            other = Path(directory) / "other.json"
            other.write_bytes(model.OBS.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                model.replay(other)

    def test_exact_receipt_and_landmarks(self):
        observed = model.replay()
        self.assertEqual(observed, json.loads(Path(model.__file__).with_name(
            "carryover_report.json").read_bytes()))
        y = observed["years"]["2020"]
        self.assertEqual(y["flexible"]["end_year"], 202963)
        self.assertEqual(y["ring_fenced_total"]["end_year"], 730682)
        self.assertEqual(y["flexible"]["peak"], y["ring_fenced_total"]["peak"])
        self.assertEqual(y["ring_fenced_by_state"]["OR"]["episode_clears"], ["2020-07-18"])
        self.assertEqual(y["minimum_constant_cap_to_end_empty"]["ring_fenced_total_slots"], 64951)
        self.assertEqual(observed["years"]["2019"]["flexible"]["weeks_with_backlog"], 0)
