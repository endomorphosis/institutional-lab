from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.eu_payment_stages import build_benchmark as assay


MODULE = [sys.executable, "-m", "empirical.eu_payment_stages.build_benchmark"]
TRANSCRIPTION = json.loads(assay.SOURCE.read_bytes())
PRIOR = json.loads(assay.PRIOR.read_bytes())


class EuPaymentStagesTest(unittest.TestCase):
    def test_all_four_commitment_rows_match_exact_vintage_sums_and_zero_payments(self):
        budget = assay.build()["cohesion_commitment_and_payment_appropriation_changes"]
        expected = {
            "05.02.01": (775337620, 805677214, 1581014834),
            "05.03.01": (241903583, 251256764, 493160347),
            "07.02.01": (51771573, 53755768, 105527341),
            "09.03.01": (10644972, 10817278, 21462250),
        }
        for row in budget["lines"]:
            a, b, total = expected.pop(row["budget_line"])
            self.assertEqual(row["run375_original_vintage_amounts_eur"], {"2024": a, "2025": b})
            self.assertEqual(a+b, total)
            self.assertEqual(row["additional_commitment_appropriations_eur"], total)
            self.assertEqual(row["additional_payment_appropriations_eur"], 0)
        self.assertFalse(expected)
        self.assertEqual(budget["printed_and_recomputed_total"],
                         {"additional_commitment_appropriations_eur": 2201164772,
                          "additional_payment_appropriations_eur": 0})
        self.assertIsNone(budget["existing_payment_appropriations_eur_observed"])
        self.assertIsNone(budget["actual_disbursement_eur_observed"])

    def test_reject_row_drift_nonzero_payments_missing_and_duplicate(self):
        for modify, expected in (
            (lambda draft: draft["rows"][0].__setitem__("additional_commitment_appropriations_eur", 1), "mismatch"),
            (lambda draft: draft["rows"][0].__setitem__("additional_payment_appropriations_eur", 1), "nonzero"),
            (lambda draft: draft["rows"].pop(), "incomplete"),
            (lambda draft: draft["rows"].append(draft["rows"][0]), "duplicate"),
            (lambda draft: draft["reported_total"].__setitem__("additional_payment_appropriations_eur", False),
             "nonnegative integer"),
        ):
            doc = deepcopy(TRANSCRIPTION)
            modify(doc["cohesion_draft_reinstatement"])
            with self.subTest(expected=expected), self.assertRaisesRegex(ValueError, expected):
                assay.evaluate(doc, PRIOR)

    def test_rrf_scope_counts_deadlines_and_observed_dates_are_distinct(self):
        rrf = assay.build()["rrf_preliminary_payment_request_assessment"]
        counts = rrf["preliminary_item_count_breakdown"]
        self.assertEqual(counts["first_non_repayable_support_installment"], {"positive": 119, "items_in_request": 120})
        self.assertEqual(counts["first_loan_support_installment"], {"positive": 7, "items_in_request": 7})
        self.assertEqual(counts["combined"], {"positive": 126, "items_in_request": 127})
        self.assertEqual(rrf["assessment"]["sole_preliminarily_unsatisfactory"],
                         {"milestone_id": 93, "installment": "non_repayable_support"})
        self.assertIs(rrf["assessment"]["payment_time_limit_suspended_for_amount_that_may_be_reduced_from_grant"], True)
        planned = rrf["closure_calendar_not_case_outcomes"]
        actual = rrf["observed_dates_and_unobserved_stages_in_this_record"]
        self.assertEqual(planned["completion_deadline"], "2026-08-31")
        self.assertEqual(planned["request_submission_deadline"], actual["request_submitted"])
        self.assertEqual(planned["preliminary_assessment_indicative_by"], actual["preliminary_assessment_dated"])
        self.assertEqual(planned["efc_opinion_indicative_by"], "2026-12-08")
        self.assertEqual(planned["payment_authorisation_indicative_by"], "2026-12-18")
        self.assertEqual(planned["commission_payment_deadline"], "2026-12-31")
        self.assertIsNone(actual["efc_opinion_date"])
        self.assertIsNone(actual["observations_period_communication_date"])
        self.assertIsNone(actual["final_reduction_decision_date"])
        self.assertIsNone(actual["payment_authorisation_date"])
        self.assertIsNone(actual["disbursement_date"])
        self.assertTrue(all(x is None for x in rrf["amounts_not_identified_by_this_record"].values()))

    def test_reject_rrf_incompatible_exception_stage_chronology_and_count(self):
        cases = {
            ("rrf_assessment", "overall_preliminarily_positive", 125): "partition",
            ("rrf_assessment", "assessment_stage", "final"): "stage",
            ("rrf_assessment", "sole_preliminarily_unsatisfactory",
             "wrong installment"): "exception",
            ("rrf_calendar_and_observed_events", "observed_request_submitted", "2026-10-01"): "chronology",
        }
        for (group, key, value), error in cases.items():
            doc = deepcopy(TRANSCRIPTION)
            if value == "wrong installment":
                value = {"milestone_id": 93, "installment": "loan_support"}
            doc[group][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, error):
                assay.evaluate(doc, PRIOR)

    def test_raw_source_parsers_isolate_correct_table_and_positive_sections(self):
        def tr(*values):
            return "<tr>" + "".join(f"<td>{x}</td>" for x in values) + "</tr>"
        def table(codes):
            return ("<table>" + tr("EUR") +
                    tr("Budget line", "Name", "Commitment appropriations", "Payment appropriations") +
                    tr("Section III – Commission") + "".join(
                        tr(code.replace(".", " "), "Item", "10", "0") for code in codes
                    ) + tr("Total", "40", "0") + "</table>")
        raw = (table(assay.LINES[:2]) + table(assay.LINES)).encode()
        self.assertEqual(len(assay._budget_table(raw)["rows"]), 4)
        with self.assertRaisesRegex(ValueError, "unique"):
            assay._budget_table(raw + table(assay.LINES).encode())
        heading = "4. Commission Preliminary Assessment:"
        text = (f"Loan support ........... 30\n{heading} satisfactory fulfilled.\n"
                f"{heading} successfully fulfilled\n\fLoan support\n{heading} satisfactorily fulfilled.\n")
        self.assertEqual(assay._positive_headings(text), (2, 1))
        with self.assertRaisesRegex(ValueError, "one standalone"):
            assay._positive_headings(text + "Loan support\n")

    def test_offline_replay_and_pins(self):
        self.assertEqual(subprocess.check_output(MODULE), assay.SOURCE.with_name("benchmark.json").read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            peer = Path(tmp) / "old_report.json"
            peer.write_bytes(assay.PRIOR.read_bytes() + b"\n")
            with patch.object(assay, "PRIOR", peer), self.assertRaisesRegex(ValueError, "byte pin"):
                assay.build()
            raw = Path(tmp) / "dab.html"
            raw.write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError, "byte pin"):
                assay.build(Path(tmp))
