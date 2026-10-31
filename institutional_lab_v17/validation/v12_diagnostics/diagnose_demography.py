"""Exploratory nonmutating observers: fixed seed100, 3 ecologies x 4 vectors, low_friction_bond0_age24, 72ticks. Not new independent evidence."""
import sys,json,gzip,glob
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from institutional_lab.viable_invasion_experiments import config_for,strategy_vector,digest
from institutional_lab.reproductive_ecology import ReproductiveWorld
from institutional_lab.multilevel import REGIMES

def aggregate():
 out={}
 for path in sorted(glob.glob(str(ROOT/'examples/viable_invasion_v011_diagnostics_part*.jsonl.gz'))):
  for line in gzip.open(path,'rt'):
   r=json.loads(line);k=r['environment'];a=out.setdefault(k,Counter());a['worlds']+=1;a.update(r['reproductive_metrics']);a['population']+=r['metrics']['population'];a['matured']+=r['metrics']['matured']
 return out

class Observed(ReproductiveWorld):
 def __init__(self,*a,**kw):
  self.observer=Counter();super().__init__(*a,**kw)
 def _pair_and_reproduce(self):
  c=self.config;o=self.observer;ad=self.living(adult=True)
  for p in ad:
   o['adult_pair_stage']+=1;o['fed_adult_pair_stage']+=p.nutrition==2;o['food_below_free_bond_floor']+=p.food<2
   peers=[q for q in ad if p.pid!=q.pid and q.society==p.society]
   nonkin=[q for q in peers if not self.close_kin(p.pid,q.pid)]
   acceptable=[q for q in nonkin if self.accepts_partner(p.pid,q.pid) and self.accepts_partner(q.pid,p.pid)]
   o['no_same_society_peer']+=not peers;o['peers_but_all_close_kin']+=bool(peers) and not nonkin;o['nonkin_but_no_mutual_acceptance']+=bool(nonkin) and not acceptable
   o['acceptable_but_none_funded']+=bool(acceptable) and not any(p.food>=2+c.bond_maintenance_cost and q.food>=2+c.bond_maintenance_cost for q in acceptable)
   if p.parents and p.age==c.maturity:
    o['matured_pair_stage']+=1;o['matured_with_hunger2']+=p.hunger==2;o['matured_not_fully_fed']+=p.nutrition<2
  super()._pair_and_reproduce()
 def _dependent_care(self):
  o=self.observer;c=self.config
  children=[p for p in self.living() if p.age<c.maturity]
  o['child_ticks']+=len(children);o['needy_child_ticks_pre_care']+=sum(p.food<2 for p in children)
  super()._dependent_care()
  o['needy_child_ticks_post_care']+=sum(p.food<2 for p in children)

expected={}
for path in glob.glob(str(ROOT/'examples/viable_invasion_v011_diagnostics_part*.jsonl.gz')):
 for line in gzip.open(path,'rt'):
  row=json.loads(line);expected[(row['environment'],row['resident'],row['profile_id'],row['seed'])]=row['full_report_sha256']
out={'declaration':__doc__,'original_384_aggregation':aggregate(),'observational_replays':[]}
for e in ('abundant','constrained','scarce'):
 for r in ('00','01','10','11'):
  w=Observed(100,config_for(e,'low_friction_bond0_age24',72),REGIMES,reproductive_trait_override=strategy_vector(r))
  mature_at={};follow=Counter()
  for _ in range(72):
   w.step()
   for q in w.living():
    if q.parents and q.age==w.config.maturity:mature_at[q.pid]=w.tick
   for pid,tick in mature_at.items():
    delay=w.tick-tick
    if delay in (1,3,6):
     follow[f'maturation_cohort_observed_plus{delay}']+=1
     follow[f'maturation_cohort_alive_plus{delay}']+=w.people[pid].alive
     if delay==1 and not w.people[pid].alive:
      follow['dead_first_postmaturity_tick']+=1
      follow['dead_first_postmaturity_tick_hunger_ge3']+=w.people[pid].hunger>=3
  w.observer.update(follow)
  out['observational_replays'].append(dict(environment=e,resident=r,seed=100,profile='low_friction_bond0_age24',report_hash_matches_original=digest(w.report())==expected[(e,r,'low_friction_bond0_age24',100)],observer=dict(w.observer),metrics=w.reproductive_metrics,population=len(w.living())))
Path(__file__).with_name('demography_evidence.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
