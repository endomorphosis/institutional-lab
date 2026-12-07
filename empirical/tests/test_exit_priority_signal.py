from fractions import Fraction as F
import subprocess
import sys
import unittest

from validation.exit_priority_signal import report


class ExitPrioritySignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture=report.inherited()
        cls.output=report.evaluate()
        cls.pinned=report.ROOT/'validation/exit_priority_signal/report.json'

    def test_exact_published_report(self):
        actual=subprocess.check_output([sys.executable,'-m','validation.exit_priority_signal.report'],
                                       cwd=report.ROOT)
        self.assertEqual(actual,self.pinned.read_bytes())

    def test_no_skill_and_perfect_endpoints(self):
        for p,q in [(F(1,2),F(1,2)),(F(0),F(1)),(F(1),F(0))]:
            r=report.score(p,q,self.fixture)
            self.assertEqual(r['exit_rate_range'],(0,0))
            self.assertEqual(r['canonical'],(0,0))
        r=report.score(F(1),F(1),self.fixture)
        self.assertEqual(r['maps'][2]['gain'],F(3,2))
        self.assertEqual(r['maps'][2]['exit_rate'],F(1,2))

    def test_accuracy_match_does_not_match_action(self):
        a,b=[report.score(p,q,self.fixture)
             for p,q in [(F(1),F(1,4)),(F(1,4),F(1))]]
        self.assertEqual(a['accuracy'],F(5,8))
        self.assertEqual(a['accuracy'],b['accuracy'])
        self.assertEqual(a['canonical'],(0,0))
        self.assertEqual(b['canonical'],(1,0))
        self.assertEqual(b['maps'][2]['gain'],F(3,8))
        self.assertEqual(b['maps'][2]['mean_loss_given_exit'],F(2))

    def test_tie_range_is_not_a_predicted_frequency(self):
        r=report.score(F(5,8),F(5,8),self.fixture)
        self.assertEqual(r['canonical'],(0,0))
        self.assertEqual(r['optimal_maps'],[(0,0),(1,0)])
        self.assertEqual(r['exit_rate_range'],(F(0),F(1,2)))
        self.assertEqual(r['maps'][2]['mean_loss_given_exit'],F(5))

    def test_every_map_and_signal_boundary(self):
        rows=self.output['rows']
        self.assertEqual(len(rows),45)
        for r in rows:
            self.assertEqual(bool(r['canonical'][0]),3*r['p']+5*r['q']>5)
            self.assertEqual(r['canonical'][1],0)
            for m in r['maps']:
                self.assertEqual(m['gain'],5*m['exit_rate']-m['linked_loss'])
                self.assertEqual(m['mean_loss_given_exit'] is None, m['exit_rate']==0)

    def test_invalid_signal_probabilities(self):
        for p,q in [(F(-1,8),F(1)),(F(1),F(9,8)),(F(1,4),F(1,4))]:
            with self.assertRaises(ValueError):
                report.score(p,q,self.fixture)
