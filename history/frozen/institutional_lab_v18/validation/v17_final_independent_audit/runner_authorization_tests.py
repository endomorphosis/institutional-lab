"""Offline synthetic planning payoff tables; no world initialization/transitions."""
import sys,copy,itertools,unittest
from pathlib import Path
from fractions import Fraction as F
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));ROOT=next(candidate for parent in HERE.parents for candidate in (parent,parent/'institutional_lab_v17') if (candidate/'institutional_lab/__init__.py').is_file() and (candidate/'validation/v17_mechanisms/common_fixture.py').is_file());sys.path.insert(0,str(ROOT))
import runner_panel as p
from validation.v17_assay import scoring,state

class AuthorizationTests(unittest.TestCase):
 def table(self):
  table={}
  for r,d,stream in itertools.product(range(3),(False,True),(0,1)):
   sites=[]
   for site in range(3):
    owner=F(10+r*2-int(d)*3+stream,2);slot=[owner/4+F(r,4),owner/4-F(r,4),owner/4,owner/4]
    sites.append(dict(executive_value=4+(1 if r==1 else -1)*int(d),owner_net=owner,slot_values=slot,resident={str(site*10+i):dict(value=(r-i)%3+int(d),consumption_value=2) for i in range(3)},executive_stake_diagnostic={'value':1000*int(d)}))
   table[r,d,stream]=state.canonical_json(dict(sites=sites,horizon=12,first_tick=13,last_tick=24))
  return table
 def test_independent_exact_authorization(self):
  for seed,site,h,weight in itertools.product((17001,17002),range(3),(12,24),(F(1,4),F(0))):
   table=self.table()
   for value in table.values():value.update(horizon=h,last_tick=12+h)
   expected=state.canonical_json(scoring.authorize(table,seed,site,h,weight));actual=p.authorization_from_payoffs(table,seed,site,h,weight);self.assertEqual(actual,expected)
 def test_stake_diagnostic_does_not_select(self):
  table=self.table();before=p.authorization_from_payoffs(table,17001,0,12,F(1,4))
  for value in table.values():
   for site in value['sites']:site['executive_stake_diagnostic']['value']=-1000000
  self.assertEqual(p.authorization_from_payoffs(table,17001,0,12,F(1,4))['selected'],before['selected'])
 def test_exec_tie_and_stockzero_abstention(self):
  table=self.table()
  for value in table.values():
   for site in value['sites']:site['executive_value']=0
  value=p.authorization_from_payoffs(table,17002,2,12,F(0))
  self.assertTrue(all(row['indifferent'] and not row['divert'] for row in value['executive_responses'].values()))
  self.assertTrue(all(c['a_votes']==c['b_votes']==0 and c['abstain']==3 for c in value['selected']['resident']['pairwise_contests']))
  self.assertEqual(value['selected']['resident']['choice'],(17002-17001+2)%3)

if __name__=='__main__':unittest.main()
