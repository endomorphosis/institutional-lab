import json
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import unittest

from empirical.archigos_return_routing import assay


class ReturnRoutingTests(unittest.TestCase):
    def test_decomposition_is_exact_and_keeps_order_interaction(self):
        d = assay.decomposition(10, 8, 15, 17)
        self.assertEqual(d["fit_component"], 7)
        self.assertEqual(d["routing_component"], 0)
        self.assertEqual(d["interaction"], 4)
        self.assertEqual(d["counter_minus_dated"], 7)
        a = assay.decomposition(F(1, 7), F(1, 7), F(3, 5), F(3, 5))
        self.assertEqual(a["routing_component"], 0)
        self.assertEqual(a["interaction"], 0)

    def test_common_completion_ranges_match_cartesian_oracle(self):
        per_spell = [
            [assay.decomposition(0, 0, 0, 1), assay.decomposition(3, 3, 3, 2)],
            [assay.decomposition(2, 0, 3, 1)],
        ]
        actual = assay.bounds(per_spell)
        self.assertEqual((actual["n"], actual["unresolved"]), (2, 1))
        for k, endpoints in actual["bounds"].items():
            values = [F(sum(d[k] for d in row), len(row)) for row in product(*per_spell)]
            self.assertEqual(endpoints, [min(values), max(values)])

    def test_committed_diagonal_matches_parent_and_all_components_close(self):
        base = Path(__file__).resolve().parents[1]
        old = json.loads((base / "archigos_return_clock/report.json").read_text())
        new = json.loads((base / "archigos_return_routing/report.json").read_text())
        self.assertEqual(new["source_sha256"], old["source_sha256"])
        for w, current in new["evaluation"].items():
            d = current["bounds"]
            for definition, term in (("dated_same_state_spell", "dated_fit__dated_route"),
                                     ("archive_counter", "counter_fit__counter_route")):
                original = old["comparisons"][definition]["5"]["evaluation"][w]["overall"]
                self.assertEqual(d[term], original["paired_gap"])
                self.assertEqual(current["n"], original["n"])
                self.assertEqual(current["unresolved"], original["unresolved"])
        h = new["evaluation"]["held_out"]["bounds"]
        self.assertEqual(F(h["fit_component"][0]) + F(h["routing_component"][0]),
                         F(h["counter_minus_dated"][0]))
