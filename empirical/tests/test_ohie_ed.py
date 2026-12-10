import os
from pathlib import Path
import tempfile
import unittest

from empirical.ohie_ed import replay


class OregonEDReplay(unittest.TestCase):
    def setUp(self):
        self.obs = replay.frozen("observed.json")
        self.r = replay.make_report(self.obs)["derived"]

    def test_exact_frozen_report(self):
        self.assertEqual(replay.canonical(replay.make_report(self.obs)),
                         (replay.HERE / "report.json").read_bytes())

    def test_denominators_and_clocks(self):
        s, c = self.obs["sample"], self.obs["clocks"]
        self.assertEqual((s["controls"], s["selected"], s["ed_individuals"]), (15020, 9626, 24646))
        self.assertEqual(self.r["ohie_outside_ed_analysis"], 50276)
        self.assertEqual(self.r["ed_calendar_days_inclusive"], 570)
        self.assertNotEqual(c["main_ever_coverage_end"], c["supplement_prose_ever_coverage_end"])

    def test_person_margins_not_additive(self):
        self.assertEqual(self.r["persons_with_both_types_range_from_rounded_control_margins"], (729, 772))
        self.assertEqual(replay.overlap_support(7, ((5, 5), (3, 3), (3, 3))), (1, 1))
        with self.assertRaisesRegex(ValueError, "infeasible binary margins"):
            replay.overlap_support(7, ((1, 1), (3, 3), (3, 3)))

    def test_raw_and_capped_encounter_counts(self):
        self.assertEqual(self.obs["raw_control_visits"], {"all": 16016, "inpatient": 1932, "outpatient": 14084})
        self.assertEqual(self.r["raw_minus_trimmed_control_count_ranges"], {
            "all": (659, 673), "inpatient": (32, 46), "outpatient": (604, 618)})
        self.obs["raw_control_visits"]["all"] += 1
        with self.assertRaisesRegex(ValueError, "must partition"):
            replay.make_report(self.obs)

    def test_itt_and_iv_not_forcibly_additive(self):
        results = self.r["trimmed_count_all_minus_parts"]
        self.assertTrue(results["control"]["zero_compatible"])
        for k, v in (("baseline_lottery", "2"), ("baseline_iv", "6"),
                     ("lottery_common_covariates", "-2")):
            self.assertFalse(results[k]["zero_compatible"])
            self.assertEqual(results[k]["center_thousandths"], v)
        self.assertEqual(self.r["itt_binary_both_types_pp_rounding_only_common_design"], ["-3/20", "3/20"])

    def test_source_disagreements_not_rewritten(self):
        f = self.obs["first_stage"]
        self.assertEqual((f["table_S2_all_lottery_pp"], f["table_S3_note_lottery_pp"],
                          f["table_S7"]["ever_any"]["lottery_pp"]), ("24.6", "24.7", "24.7"))

    def test_wrong_bytes_fail_before_pdf_extraction(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "ed.pdf").write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError, "source bytes differ"):
                replay.extract(base)

    @unittest.skipUnless(os.environ.get("OHIE_ED_SOURCE_DIR"), "source originals not provided")
    def test_both_pinned_originals(self):
        self.assertEqual(replay.extract(Path(os.environ["OHIE_ED_SOURCE_DIR"])), self.obs)


if __name__ == "__main__":
    unittest.main()
