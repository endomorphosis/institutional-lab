"""Full-instance/RNG legacy-off audit; run once against frozen source, then candidate.

The only permitted normalization is removal of new opt-in configuration defaults
and inactive adapter fields; any such normalization must be explicitly reviewed.
"""
import hashlib,json,sys
from pathlib import Path
from institutional_lab.recruitment_ecology import RecruitmentConfig, RecruitmentWorld
from institutional_lab.viable_invasion_experiments import _state_value, digest

def run():
    rows=[]
    for env in ('abundant','constrained','scarce'):
      for conflict in (False,True):
       for seed in (731,732):
        cfg=RecruitmentConfig(environment=env,conflict_enabled=conflict,maximum_age=24)
        w=RecruitmentWorld(seed,cfg)
        for step in range(61):
          state=_state_value(vars(w))
          # No new keys removed yet: audit must report schema-only changes first.
          rows.append(dict(environment=env,conflict=conflict,seed=seed,tick=step,
                           state=digest(state),report=digest(w.report())))
          if step<60:w.step()
    return rows
if __name__=='__main__':
    target=Path(sys.argv[1]); rows=run()
    if target.exists():
      expected=json.loads(target.read_text());differences=[(a,b) for a,b in zip(expected,rows) if a!=b]
      print(json.dumps(dict(rows=len(rows),expected_rows=len(expected),differences=len(differences),first=differences[:1])))
      sys.exit(bool(differences or len(rows)!=len(expected)))
    target.write_text(json.dumps(rows,sort_keys=True)+'\n');print('Frozen '+str(len(rows))+' rows: '+str(target))
