"""Metadata-only admission guards; no new scientific freeze or world construction."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from validation.v18_assay import runner as v18
from validation.v16_headroom import runner as v16

class StudyExposureGuards(unittest.TestCase):
    def test_missing_domain_refused_before_outputs_or_worlds(self):
        with tempfile.TemporaryDirectory() as d, patch.object(v18, 'initial_world') as world:
            target=Path(d)/'new/freeze.json'
            with self.assertRaisesRegex(RuntimeError,'explicit new RNG domain'):
                v18.freeze(target)
            world.assert_not_called()
            self.assertFalse(target.parent.exists())

    def test_legacy_domain_refused_before_outputs_or_worlds(self):
        with tempfile.TemporaryDirectory() as d, patch.object(v18, 'initial_world') as world:
            target=Path(d)/'new/freeze.json'
            with self.assertRaisesRegex(RuntimeError,'already exposed'):
                v18.freeze(target,rng_domain=v18.LEGACY_RNG_DOMAIN)
            world.assert_not_called()
            self.assertFalse(target.parent.exists())

    def test_new_declared_domain_metadata_only(self):
        with tempfile.TemporaryDirectory() as d, patch.object(v18,'initial_world') as world:
            metadata=v18.new_domain_metadata('test-only-continuation-domain',record_roots=[Path(d)])
            self.assertEqual(metadata['rng_domain'],'test-only-continuation-domain')
            self.assertIn('reused historical',metadata['rng_scope'])
            self.assertEqual(list(Path(d).iterdir()),[])
            world.assert_not_called()

    def test_previously_recorded_domain_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'admission.json').write_text(json.dumps({'rng_domain':'test-domain'}))
            with self.assertRaisesRegex(RuntimeError,'already declared'):
                v18.new_domain_metadata('test-domain',record_roots=[root])

    def test_unlabelled_prior_rng_map_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            prior={'rng':{'old':{'planning':v18.seeds(v18.design.SEEDS[0],'planning','test-domain')}}}
            (root/'freeze.json').write_text(json.dumps(prior))
            with self.assertRaisesRegex(RuntimeError,'seed map already present'):
                v18.new_domain_metadata('test-domain',record_roots=[root])

    def test_legacy_manifest_rejected_by_active_reader(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'freeze.json';record={'schema':'v18-bounded-matrix-v1','sources':{}}
            expected=v18.digest(record);path.write_text(json.dumps(dict(record,freeze_hash=expected)))
            with self.assertRaisesRegex(RuntimeError,'legacy freeze is reference-only'):
                v18.read_freeze(path,expected)

    def test_retired_v16_matrix_refused_before_worlds(self):
        with tempfile.TemporaryDirectory() as d, patch.object(v16,'make_world') as world:
            target=Path(d)/'new/freeze.json'
            with self.assertRaisesRegex(RuntimeError,'retired v16 seeds'):
                v16.freeze(target)
            world.assert_not_called()
            self.assertFalse(target.parent.exists())

    def test_rng_domain_changes_actual_streams(self):
        a=v18.seeds(17001,'planning','declared-test-a')
        b=v18.seeds(17001,'planning','declared-test-b')
        self.assertFalse(set(a.values()) & set(b.values()))
        self.assertEqual(a,v18.seeds(17001,'planning','declared-test-a'))

if __name__=='__main__':unittest.main()
