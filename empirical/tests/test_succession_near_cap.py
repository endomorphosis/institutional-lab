import json
from pathlib import Path
import unittest

from validation.succession_near_cap.assay import hazard


class SuccessionNearCapTests(unittest.TestCase):
    def test_local_hazard_band_edges(self):
        self.assertEqual([hazard(a) for a in (0, 22, 23, 24, 25, 26, 27)],
                         [0, 0, 16, 32, 48, 64, 64])

    def test_pooled_receipt_and_screen(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_near_cap/report.json"
        r = json.loads(path.read_text())
        self.assertEqual([row["seed"] for row in r["results"]], list(range(8)))
        for arm in ("rotation", "child_priority"):
            for regime in ("near_cap", "fixed_cap"):
                rows = [row[regime][arm] for row in r["results"]]
                p = r["pooled"][regime][arm]
                for field in ("final_living", "living_person_snapshots", "living_office_snapshots"):
                    self.assertEqual(p[field], sum(a[field] for a in rows))
                self.assertEqual(p["extinct_seeds"], [s for s, a in enumerate(rows) if not a["final_living"]])
                for t, count in p["cumulative"].items():
                    self.assertEqual(count, sum(a["cumulative"][t] for a in rows))
            n, f = (r["pooled"][regime][arm] for regime in ("near_cap", "fixed_cap"))
            self.assertEqual(r["screen"][arm], {
                "no_extinction": not n["extinct_seeds"],
                "final_headcount": n["final_living"] / f["final_living"] >= .8,
                "living_exposure": n["living_person_snapshots"] / f["living_person_snapshots"] >= .8,
            })
