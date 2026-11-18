import json
from pathlib import Path
import unittest
from institutional_lab.exit_randomization_assay import evaluate


class RandomizationAssayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=json.loads(Path('validation/exit_randomization/report.json').read_text())

    def test_full_reproduction(self):self.assertEqual(evaluate(),self.report)

    def test_original_continuous_results_unchanged(self):
        old=json.loads(Path('validation/paired_exit_cohort/report.json').read_text())
        for case,pair in zip(self.report['cases'],old['pairs']):
            self.assertEqual((case['environment'],case['seed']),(pair['environment'],pair['seed']))
            continuous=case['protocols']['continuous']
            for key in ('common_pre_intervention_initial_state_sha256','common_initial_rng_sha256','right_minus_left','first_closing_rng_divergence_by_stream'):
                self.assertEqual(continuous[key],pair[key])
            for arm,prior in zip(continuous['arms'],pair['arms']):
                for key,value in arm.items():self.assertEqual(value,prior[key])

    def test_trace_coverage_and_differences(self):
        self.assertEqual(len(self.report['cases']),8)
        for c in self.report['cases']:
            continuous,keyed=[c['protocols'][p] for p in ('continuous','tick_stream_keyed')]
            self.assertEqual(continuous['common_initial_rng_sha256'],keyed['common_initial_rng_sha256'])
            self.assertEqual([r['tick'] for r in keyed['randomization_trace']],list(range(1,13)))
            self.assertTrue(all(len(r['stream_seed_sha256'])==10 for r in keyed['randomization_trace']))
            for field in ('surviving_initial_people','initial_cohort_meals'):
                self.assertEqual(c['keyed_minus_continuous_exit_effect'][field],keyed['right_minus_left'][field]-continuous['right_minus_left'][field])
