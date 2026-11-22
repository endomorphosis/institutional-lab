import json
from fractions import Fraction
from pathlib import Path
import unittest

from validation.settled_resident_exit.assay import evaluate, resident_rows
from validation.settled_resident_exit.independent_review import check

ARTIFACT = Path(__file__).resolve().parents[2] / 'validation/settled_resident_exit/report.json'


class SettledResidentExitTests(unittest.TestCase):
    def test_replay_raw_accounts_and_distribution(self):
        report = json.loads(ARTIFACT.read_text())
        self.assertEqual(evaluate(), report)
        check(report)
        for condition in report['conditions']:
            for arm in condition['arms']:
                s = arm['summaries']
                for key, v in s['all'].items():
                    self.assertEqual(Fraction(v),
                                     sum(Fraction(s[f'baseline_site_{i}'][key]) for i in range(3)))
            for contrast in condition['exit_enabled_value_comparisons']:
                self.assertEqual(contrast['cohorts']['all']['1']['loss'], 12)
                self.assertEqual(contrast['cohorts']['focal']['19/20']['gain'], 1)
            self.assertEqual(condition['contrasts']['all']['interaction']['value_1'], '0')
            self.assertEqual(condition['contrasts']['all']['interaction']['meals'], 0)

    def test_reject_missing_and_synthetic_observations(self):
        row = dict(pid=0,tick=2,scope='final_after_migration',consumption=2)
        for observations in ([row], [row,row], [dict(row,tick=1)], [dict(row,scope='synthetic')]):
            with self.subTest(observations=observations), self.assertRaises(ArithmeticError):
                list(resident_rows(dict(observations=observations,terminal={0:(True,4,0)}), {0:0}))
        valid = [dict(row,tick=t) for t in (2,3)]
        dead, = resident_rows(dict(observations=valid,terminal={0:(False,6,0)}), {0:0})
        self.assertEqual(dead['meal_units'], [2,2,None,None,None,None])
        self.assertEqual(dead['terminal_food'], 0)
