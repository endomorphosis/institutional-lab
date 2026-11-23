import copy
from fractions import Fraction as F
from itertools import product
import json
import unittest

from empirical.cps_move_reason_microdata import assay as m


def person(g,r,f,w,year='2026'):
    layout = json.loads((m.HERE/'design.json').read_text())['layout'][year]
    row = bytearray(b' '*layout['flag'])
    row[0] = ord('3')
    row[70:78] = f'{w:08d}'.encode()
    for key,v in (('scope',str(g)),('reason',f'{r:02}'),('flag',str(f))):
        i = layout[key]-1
        row[i:i+len(v)] = v.encode()
    return bytes(row)+b'\r\n',layout


class CPSMicrodataTests(unittest.TestCase):
    def test_scope_reason_weight_and_union(self):
        args = [(2,5,0,10),(2,5,1,4),(2,0,1,5),(2,0,0,1),
                (3,5,0,5),(4,10,0,15),(6,14,4,30),(7,5,0,90),(8,0,0,100)]
        for year in ('2023','2026'):
            rows, layouts = zip(*(person(*a,year=year) for a in args))
            out = m.aggregate(*m.tally([b'1family\n',b'2family\n',*rows],layouts[0]))
            local = out['groups']['intracounty']
            cross = out['groups']['domestic_intercounty']
            self.assertEqual(local['total'],{'records':4,'centipersons':20})
            self.assertEqual(local['unknown']['centipersons'],6)
            self.assertEqual(local['flagged']['centipersons'],9)
            self.assertEqual(local['uncertain']['centipersons'],10)
            self.assertEqual(local['retained']['centipersons'],10)
            self.assertEqual(cross['total']['centipersons'],50)
            self.assertEqual(out['groups']['interstate']['total']['centipersons'],45)
            self.assertEqual(m.rates(local,'employment'),
                             dict(all=F(7,10),unflagged_known=F(1),
                                  reassignment_lower=F(1,2),reassignment_upper=F(1)))
            scope_exclusions = [out['scope_codes'][str(g)]['centipersons'] for g in (7,8)]
            self.assertEqual(scope_exclusions,[90,100])

    def test_reassigned_extrema_have_exact_witnesses(self):
        def group(n,u,t):
            return dict(total={'centipersons':t},uncertain={'centipersons':u},
                        retained={'centipersons':t-u},
                        reasons={'employment':{'centipersons':n}},
                        unflagged_reasons={'employment':{'centipersons':n}})
        for a,u,b,v in product(range(3),repeat=4):
            t,s = a+u+1,b+v+1
            x,y = m.rates(group(a,u,t),'employment'),m.rates(group(b,v,s),'employment')
            all_gaps = [F(b+i,s)-F(a+j,t) for i in range(v+1) for j in range(u+1)]
            self.assertEqual(min(all_gaps),y['reassignment_lower']-x['reassignment_upper'])
            self.assertEqual(max(all_gaps),y['reassignment_upper']-x['reassignment_lower'])

    def test_rejects_unexpected_record_formats(self):
        row, layout = person(2,5,0,10)
        for invalid in (b'4\n',row[:100],b'3'+b'?'*1700,person(9,0,0,1)[0],
                        person(2,21,0,1)[0],person(2,0,7,1)[0]):
            with self.assertRaises(ValueError):
                m.tally([invalid],layout)

    def test_actual_reference_gate_and_held_out_point_pattern(self):
        report = json.loads((m.HERE/'report.json').read_text())
        wave = report['waves']['2023']
        self.assertEqual(m.validate_2023(wave),report['validation_2023'])
        tampered = copy.deepcopy(wave)
        tampered['groups']['intracounty']['total']['centipersons'] -= 100000
        with self.assertRaises(ValueError):
            m.validate_2023(tampered)
        w = report['waves']['2026']
        self.assertEqual(w['archive_sha256'],m.ARCHIVES['2026'])
        c = m.compare(w)
        for k,direction in (('employment',1),('housing',-1)):
            self.assertEqual(c[k]['gap'],F(w['contrasts'][k]['gap']))
            self.assertGreater(direction*c[k]['unflagged_known_gap'],0)
            x,y = c[k]['reassignment_gap_bounds']
            self.assertLess(x,0)
            self.assertGreater(y,0)
