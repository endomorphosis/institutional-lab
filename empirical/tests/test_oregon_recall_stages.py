import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from empirical.oregon_recall_stages import benchmark

ROOT = Path(__file__).resolve().parents[2]
REPORT = benchmark.SOURCES.with_name("report.json")


class OregonRecallStagesTest(unittest.TestCase):
    def test_state_discrepancy_and_deadline(self):
        state = benchmark.replay()["oregon_governor_2026"]
        terms = state["signature_threshold"]
        official = terms["certified_abstract"]
        blue = terms["blue_book_separate_figure"]
        self.assertEqual(sum(official["governor_column_totals"].values()), 1952883)
        self.assertEqual(official["unrounded_product"], "5858649/20")
        self.assertEqual(official["minimum_valid_signatures"], 292933)
        self.assertEqual(terms["published_petition_minimum"], 292933)
        self.assertEqual(blue["gubernatorial_votes_denominator"], 1952833)
        self.assertEqual(blue["minimum_valid_signatures"], 292925)
        self.assertEqual((blue["denominator_minus_certified_abstract"], blue["derived_minimum_minus_published"]),
                         (-50, -8))
        self.assertEqual([state[k] for k in ("prospective_filing", "signature_submission_deadline",
                                             "official_closure")],
                         ["2026-01-14", "2026-04-14", "2026-04-16"])
        self.assertIsNone(state["verified_signature_count"])
        self.assertEqual(state["stages"]["authorized_circulation"], "not_approved")
        self.assertEqual(state["stages"]["recall_vote"], "not_reached")

    def test_threshold_uses_exact_ceiling_not_binary_or_round_to_nearest(self):
        for n in range(1, 300):
            result = benchmark.threshold(n, "3/20")["minimum_valid_signatures"]
            self.assertLess(20 * (result - 1), 3 * n)
            self.assertGreaterEqual(20 * result, 3 * n)
        layout = "General Election Abstract of Votes\nGovernor\n   TOTAL  1  2  3  4  5  6\n"
        self.assertEqual(benchmark.parse_abstract_total(layout), (1, 2, 3, 4, 5, 6))
        with self.assertRaisesRegex(ValueError, "exactly one"):
            benchmark.parse_abstract_total(layout + "TOTAL  7  8  9  10  11  12")
        for n, share in ((True, "3/20"), (25, .15), (0, "3/20"), (3, "0")):
            with self.assertRaises(ValueError):
                benchmark.threshold(n, share)

    def test_june_questions_keep_own_valid_denominators(self):
        june = benchmark.replay()["gervais_2024"]["june_recall_canvass"]
        self.assertEqual((june["registered_voters"], june["returned_ballots"]), (1453, 446))
        self.assertEqual(june["strict_yes_majority_count"], 4)
        self.assertEqual([r["valid_yes_or_no_votes"] for r in june["contests"]], [441, 445, 442, 444])
        for row, margin in zip(june["contests"], (98, 112, 96, 114), strict=True):
            h = row["hypothetical_non_yes_on_all_other_returned_ballots"]
            self.assertEqual(h["yes_margin"], margin)
            self.assertEqual(h["no_after_assigning_all_remainder_to_no"] + row["yes"], 446)
            self.assertTrue(h["strict_yes_majority"])
        synthetic = {"yes": 3, "no": 2, "cast": 5, "undervotes": 1, "overvotes": 0, "unresolved_writeins": 0}
        result = benchmark.recall_vote(synthetic, 6)
        self.assertTrue(result["strict_yes_majority"])
        self.assertFalse(result["hypothetical_non_yes_on_all_other_returned_ballots"]["strict_yes_majority"])
        with self.assertRaises(ValueError):
            benchmark.recall_vote(synthetic, 7)

    def test_choice_notice_and_exercise_remain_separate(self):
        city = benchmark.replay()["gervais_2024"]
        self.assertEqual(city["stages"]["vacancy_process_notice"], "confirmed")
        self.assertEqual(city["stages"]["interim_appointment"], "not_observed")
        self.assertIsNone(city["separate_vacancy_process"]["intervening_filled_vacancy_evidenced"])
        election = city["november_mayor_election"]
        observed = city["later_observation_of_elected_mayor"]
        self.assertEqual(election["elected"], observed["mayor_named"])
        self.assertEqual((election["elected_votes"], election["cast"], election["returned_ballots"]),
                         (417, 805, 909))
        self.assertEqual((election["elected_share_of_valid_contest_votes"], election["elected_share_of_returned_ballots"]),
                         ("417/805", "139/303"))
        self.assertEqual(observed["meeting_date"], "2025-04-03")
        self.assertIsNone(observed["exact_installation_date"])

    def test_data_mutations_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source"
            source.write_bytes(benchmark.SOURCES.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                benchmark.replay(source)
        examples = (
            ("city_mayor_minutes", "mayor_named", "Different Person", "do not match"),
            ("city_vacancy_notice", "names_a_selected_appointee", True, "not evidence"),
            ("state_petition", "verified_signature_count", 0, "procedural record"),
        )
        for source, field, value, error in examples:
            facts = json.loads(benchmark.SOURCES.read_bytes())
            facts["sources"][source]["facts"][field] = value
            with self.assertRaisesRegex(ValueError, error):
                benchmark.summarize(facts)

    def test_cli_replay_and_output_exclusivity(self):
        cmd = [sys.executable, "-m", "empirical.oregon_recall_stages.benchmark"]
        expected = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True).stdout
        self.assertEqual(expected, REPORT.read_bytes())
        source_dir = ROOT.parent / "source"
        raw_pdfs = ("or-2022-abstract.pdf", "gervais-june.pdf", "gervais-nov.pdf")
        if all((source_dir / name).is_file() for name in raw_pdfs) and shutil.which("pdftotext"):
            verified = subprocess.run(cmd + ["--verify-source-dir", str(source_dir)],
                                      cwd=ROOT, check=True, capture_output=True).stdout
            self.assertEqual(verified, expected)
        with tempfile.TemporaryDirectory() as temp:
            changed = Path(temp) / "or-2022-abstract.pdf"
            changed.write_bytes(b"pin drift")
            with self.assertRaisesRegex(ValueError, "or-2022-abstract.pdf SHA256 mismatch"):
                benchmark.replay(source_dir=Path(temp))
        blocked = subprocess.run(cmd + ["--output", str(REPORT)], cwd=ROOT, capture_output=True)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertEqual(REPORT.read_bytes(), expected)


if __name__ == "__main__":
    unittest.main()
