from copy import deepcopy
from fractions import Fraction
import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.ohie_coverage.replay import HERE, extract, ratio_envelope, read_json, report


class OregonLotteryCoverageTests(unittest.TestCase):
    def setUp(self):
        self.observed = read_json("observed.json")

    def test_exact_frozen_report(self):
        actual = (json.dumps(report(self.observed), indent=2, sort_keys=True) + "\n").encode()
        self.assertEqual((HERE / "report.json").read_bytes(), actual)

    def test_raw_lottery_and_analysis_frames(self):
        q, w = self.observed["qje"], self.observed["woodwork"]
        self.assertEqual((q["raw_registrants"], q["raw_selected_individuals"],
                          q["raw_selected_households"]), (89824, 35169, 29664))
        self.assertEqual((q["study_selected"], q["study_controls"]), (29834, 45088))
        self.assertEqual((q["application_deadline_days_from_mailing"],
                          q["standard_recertification_months"]), (45, 6))
        self.assertEqual((w["referenced_first_year_individuals"], q["study_individuals"]),
                         (74922, 74922))
        self.assertEqual((w["household_frame_before_geocoding"], w["geocoded_households"],
                          w["outlier_households"], w["study_households"]),
                         (66210, 53147, 274, 52873))
        got = report(self.observed)
        self.assertEqual(got["raw_minus_study_individuals"],
                         {"selected": 5335, "unselected": 9567, "total": 14902})
        self.assertEqual(got["reported_household_base_count_difference"], 175)
        self.assertFalse(got["household_frame_linked_by_public_counts"])

    def test_endpoint_and_member_month_units(self):
        q = self.observed["qje"]["rows"]
        self.assertEqual(q["ever_medicaid"]["lottery_coefficient"], "0.256")
        self.assertEqual(q["at_end_medicaid"]["lottery_coefficient"], "0.148")
        self.assertEqual(q["months_medicaid"]["unit"], "months_per_individual")
        self.assertEqual(q["months_medicaid"]["lottery_coefficient"], "3.355")
        got = report(self.observed)
        self.assertEqual(got["same_full_sample_ever_minus_end"],
                         {"control_mean": "0.035", "lottery_coefficient": "0.108"})
        self.assertEqual(got["woodwork_90_minus_365_printed_coefficients"], {
            "adult_lottery_coefficient": "0.082", "child_lottery_coefficient": "0.016",
        })

    def test_ratio_rounding_not_exact_division(self):
        self.assertNotEqual(Fraction(24, 223), Fraction("0.110"))
        box = ratio_envelope("0.024", "0.223", "0.110")
        self.assertEqual((box["implied_low"], box["implied_high"]), ("47/447", "49/445"))
        self.assertTrue(box["interior_overlap"])
        self.assertFalse(ratio_envelope("0.024", "0.223", "0.123")["interior_overlap"])
        self.assertTrue(all(x["interior_overlap"] for x in
                            report(self.observed)["woodwork_reported_ratio_rounding_compatibility"].values()))
        with self.assertRaises(ValueError):
            ratio_envelope("0.024", "0.000", "0.110")

    def test_frame_and_unit_errors_fail_closed(self):
        for table, field, value in (("qje", "study_controls", 45087),
                                    ("woodwork", "study_households", 52900),
                                    ("woodwork", "unit", "fraction_of_individuals")):
            altered = deepcopy(self.observed)
            altered[table][field] = value
            with self.assertRaises(ValueError):
                report(altered)

    def test_source_byte_drift_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            for file in read_json("sources.json"):
                Path(td, file).write_bytes(b"not the study PDF")
            with self.assertRaisesRegex(ValueError, "source bytes differ"):
                extract(Path(td))

    @unittest.skipUnless(os.environ.get("OHIE_COVERAGE_SOURCE_DIR"), "source originals not provided")
    def test_pinned_pdf_replay(self):
        self.assertEqual(extract(Path(os.environ["OHIE_COVERAGE_SOURCE_DIR"])), self.observed)
