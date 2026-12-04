from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.portland_rcv import benchmark as audit


MODULE = [sys.executable, "-m", "empirical.portland_rcv.benchmark"]
SNAPSHOT = Path(audit.__file__).with_name("report.json")
REPORT = json.loads(SNAPSHOT.read_bytes())


class PortlandRcvTest(unittest.TestCase):
    def test_majority_integer_boundaries_and_final_comparison(self):
        for n in range(13):
            t = audit.strict_majority(n)
            self.assertLessEqual(2*(t-1), n)
            self.assertGreater(2*t, n)
        first, final = REPORT["rounds"][0], REPORT["rounds"][-1]
        self.assertEqual((first["active_candidate_votes"], final["active_candidate_votes"],
                          final["published_inactive_stock"]), (309963, 259953, 50010))
        self.assertEqual((final["computed_live_majority_threshold"],
                          final["fixed_opening_active_threshold"]), (129977, 154982))
        self.assertEqual(final["published_candidate_votes"][audit.WINNER], 153522)
        self.assertEqual((final["wilson_live_signed_majority_gap"],
                          final["wilson_fixed_signed_majority_gap"]), (23545, -1460))

    def test_each_transition_independently_reconciles_signed_printed_changes(self):
        rounds = REPORT["rounds"]
        self.assertEqual(len(rounds), 20)
        for a, b in zip(rounds, rounds[1:]):
            self.assertEqual(b["active_plus_inactive"], 309963)
            old, new = a["published_candidate_votes"], b["published_candidate_votes"]
            dropped, = old.keys()-new.keys()
            self.assertEqual(dropped, a["defeated_after_round"])
            net = b["published_candidate_transfers_into_round"]
            self.assertEqual(net[dropped], -old[dropped])
            self.assertEqual({c: v-old[c] for c, v in new.items()},
                             {c: net.get(c, 0) for c in new})
            self.assertEqual(sum(net.values())+(b["published_inactive_transfer_into_round"] or 0), 0)
            live = b["wilson_live_signed_majority_gap"]-a["wilson_live_signed_majority_gap"]
            self.assertEqual(live, (net.get(audit.WINNER, 0)
                                    + a["computed_live_majority_threshold"]-b["computed_live_majority_threshold"]))
        self.assertEqual(rounds[1]["published_candidate_transfers_into_round"]["James A Zehren"], 0)
        self.assertNotIn("James A Zehren", rounds[1]["published_candidate_votes"])

    def test_final_redistribution_and_overall_gap_accounting(self):
        final = REPORT["rounds"][-1]
        s = final["transfer_from_previous_round"]
        self.assertEqual((s["defeated_tally"], s["wilson_vote_gain"], s["ballots_added_to_inactive_stock"],
                          s["live_threshold_drop"], s["wilson_live_gap_improvement"]),
                         (70163, 26014, 29894, 14947, 40961))
        self.assertEqual(final["published_candidate_transfers_into_round"]["Carmen Rubio"], 14255)
        self.assertEqual(REPORT["first_to_final_wilson_gap_accounting"],
                         {"wilson_vote_gain": 49133, "live_threshold_drop": 25005,
                          "wilson_live_gap_improvement": 74138})
        self.assertEqual(Fraction(final["wilson_share_of_active_exact"]), Fraction(153522, 259953))
        self.assertEqual(Fraction(final["wilson_share_of_initial_active_exact"]), Fraction(153522, 309963))

    def test_fails_for_mass_metadata_and_transfer_mutations(self):
        for field, value in (("published_majority_threshold", 1), ("published_inactive_stock", 123),
                             ("winner_marker", None), ("round", 21)):
            rounds = deepcopy(REPORT["rounds"])
            rounds[-1][field] = value
            with self.assertRaises(ValueError):
                audit.audit_rounds(rounds)
        a, b = deepcopy(REPORT["rounds"][-2:])
        b["published_candidate_transfers_into_round"][audit.WINNER] += 1
        with self.assertRaisesRegex(ValueError, "printed candidate transfer"):
            audit.transition(a, b)
        a, b = deepcopy(REPORT["rounds"][-2:])
        b["published_inactive_transfer_into_round"] = None
        with self.assertRaisesRegex(ValueError, "printed inactive transfer"):
            audit.transition(a, b)

    def test_winner_narrative_is_cross_checked_and_parse_displays_are_distinct(self):
        self.assertIsNone(audit._signed(""))
        self.assertEqual(audit._signed("0"), 0)
        self.assertEqual(audit._signed("-70,163"), -70163)
        for bad in ("70,163", "-0", "+0", "--2"):
            with self.assertRaises(ValueError):
                audit._signed(bad)
        r = REPORT["rounds"][-1]
        correct = [["Round 20", "26,014 votes transferred from Rene Gonzalez", "153,522", "59.06%"]]
        audit._winner_narrative(correct, [r])
        bad = deepcopy(correct)
        bad[0][1] = "No change"
        with self.assertRaisesRegex(ValueError, "narrative transfer"):
            audit._winner_narrative(bad, [r])

    def test_pins_and_real_html_reproduction_when_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mayor.html"
            path.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "source byte pin mismatch"):
                audit.build(path)
            with patch.object(audit, "MANIFEST", path), self.assertRaisesRegex(ValueError, "source byte pin mismatch"):
                audit.build(path)
            refused = subprocess.run(MODULE + [str(path), "--output", str(path)], capture_output=True, check=False)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn(b"refusing to overwrite", refused.stderr)
        raw = SNAPSHOT.parents[3] / "source" / "mayor.html"
        if raw.is_file():
            self.assertEqual(subprocess.check_output(MODULE + [str(raw)]), SNAPSHOT.read_bytes())
