from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from empirical.irs_state_income_mix import assay


class IRSStateIncomeMixTests(unittest.TestCase):
    def test_decomposition_exact_and_reversal(self):
        self.assertEqual(assay.components(6, 4, 60, 100), (F(35), F(-75)))
        for i, o, a, b in [(1, 5, 20, 40), (7, 11, 19, 41), (17, 6, 191, 77)]:
            vi, comp = assay.components(i, o, a, b)
            self.assertEqual(vi+comp, a-b)
            self.assertEqual(assay.components(o, i, b, a), (-vi, -comp))

    def test_two_distinct_code_97_rows_only_domestic_margin(self):
        raw = (b"y1_statefips,y2_statefips,y2_state,y2_state_name,n1,n2,AGI\n"
               b"01,97,AL,AL Total Migration-US,70,120,1000\n"
               b"01,97,AL,AL Total Migration-Same State,800,900,9999\n"
               b"01,02,AK,Alaska,50,100,800\n"
               b"02,97,AK,AK Total Migration-US,71,144,900\n")
        with patch.object(assay, "FIPS", {"01", "02"}):
            m, routes = assay.read_table(raw, "out")
            self.assertEqual(m, {"01": ("AL", 70, 120, 1000), "02": ("AK", 71, 144, 900)})
            self.assertEqual(routes, {("01", "02"): (50, 100, 800)})
            with self.assertRaisesRegex(ValueError, "disagree"):
                assay.summarize((m, {}), (m, routes))

    def test_published_decompositions_and_common_sign_reversals(self):
        r = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        reversals = []
        for wave in r["waves"].values():
            self.assertEqual(wave["states"], 51)
            rev = set()
            for row in wave["endpoints"]:
                ni, no = row["returns"]
                ai, ao = row["agi_thousands"]
                parts = assay.components(ni, no, ai, ao)
                self.assertEqual(parts, tuple(F(row[k]) for k in ("income_volume_term", "income_per_return_term")))
                self.assertEqual(sum(parts), row["net_agi_thousands"])
                self.assertEqual(ni-no, row["net_returns"])
                if (ni-no)*(ai-ao) < 0:
                    rev.add(row["state"])
                self.assertEqual(row["state"] in rev, row["opposite_sign"])
            reversals.append(rev)
        self.assertEqual(r["sign_disagreement_in_both_waves"], sorted(set.intersection(*reversals)))
