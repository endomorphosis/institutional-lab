import copy
from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from empirical.pums_mobility import decomposition as d


def fixture():
    return {a: {'numerator': [i+1], 'denominator': [100]}
            for i, a in enumerate(d.AGES)}


def exact(report, key):
    return F(report['summary'][key]['exact'])


class DecompositionTests(unittest.TestCase):
    def test_exact_identity_and_swap(self):
        p, t = fixture(), fixture()
        t[d.AGES[0]] = {'numerator': [30], 'denominator': [200]}
        before = copy.deepcopy((p, t))
        r, reverse = d.decompose(p, t), d.decompose(t, p)
        self.assertEqual((p, t), before)
        for key in ('composition', 'within_age_rate', 'pooled_change'):
            self.assertEqual(exact(r, key), -exact(reverse, key))
        self.assertEqual(exact(r, 'composition')+exact(r, 'within_age_rate'), exact(r, 'pooled_change'))
        for a in d.AGES:
            cell = r['by_age'][a]
            self.assertEqual(F(cell['composition']['exact'])+F(cell['within_age_rate']['exact']),
                             F(cell['total_contribution']['exact']))
        self.assertEqual(sum(F(c['total_contribution']['exact']) for c in r['by_age'].values()), exact(r, 'pooled_change'))

    def test_no_change(self):
        r = d.decompose(fixture(), fixture())
        for key in ('composition', 'within_age_rate', 'pooled_change', 'identity_residual'):
            self.assertEqual(exact(r, key), 0)

    def test_pure_composition(self):
        p, t = fixture(), fixture()
        t[d.AGES[0]] = {'numerator': [2], 'denominator': [200]}
        r = d.decompose(p, t)
        self.assertEqual(exact(r, 'within_age_rate'), 0)
        self.assertEqual(exact(r, 'composition'), F(121, 1600)-F(120, 1500))

    def test_pure_rate(self):
        p, t = fixture(), fixture()
        t[d.AGES[0]]['numerator'][0] = 11
        r = d.decompose(p, t)
        self.assertEqual(exact(r, 'composition'), 0)
        self.assertEqual(exact(r, 'within_age_rate'), F(10, 1500))

    def test_invalid_full_values_and_replicates_ignored(self):
        p = fixture()
        expected = d.decompose(p, p)
        for g in p.values():
            g['numerator'].append(-999)
            g['denominator'].append(0)
        self.assertEqual(d.decompose(p, p), expected)
        for n, den in ((1, 0), (-1, 100), (101, 100), (True, 100), (1, 1.0)):
            bad = fixture()
            bad[d.AGES[0]] = {'numerator': [n], 'denominator': [den]}
            with self.assertRaises(ValueError): d.decompose(bad, fixture())
        del p[d.AGES[0]]
        with self.assertRaises(ValueError): d.decompose(p, fixture())

    def test_retained_report(self):
        report = d.evaluate()
        path = Path(__file__).resolve().parents[2]/'validation/pums_mobility_decomposition/report.json'
        self.assertEqual(report, json.loads(path.read_text()))
        self.assertEqual(exact(report['evaluation'], 'identity_residual'), 0)
        prior, _, _ = d.transfer.load_prior()
        self.assertEqual(exact(report['evaluation'], 'prior_pooled_share'),
                         next(iter(d.transfer.fit(prior)['prior_pooled'].values())))
        self.assertEqual(exact(report['evaluation'], 'target_pooled_share'), F(138876, 695294))
