"""Rule boundaries, stable-ID crosswalk, and exact primary replay."""
from dataclasses import replace
from itertools import product
import json
import os
from pathlib import Path
import tempfile
from unittest import TestCase

from empirical.house_discharge_execution.replay import HERE, NAMES, analyze, encode, pinned_inputs, project
from institutional_lab.house_discharge_execution import DischargeInputs


def observed():
    return json.loads((HERE / "observed.json").read_bytes())


class HouseDischargeExecutionTest(TestCase):
    def test_exact_published_report(self):
        self.assertEqual(encode(analyze(observed())),(HERE / "report.json").read_bytes())

    def test_chronology_and_recorded_dispositions(self):
        r = analyze(observed())
        p = r["procedure"]
        self.assertEqual((p["petition"],p["calendar_number"],p["resolution"],p["bill"]),
                         ("119-6",3,"H.Res.432","H.R.2550"))
        self.assertEqual(tuple(r["civil_days_after_calendar_entry"].values()),(22,23,24))
        self.assertEqual(p["consideration_started"], "2025-12-10")
        self.assertEqual(p["rule_adoption"], "2025-12-11")
        self.assertEqual(p["call_up_legislative_day_offset"], 1)
        self.assertEqual((p["tentative_discharge_voice_indication"], p["tentative_special_rule_voice_indication"]),
                         ("noes","ayes"))
        self.assertEqual(p["special_rule_recorded_vote_postponed"], "Rule XX clause 8")
        self.assertTrue(all(x is None for x in r["not_identified"].values()))

    def test_clock_is_not_a_civil_date_proxy(self):
        r = analyze(observed())
        self.assertEqual(r["civil_days_after_calendar_entry"]["notice_date"],22)
        self.assertEqual(r["maturity_witness"]["ordinary_threshold"],7)
        self.assertIsNone(r["not_identified"]["exact_elapsed_legislative_days_before_notice"])

    def test_two_dated_signers_not_a_unique_counterfactual_actor(self):
        r = analyze(observed())
        e = r["clerk_signatures_on_entry_date"]
        self.assertEqual([(x["ordinal"],x["id"],x["date"]) for x in e],
                         [(217,"L000598","2025-11-17"),(218,"L000599","2025-11-17")])
        self.assertTrue(r["held_other_signatures"]["single_signature_pivotal"])
        self.assertFalse(r["roll_crosswalk"]["321"]["illustrative_member_ballots"]["Grijalva"]["signed"])

    def test_complete_crosswalk_preserves_missing_and_not_voting(self):
        r = analyze(observed())["roll_crosswalk"]
        for key,sy,snv,uy,rv in (("321",213,4,9,422),("331",214,3,18,426),("332",215,2,16,426)):
            with self.subTest(key=key):
                row = r[key]
                self.assertEqual(row["petition_signers"],
                    {"Yea":sy,"Nay":0,"Present":0,"Not Voting":snv,"Not in roll":1})
                self.assertEqual(row["other_roll_entries"]["Yea"],uy)
                self.assertEqual(row["signer_ids_not_in_roll"],["S001207"])
                self.assertEqual(row["all_roll_entries"],433)
                self.assertEqual(row["one_yea_slot"]["variants"]["affirmative"]["voting"],rv)
                self.assertEqual(row["affirmatives_required_at_observed_denominator"],rv//2+1)
                self.assertEqual(row["non_signer_yeas_required_at_observed_denominator"],0)
                self.assertEqual(row["speaker_ballot"],"Nay")
                self.assertFalse(row["one_yea_slot"]["single_ballot_pivotal"])

    def test_coalitions_nonmonotone_despite_passage(self):
        t = analyze(observed())["yea_set_transitions"]
        actual = [(len(x["yea_ids_added"]),len(x["yea_ids_removed"]),
                   x["signer_yeas_added"],x["signer_yeas_removed"]) for x in t.values()]
        self.assertEqual(actual,[(11,1,2,1),(3,4,1,0),(9,0,2,0)])
        self.assertEqual(t["321_to_331"]["yea_ids_removed"],["G000602"])
        self.assertIn("G000602",t["331_to_332"]["yea_ids_added"])

    def test_model_exhaustive_small_boundary_grid(self):
        for count,elapsed,offset,bits in product((217,218,219),(6,7,8),range(4),product((False,True),repeat=6)):
            cal,notice,des,mp,rp,bp = bits
            x = DischargeInputs(count,cal,elapsed,notice,des,offset,mp,rp,bp)
            ready = all((count > 217,cal,elapsed > 6,notice,des,offset in (1,2)))
            self.assertEqual(x.outcome()=="completed",ready and mp and rp and bp)
            if ready:
                expect = ("discharge_failed" if not mp else "special_rule_failed" if not rp
                          else "bill_failed" if not bp else "completed")
                self.assertEqual(x.outcome(),expect)

    def test_first_blocker_and_offset_boundaries(self):
        outcomes = analyze(observed())["held_input_execution"]
        self.assertEqual(outcomes,{"ordinary_path_witness":"completed",
            "without_one_signer":"short_signatures","without_calendar_entry":"missing_calendar",
            "premature":"immature_calendar","without_qualifying_notice":"ineligible_notice",
            "without_designation":"missing_designation","same_day_slot":"outside_notice_window",
            "second_day_slot":"completed","late_slot":"outside_notice_window",
            "discharge_vote_fails":"discharge_failed","rule_vote_fails":"special_rule_failed",
            "bill_vote_fails":"bill_failed"})
        x = DischargeInputs(218,True,7,True,True,1,True,True,True)
        self.assertEqual(replace(x,signatures=217,special_rule_pass=False).outcome(),"short_signatures")
        for kwargs in ({"signatures":True},{"notice_offset":-1},{"bill_pass":1},{"qualified_notice":None}):
            with self.assertRaises(ValueError):
                replace(x,**kwargs).outcome()

    def test_fail_closed_on_docket_match_and_changed_ballot(self):
        a = observed()
        a["roll_calls"][0]["question"] = "On Passage"
        with self.assertRaisesRegex(ValueError,"recorded metadata"):
            analyze(a)
        a = observed()
        a["roll_calls"][2]["ballots"]["L000599"] = "Nay"
        with self.assertRaisesRegex(ValueError,"totals or focal"):
            analyze(a)
        a = observed()
        a["signers"][-1]["id"] = a["signers"][-2]["id"]
        with self.assertRaisesRegex(ValueError,"petition identity"):
            analyze(a)

    def test_all_originals_and_pin_rejection(self):
        value = os.environ.get("HOUSE_DISCHARGE_EXECUTION_SOURCE_DIR")
        if not value:
            self.skipTest("set HOUSE_DISCHARGE_EXECUTION_SOURCE_DIR for the eleven pinned originals")
        raw = pinned_inputs(Path(value))
        self.assertEqual(set(raw),NAMES)
        self.assertEqual(project(raw),observed())
        with tempfile.TemporaryDirectory() as work:
            for n,p in raw.items():
                (Path(work) / n).write_bytes(p + b"\n" if n=="call-up-day.html" else p)
            with self.assertRaisesRegex(ValueError,"call-up-day.html"):
                pinned_inputs(Path(work))
