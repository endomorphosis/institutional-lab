from fractions import Fraction as F
from itertools import product
import json
import unittest

from empirical.sipp_mobility.panel_residence_2025 import (
    ROOT, POINT_PATH, POINT_HASH, TAIL_PATH, TAIL_HASH,
    compare, measures, normalize_id, receipt, summarize,
)
from empirical.sipp_mobility.propensity_counts import _decode


class SippResidence2025Tests(unittest.TestCase):
    def test_status_and_id_gate_preserve_unknown(self):
        a = normalize_id('100001', '1')
        b = normalize_id('400999', '7')
        self.assertEqual(compare(a,b), 1)
        self.assertEqual(compare(a,a), 0)
        self.assertEqual(compare(a,b,reported_only=True), 2)
        self.assertEqual(compare(a,normalize_id('.', '1')), 2)
        self.assertEqual(compare(normalize_id('100001','0'),a), 2)
        for adr,stat in [('100000','1'),('401000','1'),('100001','10')]:
            with self.assertRaises(ValueError):
                normalize_id(adr,stat)

    def test_measure_bounds_match_all_binary_completions(self):
        raw = [[3,2,1],[4,5,2]]
        m = measures(raw)
        measured = [_decode(x) for x in m['match_bounds_ignoring_missingness_model']]
        possible = [F(8+sum(v),17) for v in product((0,1),repeat=3)]
        self.assertEqual(measured,[min(possible),max(possible)])
        self.assertEqual(_decode(m['agreement_on_known']),F(8,14))
        self.assertIsNone(measures([[0,0,1],[0,0,1]])['agreement_on_known'])

    def test_pair_by_person_and_calendar_not_position_in_input(self):
        a,b = ('a','101'),('b','101')
        eligible = {a: ([1,1,1]+[0]*8,F(3)),b: ([0]*11,F(1))}
        records = {a:{},b:{}}
        for m in reversed(range(1,13)):
            records[a][m] = (str(min(100000+m,100004)),'1' if m!=3 else '7','7')
            records[b][m] = ('100123' if m!=5 else '.','1','1')
        out = summarize(eligible, records)
        self.assertEqual(out['address_id']['people_months'], [[17,0,2],[0,3,0]])
        self.assertEqual(out['address_id_both_status_one']['people_months'], [[17,0,2],[0,1,2]])
        self.assertEqual(out['exactly_three_flagged_months']['all_three_flagged_months_id_changed'],1)
        self.assertEqual(out['exactly_three_flagged_months']['exactly_three_id_changes_fully_comparable_history'],1)
        self.assertEqual(_decode(out['address_id']['december_weight_mass'][1][1]),9)
        self.assertEqual(out['amover_by_mover']['people_months'],[[11,0,0,0,0,0,8,0,0],[0,0,0,0,0,0,3,0,0]])
        self.assertEqual(_decode(out['weighted_mover_month_count_probabilities'][3]),F(3,4))

    def test_receipt_exact_parity_and_aggregate_opportunities(self):
        rpt = json.loads((ROOT/'validation/sipp_panel_residence_2025/report.json').read_text())
        point = receipt(ROOT,POINT_PATH,POINT_HASH)
        tail = receipt(ROOT,TAIL_PATH,TAIL_HASH)
        x, y = rpt['result'],point['result']
        self.assertEqual(x['month_mover_rates'],y['target_month_rates'])
        self.assertEqual(x['weighted_mover_month_count_probabilities'],y['observed']['counts']['distribution'])
        self.assertEqual(x['people_by_mover_month_count'],tail['support']['people_by_flag_count'])
        self.assertEqual(x['exactly_three_flagged_months']['people'],x['people_by_mover_month_count'][3])
        for name in ('amover_by_mover','address_id','address_id_both_status_one'):
            self.assertEqual(sum(map(sum,x[name]['people_months'])),84150)
            self.assertEqual(sum((_decode(v) for row in x[name]['december_weight_mass'] for v in row), F()),
                             11*_decode(y['target_weight']))
