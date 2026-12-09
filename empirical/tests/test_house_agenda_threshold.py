"""Exact conversion, rule boundaries and documentary fail-closed checks."""
from datetime import date
from fractions import Fraction
from itertools import product
import json
import os
from pathlib import Path
import tempfile
from unittest import TestCase

from empirical.house_agenda_threshold.replay import HERE, analyze, encode, pinned_inputs, project
from institutional_lab.house_agenda_threshold import AgendaDates, replacement_vote, signature_gate


def observed():
    return json.loads((HERE/"observed.json").read_bytes())


class HouseAgendaThresholdTest(TestCase):
    def test_exact_published_model_report(self):
        self.assertEqual(encode(analyze(observed())),(HERE/"report.json").read_bytes())

    def test_date_stages_and_actual_procedure(self):
        r=analyze(observed())
        self.assertEqual(list(r["calendar_day_lags"].values()),[21,29,50,0,0,6,1])
        a=r["evidence"]["agenda"]
        self.assertEqual((a["entry"],a["calendar_number"],a["tabled"],a["table_via"]),
                         ("2025-11-12",2,"2025-11-19","H.Res.879"))
        self.assertEqual(a["target"]["vehicle"],"H.R.185")
        self.assertEqual(r["evidence"]["roll_calls"][1]["document"],"H R 4405")
        self.assertTrue(all(x is None for x in r["not_identified"].values()))

    def test_same_day_is_not_same_timestamp(self):
        d=date(2025,11,12)
        e=date(2025,11,18)
        t=date(2025,11,19)
        self.assertEqual(AgendaDates(d,d,d,d,d,e,t).calendar_day_lags()["oath_to_signature"],0)
        with self.assertRaises(ValueError):
            AgendaDates(d,d,d,d,d,t,e).calendar_day_lags()

    def test_petition_pivot_not_magically_a_seated_majority(self):
        r=analyze(observed())
        self.assertEqual(r["held_other_signatures"],
          {"without":217,"with":218,"threshold":218,"met_without":False,"met_with":True,
           "single_signature_pivotal":True})
        bad=r["wrong_seated_denominator_diagnostic"]
        self.assertEqual(bad["threshold"],217)
        self.assertFalse(bad["single_signature_pivotal"])

    def test_signing_boundary_is_exact_over_a_grid(self):
        for other,k in product(range(221),range(1,221)):
            result=signature_gate(other,k)
            self.assertEqual(result["single_signature_pivotal"],other == k-1)

    def test_both_observed_rolls_are_nonpivotal_but_have_different_thresholds(self):
        r=analyze(observed())["held_other_floor_ballots"]
        self.assertEqual((r["285"]["observed_ballot"],r["289"]["observed_ballot"]),
                         ("negative","affirmative"))
        for key,reqs in (("285",(216,216,216)),("289",(285,286,286))):
            self.assertFalse(r[key]["single_ballot_pivotal"])
            self.assertEqual(tuple(x["affirmative_required"] for x in r[key]["variants"].values()),reqs)
            self.assertTrue(all(x["passes"] for x in r[key]["variants"].values()))

    def test_exact_fraction_oracle_for_every_focal_slot_on_small_grid(self):
        for a,b,choice,rule in product(range(11),range(11),("absent","affirmative","negative"),
                                        ("strict_majority","two_thirds_inclusive")):
            r=replacement_vote(a+int(choice=="affirmative"),b+int(choice=="negative"),rule,choice)
            outputs=set()
            for variant, d in r["variants"].items():
                yes=a+int(variant=="affirmative")
                no=b+int(variant=="negative")
                ratio=Fraction(yes,yes+no) if yes+no else None
                ok=None if ratio is None else ratio>Fraction(1,2) if rule=="strict_majority" else ratio>=Fraction(2,3)
                self.assertEqual(d["passes"],ok)
                outputs.add(ok)
            self.assertEqual(r["single_ballot_pivotal"],len(outputs)>1 if None not in outputs else None)

    def test_synthetic_vote_can_flip_and_zero_voters_are_unknown(self):
        z=analyze(observed())["synthetic_near_boundary_vote"]
        self.assertEqual([x["passes"] for x in z["variants"].values()],[False,True,False])
        self.assertTrue(z["single_ballot_pivotal"])
        self.assertIsNone(replacement_vote(0,0,"two_thirds_inclusive","absent")["single_ballot_pivotal"])

    def test_invalid_tallies_and_cross_stage_identity_are_not_imputed(self):
        for args in ((0,1,"strict_majority","affirmative"),(2,1,"plurality","absent"),(-1,1,"strict_majority","absent")):
            with self.assertRaises(ValueError):
                replacement_vote(*args)
        with self.assertRaises(ValueError):
            signature_gate(217,0)
        case=observed()
        case["roll_calls"][1]["focal_id"]="Z999999"
        with self.assertRaises(ValueError):
            analyze(case)

    def test_optional_all_originals_and_pin_rejection(self):
        directory=os.environ.get("HOUSE_AGENDA_THRESHOLD_SOURCE_DIR")
        if not directory:
            self.skipTest("set HOUSE_AGENDA_THRESHOLD_SOURCE_DIR for the nine pinned primary records")
        raw=pinned_inputs(Path(directory))
        self.assertEqual(len(raw),9)
        self.assertEqual(project(raw),observed())
        with tempfile.TemporaryDirectory() as work:
            for n,p in raw.items():
                (Path(work)/n).write_bytes(p + b"\n" if n=="calendar.html" else p)
            with self.assertRaisesRegex(ValueError,"calendar.html"):
                pinned_inputs(Path(work))
