"""Static configuration compatibility, not a claim of running the full trainer."""
import configparser
import hashlib
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class NativeConfigurationTests(unittest.TestCase):
    def test_exact_historical_configuration_bytes(self):
        hashes = {
            'default.ini': '7f493977f49f2537a59c18c2a283f062e5d6063d9e130c2d15f6be075cda1084',
            'institutional.ini': '984987a2a8c39151420d73fc204d2a76ee6655f206a950fa5a4af63c5844b8e5',
        }
        for filename, digest in hashes.items():
            data = (ROOT / 'native/config' / filename).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, filename)

    def test_vendor_manifest_and_license_notices(self):
        entries = (ROOT / 'native/vendor-sha256.txt').read_text().splitlines()
        self.assertEqual(len(entries), 4)
        for entry in entries:
            digest, historical_path = entry.split()
            self.assertTrue(historical_path.startswith('institutional_lab/native/vendor/'))
            relative = historical_path.removeprefix('institutional_lab/')
            self.assertEqual(hashlib.sha256((ROOT / relative).read_bytes()).hexdigest(), digest)
        for vendor in ('pufferlib', 'raylib'):
            notice = (ROOT / 'native/vendor' / vendor / 'LICENSE').read_text()
            self.assertIn('Copyright', notice)
            self.assertGreater(len(notice), 500)

    def test_merged_config_targets_current_native_environment(self):
        config = configparser.ConfigParser(interpolation=None)
        loaded = config.read([ROOT / 'native/config/default.ini', ROOT / 'native/config/institutional.ini'])
        self.assertEqual(len(loaded), 2)
        self.assertEqual(config['base']['env_name'], 'institutional')
        self.assertEqual(config.getint('base', 'reset_every_horizon'), 1)
        header = (ROOT / 'native/institutional.h').read_text()
        agents = int(re.search(r'^#define AGENTS (\d+)$', header, re.M)[1])
        self.assertEqual(agents, 2)
        self.assertIn('env->num_agents = AGENTS;', header)
        # Default [env].num_agents is not this environment's source of truth:
        # puf_init ignores kwargs and fixes AGENTS. Rollout slots must divide it.
        self.assertIn('(void)kwargs;', header)
        total = config.getint('vec', 'total_agents')
        self.assertEqual(total, 128)
        self.assertEqual(total % agents, 0)
        self.assertGreater(config.getint('policy', 'hidden_size'), 0)
        self.assertGreater(config.getint('policy', 'num_layers'), 0)
        self.assertEqual(config.getint('train', 'total_timesteps'), 100000)
        backend = (ROOT / 'native/check_backend.sh').read_text()
        self.assertIn('PUFFER_ENV_NAME="institutional"', backend)

    def test_documented_upstream_config_copy_path_exists(self):
        readme = (ROOT / 'native/README.md').read_text()
        paths = re.findall(r'`(config/[^`]+\.ini)`', readme)
        self.assertEqual(set(paths), {'config/default.ini', 'config/institutional.ini'})
        for path in paths:
            config = configparser.ConfigParser(interpolation=None)
            config.read(ROOT / 'native' / path)
            self.assertIn('base', config)
            self.assertIn('train', config)


if __name__ == '__main__':
    unittest.main()
