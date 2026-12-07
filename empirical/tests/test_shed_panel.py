import json
from pathlib import Path
import tempfile
import unittest

from empirical.shed_panel import report as m


class ShedPanelTests(unittest.TestCase):
    def test_shed_panel_skip_not_negative(self):
        self.assertIsNone(m.routing('Yes','No','','0','0'))
        self.assertEqual(m.routing('Yes','Yes','Not selected','0','0'),0)
        self.assertEqual(m.routing('No','',m.ACTUAL,'0','0'),1)
        for args in [('Yes','No','Not selected','0','0'),('No','','','0','0'),
                     ('No','',m.ACTUAL,'1','0'),('Yes','No','','0','1')]:
            with self.assertRaises(ValueError):
                m.routing(*args)

    def test_shed_panel_scaled_weights(self):
        self.assertEqual(m.panel_units('.5001'),5001)
        for value in ('0','-1','1.00001','', 'NA'):
            with self.assertRaises(ValueError):
                m.panel_units(value)

    def test_shed_panel_privacy_floor(self):
        data = [(a,a,b,10000,False) for a,b in m.BINS for _ in range(20)]
        self.assertEqual(m.table(data,0,2,True),(200000,)*4)
        self.assertIsNone(m.table(data[:-1],0,2,True))
        self.assertIsNone(m.measures(None))

    def test_shed_panel_same_denominator_and_directions(self):
        self.assertEqual(m.capture_change((100,30,30,25),(110,25,20,30)), 'positive')
        self.assertEqual(m.capture_change((110,25,20,30),(100,30,30,25)), 'negative')
        with self.assertRaises(ValueError):
            m.capture_change((100,30,30,25),(110,26,20,30))
        self.assertEqual(m.dependence((100,20,30,25)), 'positive')
        self.assertEqual(m.measures((60,15,20,5))['capture_bps'],2500)
        self.assertEqual(m.measures((60,15,20,5))['outcome_given_selected_bps'],2000)

    def test_shed_panel_release_keys_and_rates(self):
        d = json.loads((m.HERE/'report.json').read_bytes())
        self.assertEqual((d['joined_n'],d['routed_n']), (4419,1036))
        self.assertEqual(d['design_sha256'],m.DESIGN)
        w=d['weighted']
        self.assertEqual((w['lag']['capture_bps'],w['current']['capture_bps']),(3725,4730))
        self.assertEqual(w['lag']['outcome_bps'], w['current']['outcome_bps'])
        self.assertEqual(set(d), {'schema','design_sha256','joined_n','routed_n',
                                  'weighted','unweighted','no_imputation_direction'})

    def test_shed_panel_bad_archive(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.zip'
            p.write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                list(m.checked_rows(p,2024,('shedid',)))

    def test_shed_panel_raw_replay_when_supplied(self):
        source=Path(__file__).resolve().parents[3]/'source'
        old,new=(source/f'shed{y}.zip' for y in (2024,2025))
        if not (old.exists() and new.exists()):
            self.skipTest('optional verified SHED 2024 and 2025 ZIPs not installed')
        self.assertEqual(m.render(old,new), (m.HERE/'report.json').read_text(encoding='utf8'))
