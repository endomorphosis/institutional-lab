"""Deterministic history, holdout and report checks."""
from dataclasses import replace
from datetime import date
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from empirical.archigos_competing_risks import assay as risks
from empirical.archigos_return_clock import assay


def spell(obs="index", start=1980, end=1988, **kw):
    fields = dict(state=2, leader="P", entry="Regular", exit="Regular", previous=0)
    fields.update(kw)
    return assay.Spell(obs, fields["state"], fields["leader"], date(start, 1, 1),
                       date(end, 1, 1), fields["entry"], fields["exit"], fields["previous"])


class ArchigosReturnClockTest(unittest.TestCase):
    def test_dated_history_uses_full_archive_without_future_leakage(self):
        index = spell()
        original = spell("earlier", 1947, 1980, entry="Foreign Imposition")
        rows = [index, original, spell("other-state", 1950, 1970, state=3),
                spell("other-leader", 1950, 1970, leader="Q"),
                spell("cutoff", 1960, 1979, exit="Still in Office"),
                spell("overlaps", 1979, 1982), spell("same-start", 1980, 1980),
                spell("future", 1990, 1991)]
        self.assertEqual(assay.history(rows)[index.obs], 1)
        self.assertEqual(assay.history(rows), assay.history(reversed(rows)))
        self.assertEqual(assay.history([index, original])[index.obs], 1)

    def test_rejects_duplicate_and_invalid_rows(self):
        s = spell()
        with self.assertRaises(ValueError):
            assay.history([s, s])
        for bad in (replace(s, previous=-1), replace(s, leader=""),
                    replace(s, end=date(1910, 1, 1))):
            with self.assertRaises(ValueError):
                assay.history([bad])

    def test_shared_completion_endpoints_from_exhaustive_fixture(self):
        def support(s):
            return risks.admissible(s.start, s.end, s.exit, 1)

        returning = lambda s: "return" if s.previous else "no_prior"
        train = [spell("a", 1960, 1960), spell("b", 1962, 1962),
                 spell("c", 1965, 1969, previous=1)]
        test = [spell("d", 2015, 2015, exit="Still in Office", previous=1),
                spell("e", 2015, 2015, exit="Still in Office"),
                spell("f", 1985, 1985)]
        result = assay.compare(train, {"test": test}, returning, support, risks.probabilities)
        baseline = {"regular_exit": F(2, 3), "continuing": F(1, 3)}
        fits = {"return": "continuing", "no_prior": "regular_exit"}
        realized = []
        for completion in product(*(support(s) for s in test)):
            total = sum(
                sum((baseline.get(k, 0) - (k == observed))**2
                    - ((fits[returning(s)] == k) - (k == observed))**2
                    for k in risks.CLASSES)
                for s, observed in zip(test, completion, strict=True)
            )
            realized.append(total / len(test))
        self.assertEqual(result["evaluation"]["test"]["overall"],
                         {"n": 3, "unresolved": 2, "paired_gap": [min(realized), max(realized)]})

    def test_empty_training_cell_falls_back_to_entry_only(self):
        fit = risks.probabilities
        labels = lambda s: risks.admissible(s.start, s.end, s.exit, 1)
        train = [spell("training", 1960, 1960)]
        test = [spell("new", 1980, 1981, previous=1)]
        result = assay.compare(train, {"test": test}, lambda s: str(bool(s.previous)), labels, fit)
        self.assertNotIn("Regular/True", result["entry_plus_return"])
        self.assertEqual(result["evaluation"]["test"]["overall"]["paired_gap"], [0, 0])

    def test_pinned_receipt(self):
        path = Path(assay.__file__).with_name("report.json")
        r = json.loads(path.read_text())
        self.assertEqual(r["archive_spells"], 3409)
        self.assertEqual(r["source_sha256"], assay.clock.SHA)
        self.assertEqual(r["counts_disagree_archive_wide"], 55)
        self.assertEqual(r["return_flag_disagreements"],
                         {"whole_archive": 37, "training": 4, "held_out": 6, "right_edge": 1})
        d = r["comparisons"]["dated_same_state_spell"]
        c = r["comparisons"]["archive_counter"]
        for models in (d, c):
            for target, x in models.items():
                self.assertEqual(sum(x["train_n"].values()), 652)
                for law in (*x["entry_only"].values(), *x["entry_plus_return"].values()):
                    self.assertEqual(len(law), 9 if target == "joint_1_5" else 5)
                    self.assertEqual(sum(map(F, law.values())), 1)
                    self.assertGreaterEqual(min(map(F, law.values())), 0)
                held = x["evaluation"]["held_out"]["overall"]
                right = x["evaluation"]["right_edge"]["overall"]
                self.assertEqual((held["n"], held["unresolved"]), (944, 0))
                self.assertEqual((right["n"], right["unresolved"]), (196, 21 if target == "1" else 97))
                low, high = map(F, right["paired_gap"])
                self.assertLess(low, 0)
                self.assertGreater(high, 0)
        self.assertLess(F(d["5"]["evaluation"]["held_out"]["overall"]["paired_gap"][0]), 0)
        self.assertGreater(F(c["5"]["evaluation"]["held_out"]["overall"]["paired_gap"][0]), 0)
