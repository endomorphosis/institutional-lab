"""Offline synthetic economic identification tests; zero world transitions."""
import unittest,json,re
from fractions import Fraction as F
from unittest.mock import patch
from validation.v17_assay import analysis,scoring

def actor(first,future,diversion=0,observed=False,removed=False,stake_extra=0):
 return dict(executive_first_income=F(first),executive_future_compensation=F(future),executive_value=F(first+future),executive_initial_diversion=F(diversion),funded_observations=[{}] if observed else [],actual_removals=[{}] if removed else [],executive_stake_diagnostic=dict(contract=F(first+future),dividends_and_releases=F(stake_extra),rebates=F(0),issuer_financing=F(0),value=F(first+future+stake_extra)))
class AnalysisUnits(unittest.TestCase):
 def test_immediate_gain_future_loss_tie_and_negative_failure(self):
  h=actor(1,4);d=actor(2,0,1,True,True,stake_extra=6);r=analysis.incentive_decomposition(h,d)
  self.assertEqual((r['immediate_private_gain'],r['discounted_future_compensation_loss'],r['honesty_margin']),(1,4,3))
  self.assertEqual(r['classification'],'positive_honesty_margin_with_actual_removal');self.assertTrue(r['stake_ordering_reversal'])
  r=analysis.incentive_decomposition(actor(1,0),actor(2,0,1,True,True));self.assertEqual(r['classification'],'local_contract_incentive_failure')
  r=analysis.incentive_decomposition(actor(1,1),actor(2,0,1,True,True));self.assertEqual(r['classification'],'unidentified_exact_contract_tie')
  r=analysis.incentive_decomposition(actor(1,2),actor(1,0));self.assertEqual(r['classification'],'unidentified_no_funded_initial_deviation')
 def test_open_positive_is_not_itself_exit_incentive_effect(self):
  def result(condition,value,exit_response):return dict(context=dict(seed=17001,site=0,condition=condition),by_rebate=[dict(owner_h1=dict(planning_owner_advantage_over_zero=F(value if r else 0),evaluation_owner_advantage_over_zero=F(value if r else 0),exit_identified=exit_response if r else False)) for r in range(3)])
  a=result('favorable',2,True);b=result('blocked_exit',3,False)
  r=analysis.matched_exit_contrast(a,b)['rows'][1];self.assertEqual(r['open_minus_blocked_planning_sharing_advantage'],-1);self.assertFalse(r['local_positive_pattern'])
  b=result('blocked_exit',1,False);r=analysis.matched_exit_contrast(a,b)['rows'][1];self.assertTrue(r['local_positive_pattern'])
  a=result('favorable',2,False);self.assertFalse(analysis.matched_exit_contrast(a,b)['rows'][1]['local_positive_pattern'])
 def test_context_heldout_does_not_replace_planning_choice_or_exec_response(self):
  table={};evaluations={}
  for r in range(3):
   for d in (False,True):
    base=actor(2 if d else 1,2 if r==1 else (0 if d else 4),1 if d else 0,False,False)
    value=(100 if not d else 10) if r==1 else (2 if r==0 else 3)
    base.update(owner_net=F(value),slot_values=[F(value,4)]*4,resident={7:dict(value=F(r),consumption_value=F(0))},actual_migrations=[],migration_attempts=[])
    for stream in (0,1):table[r,d,stream]=dict(horizon=12,first_tick=13,last_tick=24,sites=[base]*3)
    actual=dict(base);actual['owner_net']=F((1000 if not d else 5) if r==1 else (4 if r==0 else 200));evaluations[r,d]=dict(sites=[actual]*3)
  auth=scoring.authorize(table,17001,0,12)
  decision=json.loads(json.dumps(dict(choices={'12':dict(primary=auth,stock0={}), '24':{}}),default=str))
  def read(path):
   name=str(path).split('/')[-1];m=re.search(r'_r([012])_d([01])$',name);r,d=int(m[1]),bool(int(m[2]))
   if name.startswith('eval'):return evaluations[r,d]
   stream=int(re.search(r'_s([01])_',name)[1]);return table[r,d,stream]
  with patch.object(analysis.runner,'read_payoff',side_effect=read):
   result=analysis.context_result('/unused',dict(id='synthetic',seed=17001,condition='favorable',site=0),decision)
  self.assertEqual(result['selected']['owner']['choice'],1)
  self.assertTrue(result['selected']['owner']['divert'])
  self.assertEqual(result['by_rebate'][1]['owner_h1']['evaluation_owner_advantage_over_zero'],1)
  self.assertEqual(result['by_rebate'][1]['owner_forecast_error'],-5)
 def test_joint_forecast_error_uses_planned_choices_not_actual_optimization(self):
  cell=dict(seed=17001,condition='favorable',id='joint_unit',permutation=['owner','resident','slot0']);decisions={};actual=[]
  for site,obj in enumerate(cell['permutation']):
   selected={obj:dict(choice=site,divert=site==1)};pred=dict(owner_net='2',slot_values=['1/2']*4,resident={'7':'4'})
   auth=dict(selected=selected,expected={str(site):pred},executive_responses={str(site):dict(values={'true':'3','false':'2'})})
   decisions[f's17001_favorable_g{site}']=dict(choices={'12':dict(primary=auth)})
   actual.append(dict(owner_net='5',slot_values=['3/4']*4,executive_value='1',resident={'7':dict(value='6')}))
  with patch.object(analysis.runner,'read_payoff',return_value=dict(sites=actual,endpoint_population=72,actual_births=3)):
   result=analysis.joint_result('/unused',cell,decisions)
  for i,row in enumerate(result['sites']):
   self.assertEqual(row['chosen_rebate'],i);self.assertEqual(row['anticipated_first_divert'],i==1)
   self.assertEqual(row['anticipation_errors'],dict(owner_net=F(3),slot0=F(1,4),executive_contract=F(-2 if i==1 else -1),resident={'7':F(2)}))
if __name__=='__main__':unittest.main()
