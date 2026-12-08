from copy import deepcopy
import json
import unittest

from institutional_lab.receipt_calibration_gate import compare_descriptors
from validation.receipt_calibration_gate.assay import HERE, comparisons, verify_pins


class ReceiptCalibrationGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = comparisons()
        cls.rows = {x["id"]: x for x in cls.report["comparisons"]}

    def test_exact_frozen_report_and_inputs(self):
        body = json.dumps(self.report, sort_keys=True, indent=2) + "\n"
        self.assertEqual(body.encode(), (HERE / "report.json").read_bytes())
        self.assertEqual(len(verify_pins()), 6)
        self.assertEqual(self.report["locked_comparisons"], len(self.rows))
        self.assertEqual(len(self.rows), 9)

    def test_smartcard_display_cannot_fill_fixed_deadline_target(self):
        expectation = {
            "interview_to_day14": [("cohort", "mismatch"), ("weighting", "mismatch"),
                                   ("clock", "mismatch"), ("followup", "unknown_source")],
            "mean_lag_to_day14": [("cohort", "mismatch"), ("statistic", "mismatch"),
                                 ("weighting", "unknown_source"), ("clock", "mismatch"),
                                 ("followup", "unknown_source")],
        }
        expectation["deviation_to_day14"] = expectation["mean_lag_to_day14"]
        for name, findings in expectation.items():
            row = self.rows[name]
            self.assertEqual(row["status"], "not_comparable")
            self.assertEqual([(x["field"], x["issue"]) for x in row["findings"]], findings)

    def test_housing_outcome_and_scope_not_interchangeable(self):
        for name, field in (("housing_judgment_to_actual", "endpoint"),
                            ("housing_broad_to_complaint", "cohort")):
            row = self.rows[name]
            self.assertEqual(row["status"], "not_comparable")
            self.assertEqual(row["findings"], [dict(field=field, issue="mismatch")])
        observed = self.rows["housing_exact_published_descriptor"]
        self.assertEqual(observed["status"], "descriptive_match_only")
        self.assertEqual((observed["publication_display"]["treated"],
                          observed["publication_display"]["control"]), (74, 66))
        self.assertEqual(observed["findings"], [])

    def test_unknown_does_not_match_and_nonobservations_fail(self):
        unresolved = self.rows["unresolved_followup_mirror"]
        self.assertEqual(unresolved["findings"], [dict(field="followup", issue="unknown_both")])
        for name in ("conditional_bound_mirror", "synthetic_deadline_control"):
            self.assertEqual(self.rows[name]["status"], "not_published_observation")
            self.assertEqual(self.rows[name]["source"], self.rows[name]["target"])
        self.assertTrue(all(not r["calibration_authorized"] for r in self.rows.values()))
        self.assertFalse(self.report["calibration_performed"] or self.report["simulation_run"])

    def test_all_fields_block_exact_match_when_changed(self):
        exact = self.rows["housing_exact_published_descriptor"]["source"]
        for field in exact:
            with self.subTest(field=field):
                target = dict(exact, **{field: None})
                result = compare_descriptors(exact, target, evidence_kind="published_aggregate")
                self.assertEqual(result.status, "not_comparable")
                self.assertEqual([(x.field, x.issue) for x in result.findings],
                                 [(field, "unknown_target")])
        as_treated = dict(exact, comparison="used_counsel_vs_no_counsel")
        result = compare_descriptors(exact, as_treated, evidence_kind="published_aggregate")
        self.assertEqual([(x.field, x.issue) for x in result.findings], [("comparison", "mismatch")])

    def test_exact_day_boundary_and_origin(self):
        source = self.rows["synthetic_deadline_control"]["source"]
        for key, value in (("boundary", "strict"), ("days", 15),
                           ("origin", "approval_date")):
            target = deepcopy(source)
            target["clock"][key] = value
            result = compare_descriptors(source, target, evidence_kind="published_aggregate")
            self.assertEqual([(x.field, x.issue) for x in result.findings], [("clock", "mismatch")])

    def test_reject_malformed_descriptor_instead_of_coercing(self):
        source = self.rows["synthetic_deadline_control"]["source"]
        variants = [dict(source, unknown_override="same"), dict(source, weighting="weightedish"),
                    {k:v for k,v in source.items() if k != "unit"},
                    dict(source, unit=""),
                    dict(source, clock=dict(source["clock"], days=True)),
                    dict(source, clock=dict(source["clock"], days=14.0)),
                    dict(source, clock=dict(source["clock"], days=-1)),
                    dict(source, clock=dict(source["clock"], boundary=["inclusive"])),
                    dict(source, clock=dict(source["clock"], horizon_alias=14))]
        for malformed in variants:
            with self.assertRaises(ValueError):
                compare_descriptors(malformed, malformed, evidence_kind="published_aggregate")
        with self.assertRaises(ValueError):
            compare_descriptors(source, source, evidence_kind="probably_published")
