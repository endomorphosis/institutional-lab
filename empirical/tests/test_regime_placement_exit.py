import unittest
from itertools import product

from institutional_lab.integrated_society import IntegratedConfig
from validation.regime_placement_exit.assay import (
    HEREDITARY, METRICS, NEO, PLACEMENTS, VOTE, run_cell, summarize, swap_contrasts,
)


def fixture_cells():
    weight = {NEO: 1, VOTE: 2, HEREDITARY: 4}
    return [
        dict(placement=p, exit_enabled=gate, sites=[
            {m: i + 2 * weight[p[i]] + i * weight[p[i]] * gate + 10 * gate
             for m in METRICS} for i in range(3)
        ])
        for p, gate in product(PLACEMENTS, (False, True))
    ]


class RegimePlacementExitTests(unittest.TestCase):
    def test_balanced_not_fixed_site(self):
        self.assertEqual(len(set(PLACEMENTS)), 6)
        for site in range(3):
            for rule in (NEO, VOTE, HEREDITARY):
                self.assertEqual(sum(p[site] == rule for p in PLACEMENTS), 2)

    def test_swaps_remove_common_exit_level_not_rule_interaction(self):
        cells = fixture_cells()
        rows = swap_contrasts(cells[::-1])
        self.assertEqual(len(rows), 6)
        for r in rows:
            self.assertNotEqual(r["site"], r["hereditary_site"])
            for metric in METRICS:
                self.assertEqual(r["gaps"][metric], {
                    "exit_off": -2, "exit_on": -2-r["site"], "interaction": -r["site"]
                })
        self.assertEqual(summarize([r["gaps"][METRICS[0]]["interaction"] for r in rows]),
                         dict(n=6, negative=4, ties=2, positive=0, minimum=-2,
                              maximum=0, exact_mean="-1"))

    def test_missing_and_duplicated_cell_are_invalid(self):
        cells = fixture_cells()
        for invalid in (cells[:-1], [cells[1], *cells[1:]], [*cells, cells[0]]):
            with self.assertRaises(ValueError):
                swap_contrasts(invalid)

    def test_native_opening_invariant_across_regime_and_exit(self):
        cells = [
            run_cell(IntegratedConfig(horizon=1, exit_enabled=gate, institutional_learning=0.0,
                                      founders_per_group=4, resistance_enabled=False),
                     77, p)
            for p, gate in product(PLACEMENTS[:2], (False, True))
        ]
        self.assertEqual(len({c["opening_sha256"] for c in cells}), 1)
        self.assertEqual(cells[0]["movement"], dict(households=0, crossings=0, cost=0))
        self.assertEqual(sum(s["founders"] for s in cells[0]["sites"]), 12)
        self.assertEqual([s["initial_regime"] for s in cells[2]["sites"]], list(PLACEMENTS[1]))
