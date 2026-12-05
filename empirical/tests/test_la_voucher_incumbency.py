from itertools import combinations
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from empirical.la_voucher_incumbency import audit


class VoucherIncumbencyTest(unittest.TestCase):
    def test_small_common_frames_exhaustive_by_sets(self):
        for n in range(6):
            ids = set(range(n))
            for a in range(n + 1):
                for b in range(n + 1):
                    brute = {len(set(left) & set(right)) for left in combinations(ids, a)
                             for right in combinations(ids, b)}
                    with self.subTest(n=n, a=a, b=b):
                        self.assertEqual([x["both"] for x in audit.endpoint_accounting(n, a, b)],
                                         sorted(brute))
        for args in [(2, 3, 1), (-2, 0, 0), (2, True, 2), (2, 2.0, 0)]:
            with self.assertRaises(ValueError):
                audit.endpoint_accounting(*args)

    def test_pinned_endpoint_margins_and_conditional_witnesses(self):
        result = audit.evaluate()
        self.assertEqual(result["net_snapshot_participant_change"], -5)
        self.assertEqual(result["nominal_reported_mean_hap_change_cents"], -839)
        joint = result["conditional_common_frame"]
        tables = joint["joint_cell_witnesses"]
        self.assertEqual(len(tables), 16)
        self.assertEqual(tables[0], dict(both=0, earlier_only=20, later_only=15, neither=37))
        self.assertEqual(tables[-1], dict(both=15, earlier_only=5, later_only=0, neither=52))
        self.assertEqual(joint["no_later_only_scenario"], tables[-1:])
        for t in tables:
            self.assertEqual(sum(t.values()), 72)
            self.assertEqual(t["both"] + t["earlier_only"], 20)
            self.assertEqual(t["both"] + t["later_only"], 15)
        self.assertTrue(all(r["new_enrollment_suspended_in_narrative"] for r in result["observations"]))
        self.assertIs(result["observations"][0]["continuous_implementation_label"], None)
        self.assertIs(result["observations"][1]["continuous_implementation_label"], True)

    def test_denominator_drift_and_duplicate_narrative_are_rejected(self):
        example = (
            "Section 8 Homeownership Program in 2000, HACLA has successfully assisted "
            "72 clients in becoming homeowners. Of those 72 clients, 15 are still in the "
            "program and receiving assistance. As of December 31, 2025, the average housing "
            "assistance payment for the 15 participants is $898.81. The program is "
            "currently suspended for new enrollments.")
        self.assertEqual(audit._parse_program(example, 2025)["mean_hap_cents"], 89881)
        with self.assertRaisesRegex(ValueError, "denominator"):
            audit._parse_program(example.replace("for the 15", "for the 14"), 2025)
        with self.assertRaisesRegex(ValueError, "one HACLA"):
            audit._parse_program(example + example, 2025)

    def test_changed_raw_bytes_fail_closed(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "la-apr-2024.pdf").write_bytes(b"not the pinned PDF")
            with self.assertRaisesRegex(ValueError, "raw source changed"):
                audit.evaluate(folder)

    def test_pinned_pdf_replay_when_supplied(self):
        folder = audit.SOURCES.parents[3] / "source"
        pins = ("la-apr-2024.pdf", "la-apr-2025.pdf")
        if not any((folder / f).exists() for f in pins):
            self.skipTest("supply both exact city PDFs under ../source")
        if not shutil.which("pdftotext"):
            self.skipTest("install pdftotext to replay the raw PDFs")
        self.assertEqual(audit.evaluate(folder)["verified_raw_pdfs"], 2)


if __name__ == "__main__":
    unittest.main()
