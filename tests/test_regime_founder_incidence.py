import json
from collections import defaultdict
from fractions import Fraction as F
import unittest

from validation.regime_founder_incidence import assay


class FounderIncidenceTests(unittest.TestCase):
    def test_binary_bounds_exhaustive_at_the_panel_roster_size(self):
        seen = defaultdict(set)
        bounds = {}
        for nn in range(11):
            for np in range(11 - nn):
                for pn in range(11 - nn - np):
                    pp = 10 - nn - np - pn
                    matrix = [[nn, np, 0, 0], [pn, pp, 0, 0], [0] * 4, [0] * 4]
                    _, off, on, inc, res, lo, hi = assay.incidence(matrix, assay.ENDPOINTS["either"])
                    self.assertEqual((inc, res), (np, pn))
                    self.assertEqual(inc - res, on - off)
                    seen[off, on].add(inc)
                    bounds[off, on] = range(lo, hi + 1)
        self.assertEqual(len(seen), 121)
        for k, possible in seen.items():
            self.assertEqual(possible, set(bounds[k]))

    def test_swapping_arms_swaps_incident_and_resolved(self):
        a = [[1, 2, 0, 0], [1, 0, 2, 0], [0, 0, 1, 2], [0, 1, 0, 0]]
        for mask in assay.ENDPOINTS.values():
            _, *forward, _, _ = assay.incidence(a, mask)
            _, *reverse, _, _ = assay.incidence(list(zip(*a)), mask)
            self.assertEqual(reverse, [forward[1], forward[0], forward[3], forward[2]])

    def test_contrasts_and_receipt_pin(self):
        result = assay.build(assay.SOURCE.read_bytes())
        recorded = json.loads((assay.SOURCE.parents[1] /
                               "regime_founder_incidence/report.json").read_text())
        self.assertEqual(json.loads(json.dumps(result, default=str)), recorded)
        contrast = result["neo_minus_comparator"]["equal_ecology_mix"]["either"]["resident_vote"]
        self.assertEqual(contrast, {
            "observed_incident_gap": F(-29, 480),
            "incident_gap_min_without_matching": F(-163, 480),
            "incident_gap_max_without_matching": F(120, 480),
            "observed_resolved_gap": F(11, 480),
            "net_change_gap": F(-40, 480),
        })
        with self.assertRaisesRegex(ValueError, "pinned"):
            assay.build(assay.SOURCE.read_bytes() + b"\n")
