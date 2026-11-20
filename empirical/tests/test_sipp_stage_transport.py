from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest

from empirical.sipp_mobility.lag_pairs import summarize
from empirical.sipp_mobility.panel_transport import score
from empirical.sipp_mobility.propensity_counts import _decode
from empirical.sipp_mobility.stage_transport import audit_source, compare, evaluate, source_domains


def history(panel, key, mover=(2, 3)):
    return [dict(SSUID=key, PNUM='101', SPANEL=str(panel), SWAVE=str(2024-panel),
                 MONTHCODE=str(m), TEHC_ST='41', RIN_UNIV='1', THHLDSTATUS='1',
                 TAGE_EHC='18' if m == 12 else '17',
                 TMOVER='0' if m == 1 else '2' if m in mover else '1',
                 AMOVER='7', WPFINWGT='1') for m in range(1, 13)]


class StageTransportTests(unittest.TestCase):
    def test_source_panel_and_incomplete_filter(self):
        a=history(2023,'10000000000001')
        b=history(2022,'10000000000002',())
        c=history(2023,'10000000000003')[:-1]
        pooled,incoming,keys,excluded=source_domains(a+b+c)
        self.assertEqual(len(pooled),2)
        self.assertEqual(incoming,[([True,True]+[False]*9,F(1))])
        self.assertEqual(len(keys),3)
        self.assertEqual(excluded,{'no_december':1})

    def test_weighted_parity_not_raw_support_parity(self):
        a=[([1,1]+[0]*9,F(1))]
        expected=summarize(a)
        d=a+[([1]*11,F())]
        audit=audit_source(d,expected)
        self.assertEqual(audit['source_complete_person_count_difference'],1)
        self.assertTrue(audit['weighted_count_month_and_55_pair_parity'])
        with self.assertRaisesRegex(ValueError,'weighted-domain parity'):
            audit_source(a+[([1]*11,F(1))],expected)
        updated={**expected,'pair_cells':[dict(c) for c in expected['pair_cells']]}
        updated['pair_cells'][0]['weighted_joint_pair_mass']=dict(numerator='0',denominator='1',value=0)
        with self.assertRaisesRegex(ValueError,'weighted-domain parity'):
            audit_source(a,updated)

    def test_exact_decomposition_and_no_refit(self):
        a=[([1,1]+[0]*9,F(1)),([0]*11,F(3))]
        b=[([1]+[0]*10,F(1)),([0,1]+[0]*9,F(1)),([0]*11,F(2))]
        x=compare(F(3),F(2),a,score(a,F(3)))
        y=compare(F(3),F(2),b,score(b,F(3)))
        for model in x['models']:
            self.assertEqual(x['models'][model]['count_prediction'],y['models'][model]['count_prediction'])
        self.assertNotEqual(x['observed_multiplier'],y['observed_multiplier'])
        for r in (x,y):
            d=r['decomposition']
            self.assertEqual(_decode(d['pooled_minus_target']),_decode(d['pooled_minus_incoming'])+_decode(d['incoming_minus_target']))
        with self.assertRaisesRegex(ValueError,'target frozen transport parity'):
            compare(F(3),F(2),a,score(b,F(3)))
        one_month=[([1]+[0]*10,F(1))]
        with self.assertRaisesRegex(ValueError,'target multiplier unidentified'):
            compare(F(1),F(1),one_month,score(one_month,F(1)))

    def test_receipt_hash_checked_before_source_read(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/'validation'/'sipp_lag_pairs'
            p.mkdir(parents=True)
            (p/'report.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'frozen receipt changed'):
                evaluate('no-source','no-target',root)

    def test_retained_arithmetic(self):
        root=Path(__file__).resolve().parents[2]
        r=json.loads((root/'validation/sipp_stage_transport/report.json').read_text())
        self.assertTrue(r['source_parity']['weighted_count_month_and_55_pair_parity'])
        self.assertEqual(r['target_overlap_audit']['incoming_matching_people'],0)
        d=r['result']['decomposition']
        self.assertEqual(_decode(d['pooled_minus_target']),_decode(d['pooled_minus_incoming'])+_decode(d['incoming_minus_target']))
