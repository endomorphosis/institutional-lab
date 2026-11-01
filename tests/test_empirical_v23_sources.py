"""Read-only source verification, including adversarial local artifact changes."""
from contextlib import redirect_stdout, redirect_stderr
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]/'empirical'/'v23'
spec=importlib.util.spec_from_file_location('v23_ingest_check',ROOT/'ingest.py')
ingest=importlib.util.module_from_spec(spec);spec.loader.exec_module(ingest)


class V23SourcesTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/'data'
        shutil.copytree(ROOT,self.root)

    def snapshot(self):
        return {p.name:p.read_bytes() for p in self.root.iterdir() if p.is_file()}

    def rewrite_json(self,name,edit,rehash=False):
        path=self.root/name
        obj=json.loads(path.read_text());edit(obj)
        path.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
        if rehash:
            mp=self.root/'manifest.json';m=json.loads(mp.read_text())
            m['files'][name]=hashlib.sha256(path.read_bytes()).hexdigest()
            mp.write_text(json.dumps(m))

    def test_default_and_verify_read_only(self):
        before=self.snapshot()
        with redirect_stdout(io.StringIO()):
            for extra in [[],['--verify']]:
                result=ingest.main(['--data-root',str(self.root)]+extra)
                self.assertTrue(result['verified']);self.assertFalse(result['writes_performed'])
        self.assertEqual(before,self.snapshot())

    def test_tampered_source_profile_and_protocol_rejected_without_writes(self):
        for name in ['shed2024_table22_excerpt.json','capacity_profile.json','scenario_protocol.json']:
            path=self.root/name;original=path.read_bytes();path.write_bytes(original+b' ')
            before=self.snapshot()
            with self.assertRaisesRegex(ValueError,'hash mismatch'): ingest.verify(self.root)
            self.assertEqual(before,self.snapshot());path.write_bytes(original)

    def test_manifest_tampering_rejected(self):
        self.rewrite_json('manifest.json',lambda m:m['files'].__setitem__('ingest.py','0'*64))
        with self.assertRaisesRegex(ValueError,'hash mismatch'): ingest.verify(self.root)

    def test_manifest_unknown_path_and_invalid_digest(self):
        for name in ['../escape','/tmp/escape','unexpected.json']:
            original=(self.root/'manifest.json').read_bytes()
            self.rewrite_json('manifest.json',lambda m:m['files'].__setitem__(name,'0'*64))
            with self.assertRaisesRegex(ValueError,'exactly'): ingest.verify(self.root)
            (self.root/'manifest.json').write_bytes(original)
        self.rewrite_json('manifest.json',lambda m:m['files'].__setitem__('ingest.py',True))
        with self.assertRaisesRegex(ValueError,'digest'): ingest.verify(self.root)

    def test_source_and_manifest_symlink_escape(self):
        for name in ['manifest.json','shed2024_table22_excerpt.json']:
            path=self.root/name;data=path.read_bytes()
            outside=Path(self.temp.name)/name;outside.write_bytes(data)
            path.unlink();path.symlink_to(outside)
            with self.assertRaisesRegex(ValueError,'inside'): ingest.verify(self.root)
            path.unlink();path.write_bytes(data)

    def test_profile_altered_with_rehashed_manifest_still_fails_derivation(self):
        self.rewrite_json('capacity_profile.json',lambda p:p.__setitem__('units','fictional'),rehash=True)
        with self.assertRaisesRegex(ValueError,'derived profile bytes'): ingest.verify(self.root)

    def test_invalid_numeric_source_even_with_rehashed_manifest(self):
        source_original=(self.root/'shed2024_table22_excerpt.json').read_bytes()
        manifest_original=(self.root/'manifest.json').read_bytes()
        edits=[lambda p:p.__setitem__('year',True),
               lambda p:p.__setitem__('published_percent_sum',True),
               lambda p:p['bins'][0].__setitem__('published_percent',True),
               lambda p:p['bins'][0].__setitem__('published_percent',-1),
               lambda p:p['bins'][0].__setitem__('lower_usd',False),
               lambda p:p['bins'][0].__setitem__('upper_exclusive_usd',float('nan')),
               lambda p:p['same_page_aggregate_comparison'].__setitem__('published_percent',69.0)]
        for edit in edits:
            self.rewrite_json('shed2024_table22_excerpt.json',edit,rehash=True)
            with self.assertRaises(ValueError): ingest.verify(self.root)
            (self.root/'shed2024_table22_excerpt.json').write_bytes(source_original)
            (self.root/'manifest.json').write_bytes(manifest_original)

    def test_clipped_rounding_envelope_infeasible(self):
        def edit(p):
            for row,pct in zip(p['bins'],[100,2,0,0,0]): row['published_percent']=pct
            p['published_percent_sum']=102
        self.rewrite_json('shed2024_table22_excerpt.json',edit,rehash=True)
        with self.assertRaisesRegex(ValueError,'infeasible'): ingest.verify(self.root)

    def test_no_rebuild_flag(self):
        with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            ingest.main(['--rebuild'])


if __name__=='__main__': unittest.main()
