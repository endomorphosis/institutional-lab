import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from empirical.v21.pums.verify import verify_source_artifacts
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'empirical/v21'

class PumsSourceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)/'v21'
        shutil.copytree(DATA,self.root,ignore=shutil.ignore_patterns('__pycache__'))
        self.pums=self.root/'pums'
    def tearDown(self):self.tmp.cleanup()
    def manifest(self):return json.loads((self.pums/'pums_manifest.json').read_text())
    def save_manifest(self,data):
        (self.pums/'pums_manifest.json').write_text(json.dumps(data))
    def test_nominal_controls_and_limits(self):
        r=verify_source_artifacts(self.root)
        self.assertEqual(r['full_joint_cells'],640)
        self.assertEqual(r['household_count'],132737145)
        self.assertEqual(r['resident_slots'],325953443)
        self.assertEqual(r['person_weighted_control'],331722429)
        self.assertEqual(r['cross_weight_residual_slots_minus_persons'],-5768986)
        self.assertFalse(r['raw_reextraction_performed'])
        self.assertFalse(r['government_signature_verified'])
    def test_derivative_tamper_rejected(self):
        p=self.pums/'acs2024_pums_household_size.json'
        p.write_text(p.read_text()+' ')
        with self.assertRaises(ValueError):verify_source_artifacts(self.root)
    def test_manifest_escape_rejected(self):
        m=self.manifest();m['retained_artifacts']['../escape']={'bytes':1,'sha256':'0'*64}
        self.save_manifest(m)
        with self.assertRaises(ValueError):verify_source_artifacts(self.root)
    def test_boolean_schema_rejected(self):
        m=self.manifest();m['schema_version']=True;self.save_manifest(m)
        with self.assertRaises(ValueError):verify_source_artifacts(self.root)
    def test_boolean_byte_metadata_rejected(self):
        m=self.manifest();m['retained_artifacts']['verify.py']['bytes']=True;self.save_manifest(m)
        with self.assertRaises(ValueError):verify_source_artifacts(self.root)
    def test_linked_raw_symlink_escape_rejected(self):
        m=self.manifest();name=next(iter(m['acs_summary_inputs'].values()))['retained_filename']
        p=self.root/'raw'/name;outside=Path(self.tmp.name)/'outside.dat';shutil.copy2(p,outside)
        p.unlink();p.symlink_to(outside)
        with self.assertRaises(ValueError):verify_source_artifacts(self.root)
    def test_python_optimized_verification_enabled(self):
        process=subprocess.run([sys.executable,'-O',str(self.pums/'verify.py'),str(self.root)],capture_output=True,text=True)
        self.assertEqual(process.returncode,0,process.stderr)
        self.assertEqual(json.loads(process.stdout)['status'],'verified_local_snapshot')
    def test_oldest_supported_python_syntax(self):
        import ast
        for name in ('verify.py','extract_household_size.py'):
            text=(self.pums/name).read_text()
            ast.parse(text,feature_version=(3,10))
            self.assertNotIn('hashlib.file_digest',text)

if __name__=='__main__':unittest.main()
