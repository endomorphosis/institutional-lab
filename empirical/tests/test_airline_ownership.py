from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.airline_ownership.replay import (
    GROUP, SOURCE_SHA, read_segments, replay, score, summarize,
)


def row(carrier, passengers, seats, *, reverse=False, kind="F", month="10"):
    fields = ["0"] * 28
    fields[0], fields[1] = "2024", month
    fields[2], fields[6] = ("SEA", "HNL") if reverse else ("HNL", "SEA")
    fields[10], fields[11], fields[14] = carrier, "00001", kind
    fields[21], fields[22] = str(seats), str(passengers)
    return "|".join(fields) + "|\n"


class AirlineOwnershipTest(unittest.TestCase):
    def test_exact_increments_include_only_regrouped_carriers(self):
        c = {"AS": 2, "HA": 3, "QX": 1, "XX": 4}
        split = score(c)
        two, three = score(c, GROUP[:2]), score(c, GROUP)
        self.assertEqual((split, two, three), tuple(map(Fraction, (3000, 4200, 5200))))
        self.assertEqual(score({"AS": 5, "XX": 5}, GROUP[:2]), 5000)
        with self.assertRaisesRegex(ValueError, "no positive mass"):
            score({"AS": 0})

    def test_direction_class_and_zero_volume_asymmetry(self):
        rows = [row("AS", 2, 4), row("AS", 3, 4), row("HA", 5, 6),
                row("QX", 0, 2), row("HA", 1, 1, reverse=True), row("HA", 10, 10, kind="L")]
        panel, periods, counters = read_segments(rows)
        self.assertEqual(periods, {(2024, 10)})
        self.assertEqual((counters["source_rows"], counters["scheduled_rows"]), (6, 5))
        out = summarize(panel, counters)
        self.assertEqual((out["positive_passenger_route_months"], out["as_ha_overlap_cells"]), (2, 1))
        self.assertEqual(out["passenger_hhi"]["volume"], 10)
        self.assertEqual(out["seat_hhi"]["volume"], 16)
        self.assertEqual(out["passenger_hhi"]["positive_increment_from_qx"], 0)
        self.assertEqual(out["seat_hhi"]["positive_increment_from_qx"], 1)

    def test_source_and_schema_fail_closed(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "invalid.zip"
            path.write_bytes(b"not the pinned ZIP")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                replay(path)
        for bad in ("truncated\n", row("AS", 1, 1, month="09"), row("AS", -1, 0)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                read_segments([bad])

    def test_retained_receipt(self):
        path = Path(__file__).resolve().parents[1] / "airline_ownership" / "report.json"
        result = json.loads(path.read_text())
        self.assertEqual(result["source_zip_sha256"], SOURCE_SHA)
        self.assertEqual(result["as_ha_overlap_cells"], sum(result["as_ha_overlap_by_month"].values()))
        self.assertEqual(result["as_ha_overlap_cells"], 238)
        self.assertEqual(result["passenger_hhi"]["max_as_ha_delta"]["operator_counts"], {"AS": 4277, "HA": 4291})
        self.assertEqual(result["seat_hhi"]["volume"], 8932863)
