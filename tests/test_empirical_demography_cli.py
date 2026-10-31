"""Offline CLI contracts; no new fit, study or historical assay is executed."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from institutional_lab import __version__
from institutional_lab.empirical_demography import DemographyProfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'empirical/v20'


def fixture_profile(year=2024):
    population = {sex: [0.] * 101 for sex in ('male', 'female')}
    population['female'][25] = 1000.
    return DemographyProfile(population, {sex: [0.] * 100 + [1.] for sex in population},
                             {sex: 2. for sex in population}, (0., 0., 0., .1, 0., 0., 0., 0.), year=year)


class EmpiricalDemographyCliTests(unittest.TestCase):
    def cli(self, *args, cwd=ROOT):
        env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONDONTWRITEBYTECODE='1')
        return subprocess.run([sys.executable, *(['-O'] if sys.flags.optimize else []), '-m', 'institutional_lab.cli',
                               'empirical-demography', *map(str, args)],
                              cwd=cwd, env=env, capture_output=True, text=True, timeout=30)

    def successful(self, *args, **kwargs):
        result = self.cli(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        return json.loads(result.stdout)

    def rejected(self, *args, **kwargs):
        result = self.cli(*args, **kwargs)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertNotIn('Traceback', result.stderr)
        return result.stderr

    def test_default_is_sourced_table_projection_not_fitted(self):
        report = self.successful()
        self.assertEqual(report['schema'], 'institutional-lab/empirical-demography-projection/v1')
        self.assertEqual(report['software_version'], __version__)
        self.assertEqual(report['start_date'], '2024-07-01')
        self.assertEqual(report['steps_per_year'], 12)
        self.assertEqual(report['months'], 12)
        self.assertIsNone(report['applied_fertility_parameters'])
        self.assertEqual(report['initial_population'], 340110988.)
        self.assertAlmostEqual(report['births'], 3621347.067371, places=5)
        self.assertLess(abs(report['stock_balance_residual']), 1e-5)
        self.assertEqual(report['verification']['source_status'], 'original_bytes_verified_against_manifest')
        self.assertTrue(report['evidence']['calculated'])
        self.assertIn('not a validated human society ABM', ' '.join(report['limits']))

    def test_explicit_fitted_profile_and_provenance(self):
        report = self.successful('--profile', DATA / 'fitted_profile.json', '--months', 1)
        fitted = json.loads((DATA / 'fitted_profile.json').read_text())
        self.assertEqual(report['applied_fertility_parameters'], fitted['fertility_parameters'])
        self.assertEqual(report['profile_payload_sha256'], fitted['payload_sha256'])
        calibration = report['provenance']['fertility_calibration']
        self.assertEqual(calibration['train_year'], 2024)
        self.assertIn('Retrospective', calibration['assessment'])
        self.assertEqual(report['verification']['source_status'], 'source_asserted_not_reverified')
        self.assertEqual(report['verification']['payload_integrity'], 'checksum_verified')
        self.assertEqual(report['evidence']['observed'], [])

    def test_profile_and_report_outputs_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            exported = Path(tmp) / 'profiles/input.json'
            target = Path(tmp) / 'reports/projection.json'
            result = self.cli('--profile', DATA, '--months', 1,
                              '--profile-output', exported, '--output', target)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, '')
            first = json.loads(target.read_text())
            profile = json.loads(exported.read_text())
            replay = self.successful('--profile', exported, '--months', 1, cwd=tmp)
            self.assertEqual(first['profile_payload_sha256'], profile['payload_sha256'])
            self.assertEqual(replay['profile_payload_sha256'], profile['payload_sha256'])
            for key in ('births', 'deaths', 'final_population', 'monthly_history', 'provenance'):
                self.assertEqual(first[key], replay[key])
            self.assertEqual(replay['verification']['source_status'], 'source_asserted_not_reverified')

    def test_portable_json_without_empirical_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'supplied.json'
            path.write_text(json.dumps(fixture_profile(year=2030).to_dict()))
            report = self.successful('--profile', path, '--year', 2030, '--steps-per-year', 24, cwd=tmp)
            self.assertEqual(report['start_date'], '2030-07-01')
            self.assertEqual(report['steps_per_year'], 24)
            self.assertAlmostEqual(report['births'], 100.)
            self.assertEqual(report['verification']['source_status'], 'supplied_unverified')
            self.assertIn('must match', self.rejected('--profile', path, '--year', 2024, cwd=tmp))

    def test_zero_month_initialization_at_all_resolutions(self):
        for steps in (12, 24, 48, 96):
            with self.subTest(steps=steps):
                report = self.successful('--months', 0, '--steps-per-year', steps)
                self.assertEqual(report['births'], 0.)
                self.assertEqual(report['monthly_history'], [])
                self.assertEqual(report['initial_population'], report['final_population'])

    def test_missing_input_has_actionable_wheel_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            error = self.rejected(cwd=tmp)
            self.assertIn('supply --profile', error)
            self.assertIn('not bundled in the wheel', error)

    def test_bad_duration_resolution_and_year_do_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'new/report.json'
            exported = Path(tmp) / 'new/profile.json'
            for option, value in (('--months', -1), ('--months', 1201), ('--months', 'true'),
                                  ('--steps-per-year', 13), ('--year', 1800), ('--year', 2300),
                                  ('--year', 2023), ('--year', 2025)):
                with self.subTest(option=option, value=value):
                    self.rejected(option, value, '--output', out, '--profile-output', exported)
                    self.assertFalse(out.parent.exists())

    def test_bad_json_and_tampered_payload_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'profile.json'
            data = fixture_profile().to_dict()
            data['population']['female'][25] += 1
            for contents in ('invalid-json', '[]', '{}', json.dumps(data)):
                with self.subTest(contents=contents[:30]):
                    path.write_text(contents)
                    self.rejected('--profile', path)
            del data['payload_sha256']
            path.write_text(json.dumps(data))
            report = self.successful('--profile', path, '--months', 0)
            self.assertEqual(report['verification']['payload_integrity'], 'unsealed')

    def test_output_collision_and_source_clobber_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'profile.json'
            original = json.dumps(fixture_profile().to_dict())
            path.write_text(original)
            for flag in ('--output', '--profile-output'):
                self.assertIn('must not overwrite', self.rejected('--profile', path, flag, path))
                self.assertEqual(path.read_text(), original)
            target = Path(tmp) / 'out.json'
            self.assertIn('different files', self.rejected('--output', target, '--profile-output', target))
            self.assertFalse(target.exists())
            for flag in ('--output', '--profile-output'):
                self.assertIn('outside the source-data directory',
                              self.rejected('--profile', DATA, flag, DATA / 'fertility_rates.csv'))

    def test_output_failure_is_reported_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.rejected('--months', 0, '--output', tmp)

    def test_supplied_continuous_parameters_drive_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'profile.json'
            data = fixture_profile().to_dict()
            del data['payload_sha256']
            data['fertility_parameters'] = dict(log_scale=math.log(200), linear=0., quadratic=0.)
            path.write_text(json.dumps(data))
            report = self.successful('--profile', path)
            self.assertAlmostEqual(report['births'], 200.)
            self.assertEqual(report['verification']['source_status'], 'supplied_unverified')

    def test_help_names_distinct_component_and_profile_dependency(self):
        result = self.cli('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Fitted JSON is opt-in', result.stdout)
        self.assertIn('Numerical resolution, not empirical uncertainty', result.stdout)


if __name__ == '__main__':
    unittest.main()
