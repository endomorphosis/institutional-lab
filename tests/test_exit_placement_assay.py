from fractions import Fraction as F
from itertools import permutations
import json
from pathlib import Path
import unittest
from institutional_lab.exit_placement_assay import evaluate,summarize,FIELDS
from institutional_lab.paired_exit_assay import run_pair
from institutional_lab.multilevel import REGIMES


class ExitPlacementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=json.loads(Path('validation/exit_placement/report.json').read_text())

    def test_reproduction(self):self.assertEqual(evaluate(),self.report)

    def test_full_factorial_balance_and_no_dropped_cases(self):
        r=self.report
        self.assertEqual(len(r['cases']),48)
        expected={(e,s,p) for e in ('abundant','constrained') for s in range(4) for p in permutations(REGIMES)}
        self.assertEqual({(c['environment'],c['seed'],tuple(c['initial_regimes'])) for c in r['cases']},expected)
        for e in ('abundant','constrained'):
            for seed in range(4):
                rows=[c for c in r['cases'] if c['environment']==e and c['seed']==seed]
                for site in range(3):
                    for regime in REGIMES:self.assertEqual(sum(c['initial_regimes'][site]==regime for c in rows),2)

    def test_origin_partition_and_recomputed_averages(self):
        for case in self.report['cases']:
            for field in FIELDS:
                d=case['arms'][1]['cohort'][field]-case['arms'][0]['cohort'][field]
                self.assertEqual(d,case['right_minus_left'][field])
                self.assertEqual(d,sum(v[field] for v in case['by_initial_regime_origin_differences'].values()))
            self.assertEqual(case['arms'][0]['committed_person_moves'],0)
            for site,regime in enumerate(case['initial_regimes']):
                for field in FIELDS:
                    self.assertEqual(case['by_initial_regime_origin_differences'][regime][field],
                        case['arms'][1]['by_initial_site'][str(site)][field]-case['arms'][0]['by_initial_site'][str(site)][field])
        for e,summary in self.report['summaries'].items():
            rows=[c for c in self.report['cases'] if c['environment']==e]
            for field in FIELDS:
                values=[c['right_minus_left'][field] for c in rows]
                self.assertEqual(F(summary['all_placements'][field]['mean_exact']),F(sum(values),24))
                self.assertEqual(sum(summary['all_placements'][field][k] for k in ('negative','zero','positive')),24)

    def test_original_placement_results_unchanged(self):
        old=json.loads(Path('validation/paired_exit_cohort/report.json').read_text())
        for pair in old['pairs']:
            matching=next(c for c in self.report['cases'] if c['seed']==pair['seed'] and c['environment']==pair['environment'] and c['initial_regimes']==list(REGIMES))
            for key in ('right_minus_left','common_pre_intervention_initial_state_sha256','common_initial_rng_sha256','first_closing_rng_divergence_by_stream'):
                self.assertEqual(matching[key],pair[key])
            for new,prior in zip(matching['arms'],pair['arms']):
                for key,value in new.items():self.assertEqual(value,prior[key])

    def test_explicit_default_regimes_match_legacy_result(self):
        original=run_pair(seed=1,ticks=2)
        explicit=run_pair(seed=1,ticks=2,regimes=REGIMES)
        self.assertEqual(explicit.pop('initial_regimes'),list(REGIMES))
        self.assertEqual(explicit,original)
        for invalid in ([],['bad']*3,'abc',[True]*3):
            with self.assertRaises(ValueError):run_pair(ticks=1,regimes=invalid)

    def test_summary_preserves_mixed_signs(self):
        rows=[dict(surviving_initial_people=v,initial_cohort_meals=2*v) for v in (-4,0,1)]
        r=summarize(rows)
        self.assertEqual(r['surviving_initial_people'],{'mean_exact':'-1','minimum':-4,'maximum':1,'positive':1,'zero':1,'negative':1})
        with self.assertRaises(ValueError):summarize([])
