import json
from pathlib import Path
import unittest

from validation.succession_synthetic_hazard.assay import hazard, run


class SuccessionSyntheticHazardTests(unittest.TestCase):
    def test_rate_band_edges(self):
        ages = (3, 4, 11, 12, 19, 20, 27, 28, 31, 32)
        self.assertEqual(tuple(map(hazard, ages)), (0, 1, 1, 4, 4, 16, 16, 32, 32, 64))

    def test_seed_zero_receipt(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_synthetic_hazard/report.json"
        self.assertEqual(run(0), json.loads(path.read_text())["results"][0])
