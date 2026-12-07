from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from empirical.shed_liquidity import project, report


class ShedLiquidityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.as_bytes=(report.HERE/'report.json').read_bytes()
        cls.doc=json.loads(cls.as_bytes)['samples']

    def test_exact_frozen_report_hash(self):
        self.assertEqual(hashlib.sha256(self.as_bytes).hexdigest(),
                         '3b3c4ecd70a2a2c5c97caa6d452fb7dd187ae5f433fd5e4033fd3171e14c5d05')
        with self.assertRaises(ValueError):
            report.load('not the pinned in-memory aggregate')

    def test_skip_not_false(self):
        d=self.doc['released']
        self.assertEqual(d['groups']['outside']['n'],9526)
        self.assertEqual(d['groups']['routed']['n'],3408)
        self.assertEqual(sum(r['n'] for r in d['linked']['routed']['cells'].values()),3408)
        with self.assertRaises(ValueError):
            report.linked([{'family_actual':'-'}])

    def test_published_rounding_controls(self):
        e=self.doc['released']
        self.assertEqual(e['groups']['all']['n'],12934)
        self.assertEqual(round(100*F(e['groups']['all']['cash_only'])),63)
        self.assertEqual(round(100*F(e['groups']['all']['hypothetical'])),10)

    def test_joint_not_independent(self):
        for e in self.doc.values():
            for x in e['linked'].values():
                lo,hi=map(F,x['margins_overlap'])
                j=F(x['observed_overlap'])
                self.assertGreater(j,F(x['independent_overlap']))
                self.assertLessEqual(lo,j)
                self.assertLessEqual(j,hi)

    def test_savings_band_order_survives(self):
        for e in self.doc.values():
            x,y=[e['groups'][k]['savings_can_400'] for k in ('actual_1','actual_0')]
            self.assertLess(F(x[1]),F(y[0]))

    def test_wrong_archive_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            fake=Path(d)/'fake.zip'
            fake.write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                project.project(fake)
