import json
import subprocess
import sys
import unittest


class ResistanceCLITests(unittest.TestCase):
    def call(self, *args):
        return subprocess.run([sys.executable, '-m', 'institutional_lab.cli',
                               'resistance', *args], capture_output=True, text=True)

    def test_smoke(self):
        result = self.call('--horizon', '3', '--trace', '--seed', '71')
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value['ledger']['balance'], 0)
        self.assertTrue(value['config']['resistance_enabled'])
        self.assertEqual(len(value['trace']), 3)

    def test_disabled(self):
        result = self.call('--horizon', '2', '--disable-resistance')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(json.loads(result.stdout)['config']['resistance_enabled'])

    def test_environments(self):
        for environment in ('abundant', 'constrained', 'scarce'):
            with self.subTest(environment=environment):
                result = self.call('--horizon', '2', '--environment', environment)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)['ledger']['balance'], 0)

    def test_invalid(self):
        for arguments in (('--horizon', '0'), ('--seed', '-1'),
                          ('--environment', 'other')):
            with self.subTest(arguments=arguments):
                self.assertNotEqual(self.call(*arguments).returncode, 0)
