import json
from pathlib import Path
import unittest

from validation.succession_seed_panel.assay import run


class SuccessionSeedPanelTests(unittest.TestCase):
    def test_reproduce_one_pair(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_seed_panel/report.json"
        target = json.loads(path.read_text())["trajectories"][0]
        self.assertEqual(json.loads(json.dumps(run(0))), target)

    def test_every_pair_has_fewer_realized_ends_in_this_fixture(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_seed_panel/report.json"
        rows = json.loads(path.read_text())["trajectories"]
        for row in rows:
            a, b = (row["arms"][k] for k in ("rotation", "child_priority"))
            self.assertLess(len(b["events"]), len(a["events"]))
            self.assertEqual(a["final_living"], b["final_living"])
