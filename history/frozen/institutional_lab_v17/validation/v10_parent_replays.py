"""Additional verification-only direct engine replays, not new study replicates.
Targets chosen from design before reading their outcome rows, 2026-10-30.
"""
import gzip,hashlib,json,sys
from dataclasses import fields
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from institutional_lab.reproductive_ecology import ReproductiveConfig,ReproductiveWorld
from institutional_lab.multilevel import REGIMES
TARGETS=[('abundant/cheap_exit',3,2),('constrained/strict_upward',3,2)]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
results=[]
for condition,seed,rotation in TARGETS:
 row=None
 for path in sorted((ROOT/'examples').glob('reproductive_ecology_v010_resources_part*.jsonl.gz')):
  with gzip.open(path,'rt') as f:
   for r in map(json.loads,f):
    if (r['condition_id'],r['seed'],r['rotation'])==(condition,seed,rotation):row=r;break
  if row is not None:break
 if row is None:raise RuntimeError('Not yet retained: '+condition)
 # Independent entry through model, not experiment worker or its serialization.
 values=dict(row['config'])
 for field in fields(ReproductiveConfig):
  if isinstance(field.default,tuple) and isinstance(values.get(field.name),list):
   def tuples(value):return tuple(tuples(v) for v in value) if isinstance(value,list) else value
   values[field.name]=tuples(values[field.name])
 cfg=ReproductiveConfig(**values)
 regimes=REGIMES[rotation:]+REGIMES[:rotation]
 world=ReproductiveWorld(seed,cfg,regimes)
 for _ in range(row['burn_in']):world.step()
 assert digest(world.report())==row['pre_intervention_hash'],condition+' prefix'
 for _ in range(row['follow_up']):world.step()
 final=world.report()
 assert digest(final)==row['full_report_sha256'],condition+' complete report'
 assert final['mineral_ledger']['balance']==0
 results.append(dict(condition_id=condition,seed=seed,rotation=rotation,pre_intervention_match=True,full_report_match=True,sha256=digest(final)))
print(json.dumps({'status':'passed','verification_only':True,'replays':results,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
