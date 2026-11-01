import copy
from fractions import Fraction as F
import json
import unittest

from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import (
    evaluate_scenario, scenario, run_frozen_suite, classify, FROZEN_CASES)


class ExitGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = load_capacity_profile()

    def test_frozen_cases_and_exact_witnesses(self):
        rows = [evaluate_scenario(self.profile, x) for x in FROZEN_CASES]
        self.assertEqual([x['classification'] for x in rows],
                         ['strict_restraint', 'strict_extraction', 'strict_extraction', 'strict_extraction'])
        self.assertEqual(rows[0]['incremental_departure_mass'], ['680', '695'])
        self.assertEqual(rows[0]['net_owner_loss_pv'], ['1360', '1390'])
        self.assertEqual(rows[2]['incremental_departure_mass'], ['100', '100'])
        self.assertEqual(rows[3]['net_owner_loss_pv'], ['340', '695/2'])
        for row in rows:
            for witness in row['exact_witnesses']:
                self.assertEqual(F(witness['loss']), F(witness['incremental_mass'])*F(witness['net_contribution']))
                self.assertEqual(F(witness['high_minus_low']), F(witness['gain'])-F(witness['loss']))

    def test_baseline_exits_are_not_discipline(self):
        row = evaluate_scenario(self.profile, scenario('both', cost=100))
        self.assertTrue(row['low_action_demands_exit'])
        self.assertTrue(row['high_action_demands_exit'])
        self.assertEqual(row['low_departure_mass'], row['high_departure_mass'])
        self.assertEqual(row['incremental_departure_mass'], ['0', '0'])
        self.assertEqual(row['classification'], 'strict_extraction')
        self.assertGreater(F(row['missing_joint_constraints_comparator']['incremental_departure_mass'][1]), 0)

    def test_no_advantage_including_equality(self):
        for cost in (700, 1000, 2000, 3000):
            row = evaluate_scenario(self.profile, scenario('neither', cost=cost))
            self.assertFalse(row['high_action_demands_exit'])
            self.assertEqual(row['incremental_departure_mass'], ['0', '0'])

    def test_zero_slots_and_blocked(self):
        for config in (scenario('zero', slots_b=0, slots_c=0), scenario('blocked', allowed=False)):
            row = evaluate_scenario(self.profile, config)
            self.assertEqual(row['high_departure_mass'], ['0', '0'])

    def test_joint_allocation_not_double_counted(self):
        row = evaluate_scenario(self.profile, scenario('joint', slots_b=400, slots_c=400))
        self.assertEqual(row['high_departure_mass'], ['680', '695'])
        self.assertNotEqual(row['high_departure_mass'], ['800', '800'])
        allocations = row['joint_destination_allocation_mass']['high']
        self.assertEqual(allocations['b'], ['400', '400'])
        self.assertEqual(allocations['c'], ['280', '295'])
        for i in range(2):
            self.assertEqual(F(allocations['b'][i])+F(allocations['c'][i]), F(row['high_departure_mass'][i]))

    def test_weak_tie_and_indeterminate(self):
        for gain, lower, upper, expected in (
                (1, 2, 3, 'strict_restraint'), (4, 2, 3, 'strict_extraction'),
                (2, 2, 3, 'weak_restraint'), (3, 2, 3, 'weak_extraction'),
                (2, 2, 2, 'tie'), (F(5,2), 2, 3, 'indeterminate')):
            self.assertEqual(classify(gain, lower, upper), expected)
        for args in ((1, 3, 2), (-1, 0, 2), (1, -1, 2)):
            with self.assertRaises(ValueError): classify(*args)

    def test_unknown_joint_does_not_establish_discipline(self):
        row = evaluate_scenario(self.profile, FROZEN_CASES[0])
        unknown = row['missing_joint_constraints_comparator']
        self.assertEqual(unknown['incremental_departure_mass'], ['0', '695'])
        self.assertEqual(unknown['classification'], 'indeterminate')

    def test_input_validation(self):
        for key, value in (('moving_cost_usd', -1), ('net_owner_pv_per_adult', True),
                           ('adult_equivalent_mass', 0), ('departure_allowed', 1),
                           ('outside_b_utility', 1600), ('origin_high_utility', 1300),
                           ('extraction_gain_pv', 1.5)):
            bad = scenario('bad'); bad[key] = value
            with self.assertRaises((ValueError, TypeError)):
                evaluate_scenario(self.profile, bad)
        bad = scenario('extra'); bad['extra'] = 2
        with self.assertRaises(ValueError): evaluate_scenario(self.profile, bad)

    def test_deterministic_nonmutating_serializable_grid(self):
        before = copy.deepcopy(self.profile)
        first = run_frozen_suite(self.profile)
        self.assertEqual(first, run_frozen_suite(self.profile))
        self.assertEqual(self.profile, before)
        self.assertEqual(len(first['sensitivity']), 80)
        self.assertEqual(len(first['cases']), 4)
        json.dumps(first, allow_nan=False)
        self.assertEqual(len(first['frozen_design_sha256']), 64)
        self.assertEqual(first['source_provenance']['mode'], 'supplied_profile_hypothetical_unverified')

    def test_default_verification_precedes_load(self):
        from unittest.mock import patch
        with patch('empirical.v23.ingest.verify', side_effect=ValueError('tampered manifest')) as verify:
            with patch('institutional_lab.empirical_exit_game.load_capacity_profile') as loader:
                with self.assertRaisesRegex(ValueError, 'tampered manifest'):
                    run_frozen_suite()
                verify.assert_called_once_with()
                loader.assert_not_called()
        row = run_frozen_suite()
        self.assertEqual(row['source_provenance']['mode'], 'verified_retained_source')
        self.assertTrue(row['source_provenance']['local_manifest_verification']['verified'])

    def test_capacity_monotonicity_and_net_value(self):
        prior = F(0)
        for slots in (0, 100, 500, 1000):
            row = evaluate_scenario(self.profile, scenario('slots', slots_b=slots, slots_c=0))
            lower = F(row['net_owner_loss_pv'][0])
            self.assertGreaterEqual(lower, prior); prior = lower
        row = evaluate_scenario(self.profile, scenario('zero_value', net_contribution=0))
        self.assertEqual(row['net_owner_loss_pv'], ['0', '0'])


class ExitGameOutputGuardTests(unittest.TestCase):
    def test_cli_rejects_protected_paths_without_changes(self):
        from pathlib import Path
        import subprocess
        import sys
        root = Path(__file__).resolve().parents[1]
        runner = root/'validation/empirical_exit/run_checks.py'
        protected = ('institutional_lab/empirical_exit_game.py',
                     'empirical/v23/capacity_profile.json', 'empirical/v23/manifest.json',
                     'empirical/v23/new_output.json', 'docs/v23/EXIT_DISCIPLINE_PROTOCOL.md',
                     'validation/empirical_exit/run_checks.py')
        for name in protected:
            path = root/name
            before = path.read_bytes() if path.exists() else None
            result = subprocess.run([sys.executable, str(runner), '--output', str(path)], capture_output=True)
            self.assertNotEqual(result.returncode, 0, name)
            self.assertEqual(path.read_bytes() if path.exists() else None, before)

    def test_runner_verification_failure_creates_no_output(self):
        from pathlib import Path
        from unittest.mock import patch
        import importlib.util
        import tempfile
        root = Path(__file__).resolve().parents[1]
        spec = importlib.util.spec_from_file_location('exit_runner_guard', root/'validation/empirical_exit/run_checks.py')
        runner = importlib.util.module_from_spec(spec); spec.loader.exec_module(runner)
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)/'not-created'/'result.json'
            with patch('sys.argv', ['run_checks.py', '--output', str(output)]):
                with patch('empirical.v23.ingest.verify', side_effect=ValueError('tampered manifest')):
                    with self.assertRaisesRegex(ValueError, 'tampered manifest'):
                        runner.main()
            self.assertFalse(output.exists())
            self.assertFalse(output.parent.exists())

    def test_symlink_and_existing_external_and_invalid_suffix_rejected(self):
        from pathlib import Path
        import importlib.util
        import tempfile
        root = Path(__file__).resolve().parents[1]
        spec = importlib.util.spec_from_file_location('exit_runner', root/'validation/empirical_exit/run_checks.py')
        runner = importlib.util.module_from_spec(spec); spec.loader.exec_module(runner)
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            target = temp/'source.json'; target.write_text('keep')
            symlink = temp/'alias.json'; symlink.symlink_to(root/'empirical/v23/capacity_profile.json')
            for path in (target, symlink, temp/'bad.py', temp):
                with self.assertRaises(ValueError): runner.safe_output_path(path)
            self.assertEqual(runner.safe_output_path(temp/'new.json'), temp/'new.json')
            self.assertEqual(target.read_text(), 'keep')
        self.assertEqual(runner.safe_output_path(root/'runs/empirical-exit.json'), root/'runs/empirical-exit.json')
        retained = root/'validation/empirical_exit/scenario_results.json'
        self.assertEqual(runner.safe_output_path(retained), retained)


if __name__ == '__main__':
    unittest.main()
