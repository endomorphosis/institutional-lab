from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import unittest
from institutional_lab.delayed_exit_assay import run_delayed,evaluate
from institutional_lab.paired_exit_assay import run_pair
from institutional_lab.multilevel import REGIMES


class DelayedTests(unittest.TestCase):
    def test_onset_one_matches_existing_assay(self):
        a=run_delayed(seed=0,onset=1,followup=4);b=run_pair(seed=0,ticks=4)
        for left,right in zip(a['arms'],b['arms']):
            self.assertEqual(left['intervention_cohort'],right['cohort'])
            self.assertEqual(left['followup_observation_sha256'],right['observation_sha256'])
            self.assertEqual(left['closing_rng_sha256'],right['closing_rng_sha256'])
            self.assertEqual(left['committed_person_moves'],right['committed_person_moves'])

    def test_same_treatment_identity_and_common_prefix(self):
        settings={'initial_food':24};saved=deepcopy(settings)
        a=run_delayed(seed=1,onset=4,followup=3,config_overrides=settings,enabled_arms=(False,False))
        self.assertEqual(a['arms'][0],a['arms'][1]);self.assertEqual(settings,saved)
        b=run_delayed(seed=1,onset=4,followup=3,config_overrides=settings,enabled_arms=(False,True))
        self.assertEqual(a['common_prefix_report_sha256'],b['common_prefix_report_sha256'])
        self.assertEqual(a['common_prefix_rng_sha256'],b['common_prefix_rng_sha256'])
        self.assertEqual(a['intervention_cohort_ids_sha256'],b['intervention_cohort_ids_sha256'])

    def test_empty_intervention_cohort(self):
        r=run_delayed(seed=0,onset=9,followup=2,config_overrides=dict(maximum_age=6,maturity=2,fertility_probability_low=0.,fertility_probability_high=0.))
        self.assertEqual(r['intervention_cohort_size'],0)
        self.assertIsNone(r['right_minus_left'])
        self.assertTrue(all(a['intervention_cohort'] is None for a in r['arms']))

    def test_invalid(self):
        for kwargs in ({'onset':True},{'onset':0},{'followup':0},{'followup':25},{'seed':-1},
                       {'config_overrides':{'exit_enabled':True}},{'enabled_arms':(0,1)}):
            with self.assertRaises(ValueError):run_delayed(**kwargs)

    def test_retained(self):
        r=json.loads((Path(__file__).resolve().parents[1]/'validation/delayed_exit/report.json').read_text())
        self.assertEqual(evaluate(),r)
        self.assertEqual(len(r['cases']),72)
        for env in ('abundant','constrained'):
            for seed in (0,1):
                for onset in (1,5,9):
                    cases=[c for c in r['cases'] if (c['environment'],c['seed'],c['onset_tick'])==(env,seed,onset)]
                    self.assertEqual({tuple(c['initial_regimes']) for c in cases},set(permutations(REGIMES)))
        for c in r['cases']:
            self.assertEqual(c['intervention_cohort_size'],c['original_founders_at_intervention']+c['pre_intervention_entrants'])
            for a in c['arms']:
                if a['intervention_cohort']:
                    self.assertEqual(a['intervention_cohort']['initial_person_ticks'],c['intervention_cohort_size']*8)
                if not a['exit_enabled']:self.assertEqual(a['committed_person_moves'],0)
