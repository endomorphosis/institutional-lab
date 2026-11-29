from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest

from empirical.sipp_mobility.panel_brr_2025 import (
    ROOT, SCALE, REPLICATES, Z, analyze, estimates, evaluate, join, lower_bound, weight_units,
)
from empirical.sipp_mobility.propensity_counts import _decode

MODELS = dict(independence=F(1), incoming_2023=F(2), all_panels_2022=F(3))


class PanelBRR2025Tests(unittest.TestCase):
    def test_exact_decimal_guard(self):
        self.assertEqual(weight_units('1.0000005'), SCALE + 500000)
        self.assertEqual(weight_units(' 0 '), 0)
        for invalid in ('', '-1', 'nan', '1e2', '1.0000000000001', '10000000', '1.'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                weight_units(invalid)

    def test_join_audits_base_reconciliation_without_substitution(self):
        a, b, c = ('a', '101'), ('b', '101'), ('c', '101')
        eligible = {a: ([1, 1] + [0]*9, F(2000001, 2000000))}
        rows = [(a, 2025, ['1.000001', '2']), (b, 2025, ['3', '4']), (c, 2024, ['3', '4'])]
        mass, audit = join(eligible, {a, b}, rows, 1)
        self.assertEqual(mass[:4], [[SCALE + 500000, SCALE*2]]*4)
        self.assertEqual(audit['eligible_matches'], 1)
        self.assertEqual(audit['eligible_final_weight_mismatches'], 1)
        self.assertEqual(_decode(audit['repwgt0_max_absolute_difference']), F(1, 2000000))
        self.assertEqual(audit['incoming_ineligible_with_positive_final'], 1)
        self.assertEqual(audit['other_panel_december'], {'2024': 1})
        for bad, message in [
            (rows + rows[:1], 'duplicate'), (rows[1:], 'missing December'),
            ([(a, 2024, rows[0][2])], 'panel/wave'),
            ([(a, 2025, ['1.0000005', '0'])], 'nonpositive'),
            ([(c, 2025, ['1', '1'])], 'absent from primary'),
            ([(a, 2025, ['1.000002', '1'])], 'exceeds half'),
        ]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                join(eligible, {a, b}, bad, 1)

    def test_joint_and_monthly_marginals_change_together(self):
        a, b, c = ('a', '101'), ('b', '101'), ('c', '101')
        eligible = {a: ([1, 1] + [0]*9, F(1)), b: ([1] + [0]*10, F(3)),
                    c: ([0]*11, F(5))}
        mass, _ = join(eligible, set(eligible), [
            (a, 2025, ['1', '4']), (b, 2025, ['3', '2']), (c, 2025, ['5', '2']),
        ], 1)
        j, s = estimates(mass)
        self.assertEqual(j, [F(1, 9), F(1, 2)])
        self.assertEqual(s, [F(4, 81), F(3, 8)])

    def test_fay_mse_and_ties(self):
        x = lower_bound([F(1)] + [F(0)]*REPLICATES)
        self.assertEqual(x['standard_error'], 2)
        self.assertEqual(x['variance'], 4)
        self.assertFalse(x['strictly_positive_lower'])
        self.assertEqual(x['tied_replicates'], REPLICATES)
        y = lower_bound([Z] + [Z + F(1, 2)]*REPLICATES)
        self.assertFalse(y['strictly_positive_lower'])  # boundary exactly zero
        with self.assertRaisesRegex(ValueError, '240'):
            lower_bound([F(1), F(1)])

    def test_ordered_midpoint_and_positivity(self):
        n = REPLICATES + 1
        rows = [[30]*n, [3]*n, [6]*n, [9]*n, *([0]*n for _ in range(9))]
        out = analyze(rows, MODELS)
        self.assertTrue(out['wins_both_boundaries'])
        self.assertEqual(out['replicates_strictly_nearest'], REPLICATES)
        for j in (F(9, 100), F(15, 100)):  # boundaries at S=.06
            r = [[100]*n, [int(100*j)]*n, [20]*n, [30]*n, *([0]*n for _ in range(9))]
            self.assertFalse(analyze(r, MODELS)['wins_both_boundaries'])
            self.assertEqual(analyze(r, MODELS)['replicates_strictly_nearest'], 0)
        with self.assertRaisesRegex(ValueError, 'positive pair baseline'):
            analyze([[30]*n, [0]*n, *([0]*n for _ in range(11))], MODELS)

    def test_frozen_source_guard(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root, 'validation/sipp_panel_transport_2025/report.json')
            path.parent.mkdir(parents=True)
            path.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'point receipt hash mismatch'):
                evaluate('/not/read', Path(root))

    def test_retained_aggregate_replay(self):
        p = ROOT / 'validation/sipp_panel_brr_2025/report.json'
        r = json.loads(p.read_text())
        audit = r['join_audit']
        self.assertEqual(audit['eligible_matches'], 7650)
        self.assertEqual(audit['eligible_missing'], 0)
        self.assertEqual(len(r['aggregates']['rows']), 241)
        models = {k: _decode(v) for k, v in r['candidate_multipliers'].items()}
        masses = list(map(list, zip(*r['aggregates']['rows'])))
        self.assertEqual(analyze(masses, models), r['result'])
