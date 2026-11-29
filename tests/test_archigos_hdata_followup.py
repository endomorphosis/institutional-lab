from datetime import date
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.archigos_hdata_followup import assay

DAY = date(2000, 1, 1)
END = date(2007, 1, 1)


def record(label, name="Garcia", person="one", code=1, birth=1960, end=END, exit_type="1b"):
    return assay.Spell(label, person, code, assay.words(name), birth, DAY, end, "Regular", exit_type)


class ArchigosHdataFollowupTests(unittest.TestCase):
    def test_exact_token_and_certain_complete_date(self):
        self.assertTrue(assay.matching_names(assay.words("García"), assay.words("Ana Maria Garcia")))
        self.assertFalse(assay.matching_names(assay.words("Gar"), assay.words("Ana Garcia")))
        good = {"Entrydateyearuncertainty": "0", "Entrydateyear": "2000",
                "Entrydatemonth": "2", "Entrydateday": "29"}
        self.assertEqual(assay.exact(good, "Entry"), date(2000, 2, 29))
        for changes in ({"Entrydateday": ""}, {"Entrydateyearuncertainty": "1"}, {"Entrydatemonth": "13"}):
            self.assertIsNone(assay.exact(good | changes, "Entry"))

    def test_crosswalk_distinct_people_and_no_reused_row(self):
        a = [record("a1", exit_type="Regular"), record("a2", "Perez", "two", birth=1965, exit_type="Regular")]
        h = [record("h1", "Ana Garcia", code=7), record("h2", "Elena Perez", code=7, birth=1965)]
        index = assay.candidate_index(h)
        self.assertEqual(assay.crosswalk(a, index), {1: 7})
        self.assertEqual(assay.crosswalk([a[0], a[0]], index), {})
        links, reasons = assay.links([a[0], record("a3"), a[1]], index, {1: 7})
        self.assertEqual(set(links), {"a2"})
        self.assertEqual(reasons["a1"], "reused_candidate")
        self.assertEqual(reasons["a3"], "reused_candidate")
        other = record("h3", "Bea Garcia", code=7)
        index = assay.candidate_index(h + [other])
        links, reasons = assay.links([a[0], record("a3", "Ana Garcia")], index, {1: 7})
        self.assertFalse(links)
        self.assertEqual(reasons, {"a1": "ambiguous", "a3": "reused_candidate"})

    def test_transition_and_beyond_horizon(self):
        a = record("a")
        targets = {"Irregular"}
        earlier = date(2002, 1, 1)
        self.assertIsNone(assay.h_outcome(a, record("h", end=earlier, exit_type="5e"), 5, targets))
        self.assertEqual(assay.h_outcome(a, record("h", end=earlier, exit_type="5a"), 5, targets), 1)
        self.assertEqual(assay.h_outcome(a, record("h", exit_type="5a"), 5, targets), 0)

    def test_archived_scores_remain_unranked_and_bounds_nested(self):
        r = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual((r["hdata_sha256"], r["prior_sha256"]), (assay.HDATA_SHA, assay.PRIOR_SHA))
        for score in r["scores"]:
            before, after = score["archigos_only"], score["conditional_continuation"]
            ll, ul = map(F, before["brier_gap_pooled_minus_entry"])
            lr, ur = map(F, after["brier_gap_pooled_minus_entry"])
            self.assertEqual(after["n"], before["n"])
            self.assertEqual(before["unresolved"]-after["unresolved"],
                             sum(score["conditionally_filled_by_entry"].values()))
            self.assertLessEqual(ll, lr)
            self.assertLessEqual(ur, ul)
            self.assertLess(lr, 0)
            self.assertGreater(ur, 0)
