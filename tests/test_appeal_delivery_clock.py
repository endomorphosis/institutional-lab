import gzip
from fractions import Fraction as F
from pathlib import Path
import unittest

from validation.appeal_delivery_clock.assay import compare, render, report, simulate


class AppealClockTests(unittest.TestCase):
    def test_exact_published_grid(self):
        blob=Path(__file__).resolve().parents[1]/'validation/appeal_delivery_clock/report.json.gz'
        r=report()
        self.assertEqual(len(r['rows']),720)
        self.assertEqual(render(r).encode(), gzip.decompress(blob.read_bytes()))

    def test_favorable_order_is_not_delivery(self):
        x=compare(F(1,3),6,2,5,'exit')
        self.assertEqual((x['early']['order_tick'],x['late']['order_tick']),(0,0))
        self.assertEqual((x['early']['implemented'],x['late']['implemented']),(F(1,3),0))
        self.assertTrue(x['late']['branches'][1]['latent_success'])
        self.assertIsNone(x['late']['branches'][1]['delivered_tick'])

    def test_earlier_delivery_can_weaken_discipline(self):
        x=compare(F(1,3),6,2,5,'exit')
        self.assertEqual((x['late']['owner_margin'],x['early']['owner_margin']),(-1,F(1,3)))
        self.assertEqual((x['late']['exit'],x['early']['exit']),(1,F(2,3)))

    def test_earlier_delivery_can_strengthen_discipline(self):
        x=compare(F(1,3),6,10,7,'exit')
        self.assertEqual((x['late']['owner_margin'],x['early']['owner_margin']),(1,F(-1,3)))
        self.assertEqual((x['late']['exit'],x['early']['exit']),(1,F(2,3)))

    def test_same_late_value_but_different_paths_at_tie(self):
        for tie, exits, delivered in [('exit',1,0),('await',0,F(2,5))]:
            x=compare(F(2,5),6,2,5,tie)
            self.assertEqual(x['late']['resident_value'],4)
            self.assertEqual((x['late']['exit'],x['late']['implemented']),(exits,delivered))

    def test_late_await_keeps_remedy_rate_but_rescues_failures(self):
        x=compare(F(1,2),-2,10,6,'exit')
        self.assertEqual((x['late']['implemented'],x['early']['implemented']),(F(1,2),F(1,2)))
        self.assertEqual((x['late']['branches'][1]['delivered_tick'],x['early']['branches'][1]['delivered_tick']),(2,1))
        self.assertEqual(x['effect']['owner_consequence'],-1)
        self.assertEqual(x['effect']['resident_value'],2)

    def test_stated_endpoints_and_guards(self):
        self.assertEqual(compare(F(0),6,2,6,'exit')['effect']['owner_margin'],0)
        self.assertEqual(compare(F(1,3),6,6,6,'exit')['early']['owner_choice'],'tie')
        self.assertEqual(compare(F(1),-2,6,7,'await')['effect']['exit'],0)
        for args in [(F(-1),6,2,5,'exit',True),(F(1),0,-1,5,'exit',True),(F(1),6,2,5,'unknown',False)]:
            with self.assertRaises(ValueError):
                simulate(*args)

    def test_grid_conservation_and_scoped_identities(self):
        for row in report()['rows']:
            p,l,r=row['p'],row['loss'],row['repair']
            for side in ['early','late']:
                a=row[side]
                self.assertEqual(a['exit']+a['implemented']+a['no_service_or_exit'],1)
            late_exit=row['late']['branches'][0]['decision']=='exit'
            self.assertEqual(row['effect']['owner_consequence'],p*(r-l) if late_exit else (1-p)*l)
            self.assertGreaterEqual(row['effect']['resident_value'],0)
