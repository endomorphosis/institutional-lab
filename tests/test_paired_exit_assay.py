from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from institutional_lab.paired_exit_assay import cohort_summary,run_pair,evaluate


class PairedExitTests(unittest.TestCase):
    def test_death_tick_meals_and_survivor_selection(self):
        rows=[{'pid':1,'tick':1,'consumption':2},{'pid':2,'tick':1,'consumption':2},
              {'pid':2,'tick':2,'consumption':1},{'pid':3,'tick':2,'consumption':2}]
        report=cohort_summary([1,2],rows,{2,3},2)
        self.assertEqual(report['initial_cohort_meals'],5)
        self.assertEqual(report['initial_person_ticks'],4)
        self.assertEqual(report['observed_initial_person_ticks'],3)
        self.assertEqual(report['meals_per_initial_person_tick_exact'],'5/4')
        self.assertEqual(report['meals_per_observed_initial_person_tick_exact'],'5/3')
        self.assertEqual(report['meals_per_survivor_selected_person_tick_exact'],'3/2')
        self.assertEqual(report['entrant_meals'],2)
        self.assertEqual(report['living_entrants'],1)
        self.assertEqual(report['dead_initial_people'],1)

    def test_extinction_is_not_missing_or_survivor_zero(self):
        r=cohort_summary([1],[{'pid':1,'tick':1,'consumption':2}],set(),3)
        self.assertEqual(r['meals_per_initial_person_tick_exact'],'2/3')
        self.assertIsNone(r['meals_per_survivor_selected_person_tick_exact'])
        r=cohort_summary([1],[],set(),3)
        self.assertEqual(r['meals_per_initial_person_tick_exact'],'0')
        self.assertIsNone(r['meals_per_observed_initial_person_tick_exact'])

    def test_reject_malformed_meals(self):
        good={'pid':1,'tick':1,'consumption':2}
        for rows in ([good,good],[dict(good,consumption=True)],[dict(good,consumption=3)],
                     [dict(good,tick=0)],[dict(good,tick=3)]):
            with self.assertRaises(ValueError):cohort_summary([1],rows,{1},2)
        with self.assertRaises(ValueError):cohort_summary([1,1],[],{1},2)

    def test_same_toggle_clones_are_identical(self):
        for enabled in (False,True):
            r=run_pair(seed=3,ticks=4,enabled_arms=(enabled,enabled))
            self.assertEqual(r['arms'][0],r['arms'][1])
            self.assertIsNone(r['first_closing_rng_divergence_tick'])
            self.assertEqual(len(r['rng_streams']),10)
            self.assertTrue(all(v is None for v in r['first_closing_rng_divergence_by_stream'].values()))
            self.assertEqual(r['right_minus_left']['initial_cohort_meals'],0)

    def test_input_preservation_reproducibility_and_only_assigned_config_change(self):
        settings={'environment':'constrained','initial_food':10}
        original=deepcopy(settings)
        r=run_pair(seed=2,ticks=3,config_overrides=settings)
        self.assertEqual(r,run_pair(seed=2,ticks=3,config_overrides=settings))
        self.assertEqual(settings,original)
        left,right=[dict(a['configuration']) for a in r['arms']]
        self.assertIs(left.pop('exit_enabled'),False);self.assertIs(right.pop('exit_enabled'),True)
        self.assertEqual(left,right)
        self.assertEqual(r['arms'][0]['committed_person_moves'],0)

    def test_grid_reproduction_and_accounting(self):
        saved=json.loads(Path('validation/paired_exit_cohort/report.json').read_text())
        self.assertEqual(evaluate(),saved)
        self.assertEqual([(p['environment'],p['seed']) for p in saved['pairs']],
                         [(e,s) for e in ('abundant','constrained') for s in range(4)])
        for pair in saved['pairs']:
            divergence=[t for t in pair['first_closing_rng_divergence_by_stream'].values() if t is not None]
            self.assertEqual(pair['first_closing_rng_divergence_tick'],min(divergence) if divergence else None)
            left,right=pair['arms']
            self.assertEqual(left['committed_person_moves'],0)
            self.assertGreater(right['committed_person_moves'],0)
            for arm in pair['arms']:
                c=arm['cohort'];groups=arm['by_initial_site'].values()
                for field in ('initial_people','surviving_initial_people','initial_cohort_meals','observed_initial_person_ticks'):
                    self.assertEqual(sum(g[field] for g in groups),c[field])
                self.assertEqual(c['initial_people'],30)
                self.assertEqual(c['initial_person_ticks'],360)
                self.assertLessEqual(F(c['meals_per_initial_person_tick_exact']),2)
                self.assertEqual(arm['trajectory'][-1]['initial_cohort_meals'],c['initial_cohort_meals'])
            self.assertEqual(pair['right_minus_left']['initial_cohort_meals'],right['cohort']['initial_cohort_meals']-left['cohort']['initial_cohort_meals'])

    def test_invalid_requests(self):
        for kwargs in ({'seed':True},{'ticks':0},{'ticks':121},{'enabled_arms':(0,1)},
                       {'config_overrides':{'exit_enabled':True}}, {'config_overrides':{'horizon':3}}):
            with self.assertRaises(ValueError):run_pair(**kwargs)
