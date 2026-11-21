"""The endpoint categories are source codes, not inferred causes or rules."""
from fractions import Fraction as F
import json
import unittest

from empirical.succession.natural_ends import ROOT, evaluate, load
from empirical.succession.ruler_records import load_extract


class NaturalEndsTests(unittest.TestCase):
    def test_report_reproduces_and_counts_close_kin(self):
        result = evaluate(load(), load_extract())
        self.assertEqual(json.loads(json.dumps(result, default=str)),
                         json.loads((ROOT / "report.json").read_text()))
        table = result["successor_by_terminal_codes"]
        self.assertEqual(sum(c["n"] for c in table.values()), 709)
        self.assertEqual(table["natural_death"]["close_family_share"], F(354, 453))
        self.assertEqual(table["neither_coded"]["n"], 69)

    def test_missing_terminal_not_reclassified(self):
        terminal, records = load(), load_extract()
        key = next((r.polity, r.reign) for r in records if not r.terminal_observed)
        terminal[key] = (0, 0)
        with self.assertRaisesRegex(ValueError, "one-to-one"):
            evaluate(terminal, records)

    def test_overlapping_death_and_deposition_fails(self):
        terminal, records = load(), load_extract()
        key = next((r.polity, r.reign) for r in records if r.authors_deposition)
        terminal[key] = (1, terminal[key][1])
        with self.assertRaisesRegex(ValueError, "unexpectedly overlap"):
            evaluate(terminal, records)
