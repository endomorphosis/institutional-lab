"""Regression and adversarial checks for basis-versus-holder observations."""
from datetime import date, datetime, timedelta
from itertools import product
import json
import os
from pathlib import Path
from unittest import TestCase

from empirical.senate_authority_basis.replay import HERE, check_originals, observation, pins, report
from institutional_lab.senate_authority_basis import AuthoritySpell, summarize

DAY = date(2024, 12, 9)
APPOINTED, ELECTED = "appointed", "elected_unexpired"


def at(n):
    return DAY + timedelta(days=n)


class SenateAuthorityBasisTests(TestCase):
    def test_exact_report(self):
        self.assertEqual(report(), json.loads((HERE / "report.json").read_bytes()))

    def test_complete_oath_cohort_voted_under_two_bases(self):
        data = observation()
        self.assertEqual(data["oath_order"], ["NJ", "NE", "CA"])
        self.assertEqual(data["senate_roll_call"]["index_numbers_on_oath_date"], [317])
        self.assertEqual(data["senate_roll_call"]["by_state"], {"CA": "Yea", "NJ": "Yea", "NE": "Nay"})
        self.assertEqual(data["senate_roll_call"]["official_totals"], {"Yea":48, "Nay":44, "Not Voting":8})

    def test_vote_poll_credential_oath_not_interchangeable(self):
        ca,nj,ne=observation()["cases"]
        self.assertEqual(ca["dec09_basis"],APPOINTED)
        self.assertEqual(nj["dec09_basis"],APPOINTED)
        self.assertEqual(ne["dec09_basis"],ELECTED)
        self.assertEqual(ne["credential_date"],"2024-12-02")
        later=ca["later_qualification"]
        self.assertLess(later["election_date"],ca["credential_date"])
        self.assertLess(ca["credential_date"],ca["oath_date"])
        self.assertLess(ca["oath_date"],later["credential_date"])
        self.assertLess(later["credential_date"],later["oath_date"])

    def test_basis_and_holder_transition_are_different(self):
        ca,nj,ne=report()["date_slot_accounting"]
        self.assertEqual([(x["new_person_at_cohort_oath"],x["new_basis_at_cohort_oath"])
                          for x in (ca,nj,ne)], [(True,False),(True,False),(False,True)])
        self.assertEqual([(x["within_window_holder_changes"],x["within_window_basis_changes"])
                          for x in (ca,nj,ne)], [(0,1),(0,0),(0,0)])

    def test_observed_exposures_and_synthetic_comparison(self):
        results=report()
        ca,nj,ne=results["date_slot_accounting"]
        control=results["synthetic_CA_no_basis_switch_before_window_end"]
        for x in (ca,nj,ne,control):
            self.assertEqual((x["classified_occupied_date_slots"],x["unclassified_date_slots"]),(25,0))
        got=[(x["date_slots_by_basis"][APPOINTED],x["date_slots_by_basis"][ELECTED])
             for x in (ca,nj,ne,control)]
        self.assertEqual(got,[(10,15),(25,0),(0,25),(25,0)])
        self.assertEqual(ca["date_slots_by_holder"],control["date_slots_by_holder"])

    def test_half_open_clipping_against_day_enumeration(self):
        for a,b,c,x,y in product(range(-2,3),range(3,5),range(5,8),range(-1,4),range(5,9)):
            spans=[AuthoritySpell("A",APPOINTED,at(a),at(b)), AuthoritySpell("A",ELECTED,at(b),at(c))]
            out=summarize(list(reversed(spans)),at(x),at(y))
            day_basis=[APPOINTED if a<=d<b else ELECTED if b<=d<c else None for d in range(x,y)]
            self.assertEqual(out["date_slots_by_basis"][APPOINTED],day_basis.count(APPOINTED))
            self.assertEqual(out["date_slots_by_basis"][ELECTED],day_basis.count(ELECTED))
            self.assertEqual(out["unclassified_date_slots"],day_basis.count(None))
            self.assertEqual(out["within_window_basis_changes"],int(x<b<y))

    def test_gaps_and_boundary_do_not_invent_transitions(self):
        a,b=AuthoritySpell("A",APPOINTED,at(0),at(2)),AuthoritySpell("B",ELECTED,at(3),at(5))
        out=summarize([a,b],at(0),at(5))
        self.assertEqual((out["unclassified_date_slots"],out["within_window_holder_changes"]),(1,0))
        c=AuthoritySpell("B",ELECTED,at(2),at(5))
        self.assertEqual(summarize([a,c],at(0),at(5))["within_window_holder_changes"],1)
        self.assertEqual(summarize([a,c],at(2),at(5))["within_window_holder_changes"],0)

    def test_reject_invalid_or_overlapping_spells(self):
        a=AuthoritySpell("A",APPOINTED,at(0),at(2))
        with self.assertRaisesRegex(ValueError,"double count"):
            summarize([a,AuthoritySpell("B",ELECTED,at(1),at(3))],at(1),at(3))
        with self.assertRaises(ValueError):
            AuthoritySpell("A","winner",at(0),at(1))
        with self.assertRaises(ValueError):
            AuthoritySpell("A",APPOINTED,datetime(2024,12,9),at(1))
        with self.assertRaises(ValueError):
            summarize([],at(1),at(1))

    def test_optional_all_originals(self):
        location=os.environ.get("SENATE_AUTHORITY_SOURCE_DIR")
        if not location:
            self.skipTest("set SENATE_AUTHORITY_SOURCE_DIR to the 7 pinned primary records")
        self.assertEqual(len(pins()["raw"]),7)
        self.assertEqual(check_originals(Path(location)),observation())
