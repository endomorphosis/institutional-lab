from collections import Counter
from datetime import date
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from empirical.archigos_spell_clocks import assay


class ArchigosSpellClockTests(unittest.TestCase):
    def test_inclusive_exit_and_observed_through_horizon(self):
        start, horizon = date(2012, 2, 29), date(2013, 2, 28)
        targets = assay.ENDPOINTS["strict"]
        self.assertEqual(assay.anniversary(start, 1), horizon)
        for end, code, expected in (
            (horizon, "Irregular", 1),
            (horizon, "Foreign", 0),
            (horizon, "Natural Death", 0),
            (horizon, "Still in Office", 0),
            (horizon, "Unknown", None),
            (date(2013, 2, 27), "Still in Office", None),
            (date(2013, 3, 1), "Irregular", 0),
        ):
            self.assertEqual(assay.outcome(start, end, code, 1, targets), expected)
        self.assertEqual(assay.outcome(start, horizon, "Foreign", 1, assay.ENDPOINTS["broad"]), 1)

    def test_globally_sharp_brier_bounds_over_binary_completions(self):
        labels = {"Regular": (1, None, 0), "Irregular": (0, None)}
        specific = {"Regular": F(1, 10), "Irregular": F(1, 2)}
        pooled = F(1, 4)
        rows = {g: assay.counted(Counter(ys)) for g, ys in labels.items()}
        self.assertEqual(rows["Regular"]["incidence_bounds"], [F(1, 3), F(2, 3)])
        expected = []
        for a, b in product((0, 1), repeat=2):
            gap = sum((pooled-y)**2-(specific[g]-y)**2
                      for g, ys in [("Regular", (1, a, 0)), ("Irregular", (0, b))]
                      for y in ys)
            expected.append(gap/5)
        self.assertEqual(assay.brier_contrast(rows, pooled, specific)["brier_gap_pooled_minus_entry"],
                         [min(expected), max(expected)])

    def test_no_outcomes_past_release_and_no_duplicate_spells(self):
        s = ("synthetic", 1, date(2015, 12, 27), date(2015, 12, 31), "Regular", "Still in Office")
        for records in ([s, s], [(*s[:3], date(2016, 1, 1), *s[4:])]):
            with self.assertRaisesRegex(ValueError, "source spell"):
                assay.build(records)

    def test_archived_population_and_scorebook(self):
        r = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(r["source_sha256"], assay.SHA)
        self.assertEqual(sum(r["excluded_spells"].values())+sum(c["spells"] for c in r["cohorts"].values()),
                         r["source_spells"])
        for i, row in enumerate(r["fixed_forecast_scores"]):
            forecast = {g:F(v) for g,v in row["train_by_entry"].items()}
            for name in ("held_out", "right_edge"):
                c = r["cohorts"][name]["cuts"][i]
                self.assertEqual((c["years"], c["endpoint"]), (row["years"], row["endpoint"]))
                self.assertEqual(sum(g["n"] for g in c["groups"].values()), r["cohorts"][name]["spells"])
                self.assertEqual(row[name], json.loads(json.dumps(
                    assay.brier_contrast(c["groups"], F(row["train_pooled"]), forecast), default=str)))
                lo, hi = map(F, row[name]["brier_gap_pooled_minus_entry"])
                if name == "held_out":
                    self.assertGreater(lo, 0)
                    self.assertEqual(lo, hi)
                else:
                    self.assertLess(lo, 0)
                    self.assertGreater(hi, 0)
