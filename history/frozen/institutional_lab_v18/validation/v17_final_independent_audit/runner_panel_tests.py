"""Synthetic retained graph corruption tests: no model imports or transitions."""
import sys,tempfile,json,hashlib,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import runner_panel as p
from runner_retained import digest

def write(path,value):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value))
class GraphTests(unittest.TestCase):
 def root(self):
  temp=tempfile.TemporaryDirectory(prefix='v17_graph_unit_');self.addCleanup(temp.cleanup);return Path(temp.name)
 def commitment(self,root):
  value=dict(source_hash='synthetic',planning_worlds=720,planning_ticks=12960,evaluation_admissions_so_far=0,time_ns=200,decision_files={str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (root/'decisions').glob('*.json')});value['commitment_hash']=digest(value);write(root/'PLANNING_COMMITMENT.json',value)
 def decisions(self,root):
  for c in p.contexts():
   inputs={}
   for b in p.specs():
    if b['kind']!='planning':continue
    path=root/'planning'/c['id']/b['id']/'payoffs.json.gz';path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'synthetic payoff bytes, not model output');inputs[str(path.relative_to(root))]=hashlib.sha256(path.read_bytes()).hexdigest()
   choices={str(h):{v:dict(horizon=h,stock_weight=w,no_evaluation_outcomes_used=True) for v,w in [('primary','1/4'),('stock0',0)]} for h in (12,24)}
   write(root/'decisions'/f"{c['id']}.json",dict(context=c,choices=choices,planning_inputs=inputs,prefixes_equal=True))
  self.commitment(root)
 def test_planning_only_commitment(self):
  root=self.root();self.decisions(root);decisions,_,_=p.verify_decisions(root,'synthetic');self.assertEqual(len(decisions),30)
 def test_evaluation_input_cannot_be_committed_as_planning(self):
  root=self.root();self.decisions(root);path=root/'decisions'/f"{p.contexts()[0]['id']}.json";data=json.loads(path.read_text());key=next(iter(data['planning_inputs']));value=data['planning_inputs'].pop(key);data['planning_inputs'][key.replace('planning/','evaluation/',1)]=value;write(path,data);self.commitment(root)
  with self.assertRaisesRegex(RuntimeError,'planning-only'):p.verify_decisions(root,'synthetic')
 def test_horizon_mislabel_even_with_valid_new_commitment(self):
  root=self.root();self.decisions(root);path=root/'decisions'/f"{p.contexts()[0]['id']}.json";data=json.loads(path.read_text());data['choices']['12']['primary']['horizon']=24;write(path,data);self.commitment(root)
  with self.assertRaisesRegex(RuntimeError,'horizon'):p.verify_decisions(root,'synthetic')
 def test_changed_decision_bytes_rejected(self):
  root=self.root();self.decisions(root);path=next((root/'decisions').glob('*.json'));path.write_text(path.read_text()+' ')
  with self.assertRaisesRegex(RuntimeError,'decision bytes'):p.verify_decisions(root,'synthetic')
 def completed(self,root):
  for index,(key,entry) in enumerate(p.registry().items()):
   write(root/'admissions'/f'{index}.json',dict(key=key,**entry,time_ns=100 if entry['kind'] in ('warmup','planning') else 300));write(root/key/'completion.json',dict(status='complete',ticks=entry['ticks']));write(root/key/'attempt.json',dict(synthetic=True))
  write(root/'execution.json',dict(freeze_hash='synthetic',workers=4));write(root/'EXECUTION_COMPLETE.json',dict(freeze_hash='synthetic',branch_worlds=960,branch_ticks=15840,warmup_ticks=24))
  for stage,jobs in (('planning',p.contexts()),('evaluation',p.contexts()),('joint',p.joints())):
   for worker in range(4):
    assigned=jobs[worker::4];keys=['joint/'+j['id'] for j in assigned] if stage=='joint' else [f"{stage}/{c['id']}/{b['id']}" for c in assigned for b in p.specs() if b['kind']==stage]
    write(root/'workers'/f'{stage}_{worker}.json',dict(status='complete',jobs=assigned,completed=keys))
 def test_complete_962_admission_graph(self):
  root=self.root();self.completed(root);self.assertEqual(p.final_accounting(root,{},'synthetic',{'time_ns':200})['unique_admissions'],962)
 def test_duplicate_admission_rejected(self):
  root=self.root();self.completed(root);f=next((root/'admissions').glob('*.json'));(root/'admissions/duplicate.json').write_bytes(f.read_bytes())
  with self.assertRaisesRegex(RuntimeError,'admissions'):p.final_accounting(root,{},'synthetic',{'time_ns':200})
 def test_evaluation_before_commit_rejected(self):
  root=self.root();self.completed(root)
  for f in (root/'admissions').glob('*.json'):
   d=json.loads(f.read_text())
   if d['kind']=='evaluation':d['time_ns']=199;write(f,d);break
  with self.assertRaisesRegex(RuntimeError,'admission order'):p.final_accounting(root,{},'synthetic',{'time_ns':200})

if __name__=='__main__':unittest.main()
