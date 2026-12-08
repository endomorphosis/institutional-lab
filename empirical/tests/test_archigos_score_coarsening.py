from fractions import Fraction as F
import os
from pathlib import Path
import unittest

from empirical.archigos_score_coarsening import assay


class ArchigosScoreCoarseningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior=assay.load_prior()
        cls.results=assay.evaluate(cls.prior)['windows']
        cls.pinned=assay.ROOT/'empirical/archigos_score_coarsening/report.json'

    def test_exact_published_report(self):
        self.assertEqual(self.pinned.read_text(),assay.encode(assay.evaluate(self.prior)))

    def test_official_source_replay(self):
        raw=Path(os.environ.get('ARCHIGOS_41_RAW',str(assay.ROOT.parent/'source/Archigos_4.1_stata14.dta')))
        if not raw.is_file():
            self.skipTest('exact author-hosted Archigos raw file not installed')
        self.assertEqual(self.prior,assay.load_prior(raw))

    def test_projection_cardinalities(self):
        self.assertEqual([len({assay.project(p,t) for p in assay.joint.VALID})
                          for t in assay.TARGETS],[9,3,5,2])
        self.assertEqual(assay.project(('continuing','regular_exit'),'timing'),'late')
        self.assertEqual(assay.project(('regular_exit','regular_exit'),'timing'),'early')
        self.assertEqual(assay.project(('continuing','continuing'),'timing'),'continuing')

    def test_holdout_reversal_at_same_frozen_law(self):
        r=self.results['held_out']
        self.assertEqual(r['n'],944)
        self.assertLess(r['targets']['cause_at_five']['paired_gap'][1],0)
        for t in ['path','timing','any_exit_at_five']:
            self.assertGreater(r['targets'][t]['paired_gap'][0],0)

    def test_right_edge_shared_completion(self):
        r=self.results['right_edge']
        self.assertEqual(r['n'],196)
        self.assertEqual({a['unresolved'] for a in r['targets'].values()},{97})
        for a in r['targets'].values():
            self.assertLess(a['paired_gap'][0],0)
            self.assertGreater(a['paired_gap'][1],0)
        joint=r['blend']['paired_gap']
        separate=r['blend']['separate_relaxation']
        self.assertEqual(joint[0],separate[0])
        self.assertLess(joint[1],separate[1])

    def test_impossible_mass_never_silently_removed(self):
        x={k:F(0) for k in assay.joint.FULL}
        x['regular_exit','continuing']=F(1)
        with self.assertRaisesRegex(ValueError,'impossible path'):
            assay.project_law(x,'timing')

    def test_simple_fine_and_coarse_brier_reversal(self):
        self.assertLess(assay.joint.gap({'a':F(1,2),'b':F(0),'c':F(1,2)},
                                        {'a':F(1,4),'b':F(3,4),'c':F(0)},'a'),0)
        self.assertGreater(assay.joint.gap({'ab':F(1,2),'c':F(1,2)},
                                           {'ab':F(1),'c':F(0)},'ab'),0)
