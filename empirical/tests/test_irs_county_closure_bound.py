from fractions import Fraction
from itertools import product
import json
import unittest

from empirical.irs_county_mobility.benchmark import DESIGN
from empirical.irs_county_mobility.closure_bound import evaluate


class IrsClosureBoundTests(unittest.TestCase):
    def test_exact_projection_and_accounting(self):
        result=evaluate()
        self.assertEqual(result,json.loads(DESIGN.with_name('closure_bound.json').read_text()))
        waves=[json.loads(DESIGN.with_name('development.json').read_text()),
               json.loads(DESIGN.with_name('holdout.json').read_text())['observed']]
        for key,source in zip(('development','holdout'),waves,strict=True):
            rows=source['counties']
            for site,c in rows.items():
                for label in ('outgoing','incoming'):
                    r=result[key]['county_rows'][site][label]
                    a,b=c[label],r['sharp_closed_row']
                    D=sum(a.values())
                    self.assertEqual(D,sum(b.values()))
                    self.assertEqual(b['outside'],0)
                    exposed=Fraction(sum(abs(a[k]-b[k]) for k in a),2*D)
                    self.assertEqual(exposed,Fraction(r['minimum_tv']))
                    self.assertEqual(exposed,Fraction(a['outside'],D))
        self.assertEqual((result['holdout']['net'],result['holdout']['observed_gross']),(405,90083))

    def test_bounded_gross_formula_and_sharp_support(self):
        for a_cap,d_cap,net in product(range(5),range(5),range(-6,7)):
            observed={a+d for a,d in product(range(a_cap+1),range(d_cap+1)) if a-d==net}
            predicted={net+2*d for d in range(max(0,-net),min(d_cap,a_cap-net)+1)}
            self.assertEqual(predicted,observed)
        for a,b,c,outside in product(range(3),repeat=4):
            total=a+b+c+outside
            best=min(abs(a-i)+abs(b-j)+abs(c-(total-i-j))+outside
                     for i in range(total+1) for j in range(total-i+1))
            self.assertEqual(best,2*outside)
