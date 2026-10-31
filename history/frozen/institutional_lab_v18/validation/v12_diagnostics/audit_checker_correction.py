"""Independent verification-only diagnosis; no physical/model alteration."""
import json,sys
from copy import deepcopy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from institutional_lab import recruitment_experiments as E
from institutional_lab.viable_invasion_experiments import canonical,digest,_state_value,config_for,strategy_vector
from institutional_lab.reproductive_ecology import ReproductiveWorld
cell=next(c for c in E.design() if c['environment']=='abundant' and c['resident']=='11' and c['maturity']==2 and c['bond_reserve_food']==2)
row,report,state=E.run_world((cell,E.SEEDS[-1]),True)
legacy=ReproductiveWorld(E.SEEDS[-1],config_for('abundant',cell['profile_id'],E.HORIZON),E.REGIMES,reproductive_trait_override=strategy_vector('11'))
for _ in range(E.HORIZON):legacy.step()
expected=legacy.report()
bad=json.loads(canonical(report));bad['config'].pop('bond_reserve_food')
good=deepcopy(report);good['config'].pop('bond_reserve_food')
assert bad==json.loads(canonical(expected))
assert canonical(bad)!=canonical(expected)
assert canonical(good)==canonical(expected)
state['config'].pop('bond_reserve_food')
assert canonical(state)==canonical(_state_value(vars(legacy)))
assert 'bond_reserve_food' in report['config']
print(json.dumps(dict(diagnosis='JSON key-type conversion changes canonical key sorting; verification-only mismatch',cell=cell,seed=E.SEEDS[-1],json_roundtrip_logically_equal=True,json_roundtrip_hash_false_mismatch=True,deepcopy_report_exact=True,full_state_rng_exact=True,expected_report_sha256=digest(expected),corrected_report_sha256=digest(good),full_state_sha256=digest(state)),indent=2))
