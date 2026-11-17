"""Prior refits are paired within year; target remains fixed, not total uncertainty."""
import copy
from decimal import Decimal, localcontext
from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from empirical.pums_mobility import training_variability as t


def fixture():
    return {a: {'denominator': [100] + [200 if i == 0 else 100]*80,
                'numerator': [i+1] + [20 if i == 0 else i+1]*80}
            for i, a in enumerate(t.AGES)}


class TrainingVariabilityTests(unittest.TestCase):
    def test_refit_both_models_and_denominators(self):
        prior = fixture()
        before = copy.deepcopy(prior)
        models = t.refit(prior, 1)
        self.assertEqual(models['prior_age'][t.AGES[0]], F(20, 200))
        self.assertEqual(models['prior_pooled'][t.AGES[0]], F(139, 1600))
        self.assertNotEqual(models, t.refit(prior, 0))
        self.assertEqual(prior, before)
        self.assertEqual(t.refit(prior, 0), t.transfer.fit(prior))

    def test_target_replicates_ignored_and_inputs_unchanged(self):
        prior, target = fixture(), fixture()
        before = copy.deepcopy((prior, target))
        result = t.score(prior, target)
        self.assertEqual((prior, target), before)
        for g in target.values():
            g['numerator'][1:] = [-999]*80
            g['denominator'][1:] = [0]*80
        self.assertEqual(t.score(prior, target), result)

    def test_independent_loss_difference_algebra(self):
        prior, target = fixture(), fixture()
        target[t.AGES[0]]['denominator'][0] = 200
        result = t.score(prior, target)
        for k in (0, 1, 80):
            pooled = F(sum(g['numerator'][k] for g in prior.values()),
                       sum(g['denominator'][k] for g in prior.values()))
            diffs = {}
            for a in t.AGES:
                p = F(prior[a]['numerator'][k], prior[a]['denominator'][k])
                r = F(target[a]['numerator'][0], target[a]['denominator'][0])
                diffs[a] = 2*(p-pooled)*(p+pooled-2*r)
            for label, expected in (
                    ('equal_age', sum(diffs.values())/15),
                    ('target_population', sum(F(target[a]['denominator'][0], 1600)*diffs[a]
                                              for a in t.AGES))):
                self.assertEqual(F(result['summaries'][label]['full_and_prior_replicate_differences'][k]), expected)

    def test_sdr_full_center_and_zero(self):
        # A replicate-mean-centered variance would incorrectly be zero.
        result = t.sdr([F(1)]+[F(2)]*80)
        self.assertEqual(Decimal(result['variance_decimal_50']), 4)
        self.assertEqual(result['standard_error'], 2)
        self.assertEqual(t.sdr([F(1)]*81)['standard_error'], 0)
        with self.assertRaisesRegex(ValueError, '81|80'): t.sdr([F(1)]*80)
        with self.assertRaises(ValueError): t.sdr([1.0]*81)

    def test_nonpositive_denominators_and_signed_ratios(self):
        prior, target = fixture(), fixture()
        prior[t.AGES[0]]['numerator'][1] = -2
        self.assertEqual(t.refit(prior, 1)['prior_age'][t.AGES[0]], F(-1,100))
        self.assertEqual(t.score(prior, target)['refitted_age_and_repeated_pooled_values_outside_unit_interval'], 1)
        prior[t.AGES[0]]['denominator'][1] = 0
        with self.assertRaisesRegex(ValueError, 'prior'): t.score(prior, target)
        target[t.AGES[0]]['denominator'][0] = 0
        with self.assertRaisesRegex(ValueError, 'target'): t.score(fixture(), target)
        for bad in (-1, 81, True):
            with self.assertRaises(ValueError): t.refit(fixture(), bad)

    def test_retained_report_and_exact_variance(self):
        report = t.evaluate()
        path = Path(__file__).resolve().parents[2]/'validation/pums_mobility_training_variability/report.json'
        self.assertEqual(report, json.loads(path.read_text()))
        baseline = t.transfer.evaluate()
        for label, result in report['evaluation']['summaries'].items():
            self.assertEqual(result['full_scores'], baseline['evaluation']['summaries'][label]['full_scores'])
            values = list(map(F, result['full_and_prior_replicate_differences']))
            variance = sum((x-values[0])**2 for x in values[1:])/20
            with localcontext() as ctx:
                ctx.prec = 50
                self.assertEqual(str(Decimal(variance.numerator)/Decimal(variance.denominator)),
                                 result['age_minus_pooled']['variance_decimal_50'])
            self.assertEqual(len(values), 81)
        self.assertNotIn('moe_90', report['evaluation']['summaries']['equal_age']['age_minus_pooled'])
