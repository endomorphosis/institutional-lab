"""Independent economic scoring tests, seed0 transitions or synthetic receipts only."""
import unittest
from fractions import Fraction as F
from validation.v17_mechanisms.common_fixture import make_world
from validation.v17_assay.scoring import actors_at_decision,payoff_table,authorize,executive_stake_diagnostic
class ScoringUnits(unittest.TestCase):
 def test_actual_receipts_recomputed_without_objective_helpers(self):
  w,_=make_world(seed=0,horizon=4,exit_enabled=True);actors=actors_at_decision(w)
  for t in range(4):
   w.set_actions([dict(rebate=1 if i==0 else 0,divert=t==0 and i==0) for i in range(3)]);w.step()
  table=payoff_table(w,actors,4);es=w.mechanism_events;delta=F(19,20)
  for site,row in enumerate(table['sites']):
   pid=actors['executives'][site]
   income=sum((delta**(e['tick']-1)*e['amount'] for e in es if 1<=e['tick']<=4 and e.get('pid')==pid and e['event'] in ('executive_stipend','executive_diversion')),F())
   self.assertEqual(income,row['executive_value'])
   gross=sum((delta**(e['tick']-1)*e['amount'] for e in es if 1<=e['tick']<=4 and e.get('group')==site and e['event'] in ('dividend','claim_escrow_release')),F())
   cost=sum((delta**(e['tick']-1)*e['amount'] for e in es if 1<=e['tick']<=4 and e.get('group')==site and e['event']=='claimant_cost'),F())
   self.assertEqual(gross,row['owner_gross']);self.assertEqual(gross-cost,row['owner_net']);self.assertEqual(sum(row['slot_values']),row['owner_net'])
   for voter,v in row['resident'].items():
    p=w.people[voter];cons=sum((delta**(e['tick']-1)*e['amount'] for e in es if 1<=e['tick']<=4 and e.get('pid')==voter and e['event']=='consumption'),F())
    self.assertEqual(v['consumption_value'],cons);self.assertEqual(v['value'],cons+delta**4*F(1,4)*(p.food if p.alive else 0))
  self.assertFalse(w.people[23].alive);self.assertEqual(table['sites'][0]['resident'][23]['terminal_food'],0)
 def test_pending_first_tick_removal_included_by_effective_tick(self):
  w,_=make_world(seed=0,horizon=1);pid=w.executives[0];w.pending_removals[0]=dict(pid=pid,effective_tick=1);a=actors_at_decision(w)
  w.step();row=payoff_table(w,a,1)['sites'][0]
  self.assertEqual(len(row['actual_removals']),1)
  self.assertEqual(row['actual_removals'][0]['effective_tick'],1)
  self.assertEqual(row['executive_value'],0)
 def test_offline_stake_counts_original_actor_canonical_financial_flows_once(self):
  rows=[dict(tick=3,event=kind,pid=pid,amount=n) for kind,pid,n in [('executive_stipend',7,1),('executive_diversion',7,1),('dividend',7,4),('claim_escrow_release',7,2),('resident_rebate',7,1),('financing_contribution',7,3),('claimant_cost',7,3),('dividend',8,100),('dividend_escrow',7,20),('consumption',7,2)]]
  rows.append(dict(tick=3,event='personal_food_flow',kind='dividend',pid=7,credit=4,debit=0))
  rows.append(dict(tick=4,event='dividend',pid=7,amount=2))
  out=executive_stake_diagnostic(rows,7,2,3)
  self.assertEqual(out['contract'],2);self.assertEqual(out['dividends_and_releases'],6+F(19,20)*2)
  self.assertEqual(out['rebates'],1);self.assertEqual(out['issuer_financing'],3)
  self.assertEqual(out['value'],6+F(19,20)*2)
 def test_actual_financing_receipt_pair_is_not_double_charged(self):
  w,_=make_world(seed=0,horizon=1);pid=w.executives[0]
  w.people[pid].food-=2;w.outflows['governance_activity']+=2
  w._pflow(pid,'opening_governance',debit=2,group=0)
  rows=w.mechanism_events
  self.assertEqual(sum(e['amount'] for e in rows if e['event']=='financing_contribution'),2)
  self.assertEqual(sum(e['amount'] for e in rows if e['event']=='claimant_cost'),2)
  value=executive_stake_diagnostic(rows,pid,1,0)
  self.assertEqual(value['issuer_financing'],2);self.assertEqual(value['value'],-2)
 def test_executive_best_response_precedes_policy_and_all_slots_reported(self):
  planning={}
  for r in range(3):
   for d in (False,True):
    for stream in (0,1):
     execvalue=3 if (d==(r==1)) else 1
     owner=100 if r==1 and not d else (2,1,3)[r]
     # Three strict voters create majority cycle; fourth genuinely abstains.
     vals=([3,2,1],[1,3,2],[2,1,3],[0,0,0])
     resident={pid:dict(value=F(v[r]),consumption_value=F(0)) for pid,v in enumerate(vals)}
     row=dict(executive_value=F(execvalue),executive_stake_diagnostic={'value':F(10-execvalue)},owner_net=F(owner),slot_values=[F(owner,4)]*4,resident=resident)
     planning[r,d,stream]=dict(horizon=12,first_tick=1,last_tick=12,sites=[row]*3)
  result=authorize(planning,17001,0,12)
  self.assertTrue(result['executive_responses'][1]['divert'])
  self.assertTrue(result['executive_responses'][1]['stake_ordering_reversal'])
  self.assertTrue(all(v['stake_ordering_reversal'] for v in result['executive_responses'].values()))
  self.assertEqual(result['selected']['owner']['choice'],2)
  self.assertEqual(result['selected']['resident']['ties'],[0,1,2])
  self.assertEqual(result['selected']['resident']['choice'],0)
  self.assertTrue(all(c['abstain']==1 for c in result['selected']['resident']['pairwise_contests']))
  for i in range(4):self.assertEqual(result['selected'][f'slot{i}']['choice'],2)
  zero=authorize(planning,17001,0,12,stock_weight=0)
  self.assertTrue(all(c['abstain']==4 for c in zero['selected']['resident']['pairwise_contests']))
if __name__=='__main__':unittest.main()
