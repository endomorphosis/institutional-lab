from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import unittest

from empirical.archigos_polity_concentration import assay


class ArchigosPolityConcentrationTests(unittest.TestCase):
    def test_signed_deletion_breakpoint_matches_enumeration(self):
        cases = [[(13, 5), (11, 2), (-7, 1), (3, 9)],
                 [(4, 3), (-4, 3)],
                 [(1, 1), (2, 1), (3, 1)]]
        for blocks in cases:
            for equal in (False, True):
                want = None
                means_after_one = []
                for j in range(len(blocks)):
                    for omitted in combinations(range(len(blocks)), j):
                        survivors = [b for i, b in enumerate(blocks) if i not in omitted]
                        if equal:
                            score = sum(F(s, n) for s, n in survivors)/len(survivors)
                        else:
                            score = F(sum(s for s, _ in survivors), sum(n for _, n in survivors))
                        if j == 1:
                            means_after_one.append(score)
                        if score <= 0 and want is None:
                            want = j
                got = assay.summarize(blocks, equal=equal)
                self.assertEqual(got["first_k_allowing_nonpositive"], want)
                self.assertEqual(got["leave_one_bounds"], [min(means_after_one), max(means_after_one)])

    def test_frozen_archived_scores_and_group_accounting(self):
        prior = json.loads(assay.PRIOR.read_text())
        out = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(out["prior_report_sha256"], assay.PRIOR_SHA)
        for f, row in zip(prior["fixed_forecast_scores"], out["results"], strict=True):
            self.assertEqual((f["years"], f["endpoint"]), (row["years"], row["endpoint"]))
            self.assertEqual(row["spells"], f["held_out"]["n"])
            self.assertEqual(row["spell_weighted"]["brier_gap"],
                             f["held_out"]["brier_gap_pooled_minus_entry"][0])
            for k in ("spell_weighted", "state_equal"):
                s = row[k]
                self.assertEqual(sum(s[x] for x in ("positive_blocks", "zero_blocks", "negative_blocks")),
                                 row["state_codes"])
