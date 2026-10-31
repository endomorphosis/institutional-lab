import json,tempfile,unittest,multiprocessing as mp,os
from pathlib import Path
from threading import Event
from validation.v15_execution import dispatch as d
def die_locked(path):
    with d.admission_lock(path):os._exit(7)

class Tests(unittest.TestCase):
    def test_dead_worker_releases_admission_lock(self):
        with tempfile.TemporaryDirectory() as directory:
            path=str(Path(directory)/'lock');p=mp.get_context('spawn').Process(target=die_locked,args=(path,));p.start();p.join(10)
            self.assertFalse(p.is_alive());self.assertEqual(p.exitcode,7)
            with d.admission_lock(path):pass
    def test_dead_original_does_not_leave_infinite_pending(self):
        with tempfile.TemporaryDirectory() as directory:
            dest=Path(directory)/'results';dest.mkdir();support=Path(directory)/'support';support.mkdir()
            (dest/'0').mkdir();(dest/'0'/'attempt.json').write_text('{}')
            d.publish_stop(support,'synthetic_failure',{})
            (support/'original_session_status.json').write_text(json.dumps({'session':52381,'alive':False,'exit_code':1}))
            d.quarantine_diagnostics({'cells':[{'cell':{'id':str(i)}} for i in range(160)]},dest,support)
            result=json.loads((support/'quarantined_diagnostics.json').read_text());self.assertTrue(result['affected'][0]['original_session_terminated'])

    def test_disjoint_partition(self):
        p=d.assignments();self.assertEqual(len(p),3);self.assertEqual(sorted(sum(p,[])),list(range(32,160)));self.assertEqual(len(set(sum(p,[]))),128)
    def test_stop_blocks_new_admission(self):
        with tempfile.TemporaryDirectory() as directory:
            event=Event();self.assertTrue(d.may_admit(directory,event));d.publish_stop(directory,'synthetic_failure',{});self.assertFalse(d.may_admit(directory,event))
            d.publish_stop(directory,'later',{});self.assertEqual(json.loads((Path(directory)/'STOP_ADMISSIONS.json').read_text())['kind'],'synthetic_failure')
    def test_original_barrier_does_not_touch_admitted(self):
        with tempfile.TemporaryDirectory() as directory:
            dest=Path(directory)/'results';dest.mkdir();evidence=Path(directory)/'evidence';evidence.mkdir()
            cells={'cells':[{'cell':{'id':str(i)}} for i in range(160)]};(dest/'0').mkdir();(dest/'0'/'attempt.json').write_text('{}')
            record=d.stop_original_admissions(cells,dest,evidence)
            self.assertEqual(record['index'],1);self.assertTrue((dest/'1').is_file());self.assertTrue((dest/'0'/'attempt.json').is_file())
            self.assertEqual(d.stop_original_admissions(cells,dest,evidence),record)
if __name__=='__main__':unittest.main()
