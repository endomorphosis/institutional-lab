from collections import Counter
from datetime import date
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.archigos_joint_trajectories import assay


class JointTrajectoryTests(unittest.TestCase):
    def test_support_respects_absorption_and_office_cutoff(self):
        s = date(2000, 1, 1)
        self.assertEqual(assay.compatible(s, date(2001, 1, 1), "Regular"),
                         (("regular_exit", "regular_exit"),))
        end = date(2002, 1, 1)
        self.assertEqual(assay.compatible(s, end, "Irregular"), (("continuing", "irregular_exit"),))
        self.assertEqual(len(assay.compatible(s, end, "Unknown")), 4)
        self.assertEqual(len(assay.compatible(s, end, "Still in Office")), 5)
        self.assertEqual(len(assay.compatible(s, date(2000, 12, 31), "Still in Office")), 9)
        self.assertEqual(assay.compatible(s, date(2005, 1, 1), "Still in Office"),
                         (("continuing", "continuing"),))

    def test_reconstruction_unique_and_product_can_be_incoherent(self):
        terminal = "regular_exit"
        cont = "continuing"
        p = dict.fromkeys(assay.FULL, F(0))
        p[terminal, terminal] = F(1, 4)
        p[cont, terminal] = F(1, 4)
        p[cont, cont] = F(1, 2)
        one, five = assay.margins(p)
        self.assertEqual(assay.coherent_from_margins(one, five), p)
        laws = assay.product_laws(p)
        self.assertEqual(assay.margins(laws["independent"]), (one, five))
        self.assertEqual(laws["independent"][terminal, cont], F(1, 8))
        self.assertEqual(laws["independent_conditioned"][terminal, cont], 0)
        self.assertNotEqual(assay.margins(laws["independent_conditioned"]), (one, five))
        with self.assertRaisesRegex(ValueError, "incompatible"):
            assay.coherent_from_margins(five, one)

    def test_sharing_path_can_tighten_marginal_bounds(self):
        groups = {"Regular": Counter({assay.VALID: 1})}
        # Separate maxima favor an early terminal followed by continuation.
        def score(_, p):
            return F((p[0] == "regular_exit") + (p[1] == "continuing"), 2)
        coupled = assay.summarize(groups, score, compatible_only=True)
        relaxed = assay.summarize(groups, score, compatible_only=False)
        self.assertEqual(coupled["paired_gap"], [0, F(1, 2)])
        self.assertEqual(relaxed["paired_gap"], [0, 1])

    def test_archived_uncoupled_comparison_matches_prior_marginal_bounds(self):
        root = Path(assay.__file__).resolve().parent.parent
        previous = json.loads((root/"archigos_competing_risks"/"report.json").read_text())
        new = json.loads((root/"archigos_joint_trajectories"/"report.json").read_text())
        for w in ("training", "held_out", "right_edge"):
            sums = [sum(F(r["windows"][w]["comparison"]["brier_gap_pooled_minus_entry"][i])
                        for r in previous["cuts"])/2 for i in (0, 1)]
            v = new["windows"][w]["average_marginal_brier_pooled_minus_entry"]
            self.assertEqual(list(map(F, v["uncoupled_relaxation"]["paired_gap"])), sums)
            lo, hi = map(F, v["coupled"]["paired_gap"])
            self.assertLessEqual(sums[0], lo)
            self.assertLessEqual(hi, sums[1])
        self.assertEqual(new["windows"]["right_edge"]["completion_size_counts"],
                         {"1": 99, "5": 76, "9": 21})
