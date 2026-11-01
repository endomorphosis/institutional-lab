"""Metadata-only discovery checks: no heldout cells or training are executed."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from institutional_lab import __version__
from institutional_lab.capabilities import catalog, format_catalog


class CapabilityTests(unittest.TestCase):
    def test_schema_ids_and_module_availability(self):
        value = catalog()
        self.assertEqual(value['schema'], 'institutional-lab/capabilities/v1')
        self.assertEqual(value['current_version'], __version__)
        self.assertEqual(value['execution'], 'metadata_only')
        ids = [f['id'] for f in value['features']]
        self.assertEqual(len(ids), len(set(ids)))
        bundles = {b['id'] for b in value['bundles']}
        for feature in value['features']:
            self.assertIn(feature['bundle'], bundles)
            for module in feature['modules']:
                self.assertIsNotNone(importlib.util.find_spec(module), module)

    def test_all_historical_releases_are_addressed(self):
        value = catalog()
        versions = {f['introduced_in'] for f in value['features'] + value['source_components']}
        self.assertEqual(versions, {'0.' + str(v) for v in range(1, 24)})

    def test_known_exclusions_are_not_sold_as_compatibility(self):
        value = catalog()
        rules = {r['id']: r for r in value['compatibility']}
        rule = rules['latest-excludes-conflict']
        self.assertEqual(rule['status'], 'incompatible')
        self.assertTrue({'conflict', 'resistance', 'social-genetics'} <= set(rule['features']))
        self.assertEqual(rules['latest-fixed-cooperation']['status'], 'incompatible')
        self.assertIn('mine-only', rules['native-scope']['reason'])
        self.assertIn('not whole-program', rules['evidence-layers']['reason'])
        self.assertIn('wheel is not', value['distribution_note'])

    def test_integrated_is_distinct_from_preserved_bounded_model(self):
        value = catalog()
        self.assertIn('integrated-society', {f['id'] for f in value['features']})
        rules = {r['id']: r for r in value['compatibility']}
        self.assertEqual(rules['integrated-scope']['status'], 'conditional_integration')
        self.assertIn('InstitutionalMechanismWorld', rules['latest-excludes-conflict']['reason'])

    def test_catalog_does_not_execute_model_or_touch_files(self):
        with patch('builtins.open', side_effect=AssertionError('unexpected file access')):
            value = catalog()
            rendered = format_catalog(value)
        self.assertIn('no simulation', rendered)
        self.assertIn('Compatibility boundaries', rendered)

    def test_empirical_demography_is_not_integrated_calibration(self):
        value = catalog()
        feature = next(row for row in value['features'] if row['id'] == 'empirical-demography')
        self.assertEqual(feature['introduced_in'], '0.20')
        self.assertEqual(feature['bundle'], 'empirical-components')
        self.assertIn('loses to persistence', feature['scope'])
        rule = next(row for row in value['compatibility'] if row['id'] == 'empirical-demography-not-society-coupling')
        self.assertEqual(rule['status'], 'unsupported_coupling')
        self.assertIn('integrated-society', rule['features'])
        self.assertIn('Historical defaults and exclusions remain unchanged', rule['reason'])
        self.assertIn('source data are not bundled', value['distribution_note'])

    def test_empirical_households_and_labor_keep_causal_boundaries(self):
        value = catalog()
        features = {row['id']: row for row in value['features']}
        self.assertEqual(features['empirical-household-income']['introduced_in'], '0.21')
        self.assertEqual(features['empirical-labor']['introduced_in'], '0.22')
        self.assertIn('static reweighting', features['empirical-household-income']['scope'])
        self.assertIn('Loses all five', features['empirical-labor']['scope'])
        rule = next(row for row in value['compatibility']
                    if row['id'] == 'empirical-components-not-causal-society')
        self.assertEqual(rule['status'], 'unsupported_coupling')
        self.assertIn('Causal whole-society validity remains false', rule['reason'])
        self.assertIn('CPS is not joined to ACS households or demographic age states', rule['reason'])
        self.assertIn('not new legacy-CLI subcommands', value['distribution_note'])

    def test_independent_catalog_results(self):
        value = catalog()
        value['features'][0]['modules'].clear()
        value['compatibility'][0]['status'] = 'compatible'
        self.assertTrue(catalog()['features'][0]['modules'])
        self.assertEqual(catalog()['compatibility'][0]['status'], 'incompatible')

    def test_cli_json_and_text(self):
        args = [sys.executable, '-m', 'institutional_lab.cli', 'capabilities']
        process = subprocess.run(args + ['--json'], capture_output=True, text=True, check=True, timeout=30)
        self.assertEqual(json.loads(process.stdout), catalog())
        process = subprocess.run(args, capture_output=True, text=True, check=True, timeout=30)
        self.assertEqual(process.stdout, format_catalog())

    def test_cli_output_and_invalid_options(self):
        args = [sys.executable, '-m', 'institutional_lab.cli', 'capabilities']
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'nested' / 'capabilities.json'
            process = subprocess.run(args + ['--json', '--output', str(target)], capture_output=True, text=True, check=True, timeout=30)
            self.assertEqual(process.stdout, '')
            self.assertEqual(json.loads(target.read_text()), catalog())
        process = subprocess.run(args + ['--horizon', '1'], capture_output=True, text=True, timeout=30)
        self.assertNotEqual(process.returncode, 0)
        self.assertIn('unrecognized arguments', process.stderr)


if __name__ == '__main__':
    unittest.main()
