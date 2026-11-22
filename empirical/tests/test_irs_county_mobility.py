from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import json
import tempfile
import unittest

from empirical.irs_county_mobility import benchmark as irs


class IrsCountyMobilityTests(unittest.TestCase):
    def setUp(self):
        self.panel=json.loads(irs.DESIGN.read_text())['panel']
        self.sample=json.loads(irs.DESIGN.with_name('development.json').read_text())
        self.out,self.inc=({(a,b):n for a,b,n in self.sample['selected_rows'][key]}
                           for key in ('outflow','inflow'))

    def test_endpoint_views_and_published_remainders(self):
        r=irs.build(self.out,self.inc,self.panel)
        self.assertEqual(r,self.sample['counties'])
        self.assertEqual(sum(v['domestic_net'] for v in r.values()),-492)
        self.assertEqual(r['41051']['outgoing']['53011'],2886)
        self.assertEqual(r['53011']['outgoing']['41051'],1939)
        self.assertEqual(r['41051']['outgoing']['outside'],22913)
        for v in r.values():
            self.assertEqual(sum(v['incoming'].values()),v['destination_total'])
            self.assertEqual(sum(v['outgoing'].values()),v['origin_total'])

    def test_fail_closed_on_missing_suppressed_or_mismatched_edges(self):
        pair=('41051','53011')
        missing={k:v for k,v in self.inc.items() if k!=pair}
        suppressed=self.inc | {pair:-1}
        for other in (missing,suppressed):
            with self.assertRaises(ValueError):
                irs.build(self.out,other,self.panel)
        other=self.inc.copy()
        other[pair]+=1
        with self.assertRaisesRegex(ValueError,'copies disagree'):
            irs.build(self.out,other,self.panel)

    def test_frozen_score_weights_each_share_equally(self):
        rows=self.sample['counties']
        self.assertEqual(irs.metric(rows,rows)['macro_mean_absolute_percentage_point_error'],'0')
        change=deepcopy(rows)
        cell=change['53011']
        cell['incoming']['outside']-=1
        cell['incoming']['41051']+=1
        result=irs.metric(rows,change)
        self.assertEqual(Fraction(result['macro_mean_absolute_percentage_point_error']),
                         Fraction(2*100,24*cell['destination_total']))

    def test_csv_inflow_orientation_and_no_negative_imputation(self):
        header='y2_statefips,y2_countyfips,y1_statefips,y1_countyfips,n1,label\n'
        data='53,011,41,051,2886,example\n53,011,97,000,15130,summary\n'
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'input.csv'
            p.write_bytes(b'\xef\xbb\xbf'+(header+data).encode())
            self.assertEqual(irs.selected_rows(p,2,self.panel),
                             {('41051','53011'):2886,('97000','53011'):15130})
            p.write_text(header+data.replace('2886','-1'))
            with self.assertRaisesRegex(ValueError,'Suppressed'):
                irs.selected_rows(p,2,self.panel)
