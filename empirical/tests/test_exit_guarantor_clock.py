from fractions import Fraction as F
import gzip
import json
import unittest

from validation.exit_guarantor_clock import assay


class ExitGuarantorClockTests(unittest.TestCase):
    def test_delivery_on_deadline(self):
        for a,b in [(0,0),(0,1),(1,0),(1,1)]:
            self.assertEqual(assay.departure(a,b,3),(a,b))
            self.assertEqual(assay.departure(a,b,2),(a,int(bool(a or b))))
        with self.assertRaises(ValueError):
            assay.departure(1,0,0)

    def test_mass_and_margins(self):
        for row in assay.report()['rows']:
            p1,p2,q=[row[k] for k in ('p1','p2','q')]
            cells=row['branches']
            self.assertTrue(all(c[2]>=0 for c in cells))
            self.assertEqual(sum(c[2] for c in cells),1)
            self.assertEqual(sum(c[0]*c[2] for c in cells),p1)
            self.assertEqual(sum(c[1]*c[2] for c in cells),p2)
            self.assertEqual(row['extra'],p1-q)
            self.assertEqual(row['late']['margin']-row['early']['margin'],(p1-q)*row['l2'])

    def test_domain_rejects_bad_joint(self):
        with self.assertRaises(ValueError):
            assay.joint_law(F(3,4),F(3,4),F(1,4))
        with self.assertRaises(ValueError):
            assay.joint_law(F(-1,4),F(1,4),F(0))

    def test_joint_law_can_change_choice(self):
        low=assay.case(F(1,4),F(1,4),'low',F(0),2,4,F(2))
        high=assay.case(F(1,4),F(1,4),'high',F(1,4),2,4,F(2))
        self.assertEqual(low['late'],high['late'])
        self.assertEqual((low['early']['margin'],high['early']['margin']),(F(-1,2),F(1,2)))

    def test_signed_loss_can_reverse_response(self):
        row=assay.case(F(1,2),F(1,4),'high',F(1,4),4,-4,F(1,4))
        self.assertEqual(row['movement'],'restrain->extract')
        self.assertEqual(row['extra'],F(1,4))

    def test_exact_frozen_report_and_continuous_ties(self):
        with gzip.open(assay.HERE/'report.json.gz','rb') as f:
            self.assertEqual(f.read(),assay.render())
        d=assay.report()
        self.assertEqual(len(d['rows']),1134)
        sampled=d['summary']['early_identification']
        cont=d['summary']['early_continuous_identification']
        self.assertEqual(sampled['extract+restrain'],2)
        self.assertNotIn('extract+restrain',cont)
        self.assertEqual(cont['extract+restrain+tie'],3)
        self.assertEqual(sum(cont.values()),378)
