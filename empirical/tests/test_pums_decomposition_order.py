import copy
from fractions import Fraction as F
import json
from pathlib import Path
import random
import unittest
from unittest.mock import patch
from empirical.pums_mobility import decomposition as d, decomposition_order as o
from empirical.tests.test_pums_decomposition import fixture


def value(report, key):
    return F(report['summary'][key]['exact'])


class OrderTests(unittest.TestCase):
    def test_synthetic_interaction_and_midpoint(self):
        p, t = fixture(), fixture()
        t[d.AGES[0]] = {'numerator': [60], 'denominator': [200]}
        s = d.decompose(p, t)
        before = copy.deepcopy(s)
        r = o.audit(s)
        self.assertEqual(s, before)
        self.assertNotEqual(value(r, 'interaction'), 0)
        self.assertEqual(value(r, 'symmetric_composition'), value(s, 'composition'))
        self.assertEqual(value(r, 'symmetric_within_age_rate'), value(s, 'within_age_rate'))
        self.assertEqual(value(r, 'composition_after_rate')-value(r, 'composition_first'), value(r, 'interaction'))
        self.assertEqual(value(r, 'rate_after_composition')-value(r, 'rate_first'), value(r, 'interaction'))

    def test_random_direct_endpoint_sums_and_reverse_order(self):
        rng = random.Random(11)
        for _ in range(30):
            profiles = []
            for year in range(2):
                groups = {}
                for a in d.AGES:
                    den = rng.randrange(1, 1000)
                    groups[a] = {'numerator': [rng.randrange(den+1)], 'denominator': [den]}
                profiles.append(groups)
            p, t = profiles
            r, rev = o.audit(d.decompose(p, t)), o.audit(d.decompose(t, p))
            total0 = sum(g['denominator'][0] for g in p.values())
            total1 = sum(g['denominator'][0] for g in t.values())
            direct = sum((F(t[a]['denominator'][0], total1)-F(p[a]['denominator'][0], total0))
                         * F(p[a]['numerator'][0], p[a]['denominator'][0]) for a in d.AGES)
            self.assertEqual(value(r, 'composition_first'), direct)
            for first, last in (('composition_first', 'composition_after_rate'), ('rate_first', 'rate_after_composition')):
                self.assertEqual(value(r, first), -value(rev, last))
            self.assertEqual(value(r, 'interaction'), value(rev, 'interaction'))
            for k in r['by_age'][d.AGES[0]]:
                self.assertEqual(sum(F(cell[k]['exact']) for cell in r['by_age'].values()), value(r, k))

    def test_pure_changes_and_no_change(self):
        p, t = fixture(), fixture()
        for changed in (False, True):
            if changed: t[d.AGES[0]]['numerator'][0] = 31
            r = o.audit(d.decompose(p, t))
            self.assertEqual(value(r, 'interaction'), 0)
            self.assertEqual(value(r, 'composition_first'), 0)
        t = fixture()
        t[d.AGES[0]] = {'numerator': [2], 'denominator': [200]}
        r = o.audit(d.decompose(p, t))
        self.assertEqual(value(r, 'interaction'), 0)
        self.assertEqual(value(r, 'rate_first'), 0)

    def test_retained_report_and_composition_sign_sensitivity(self):
        report = o.evaluate()
        path = Path(__file__).resolve().parents[2]/'validation/pums_mobility_decomposition_order/report.json'
        self.assertEqual(report, json.loads(path.read_text()))
        r = report['evaluation']
        self.assertGreater(value(r, 'composition_first'), 0)
        self.assertLess(value(r, 'composition_after_rate'), 0)
        self.assertLess(value(r, 'rate_first'), 0)
        self.assertLess(value(r, 'rate_after_composition'), 0)

    def test_reuses_single_validated_evaluation(self):
        source = d.evaluate()
        with patch.object(d, 'evaluate', return_value=source) as load:
            with patch.object(Path, 'open', side_effect=AssertionError('Unexpected reread')):
                result = o.evaluate('prior', 'target')
        load.assert_called_once_with('prior', 'target')
        for key in ('prior_source_sha256', 'target_aggregate_sha256', 'prior_verification'):
            self.assertEqual(result[key], source[key])

    def test_inconsistent_midpoint_rejected(self):
        s = d.decompose(fixture(), fixture())
        s['by_age'][d.AGES[0]]['composition']['exact'] = '1'
        with self.assertRaises(ArithmeticError): o.audit(s)
