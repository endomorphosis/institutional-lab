from copy import deepcopy
from dataclasses import replace
from itertools import product
import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.house_discharge_cohort.replay import HERE, NAMES, analyze, replay
from institutional_lab.house_discharge_cohort import AgendaOutcome, suspension_required_yeas


class HouseDischargeCohortTest(unittest.TestCase):
    def setUp(self):
        self.observed = json.loads((HERE / "observed.json").read_bytes())

    def test_closed_cohort_and_route_denominators(self):
        result = json.loads(replay())
        self.assertEqual((result["filed"], result["calendar_entered"],
                          result["downstream_outcome_unclassified"]), (20, 2, 18))
        self.assertEqual((result["calendar_entered_with_passage_by_any_traced_route"],
                          result["calendar_entered_with_direct_passage"],
                          result["calendar_entered_with_suspension_passage"]), (2, 0, 2))
        self.assertEqual([x["petition"] for x in result["reached"]], [11,16])
        self.assertTrue(all(x["discharge_motion_action"] is None for x in result["reached"]))

    def test_vote_joins_and_civil_clocks(self):
        rows = analyze(self.observed)["reached"]
        keys = ("Yea", "Nay", "Present", "Not Voting", "Not in roll")
        self.assertEqual([[r["recorded_signer_votes"][k] for k in keys] for r in rows],
                         [[202,0,0,16,0],[200,3,0,15,0]])
        self.assertEqual([[r["other_listed_votes"][k] for k in keys] for r in rows],
                         [[180,7,0,24,0],[127,72,1,14,0]])
        columns = ("file_to_entry_civil_days","entry_to_passage_civil_days","entry_to_tabling_civil_days",
                   "passage_to_tabling_civil_days","yea_nay_cast","minimum_yeas_fixed_cast",
                   "additional_yeas_needed_over_recorded_signer_yeas",
                   "additional_yeas_needed_even_if_all_218_signed_yes")
        self.assertEqual([[r[k] for k in columns] for r in rows],
                         [[15,6,6,0,389,260,58,42],[9,54,57,3,402,268,68,50]])
        self.assertEqual([r["ordinal_218_vote"] for r in rows], ["Yea", "Yea"])

    def test_present_and_missing_are_not_nays(self):
        data = deepcopy(self.observed)
        row = data["reached"][0]
        code = next(i for _, i, _ in row["signers"] if row["passage"]["ballots"][i] == "Not Voting")
        row["passage"]["ballots"].pop(code)
        changed = analyze(data)["reached"][0]
        self.assertEqual(changed["recorded_signer_votes"]["Not in roll"], 1)
        self.assertEqual(changed["recorded_signer_votes"]["Not Voting"], 15)
        self.assertEqual(changed["yea_nay_cast"], 389)

    def test_fail_incompatible_observations(self):
        a,b,c,d,e = [deepcopy(self.observed) for _ in range(5)]
        a["reached"].pop()
        b["reached"][0]["signers"][1][1] = b["reached"][0]["signers"][0][1]
        c["reached"][1]["events"]["tabled"] = "2024-09-18"
        d["reached"][0]["passage"]["question"] = "On Passage"
        e["filings"][0], e["filings"][1] = e["filings"][1], e["filings"][0]
        for index, case in enumerate((a,b,c,d,e)):
            with self.subTest(case=index), self.assertRaises(ValueError):
                analyze(case)

    def test_route_model_all_records(self):
        for entered, discharged, rule, direct_bill, alternate_bill in product((False, True), repeat=5):
            arg = AgendaOutcome(entered, discharged, rule, direct_bill, alternate_bill)
            direct = entered and discharged and rule and direct_bill
            self.assertEqual(arg.completions(), (direct, alternate_bill))
            self.assertEqual(arg.same_bill_passed(), direct or alternate_bill)
        direct = AgendaOutcome(True, True, True, True, False)
        alternate = AgendaOutcome(True, False, False, False, True)
        self.assertEqual(direct.same_bill_passed(), alternate.same_bill_passed())
        self.assertNotEqual(direct.completions(), alternate.completions())
        with self.assertRaises(ValueError):
            replace(direct, calendar_entered=1).completions()

    def test_threshold_against_exhaustive_integer_criterion(self):
        for cast in range(1,436):
            at = suspension_required_yeas(cast)
            self.assertGreaterEqual(3*at, 2*cast)
            self.assertLess(3*(at-1), 2*cast)
        self.assertEqual(suspension_required_yeas(403), 269)  # Including Present would change #456.
        self.assertEqual(suspension_required_yeas(218), 146)  # Different denominator, different claim.
        for value in (0,-1,True,3.0):
            with self.assertRaises(ValueError):
                suspension_required_yeas(value)

    @unittest.skipUnless(os.environ.get("HOUSE_DISCHARGE_COHORT_SOURCE_DIR"), "original snapshots optional")
    def test_primary_snapshots(self):
        source = Path(os.environ["HOUSE_DISCHARGE_COHORT_SOURCE_DIR"])
        self.assertEqual(replay(source), replay())

    @unittest.skipUnless(os.environ.get("HOUSE_DISCHARGE_COHORT_SOURCE_DIR"), "original snapshots optional")
    def test_reject_changed_bytes_before_extraction(self):
        source = Path(os.environ["HOUSE_DISCHARGE_COHORT_SOURCE_DIR"]).resolve()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in NAMES - {"roll456.xml"}:
                (root / name).symlink_to(source / name)
            raw = (source / "roll456.xml").read_bytes()
            (root / "roll456.xml").write_bytes(raw.replace(b"<vote-result>Passed", b"<vote-result>Dassed", 1))
            self.assertNotEqual((root / "roll456.xml").read_bytes(), raw)
            self.assertEqual((root / "roll456.xml").stat().st_size, len(raw))
            with self.assertRaisesRegex(ValueError, "official snapshot pin mismatch: roll456.xml"):
                replay(root)
