"""Local mocked tests; never invokes GitHub or reads authentication."""
import contextlib,hashlib,importlib.util,io,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
SOURCE=Path(__file__).resolve().with_name('publish_release_assets.py')
s=importlib.util.spec_from_file_location('publisher',SOURCE);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class LookupTests(unittest.TestCase):
 def run_case(self,pages,private=True,upload=False):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'history').mkdir();(root/'assets').mkdir();f=root/'assets/one.zip';f.write_bytes(b'test');h=hashlib.sha256(b'test').hexdigest()
   (root/'history/RELEASE_ASSETS.json').write_text(json.dumps({'archives':[{'filename':'one.zip','bytes':4,'sha256':h}]})); calls=[];sent=False
   def fake_gh(*args):
    nonlocal sent
    calls.append(args)
    if args==('api','repos/owner/repo'):return json.dumps({'private':private})
    if args==('api','--paginate','repos/owner/repo/releases?per_page=100'):return " \n".join(json.dumps(page) for page in pages)
    if args==('api','--paginate','repos/owner/repo/releases/22/assets?per_page=100'):
     return json.dumps([{'name':'one.zip','size':4,'digest':'sha256:'+h}] if not upload or sent else [])
    if args[:3]==('release','upload','v0.18'):
     sent=True;return ''
    raise AssertionError('Unexpected command: '+repr(args))
   args=['publish','--repo','owner/repo','--archive-directory',str(root/'assets'),'--tag','v0.18','--upload']
   with patch.object(m,'__file__',str(root/'tools/pub.py')),patch.object(m,'gh',fake_gh),patch('sys.argv',args),contextlib.redirect_stdout(io.StringIO()):m.main()
   return calls
 def test_second_page_exact_draft(self):
  calls=self.run_case([[{'tag_name':'other','id':11,'draft':True}],[{'tag_name':'v0.18','id':22,'draft':True}]])
  self.assertFalse(any(c[:2]==('release','upload') for c in calls))
 def test_missing_rejected(self):
  with self.assertRaisesRegex(RuntimeError,'exactly one'):self.run_case([[]])
 def test_ambiguous_rejected(self):
  with self.assertRaisesRegex(RuntimeError,'exactly one'):self.run_case([[{'tag_name':'v0.18'}],[{'tag_name':'v0.18'}]])
 def test_published_rejected(self):
  with self.assertRaisesRegex(RuntimeError,'existing draft'):self.run_case([[{'tag_name':'v0.18','id':22,'draft':False}]])
 def test_nonprivate_rejected(self):
  with self.assertRaisesRegex(RuntimeError,'private'):self.run_case([],private=False)
 def test_upload_uses_exact_tag_and_checks_asset(self):
  calls=self.run_case([[{'tag_name':'v0.18','id':22,'draft':True}]],upload=True)
  self.assertEqual(sum(c[:2]==('release','upload') for c in calls),1)
  self.assertEqual(sum(c[-1].endswith('/22/assets?per_page=100') for c in calls),2)
class PaginationTests(unittest.TestCase):
 def test_concatenated_arrays_and_whitespace(self):
  with patch.object(m,'gh',return_value=' \n[{"id":1}]\n [{"id":2}]  [] \t'):
   self.assertEqual(m.pages('route'),[[{'id':1}],[{'id':2}],[]])
 def test_malformed_json_rejected(self):
  with patch.object(m,'gh',return_value='[] [bad'):
   with self.assertRaises((ValueError,RuntimeError)):m.pages('route')
 def test_nonarray_rejected(self):
  for value in ['{}','42','null','"oops"']:
   with self.subTest(value=value),patch.object(m,'gh',return_value=value):
    with self.assertRaises((ValueError,RuntimeError)):m.pages('route')
if __name__=='__main__':unittest.main(verbosity=2)
