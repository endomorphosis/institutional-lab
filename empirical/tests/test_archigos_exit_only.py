from fractions import Fraction as F
import os
from pathlib import Path
import unittest

from empirical.archigos_exit_only import assay


class ArchigosExitOnlyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior=assay.coarsen.load_prior()
        cls.base=assay.load_base(cls.prior)
        cls.output=assay.evaluate(cls.prior,cls.base)
        cls.pinned=assay.ROOT/'empirical/archigos_exit_only/report.json'

    def test_exact_published_report(self):
        self.assertEqual(self.pinned.read_text(),assay.coarsen.encode(self.output))

    def test_official_source_and_both_reference_replays(self):
        raw=Path(os.environ.get('ARCHIGOS_41_RAW',str(assay.ROOT.parent/'source/Archigos_4.1_stata14.dta')))
        if not raw.is_file():
            self.skipTest('exact author-hosted Archigos raw file not installed')
        self.assertEqual(self.prior,assay.coarsen.load_prior(raw))
        self.assertEqual(self.base,assay.load_base(self.prior,raw))

    def test_known_exit_subsets(self):
        a,b=[self.output['windows'][w] for w in ('training','held_out')]
        self.assertEqual((a['fixed_exit'],a['fixed_continuing']), (460,192))
        self.assertEqual((b['fixed_exit'],b['fixed_continuing']), (657,287))
        self.assertGreater(a['paired_gap'][0],0)
        self.assertLess(b['paired_gap'][1],0)
        self.assertEqual(b['paired_gap'][0],b['paired_gap'][1])

    def test_right_edge_joint_denominator_cut(self):
        r=self.output['windows']['right_edge']
        self.assertEqual((r['fixed_exit'],r['fixed_continuing'],r['optional_exit']),(89,10,97))
        rows=r['by_exit_n']
        self.assertEqual([x['exit_n'] for x in rows],list(range(89,187)))
        self.assertEqual([x['exit_n'] for x in rows if x['paired_gap'][1]<0],list(range(89,103)))
        self.assertTrue(all(x['paired_gap'][0]<0 for x in rows))
        self.assertEqual(r['attaining_exit_counts'],[[184],[184]])

    def test_optional_spell_denominator_moves_with_numerator(self):
        c='continuing→continuing'
        a='continuing→regular_exit'
        counts={'a':{a:1},'b':{c+'|'+a:1},'d':{c+'|'+a:1}}
        g={k:{'regular_exit':F(v)} for k,v in [('a',3),('b',-4),('d',2)]}
        r=assay.window_report(counts,g,[0,0])
        self.assertEqual(r['paired_gap'],[F(-1,2),F(3)])
        self.assertEqual(r['attaining_exit_counts'],[[2],[1]])
        self.assertEqual(r['by_exit_n'][-1]['paired_gap'],[F(1,3),F(1,3)])

    def test_empty_exit_population_is_not_a_zero_score(self):
        r=assay.window_report({'a':{'continuing→continuing':2}}, {}, [0,0])
        self.assertTrue(r['empty_possible'])
        self.assertIsNone(r['paired_gap'])
        self.assertEqual(r['by_exit_n'],[])

    def test_forecast_with_zero_exit_probability_refused(self):
        with self.assertRaisesRegex(ValueError,'positive'):
            assay.condition({x:F(0) for x in assay.EVENTS})
