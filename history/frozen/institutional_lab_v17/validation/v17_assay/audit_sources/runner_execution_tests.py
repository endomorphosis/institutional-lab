"""Synthetic metadata/process-fault tests; no world initialization or transitions."""
import sys,os,json,tempfile,unittest,fcntl,multiprocessing
from pathlib import Path
from unittest.mock import patch
ROOT=next(candidate for parent in Path(__file__).resolve().parents for candidate in (parent,parent/'institutional_lab_v17') if (candidate/'institutional_lab/__init__.py').is_file() and (candidate/'validation/v17_mechanisms/common_fixture.py').is_file());sys.path.insert(0,str(ROOT))
from validation.v17_assay import execution as e

def die_locked(path):
 with open(path,'a') as f:fcntl.flock(f,fcntl.LOCK_EX);os._exit(17)
class ExecutionTests(unittest.TestCase):
 def root(self):
  temp=tempfile.TemporaryDirectory(prefix='v17_synthetic_execution_');self.addCleanup(temp.cleanup);root=Path(temp.name);(root/'admissions').mkdir();(root/'workers').mkdir();return root
 def test_unique_atomic_publication_and_no_overwrite(self):
  root=self.root();p=root/'marker.json';self.assertTrue(e.atomic_publish(p,{'x':1}));self.assertFalse(e.atomic_publish(p,{'x':2}));self.assertEqual(json.loads(p.read_text()),{'x':1});self.assertFalse(list(root.glob('*.tmp.*')))
 def test_exact_registry_budget(self):
  rows=e.registry();self.assertEqual(len(rows),962);self.assertEqual(sum(x['ticks'] for x in rows.values() if x['kind']=='warmup'),24);self.assertEqual(sum(x['ticks'] for x in rows.values() if x['kind']!='warmup'),15840)
 def test_duplicate_offmatrix_and_stop_admission(self):
  root=self.root()
  with patch.object(e,'MANIFEST',{'sources':{}}),patch.object(e,'SUPERVISOR_PID',os.getpid()),patch.object(e.runner,'sources',return_value={}):
   self.assertTrue(e.admit(root,'warmup/s17001'))
   with self.assertRaisesRegex(RuntimeError,'duplicate'):e.admit(root,'warmup/s17001')
   with self.assertRaisesRegex(RuntimeError,'off-matrix'):e.admit(root,'warmup/s17003')
   e.stop(root,'synthetic failure');self.assertFalse(e.admit(root,'warmup/s17002'));self.assertEqual(len(list((root/'admissions').glob('*.json'))),1)
 def test_orphan_admission_rejected(self):
  root=self.root()
  with patch.object(e,'MANIFEST',{'sources':{}}),patch.object(e,'SUPERVISOR_PID',12345),patch.object(e.os,'getpid',return_value=23456),patch.object(e.os,'getppid',return_value=1),patch.object(e.runner,'sources',return_value={}):
   with self.assertRaisesRegex(RuntimeError,'supervisor died'):e.admit(root,'warmup/s17001')
  self.assertEqual(list((root/'admissions').glob('*.json')),[])
 def test_partial_launch_failure_stops_and_joins(self):
  root=self.root();created=[]
  class Process:
   def __init__(self,**kwargs):self.index=len(created);self.joined=False;created.append(self)
   def start(self):
    if self.index==1:raise RuntimeError('synthetic start failure')
   def join(self):self.joined=True
  class Context:pass
  context=Context();context.Process=Process
  with patch.object(e.multiprocessing,'get_context',return_value=context):
   with self.assertRaisesRegex(RuntimeError,'synthetic start failure'):e.run_stage('planning',[],root,2)
  self.assertTrue(created[0].joined);self.assertTrue((root/'STOP.json').is_file())
 def test_dead_worker_releases_flock(self):
  root=self.root();path=root/'admission.lock';p=multiprocessing.get_context('fork').Process(target=die_locked,args=(str(path),));p.start();p.join(10);self.assertEqual(p.exitcode,17)
  with path.open('a') as f:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN)

if __name__=='__main__':unittest.main()
