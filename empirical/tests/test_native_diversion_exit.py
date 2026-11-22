from pathlib import Path
import json
import unittest

from validation.native_diversion_exit import assay, independent_review


class NativeDiversionExitTests(unittest.TestCase):
    def test_retained_report_and_independent_phase_reads(self):
        expected=Path(assay.__file__).with_name('report.json').read_text()
        report=assay.evaluate()
        self.assertEqual(assay.render(report)+'\n',expected)
        self.assertEqual(independent_review.check(json.loads(expected)),32)
        for state in report['states']:
            for trial in state['conditions']:
                for arm in trial['arms']:
                    self.assertEqual([t['diversion'] for t in arm['ticks']],
                                     [int(arm['request'])]+[0]*6)
                    if not arm['gate']:
                        self.assertTrue(all(not t['flow'] for t in arm['ticks']))
                off,on=trial['open_request_contrast'][0],trial['open_request_contrast'][1]
                self.assertLessEqual(off['out_delta'],0)
                self.assertLessEqual(off["out_delta"],off["in_delta"])
                self.assertEqual(on['t'],2)

    def test_same_net_flow_can_hide_changed_movers(self):
        a=dict(flow=[[0,1,[1]],[2,0,[8]]],t=1,meals=9,survivors=[1,2,8],receipts=3)
        b=dict(flow=[[0,2,[2]],[1,0,[8]]],t=1,meals=12,survivors=[1,2,8],receipts=4)
        delta,=assay.compare({'ticks':[a]},{'ticks':[b]})
        self.assertEqual(delta['out_delta'],0)
        self.assertEqual(delta['in_delta'],0)
        self.assertEqual(delta['source_exit_only_request'],[2])
        self.assertEqual(delta['source_exit_only_control'],[1])
        self.assertEqual(delta['meal_delta'],3)
