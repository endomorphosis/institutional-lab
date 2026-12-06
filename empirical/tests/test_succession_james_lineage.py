from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest

from empirical.succession.james_lineage import audit


class JamesLineageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.evaluate()

    def test_exact_published_report(self):
        p = audit.prior.ROOT / "succession_james_lineage" / "report.json"
        self.assertEqual(p.read_text(),json.dumps(self.report,indent=2,sort_keys=True)+"\n")

    def test_two_office_ids_share_named_life_years(self):
        a,b = self.report["archive"]
        self.assertEqual([(8,281,249),(25,813,744)],
                         [(r["polity"],r["reign"],r["ruler"]) for r in (a,b)])
        self.assertEqual((a["archive_name"],a["birth"],a["death"]),
                         (b["archive_name"],b["birth"],b["death"]))
        self.assertEqual([(1,1)]*2,[(r["authors_deposition"],r["dow_deposition"]) for r in (a,b)])

    def test_no_borrowing_or_later_statute_backfill(self):
        a = self.report["timeline"]["as_of"]
        self.assertTrue(a["1689-02-13"]["England"]["acceptance"])
        self.assertFalse(a["1689-02-13"]["England"]["assent"])
        self.assertFalse(a["1689-02-13"]["Scotland"]["vacancy"])
        self.assertTrue(a["1689-04-04"]["Scotland"]["vacancy"])
        self.assertTrue(a["1689-04-11"]["Scotland"]["offer"])
        self.assertFalse(a["1689-04-11"]["Scotland"]["acceptance"])
        self.assertTrue(a["1689-05-11"]["Scotland"]["acceptance"])
        self.assertTrue(a["1689-12-16"]["England"]["assent"])

    def test_milestone_labels_not_binary_codes(self):
        t = self.report["timeline"]
        self.assertEqual({x["description"] for x in t["events"] if x["kind"]=="vacancy"},
                         {"abdication","forfeiture"})
        self.assertEqual(t["distance_days"],{"english_decision_to_scottish_decision":57,
                    "scottish_decision_to_scottish_acceptance":37,
                    "english_acceptance_to_scottish_acceptance":87})

    def test_malformed_evidence_rejected(self):
        base = audit.load_evidence()
        dup = deepcopy(base)
        dup["events"].append(dup["events"][0])
        with self.assertRaises(ValueError):
            audit.chronology(dup)
        bad = deepcopy(base)
        bad["events"][6]["date"]="1689-04-10"
        with self.assertRaises(ValueError):
            audit.chronology(bad)
        bad = deepcopy(base)
        bad["events"][0]["sources"]=["unlinked"]
        with self.assertRaises(ValueError):
            audit.chronology(bad)

    def test_pair_deletion_estimand_differs_by_weighting(self):
        a,b = [self.report["forward"][k] for k in audit.prior.CODINGS]
        for x in (a,b):
            self.assertEqual((x["train_resolved"],x["full_n"],x["omit_n"]),(575,72,70))
            self.assertEqual(Fraction(x["full_reign_gain"])*72 -
                             sum(map(Fraction,x["omitted_pair_scores"])),
                             Fraction(x["omit_reign_gain"])*70)
        self.assertGreater(Fraction(a["omit_reign_gain"]),0)
        self.assertLess(Fraction(b["omit_reign_gain"]),0)
        self.assertGreater(Fraction(b["omit_equal_polity_gain"]),0)

    def test_replay_raw_crosswalk_if_available(self):
        raw = Path("../source/bloodisthicker_data.tab")
        if raw.exists():
            self.assertEqual(audit.raw_crosswalk(raw),self.report["archive"])
        # Portable tests always verify published crosswalk against pinned projection.
        self.assertEqual(tuple((r["polity"],r["reign"]) for r in self.report["archive"]),audit.CASE_KEYS)
