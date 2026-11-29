from fractions import Fraction as F
from itertools import product
import json
from math import comb
from pathlib import Path
import tempfile
import unittest

from empirical.sipp_mobility.panel_tail_2025 import (
    BRR_HASH, BRR_PATH, POINT_HASH, POINT_PATH, REPLICATES, ROOT,
    Shape, analyze, contribution, paired_summary, predict, receipt,
)
from empirical.sipp_mobility.panel_brr_2025 import join
from empirical.sipp_mobility.propensity_counts import _decode


class SippPanelTail2025Tests(unittest.TestCase):
    def test_participating_status_partition(self):
        flags = [1,1,1,1] + [0]*7
        statuses = [1,1,7,9] + [8]*7
        self.assertEqual(contribution(flags, statuses), [0,0,0,1,2,3,0,1,3])
        self.assertEqual(contribution([1,1]+[0]*9, [1,9]+[1]*9), [0,0,1]+[0]*6)
        with self.assertRaises(ValueError):
            contribution(flags, [0]*11)

    def test_exact_frozen_shape_matches_exhaustive_mixture(self):
        q = [F(i,40) for i in range(1,12)]
        for m in (F(1),F(2)):
            values = [F(), F(), F()]
            for flags in product((0,1), repeat=11):
                k = sum(flags)
                prob = F(1,m)
                for flag, risk in zip(flags,q):
                    prob *= m*risk if flag else 1-m*risk
                values[0] += prob * (k == 2)
                values[1] += prob * (comb(k,2) if k >= 3 else 0)
                values[2] += prob * comb(k,3)
            self.assertEqual(predict(q,m), tuple(values))
        with self.assertRaises(ValueError):
            predict(q, F(5))

    def test_survey_pairing_uses_replicate_prediction(self):
        base, reps = F(1,10), [F(1,5)] * REPLICATES
        matched = paired_summary([base,*reps], [base,*reps])
        stale = paired_summary([base,*reps], [base]*(REPLICATES+1))
        self.assertEqual(matched['approximate_fay_se'], 0)
        self.assertAlmostEqual(stale['approximate_fay_se'], .2)
        with self.assertRaises(ValueError):
            paired_summary([base],[base])

    def test_support_groups_unit_overlap_without_exporting_keys(self):
        codes = {key: dict.fromkeys(range(2,13),1) for key in (('x','1'),('x','2'),('y','1'))}
        shape = Shape(codes, n=1)
        shape.on_match(('x','1'), [1,1,1]+[0]*8, [10])
        shape.on_match(('x','2'), [1,1]+[0]*9, [10])
        shape.on_match(('y','1'), [1,1,1]+[0]*8, [20])
        a = shape.support(40)
        self.assertEqual([a['exactly_two_units'],a['three_plus_units'],a['units_in_both']], [1,2,1])
        self.assertEqual(_decode(a['max_unit_share_three_plus_pairs']), F(2,3))
        self.assertEqual(_decode(a['omit_one_unit_three_plus_min']), F(3,2))
        self.assertEqual(_decode(a['omit_one_unit_three_plus_max']), F(3))

    def test_shared_join_callback_observes_immutable_weights_and_preserves_parent(self):
        key = ('unit','101')
        args = ({key: ([1,1]+[0]*9,F(2))}, {key}, [(key,2025,['2','3'])], 1)
        seen = []
        self.assertEqual(join(*args), join(*args,on_match=lambda *row: seen.append(row)))
        self.assertEqual(len(seen), 1)
        self.assertIsInstance(seen[0][1], tuple)
        self.assertIsInstance(seen[0][2], tuple)

    def test_frozen_receipt_hash_guard(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, BRR_PATH)
            path.parent.mkdir(parents=True)
            path.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'receipt hash'):
                receipt(Path(d), BRR_PATH, BRR_HASH)

    def test_report_replays_all_matched_replicates_and_rejects_corruption(self):
        rpt = json.loads((ROOT / 'validation/sipp_panel_tail_2025/report.json').read_text())
        brr = receipt(ROOT, BRR_PATH, BRR_HASH)
        point = receipt(ROOT, POINT_PATH, POINT_HASH)
        agg = rpt['aggregates']
        models = {k:_decode(x) for k,x in brr['candidate_multipliers'].items()}
        rows = brr['aggregates']['rows']
        counts, status = (list(map(list, zip(*agg[key]))) for key in ('counts','status'))
        self.assertEqual(analyze(rows,counts,status,models), rpt['result'])
        self.assertEqual(rpt['result']['observed_count_probabilities'], point['result']['observed']['counts']['distribution'])
        self.assertEqual(sum(rpt['support']['people_by_flag_count']), 7650)
        status[6][1] += 1
        with self.assertRaisesRegex(ValueError, 'status contribution partition'):
            analyze(rows,counts,status,models)
