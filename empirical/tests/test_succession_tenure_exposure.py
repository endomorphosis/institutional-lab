import json
from pathlib import Path
import unittest

from validation.succession_tenure_exposure.assay import decompose, summarize
from validation.succession_tenure_exposure.independent_review import check


class SuccessionTenureExposureTests(unittest.TestCase):
    def test_exact_known_composition_and_missing_duration(self):
        result = decompose({"rotation": [[1, 22, 2]], "priority": [[1, 23, 2], [2, 22, 1]]})
        self.assertEqual(result["weights"], [32, 96])
        self.assertEqual((result["duration_weight"], result["age_at_entry_weight"]), ("32", "32"))
        self.assertEqual((result["shared_durations"], result["unmatched_durations"]), (1, 1))

    def test_receipt_and_previous_age_projection(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_tenure_exposure/report.json"
        receipt = json.loads(path.read_text())
        check(receipt)
        self.assertEqual(summarize(receipt["rows"]), receipt)
