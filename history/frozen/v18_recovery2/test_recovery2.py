import ast,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import recover2 as z
class Controls(unittest.TestCase):
    def test_no_reselection_call(self):
        tree=ast.parse(Path(z.__file__).read_text())
        self.assertFalse(any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('summarize','select_context','authorize') for n in ast.walk(tree)))
    def test_pinned_scope(self):
        s=z.scope();self.assertEqual(s['new_logical_branches'],56);self.assertEqual(s['total_physical_ticks'],5280)
        self.assertEqual(s['commitment_sha256'],'050bcfb0cbe5b9d248fdb7fa02dc43191595a2a06f5370825004acabef813d1d')
    def test_missing_inventory_not_equal_to_seal(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(z.inventory(Path(d)),dict(files={},links={}))
            self.assertNotEqual(z.inventory(Path(d)),z.load(z.HERE/'audit_sources/PREVIOUS_RESULT_SEAL.json'))
    def test_go_source_scope_guards(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'freeze.json';x=dict(z.scope(),sources=z.own_sources());h=z.q.digest(x);z.write(p,dict(x,recovery_hash=h))
            self.assertEqual(z.read_amendment(p,h)[1],h)
            with self.assertRaises(RuntimeError):z.read_amendment(p,'wrong')
            with patch.object(z,'own_sources',return_value={}):
                with self.assertRaises(RuntimeError):z.read_amendment(p,h)
            p.unlink();x['new_logical_branches']=57;h=z.q.digest(x);z.write(p,dict(x,recovery_hash=h))
            with self.assertRaises(RuntimeError):z.read_amendment(p,h)
if __name__=='__main__':unittest.main()
