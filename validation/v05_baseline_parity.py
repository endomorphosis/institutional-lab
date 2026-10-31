"""Compare current base engine with the historical v0.4 release source.
Requires an explicitly supplied hash-verified v0.4 archive; optional historical replay, not make test.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from institutional_lab.multilevel import StressConfig, run
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--archive',type=Path,required=True)
archive=parser.parse_args().archive
root=Path(__file__).resolve().parents[1]
assets=json.loads((root/'history/RELEASE_ASSETS.json').read_text())['archives']
expected=next(a['sha256'] for a in assets if a['filename']=='institutional_lab_v0_4.zip')
if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:
    raise RuntimeError('historical v0.4 archive identity mismatch')
with zipfile.ZipFile(archive) as z:
    name=next(n for n in z.namelist() if n.endswith('/institutional_lab/multilevel.py'))
    source=z.read(name)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'historical_v04.py';path.write_bytes(source)
    spec=importlib.util.spec_from_file_location('historical_v04',path)
    old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
    count=0
    for environment in ('abundant','constrained','scarce'):
        for seed in range(10):
            for temptation in (1,5):
                kwargs=dict(environment=environment,horizon=30,trace=True,defection_temptation=temptation)
                prior=old.run(seed,old.StressConfig(**kwargs))
                current=run(seed,StressConfig(**kwargs))
                if prior!=current:raise RuntimeError((environment,seed,temptation,'base semantic drift'))
                count+=1
print(json.dumps({'historical_release_worlds':count,'horizon':30,'exact_reports_match':True}))
