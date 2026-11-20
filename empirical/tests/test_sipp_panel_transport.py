import json
from fractions import Fraction as F
from pathlib import Path
import tempfile
import unittest

from empirical.sipp_mobility.panel_transport import evaluate, score, select


def rows_for(panel=2024, ssuid='10000000000001', mover=(2,3)):
    return [dict(SSUID=ssuid,PNUM='101',SPANEL=str(panel),SWAVE=str(2025-panel),
                 MONTHCODE=str(m),TEHC_ST='41',RIN_UNIV='1',THHLDSTATUS='1',
                 TAGE_EHC='18' if m==12 else '17',
                 TMOVER='0' if m==1 else '2' if m in mover else '1',
                 AMOVER='7',WPFINWGT='1') for m in range(1,13)]


class PanelTransportTests(unittest.TestCase):
    def test_overlap_guards_and_domain(self):
        old={('10000000000002','101')}
        incoming=rows_for(); continuing=rows_for(2023,'10000000000002')
        rows,audit=select(incoming+continuing,old)
        self.assertEqual(rows,[([1,1]+[0]*9,1)])
        self.assertEqual(audit['continuing_matching_people'],1)
        for bad,pattern in [(incoming+incoming+continuing,'duplicate'),(incoming,'positive control'),
                            (rows_for(2024,'10000000000002')+continuing,'overlaps')]:
            with self.assertRaisesRegex(ValueError,pattern):select(bad,old)
        rows,audit=select(incoming[:-1]+continuing,old)
        self.assertEqual(rows,[]); self.assertEqual(audit['no_december'],1)
        self.assertEqual(select(incoming[:3]+incoming[4:]+continuing,old)[1]['incomplete_history'],1)
        self.assertEqual(select(incoming[:-1]+[{**incoming[-1],'TAGE_EHC':'17'}]+continuing,old)[1]['outside_december_adult_domain'],1)

    def test_outcome_cannot_refit_or_change_prediction_at_fixed_marginals(self):
        a=score([([0]*11,1),([1,1]+[0]*9,1)],2)
        b=score([([1]+[0]*10,1),([0,1]+[0]*9,1)],2)
        self.assertEqual(a['target_month_rates'],b['target_month_rates'])
        self.assertEqual(a['counts']['transported'],b['counts']['transported'])
        self.assertEqual(a['expected_pair_sum'],b['expected_pair_sum'])
        self.assertNotEqual(a['observed_pair_sum'],b['observed_pair_sum'])
        with self.assertRaisesRegex(ValueError,'invalid probability'):
            score([([1]+[0]*10,1)],2)

    def test_frozen_source_guard(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/'validation'/'sipp_lag_pairs'
            p.mkdir(parents=True); (p/'report.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'frozen training receipt changed'):
                evaluate('/nonexistent','/nonexistent',root)

    def test_retained_receipt(self):
        root=Path(__file__).resolve().parents[2]
        r=json.loads((root/'validation/sipp_panel_transport/report.json').read_text())
        p=json.loads((root/'validation/sipp_lag_pairs/report.json').read_text())
        self.assertEqual(r['result']['frozen_multiplier'],p['result']['global_multiplier'])
        self.assertEqual(r['source_audit']['incoming_matching_people'],0)
        self.assertEqual(r['source_audit']['incoming_matching_sample_units'],0)
        self.assertGreater(r['source_audit']['continuing_matching_people'],0)
        self.assertEqual(r['result']['target_domain_people'],r['source_audit']['complete_history'])
