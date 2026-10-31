import gzip,json,tempfile,unittest
from pathlib import Path
import recover as q

class RecoveryControls(unittest.TestCase):
    def test_portable_relative_reference(self):
        import shutil,os
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)/'package';old=base/'original';new=base/'recovery';old.mkdir(parents=True);new.mkdir()
            (old/'x').write_text('sealed')
            q.relative_link(new/'evidence',old,is_directory=True)
            self.assertFalse(os.path.isabs(os.readlink(new/'evidence')))
            moved=Path(d)/'moved';shutil.copytree(base,moved,symlinks=True)
            shutil.rmtree(base)
            self.assertEqual((moved/'recovery/evidence/x').read_text(),'sealed')
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json';q.no_overwrite(p,dict(a=1))
            with self.assertRaises(FileExistsError):q.no_overwrite(p,dict(a=2))
            self.assertEqual(q.load(p),dict(a=1))
    def test_exact_rows_required(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a';b=Path(d)/'b';a.mkdir();b.mkdir()
            for folder in (a,b):
                with gzip.open(folder/'ticks.jsonl.gz','wt') as f:
                    for i in range(12):f.write(json.dumps(dict(tick=i,x=2))+'\n')
            self.assertTrue(q.compare_ticks(a,b)['equal'])
            with gzip.open(b/'ticks.jsonl.gz','wt') as f:
                for i in range(12):f.write(json.dumps(dict(tick=i,x=3 if i==11 else 2))+'\n')
            with self.assertRaisesRegex(RuntimeError,'differ'):q.compare_ticks(a,b)
    def test_short_prefix_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a';b=Path(d)/'b';a.mkdir();b.mkdir()
            for folder,n in ((a,12),(b,11)):
                with gzip.open(folder/'ticks.jsonl.gz','wt') as f:
                    for i in range(n):f.write(json.dumps(dict(tick=i))+'\n')
            with self.assertRaises(RuntimeError):q.compare_ticks(a,b)
    def test_wrong_go_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'freeze.json';x=dict(a=1);x['recovery_hash']=q.digest(x);q.no_overwrite(p,x)
            with self.assertRaisesRegex(RuntimeError,'GO'):q.read_amendment(p,'wrong')
    def test_amendment_source_and_budget_guards(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'freeze.json'
            x=dict(sources=q.own_sources(),original_freeze=q.ORIGINAL_GO,interrupted=q.INTERRUPTED,new_logical_branches=260,logical_branches=432,logical_branch_ticks=5184,original_warmup_ticks=24,supplementary_warmup_replay_ticks=24,supplementary_branch_replay_ticks=12,total_physical_ticks=5244,runtime=dict(python=q.sys.version,platform=q.platform.platform()))
            h=q.digest(x);q.no_overwrite(p,dict(x,recovery_hash=h))
            self.assertEqual(q.read_amendment(p,h)[1],h)
            with patch.object(q,'own_sources',return_value={}):
                with self.assertRaisesRegex(RuntimeError,'drift'):q.read_amendment(p,h)
            p.unlink();x['total_physical_ticks']=5220;h=q.digest(x);q.no_overwrite(p,dict(x,recovery_hash=h))
            with self.assertRaisesRegex(RuntimeError,'scope'):q.read_amendment(p,h)
    def test_seed_zero_factory_replay(self):
        # No main-context transition. Same factory preserves alias semantics.
        with tempfile.TemporaryDirectory() as d:
            worlds=[]
            for name in ('a','b'):
                w,initial=q.r.initial_world(0);worlds.append(w)
                q.r.trajectory(w,Path(d)/name,dict(seed=0,development=True),lambda t:[dict(rebate=0,divert=False) for _ in range(3)])
            self.assertTrue(q.compare_ticks(Path(d)/'a',Path(d)/'b')['equal'])
            self.assertEqual(q.state_hash(worlds[0]),q.state_hash(worlds[1]))
            self.assertEqual(q.load(Path(d)/'a/endpoint_state.json.gz'),q.load(Path(d)/'b/endpoint_state.json.gz'))
if __name__=='__main__':unittest.main()
