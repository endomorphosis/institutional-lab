from pathlib import Path
import json
import unittest

from validation.diversion_signal_swap import assay, independent_review


class DiversionSignalSwapTests(unittest.TestCase):
    def test_factual_parity_and_independent_routes(self):
        artifact=Path(assay.__file__).with_name('report.json')
        report=json.loads(artifact.read_text())
        self.assertEqual(assay.evaluate(), report)
        self.assertEqual(independent_review.review(report),16)
        self.assertEqual(sum(s['factual_routes_differ'] for s in report['states']),6)
        for opening in report['states']:
            changed=opening['factual_routes_differ']
            self.assertEqual(opening['changes_on_p0_signal'],changed)
            self.assertEqual(opening['changes_on_p1_signal'],changed)
            self.assertFalse(opening['changes_at_s0_physical'])
            self.assertFalse(opening['changes_at_s1_physical'])
            difference,=opening['stock_delta']
            self.assertEqual(difference['after']-difference['before'],1)
            self.assertEqual(difference['site'],0)

    def test_snapshot_guards_and_identity_matching(self):
        a=dict(tick=1,pid=0,consumption=2,stock_change=7,scope='decision_before_migration')
        b=dict(tick=1,pid=1,consumption=1,stock_change=18,scope='decision_before_migration')
        self.assertEqual(assay.pair_rows([a,b],[dict(b,stock_change=25),dict(a,stock_change=10)]),
                         [dict(a,stock_change=10),dict(b,stock_change=25)])
        for bad in ([a,a],[a],[a,dict(b,consumption=2)],[a,dict(b,stock_change=True)]):
            with self.subTest(bad=bad), self.assertRaises(ArithmeticError):
                assay.pair_rows([a,b],bad)
