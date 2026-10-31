import json
import subprocess
import sys
import unittest


class SocialGeneticsCLITests(unittest.TestCase):
    def call(self, *args):
        return subprocess.run([sys.executable, '-m', 'institutional_lab.cli',
                               'social-genetics', *args], capture_output=True, text=True)

    def test_smoke(self):
        result = self.call('--horizon', '3', '--trace', '--seed', '97')
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value['ledger']['balance'], 0)
        self.assertTrue(value['config']['social_genetics_enabled'])
        self.assertEqual(len(value['trace']), 3)

    def test_disabled(self):
        result = self.call('--horizon', '2', '--disable-social-genetics')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(json.loads(result.stdout)['config']['social_genetics_enabled'])

    def test_channels_and_assortment(self):
        for channel, assortment in [('off', 'marker'), ('individual', 'kin'), ('state', 'tag'), ('both', 'marker')]:
            with self.subTest(channel=channel, assortment=assortment):
                result = self.call('--horizon', '2', '--expression', channel,
                                   '--assortment', assortment, '--linkage', 'unlinked')
                self.assertEqual(result.returncode, 0, result.stderr)
                value = json.loads(result.stdout)
                self.assertEqual(value['config']['social_expression'], channel)
                self.assertEqual(value['config']['social_assortment'], assortment)
                self.assertEqual(value['ledger']['balance'], 0)

    def test_invalid(self):
        for args in [('--seed', '-1'), ('--horizon', '0'), ('--expression', 'invalid'),
                     ('--assortment', 'ethnic_gene'), ('--linkage', 'invalid')]:
            with self.subTest(args=args):
                self.assertNotEqual(self.call(*args).returncode, 0)
