import json
from validation.v17_mechanisms.common_fixture import make_world
from validation.v17_assay.state import typed
w,_=make_world(seed=17001,probability=.65,exit_enabled=True,movement_fee_per_adult=0)
for _ in range(12):w.step()
def scrub(x):
 if isinstance(x,list):
  if x and x[0]=='function':return x[:3]
  if len(x)==2 and x[0]=='institutional_lab.institutional_mechanisms.MechanismConfig':return [x[0],[scrub(y) for y in x[1] if y[0]!='owner_exit_restriction_enabled']]
  return [scrub(y) for y in x]
 return x
print(json.dumps(scrub(typed(w.__dict__)),sort_keys=True))
