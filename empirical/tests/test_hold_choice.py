from fractions import Fraction as F
import gzip
from pathlib import Path
import unittest

from validation.hold_choice.assay import choose, encode, pairing, report


def worked(p, premium=8, loss=F(7,2), priority='direct', hold=40, price=80):
    return pairing(F(p),6,4,hold,price,premium,loss,priority)['outcomes']


class HoldChoiceTests(unittest.TestCase):
    def test_hold_choice_substitution_removes_reversal(self):
        r=worked(F(1,2))
        e,l=(r[f'choice_{k}'] for k in ('early','late'))
        self.assertEqual((e['extraction']['plan'],l['extraction']['plan']), ('hold','direct'))
        self.assertEqual((e['extraction']['exit'],l['extraction']['exit']),(1,1))
        self.assertEqual((e['margin'],l['margin']),(-F(1,2),-F(1,2)))
        self.assertEqual(r['no_direct_late']['margin'],F(5,4))

    def test_hold_choice_genuine_loss_with_high_success(self):
        r=worked(F(3,4))
        self.assertEqual(r['choice_late']['extraction']['plan'],'hold')
        self.assertEqual(r['choice_late']['extraction']['paths'],['B','A'])
        self.assertEqual((r['choice_early']['margin'],r['choice_late']['margin']),(-F(1,2),F(3,8)))

    def test_hold_choice_stronger_discipline_when_late(self):
        r=worked(F(3,5),premium=2,loss=F(8))
        l=r['choice_late']
        self.assertEqual((l['restraint']['exit'],l['extraction']['exit']), (F(3,5),1))
        self.assertEqual((r['choice_early']['margin'],l['margin']),(3,-F(1,5)))

    def test_hold_choice_positive_tie_and_zero_stay(self):
        for priority,wanted in (('direct','direct'),('hold','hold')):
            r=worked(F(2,3),priority=priority)['choice_late']['extraction']
            self.assertEqual(r['values']['hold'],r['values']['direct'])
            self.assertEqual(r['plan'], wanted)
        self.assertEqual(choose(F(0),0,0,40,80,'early','choice','hold')['plan'],'stay')

    def test_hold_choice_cash_controls(self):
        for h,p in ((0,80),(40,60),(40,120)):
            r=worked(F(1,2),hold=h,price=p)
            self.assertEqual(r['choice_early'], r['choice_late'])
            self.assertEqual(r['no_direct_early'], r['no_direct_late'])

    def test_hold_choice_grid_consistency(self):
        header,rows=report()
        self.assertEqual(header['rows'],3888)
        self.assertEqual(header['counts']['choice_no_loss_when_restricted_loses'],279)
        self.assertEqual(header['counts']['choice_retains_extraction_loss'],261)
        self.assertEqual(header['transitions']['choice']['extract->restrain'],4)
        for r in rows:
            p,l=r['p'],r['loss']
            for o in r['outcomes'].values():
                for pol in ('restraint','extraction'):
                    v=o[pol]
                    self.assertEqual(v['utility'], max(x for x in v['values'].values() if x is not None))
                    self.assertEqual(v['exit'],p*(v['paths'][0]!='A')+(1-p)*(v['paths'][1]!='A'))
                self.assertEqual(o['margin'],3-l*(o['extraction']['exit']-o['restraint']['exit']))

    def test_hold_choice_pinned_report(self):
        path=Path(__file__).resolve().parents[2]/'validation/hold_choice/report.json.gz'
        self.assertEqual(gzip.decompress(path.read_bytes()),encode(*report()).encode())
