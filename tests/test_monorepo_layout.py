"""Portable current-package boundaries; no historical scientific execution."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]

class MonorepoLayoutTests(unittest.TestCase):
    def test_current_import_identity(self):
        env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONDONTWRITEBYTECODE='1')
        result = subprocess.check_output(
            [sys.executable, '-B', '-c',
             'import institutional_lab; print(institutional_lab.__file__)'],
            cwd=ROOT, env=env, text=True)
        self.assertEqual(Path(result.strip()).resolve(), ROOT/'institutional_lab/__init__.py')

    def test_frozen_v14_fixture_identity(self):
        source = ROOT/'history/frozen/institutional_lab_v14/institutional_lab/circular_recruitment.py'
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                         'f42790ae5de5bf911960261375eb9e320f38c6a8882bf98ae488204ae4a5dad7')

    def test_no_current_assay_execution_attestations(self):
        for name in ('v16_headroom', 'v17_assay', 'v18_assay'):
            root = ROOT/'validation'/name
            self.assertFalse((root/'freeze.json').exists())
            self.assertFalse(list(root.glob('consumed*.json')))
            self.assertFalse((root/'results').exists())

    def test_committed_v18_inputs_match_frozen(self):
        active = ROOT/'validation/v18_assay/inputs'
        files = sorted(active.glob('*.json'))
        self.assertEqual(len(files), 6)
        for path in files:
            frozen = ROOT/'history/frozen/institutional_lab_v18'/path.relative_to(ROOT)
            self.assertEqual(path.read_bytes(), frozen.read_bytes())

    def test_legacy_freeze_needs_explicit_evidence_inputs(self):
        from validation.v17_assay.runner import snapshot_evidence
        with self.assertRaisesRegex(RuntimeError, 'explicit audit_directory'):
            snapshot_evidence()

    def test_source_baselines_resolve_without_external_siblings(self):
        from validation.v16_headroom.runner import sources
        from validation.v17_assay.runner import source_files
        self.assertTrue(sources())
        self.assertTrue(all(p.is_file() for p in source_files()))

if __name__ == '__main__':
    unittest.main()
