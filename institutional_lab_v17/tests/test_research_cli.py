"""Public CLI checks for independent v0.3 models."""
import json
import subprocess
import sys
import unittest

class ResearchCLITests(unittest.TestCase):
    def call(self, *args):
        return subprocess.run([sys.executable, '-m', 'institutional_lab.cli', *args],
                              capture_output=True, text=True)

    def test_accountability(self):
        result = self.call('accountability')
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(sum(value['counts'].values()), len(value['grid']))

    def test_tags(self):
        result = self.call('tags', '--ticks', '3', '--seed', '2')
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value['ticks'], 3)
        self.assertEqual(value['tail'], 3)

    def test_fairness(self):
        result = self.call('fairness', '--replicates', '2', '--population', '10', '--max-steps', '100')
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value['replicates_per_condition'], 2)
        self.assertEqual(len(value['scenarios']), 3)

    def test_resource_stress(self):
        result = self.call('stress', '--environment', 'scarce', '--seed', '2', '--horizon', '3', '--trace')
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value['config']['environment'], 'scarce')
        self.assertEqual(value['ledger']['balance'], 0)
        self.assertEqual(len(value['trace']), 3)

    def test_invalid_stress_horizon(self):
        result = self.call('stress', '--horizon', '0')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('horizon >= 1', result.stderr)

    def test_invalid_ticks(self):
        self.assertNotEqual(self.call('tags', '--ticks', '0').returncode, 0)

    def test_invalid_fairness_population(self):
        result = self.call('fairness', '--population', '1')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('population >= 4', result.stderr)

if __name__ == '__main__':
    unittest.main()
