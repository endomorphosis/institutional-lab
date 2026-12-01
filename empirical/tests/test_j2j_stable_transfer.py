"""J2J frozen source boundary, exact grouped scoring and chronological checks."""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest

from empirical.j2j_stable_transfer import assay as a


class J2JStableTransferTests(unittest.TestCase):
    def setUp(self):
        self.source = a.read_source()

    def test_report_replays_byte_for_byte(self):
        got = json.dumps(a.build(self.source), default=str, sort_keys=True, indent=2) + "\n"
        self.assertEqual(got.encode(), Path(a.__file__).with_name("report.json").read_bytes())

    def test_frozen_source_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "source.json")
            p.write_bytes(a.SOURCE.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "bytes"):
                a.read_source(p)

    def test_brier_matches_individual_binary_labels(self):
        for n in range(1, 7):
            for yes in range(n + 1):
                labels = [1]*yes + [0]*(n-yes)
                for forecast in (F(0), F(1, 7), F(2, 3), F(1)):
                    expected = sum((y-forecast)**2 for y in labels)
                    self.assertEqual(a.brier_total((n, yes), forecast), expected)

    def test_annual_standardization_never_adds_all_origin(self):
        x = a.build(self.source)["by_destination"]
        expected = {"Oregon": (12238, 21112, 166393, 290905),
                    "Washington": (13647, 22605, 290105, 498193)}
        for d, (p, pn, s, sn) in expected.items():
            row = x[d]["annual_standardization"]
            self.assertEqual(row["partner_minus_same"], F(p, pn) - F(s, sn))
            self.assertEqual(row["same_state"], F(s, sn))
            self.assertEqual(row["within_class_component_at_same_mix"]+row["composition_component_at_partner_rates"],
                             row["partner_minus_same"])

    def test_partner_scope_split_underperforms_in_each_heldout_quarter(self):
        for d, data in a.build(self.source)["by_destination"].items():
            for q, scopes in data["holdout"].items():
                self.assertLess(scopes["partner_state"]["class_minus_class_scope"], 0, (d, q))
                self.assertGreater(scopes["same_state"]["class_minus_class_scope"], 0, (d, q))

    def test_fit_excludes_heldout_labels(self):
        before = a.build(self.source)["by_destination"]
        changed = deepcopy(self.source)
        target = next(row for row in changed["quarters"] if row["quarter"] == 3
                      and row["destination_fips"] == "41" and row["origin_fips"] == "53")
        target["EES"] = 0
        after = a.build(changed)["by_destination"]
        self.assertEqual(before["Oregon"]["forecast"], after["Oregon"]["forecast"])
        self.assertNotEqual(before["Oregon"]["holdout"]["Q3"]["partner_state"],
                            after["Oregon"]["holdout"]["Q3"]["partner_state"])
        self.assertEqual(before["Oregon"]["holdout"]["Q4"], after["Oregon"]["holdout"]["Q4"])
        self.assertEqual(before["Washington"], after["Washington"])

    def test_rejects_invalid_duplicate_and_incomplete_panel(self):
        for corruption in ("duplicate", "missing", "subset", "zero"):
            bad = deepcopy(self.source)
            rows = bad["quarters"]
            index = next(i for i, r in enumerate(rows) if r["origin_fips"] == "53")
            if corruption == "duplicate":
                rows.append(rows[index])
            elif corruption == "missing":
                rows.pop(index)
            elif corruption == "subset":
                rows[index]["EES"] = rows[index]["EE"] + 1
            else:
                rows[index]["EE"] = rows[index]["EES"] = 0
            with self.subTest(corruption=corruption), self.assertRaises(ValueError):
                a.decode(bad)
