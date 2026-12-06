"""Contract checks plus an exact source replay when originals are available."""
import json
from pathlib import Path
import tempfile
import unittest

from empirical.sf2021_recall_cvr import benchmark as b


def contest(key, under, over, *marks):
    return {"Id": key, "Undervotes": under, "Overvotes": over, "Marks": [
        {"CandidateId": c, "IsVote": v, "Rank": 1, "IsAmbiguous": False} for c, v in marks
    ]}


def state(current, *contests):
    return {"IsCurrent": current, "Cards": [{"PaperIndex": 0, "Contests": list(contests)}]}


class SF2021RecallCVRTest(unittest.TestCase):
    def test_only_effective_vote_counts(self):
        c = contest(2, 0, 0, (25, False), (50, True))
        self.assertEqual(b.classify(c, {25: "regular", 50: "qualified"}), "qualified")

    def test_statuses_are_mutually_exclusive(self):
        self.assertEqual(b.classify(contest(1, 0, 1, (1, False), (2, False)), {}), "overvote")
        self.assertEqual(b.classify(contest(1, 1, 0, (1, False)), {}), "undervote")
        with self.assertRaisesRegex(ValueError, "Invalid contest count flag"):
            b.classify(contest(1, True, 0), {})
        for co in (contest(1, 1, 1), contest(1, 0, 0), contest(1, 1, 0, (1, True)),
                   contest(1, 0, 0, (1, True), (2, True))):
            with self.subTest(co=co), self.assertRaisesRegex(ValueError, "Inconsistent"):
                b.classify(co, {1: "YES", 2: "NO"})

    def test_invalid_candidate_or_non_rank_one_fails(self):
        c = contest(2, 0, 0, (49, True))
        with self.assertRaisesRegex(ValueError, "Invalid active candidate"):
            b.classify(c, {50: "qualified"})
        c["Marks"][0]["Rank"] = 2
        with self.assertRaisesRegex(ValueError, "Unexpected active mark"):
            b.classify(c, {49: "candidate"})

    def test_adjudicated_record_and_card_alignment(self):
        old = state(False, contest(1, 0, 0, (1, True)), contest(2, 1, 0))
        new = state(True, contest(1, 0, 0, (2, True)), contest(2, 0, 0, (50, True)))
        key, contests = b.choose_current({"Original": old, "Modified": new})
        self.assertEqual((key, b.classify(contests[1], {2: "NO"})), ("Modified", "NO"))
        with self.assertRaisesRegex(ValueError, "exactly one"):
            b.choose_current({"Original": new, "Modified": new})
        with self.assertRaisesRegex(ValueError, "exactly one"):
            b.choose_current({"Original": old})
        with self.assertRaisesRegex(ValueError, "same card"):
            b.choose_current({"Original": state(True, contests[1], contests[1])})

    def test_tampered_artifact_not_read(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d)
            (src / "CVR_Export_20211005115809.zip").write_bytes(b"not official")
            with self.assertRaisesRegex(ValueError, "pin mismatch"):
                b.pinned(src, "cvr")

    def test_sharp_bounds_and_endpoints(self):
        with self.assertRaisesRegex(ValueError, "Invalid overlap margins"):
            b.overlap(5, 6, 3, 3)
        for n in range(10):
            for a in range(n + 1):
                for v in range(n + 1):
                    for x in range(n + 1):
                        cells = (x, a-x, v-x, n-a-v+x)
                        if min(cells) < 0:
                            with self.assertRaises(ValueError):
                                b.overlap(n, a, v, x)
                        else:
                            r = b.overlap(n, a, v, x)
                            self.assertEqual(r["observed_table"], list(cells))
                            for peer in r["endpoint_tables"]:
                                self.assertGreaterEqual(min(peer), 0)
                                self.assertEqual((sum(peer), peer[0]+peer[1], peer[0]+peer[2]),
                                                 (n, a, v))

    def test_report_distinguishes_margins_and_joint(self):
        r = json.loads((b.ROOT / "report.json").read_text())
        self.assertEqual(r["turnout"], 341055)
        self.assertEqual(r["no_and_any_valid_replacement"]["observed_table"],
                         [80755, 211989, 44683, 3628])
        self.assertEqual(r["no_and_any_valid_replacement"]["marginal_bounds"], [77127, 125438])
        self.assertEqual(r["no_and_named_replacement"]["LARRY A. ELDER"]["observed"], 567)
        self.assertEqual(r["no_and_named_replacement"]["KEVIN PAFFRATH"]["observed"], 24702)
        self.assertEqual(len(r["reconciled_named_candidate_margins"]), 53)

    def test_exact_official_source_replay(self):
        source = b.ROOT.parents[2] / "source"
        if not (source / "CVR_Export_20211005115809.zip").exists() or not (
            source / "sf21-summary.pdf"
        ).exists():
            self.skipTest("optional certified SF originals not installed")
        actual = json.dumps(b.run(source), indent=2, sort_keys=True) + "\n"
        self.assertEqual(actual, (b.ROOT / "report.json").read_text())
