from fractions import Fraction
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.foia_closure.replay import CONSULTATION, from_csv, joint_bounds, replay


HEADER = ("Component/Office,Request Number," + CONSULTATION +
          ",Date Completed,Date Initially Received,Track,Disposition Reason\n")


class FoiaClosureTest(unittest.TestCase):
    def test_closed_frame_does_not_mix_consultations_open_or_later(self):
        rows = [
            "DOJ,x,N,10/31/2024,10/01/2024,S,1",
            "DOJ,y,N,11/01/2024,10/01/2024,S,2",
            "DOJ,w,N,10/01/2024,10/01/2024,,9",
            "DOJ,z,N,,10/01/2024,S,",
            "DOJ,q,N,10/01/2025,10/01/2025,S,2",
            "DOJ,v,Y,10/01/2024,10/01/2024,S,1",
        ]
        counters, status, _, grids = from_csv(StringIO(HEADER + "\n".join(rows)))
        self.assertEqual([counters[k] for k in ("rows", "consultation_rows",
                         "nonconsultation_without_completion", "nonconsultation_completed_outside_fy")],
                         [6, 1, 1, 1])
        self.assertEqual(status, {"1": 1, "2": 1, "9": 1})
        self.assertEqual(grids[30]["S"], {(True, True): 1, (False, True): 1})
        self.assertEqual(grids[30]["unrecorded"], {(True, False): 1})

    def test_invalid_rows_fail_closed(self):
        for raw in ["DOJ,x,N,10/01/2024,10/02/2024,S,1",
                    "DOJ,x,N,10/01/2024,10/01/2024,S,13",
                    "DOJ,x,N,10/01/2024,10/01/2024,S,1\nDOJ,x,N,10/01/2024,10/01/2024,S,2"]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                from_csv(StringIO(HEADER + raw))

    def test_joint_bounds_are_sharp_integer_endpoints(self):
        for n in range(10):
            for f in range(n + 1):
                for g in range(n + 1):
                    feasible = [j for j in range(n + 1) if min(j, f-j, g-j, n-f-g+j) >= 0]
                    self.assertEqual(joint_bounds(n, f, g), (min(feasible), max(feasible)))
        with self.assertRaises(ValueError):
            joint_bounds(2, 3, 1)

    def test_pin_and_retained_aggregate(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fake.csv"
            path.write_text("corrupt")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                replay(path, path)
        path = Path(__file__).resolve().parents[1] / "foia_closure/report.json"
        data = json.loads(path.read_text())
        d = data["calendar_day_cutoffs"]["30"]
        self.assertEqual([d["total"], d["fast"], d["any_grant"], d["fast_and_grant"]],
                         [147587, 105413, 70019, 38691])
        self.assertEqual(data["day30_track_margin_joint_bounds"], [33566, 69857])
        self.assertEqual(Fraction(data["day30_independence_given_track_joint_count"]),
                         Fraction(112140047204008266, 2198063744573))
        self.assertEqual(data["component_total_full_partial_discrepancies"],
                         {"Civil Rights": {"published": [631, 61, 133], "raw": [630, 61, 132]}})
