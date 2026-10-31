"""Compare every retained row and certify the verifier-only source amendment."""
import ast
import gzip
import hashlib
import json
import tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'validation/v12_recruitment_original_checker_attempt'
NEW=ROOT/'examples/recruitment_v012'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def raw(path):
    rows=[]
    for file in sorted(path.glob('recruitment_v012_raw_part*.jsonl.gz')):
        with gzip.open(file,'rt') as stream:rows.extend(json.loads(line) for line in stream)
    return rows
def run():
    old=raw(OLD);new=raw(NEW)
    assert len(old)==len(new)==384
    key=lambda r:(r['condition_id'],r['seed'])
    a={key(r):r for r in old};b={key(r):r for r in new}
    assert a.keys()==b.keys() and len(a)==384
    checks=[]
    for k in sorted(a):
        assert a[k]==b[k],k
        hashes={name:a[k][name] for name in ('full_report_sha256','final_state_sha256','cohort_report_sha256')}
        checks.append(dict(condition_id=k[0],seed=k[1],entire_row_identical=True,**hashes))
    original=json.loads((OLD/'recruitment_v012_design.json').read_text())
    corrected=json.loads((NEW/'recruitment_v012_design.json').read_text())
    for name in ('seeds','horizon','design','worlds'):assert original[name]==corrected[name]
    oldhash=original['provenance']['files_sha256'];newhash=corrected['provenance']['files_sha256']
    assert oldhash.keys()==newhash.keys()
    changed=[name for name in oldhash if oldhash[name]!=newhash[name]]
    assert set(changed)=={'institutional_lab/recruitment_experiments.py','tests/test_recruitment_experiments.py'},changed
    with tarfile.open(OLD/'recruitment_v012_sources.tar.gz') as archive:
        oldsource=archive.extractfile('institutional_lab/recruitment_experiments.py').read().decode()
    with tarfile.open(NEW/'recruitment_v012_sources.tar.gz') as archive:
        newsource=archive.extractfile('institutional_lab/recruitment_experiments.py').read().decode()
    oldast=ast.parse(oldsource);newast=ast.parse(newsource)
    newast.body=[n for n in newast.body if not (isinstance(n,ast.ImportFrom) and n.module=='copy' and [x.name for x in n.names]==['deepcopy'])]
    oldcheck=next(n for n in oldast.body if isinstance(n,ast.FunctionDef) and n.name=='legacy_check')
    newcheck=next(n for n in newast.body if isinstance(n,ast.FunctionDef) and n.name=='legacy_check')
    getassign=lambda f:next(n for n in f.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='actual' for t in n.targets))
    oldassign=getassign(oldcheck);newassign=getassign(newcheck)
    assert ast.dump(oldassign.value)==ast.dump(ast.parse('json.loads(canonical(report))',mode='eval').body)
    assert ast.dump(newassign.value)==ast.dump(ast.parse('deepcopy(report)',mode='eval').body)
    newassign.value=oldassign.value
    assert ast.dump(oldast)==ast.dump(newast),'unexpected runner AST change'
    result=dict(original_source_sha256=original['provenance']['combined_sha256'],
        corrected_source_sha256=corrected['provenance']['combined_sha256'],
        original_frozen_utc=original['frozen_utc'],corrected_frozen_utc=corrected['frozen_utc'],
        distinct_scientific_worlds=384,engineering_replay_worlds=384,
        entire_compact_rows_identical=384,report_state_cohort_hashes_identical=384,
        changed_source_files=changed,checker_only_runner_ast_delta=True,
        unchanged_physical_model_design_seeds_horizon=True,
        original_attempt_artifacts=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OLD.iterdir()) if p.is_file()],
        rows=checks)
    target=ROOT/'validation/v12_diagnostics/recruitment_corrected_replay_identity.json'
    target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('rows','original_attempt_artifacts')}))
if __name__=='__main__':run()
