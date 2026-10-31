"""Synthetic graph-to-aggregate checks, including tempting evaluation winners."""
import sys,tempfile,json,gzip,copy,unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import runner_panel as p

def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 with (gzip.open(path,'wt') if str(path).endswith('.gz') else path.open('w')) as f:json.dump(data,f,default=str)
class AggregateTests(unittest.TestCase):
 def prepare(self):
  temp=tempfile.TemporaryDirectory(prefix='v17_aggregate_unit_');self.addCleanup(temp.cleanup);root=Path(temp.name);decisions={};results=[];joint_results=[]
  for c in p.contexts():
   site=c['site'];pid=str(site*24);expected={str(r):dict(owner_net=v,slot_values=[str(F(v,4))]*4,resident={pid:10+r}) for r,v in enumerate((10,12,11))};selected={name:dict(choice=1,divert=False,ties=[1]) for name in ('owner','resident','slot0','slot1','slot2','slot3')};responses={str(r):dict(divert=False,honesty_margin=2,values={'false':5,'true':3}) for r in range(3)};auth=dict(selected=selected,expected=expected,executive_responses=responses);choices={'12':dict(primary=auth,stock0={'diagnostic':'12 stock0'}),'24':{'diagnostic':'24'}};decisions[c['id']]=dict(choices=choices);by=[]
   for r in range(3):
    # Evaluation rebate2 wins by a mile, but the committed planning winner remains1.
    actual_owner=100 if r==2 else 10+r
    for divert in (False,True):
     sitevalues=dict(owner_net=actual_owner,executive_value=3 if divert else 5)
     write(root/'evaluation'/c['id']/f'eval_h12_r{r}_d{int(divert)}'/'payoffs.json.gz',dict(sites=[copy.deepcopy(sitevalues) for _ in range(3)]))
    by.append(dict(rebate=r,anticipated_divert=False,owner_forecast_error=str(F(actual_owner)-F(expected[str(r)]['owner_net'])),owner_h1=dict(planning_owner_advantage_over_zero=expected[str(r)]['owner_net']-10,evaluation_owner_advantage_over_zero=actual_owner-10),executive_h2=dict(planning_honesty_margin=2,evaluation=dict(honesty_margin=2),local_contract_failure=False,corroborated_honesty_pattern=False)))
   results.append(dict(context=c,selected=selected,by_rebate=by,positive_owner_rebate_strict_advantage=True,horizon_diagnostic=choices['24'],stock_zero_diagnostic=choices['12']['stock0']))
  contrasts=[dict(seed=s,site=g,rows=[dict(rebate=r,open_minus_blocked_planning_sharing_advantage=0,open_minus_blocked_evaluation_sharing_advantage=0,local_positive_pattern=False,open_policy_exit_response=False) for r in range(3)]) for s in (17001,17002) for g in range(3)]
  for cell in p.joints():
   sites=[];actuals=[]
   for site,objective in enumerate(cell['permutation']):
    auth=decisions[f"s{cell['seed']}_{cell['condition']}_g{site}"]['choices']['12']['primary'];pred=auth['expected']['1'];pid=str(site*24);actual=dict(owner_net=15,slot_values=['15/4']*4,executive_value=6,resident={pid:{'value':21}});actuals.append(actual)
    sites.append(dict(site=site,authority_objective=objective,chosen_rebate=1,anticipated_first_divert=False,neutral_background_prediction=pred,actual_joint=actual,anticipation_errors=dict(owner_net=3,slot0='3/4',executive_contract=1,resident={pid:10})))
   payoff=dict(sites=actuals,endpoint_population=72,actual_births=36);write(root/'joint'/cell['id']/'payoffs.json.gz',payoff);joint_results.append(dict(cell=cell,sites=sites,endpoint_population=72,actual_births=36))
  aggregate=dict(seeds=[17001,17002],probability=.65,branch_worlds=960,branch_ticks=15840,separate_warmup_ticks=24,contexts=results,matched_exit_contrasts=contrasts,joint_worlds=joint_results)
  summary=dict(contexts=30,joint_worlds=60,branch_ticks=15840,warmup_ticks=24,positive_owner_rebate_contexts=30,strictly_advantageous_positive_owner_rebate_contexts=30,matched_h1_positive_patterns=0,h1_unidentified_policy_contrasts=12,h2_local_contract_failures=0,h2_corroborated_honesty_patterns=0,counts_are_paired_descriptions_not_independent_samples=True)
  # Roundtrip decisions too, as all provenance checking reads persisted JSON.
  decisions=json.loads(json.dumps(decisions));write(root/'aggregate.json.gz',aggregate);write(root/'summary.json',summary);return root,decisions,aggregate
 def test_valid_fixed_planning_choices_despite_evaluation_winner(self):
  root,d,_=self.prepare();self.assertEqual(p.verify_aggregate(root,d)['positive_owner_rebate_contexts'],30)
 def test_evaluation_winner_cannot_replace_committed_selection(self):
  root,d,data=self.prepare();data['contexts'][0]['selected']=copy.deepcopy(data['contexts'][0]['selected']);data['contexts'][0]['selected']['owner']['choice']=2;write(root/'aggregate.json.gz',data)
  with self.assertRaisesRegex(RuntimeError,'primary selection'):p.verify_aggregate(root,d)
 def test_joint_policy_cannot_use_other_horizon_or_choice(self):
  root,d,data=self.prepare();data['joint_worlds'][0]['sites'][0]['chosen_rebate']=2;write(root/'aggregate.json.gz',data)
  with self.assertRaisesRegex(RuntimeError,'joint primary'):p.verify_aggregate(root,d)
 def test_joint_forecast_error_corruption(self):
  root,d,data=self.prepare();data['joint_worlds'][0]['sites'][0]['anticipation_errors']['owner_net']=4;write(root/'aggregate.json.gz',data)
  with self.assertRaisesRegex(RuntimeError,'joint owner'):p.verify_aggregate(root,d)

if __name__=='__main__':unittest.main()
