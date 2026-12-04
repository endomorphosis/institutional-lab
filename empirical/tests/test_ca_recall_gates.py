from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.ca_recall_gates import benchmark as audit


SNAPSHOT = Path(audit.__file__).with_name("report.json")
MODULE = [sys.executable, "-m", "empirical.ca_recall_gates.benchmark"]
REPORT = json.loads(SNAPSHOT.read_bytes())


class CaliforniaRecallGatesTest(unittest.TestCase):
    def test_historical_statewide_totals_and_rounding_up(self):
        p = REPORT["petition_stage"]
        self.assertEqual(p["statewide_2018_governor_vote_denominator"], 12464235)
        self.assertEqual(audit.ceil_fraction(12464235, Fraction(12, 100)), 1495709)
        self.assertEqual(audit.ceil_fraction(100, Fraction(1, 100)), 1)
        self.assertEqual(audit.ceil_fraction(101, Fraction(1, 100)), 2)
        post = p["statewide_post_withdrawal_table"]
        self.assertEqual((post["received"], post["verified"], post["invalid"]), (2161349, 2161349, 441406))
        self.assertEqual((post["valid_before_withdrawals"], post["withdrawn"], post["final_valid"]),
                         (1719943, 43, 1719900))
        self.assertEqual(p["statewide_signature_surplus"], 224191)
        self.assertEqual(p["counties_reporting_withdrawals"], 18)
        self.assertEqual(p["counties_meeting_local_threshold"], 58)
        self.assertTrue(p["meets_statewide_gate"] and p["meets_geographic_gate"])

    def test_both_witnesses_and_independent_county_cost_order(self):
        p = REPORT["petition_stage"]
        geo, statewide = (p[k] for k in ("geographic_gate_failure_witness", "statewide_gate_failure_witness"))
        self.assertEqual((geo["minimum_additional_deletions_to_fail_geographic_gate"],
                          geo["number_of_passing_counties_to_break"]), (847483, 54))
        self.assertEqual(geo["still_passing_counties_after_witness"], ["los angeles", "orange", "riverside", "san diego"])
        self.assertEqual(geo["signature_total_after_witness"], 872417)
        self.assertFalse(geo["still_meets_statewide_gate"])
        self.assertEqual(statewide["minimum_additional_deletions_to_fail_statewide_gate"], 224192)
        self.assertEqual(statewide["hypothetical_deletions_by_county"], {"los angeles": 224192})
        self.assertEqual(statewide["signature_total_after_witness"], 1495708)
        self.assertEqual(statewide["counties_still_passing_local_gate"], 58)
        candidates = {}
        for c, row in p["by_county"].items():
            vote = sum(row["governor_2018_candidate_counts"].values())
            threshold = (vote+99)//100
            final = row["printed_signature_counts_before_and_after_withdrawal"]["final_valid"]
            self.assertEqual(threshold, row["local_qualifying_threshold"])
            candidates[c] = final-threshold+1
        self.assertEqual(sum(sorted(candidates.values())[:54]), 847483)
        for c, deleted in geo["hypothetical_deletions_by_county"].items():
            self.assertEqual(deleted, candidates[c])

    def test_small_gate_witness_matches_bruteforce_feasible_deletions(self):
        labels = ("a", "b", "c")
        for a, b, c in product(range(4), repeat=len(labels)):
            counts = dict(zip(labels, (a, b, c), strict=True))
            for levels in product((1, 2), repeat=3):
                minima = dict(zip(labels, levels, strict=True))
                for required in (1, 2, 3):
                    minimum = min(sum(d) for d in product(*(range(counts[k]+1) for k in labels))
                                  if sum(counts[k]-x >= minima[k]
                                         for k, x in zip(labels, d, strict=True)) < required)
                    actual = audit.geographic_witness(counts, minima, required)
                    self.assertEqual(actual["minimum_additional_deletions_to_fail_geographic_gate"], minimum)
        with self.assertRaisesRegex(ValueError, "keys must match"):
            audit.geographic_witness({"a": 1}, {"b": 1}, 1)

    def test_final_ballot_question_is_separate_with_certified_totals(self):
        q = REPORT["certified_removal_question"]
        self.assertEqual((q["statewide_yes"], q["statewide_no"], q["statewide_yes_and_no_total"]),
                         (4894473, 7944092, 12838565))
        self.assertEqual(q["strict_yes_majority_for_this_observed_total"], 6419283)
        self.assertEqual(q["yes_shortfall_at_fixed_yes_no_total"], 1524810)
        self.assertFalse(q["yes_meets_statewide_strict_majority"])
        self.assertEqual(q["yes_majority_counties_descriptive_only"], 29)
        table = q["by_county_yes_and_no"]
        self.assertEqual(sum(v["yes"] > v["no"] for v in table.values()), 29)
        self.assertEqual(sum(v["no"] for v in table.values()), 7944092)

    def test_pdf_layout_parsers_reject_duplicates_or_inconsistent_counts(self):
        with self.assertRaisesRegex(ValueError, "duplicate county"):
            audit.parse_election("Governor\nYolo   49,759   23,611\nYolo 49,759 23,611\n", ("a", "b"), "Governor")
        heading = "FINAL REPORT WITH WITHDRAWN SIGNATURES REMOVED\n"
        inconsistent = heading + "ALAMEDA   29,343   29,343   3,285   26,058   88.80%   1   26,058"
        with self.assertRaisesRegex(ValueError, "signature accounting"):
            audit.parse_signatures(inconsistent, True)
        with self.assertRaisesRegex(ValueError, "58 county rows"):
            audit.parse_signatures(inconsistent.replace("1   26,058", "1   26,057"), True)

    def test_integrity_and_full_publisher_cli_reproduction_when_available(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            file = folder / "pre.pdf"
            file.write_bytes(b"bad data")
            with self.assertRaisesRegex(ValueError, "source byte pin mismatch: pre.pdf"):
                audit.build(folder)
            with patch.object(audit, "MANIFEST", file), self.assertRaisesRegex(ValueError, "source byte pin mismatch"):
                audit.build(folder)
            out = subprocess.run(MODULE + [str(folder), "--output", str(file)], capture_output=True, check=False)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn(b"refusing to overwrite", out.stderr)
        sources = SNAPSHOT.parents[3] / "source"
        if all((sources / f"{name}.pdf").is_file() for name in audit.FILES):
            self.assertEqual(subprocess.check_output(MODULE + [str(sources)]), SNAPSHOT.read_bytes())
