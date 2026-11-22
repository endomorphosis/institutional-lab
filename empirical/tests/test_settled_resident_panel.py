from dataclasses import replace
from fractions import Fraction
from itertools import product
from unittest.mock import patch
import unittest

from institutional_lab.settled_diversion_exit import prepare, MissingOnsetActors
from validation.settled_resident_panel import assay, independent_review


class ResidentPanelTests(unittest.TestCase):
    def test_replay_and_raw_cross_check(self):
        artifact = assay.DESIGN.with_name('report.json')
        raw = artifact.read_text()
        report = assay.evaluate()
        self.assertEqual(raw, assay.render(report)+'\n')
        self.assertEqual(independent_review.check(report), 32)
        expected=list(product(('abundant','constrained'),range(410,418)))
        self.assertEqual([(o['environment'],o['seed']) for o in report['openings']], expected)
        for opening in report['openings']:
            self.assertEqual(len(opening['outcomes']), 2)
            for trial in opening['outcomes']:
                self.assertTrue(trial['full_stage'])
                a,b,c,d=trial['arms']
                self.assertEqual(a['before_gate'],b['before_gate'])
                self.assertEqual(c['before_gate'],d['before_gate'])
                self.assertEqual([a['diversion'],b['diversion'],c['diversion'],d['diversion']],[0,0,1,1])
                for p in trial['pairs']:
                    for v in p['values'].values():
                        self.assertEqual(sum(v.values()),30)
        for s in report['summary']:
            if s['full_stage']:
                self.assertEqual(s['values']['1'], dict(positive=17,zero=0,negative=15,
                                                       aggregate_gain_with_losses=17))

    def test_unfulfilled_and_unavailable_openings_are_retained(self):
        w, actor, focal = prepare()
        w.config = w.mechanism_config = replace(w.config, movement_fee_per_adult=1000)
        with patch.object(assay,'prepare',return_value=(w,actor,focal)):
            result=assay.evaluate_opening(0,'abundant',(False,True))
        self.assertEqual(result['status'],'ran')
        for condition in result['outcomes']:
            self.assertFalse(condition['full_stage'])
            self.assertEqual(len(condition['arms']),4)
            self.assertTrue(all(not a['move'] for a in condition['arms']))
            self.assertTrue(all(not Fraction(p['value_change']['1']) for p in condition['pairs']))
        with patch.object(assay,'prepare',side_effect=MissingOnsetActors):
            absent=assay.evaluate_opening(0,'abundant',(False,True))
        self.assertEqual(absent['status'],'missing_onset_actors')
        self.assertEqual(absent['outcomes'],[])
