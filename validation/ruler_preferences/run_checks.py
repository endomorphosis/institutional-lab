"""Run only the predeclared exact preference grid; no fitting/download/training."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import FROZEN_CASES, _jsonable
from institutional_lab.ruler_preferences import evaluate_exit_scenario, finite_cap_witness, evaluate_exit_feedback


def safe_output_path(path):
    output=path.resolve()
    retained=(ROOT/'validation/ruler_preferences/results.json').absolute()
    if output.suffix.lower()!='.json' or output.is_dir():
        raise ValueError('JSON file required')
    if ROOT==output or ROOT in output.parents:
        if output!=retained and ROOT/'runs' not in output.parents:
            raise ValueError('only runs/ or new preference results path allowed; v23 inputs and receipts protected')
    elif output.exists(): raise ValueError('external output must not exist')
    return output


def run():
    from empirical.v23.ingest import verify
    verification=verify()  # Fail closed before reading capacity or writing anything.
    profile=load_capacity_profile()
    design_path=ROOT/'validation/ruler_preferences/frozen_design.json'
    design=json.loads(design_path.read_text())
    configs={x['name']:x for x in FROZEN_CASES}
    rows=[]
    for name in design['exit_scenarios']:
        for alpha in map(F,design['alphas']):
            for benefit in map(F,design['additional_private_benefits']):
                rows.append(evaluate_exit_scenario(profile,configs[name],alpha=alpha,
                    private=(benefit,benefit),product_domain=True))
    feedback=[]
    for case in design['exit_feedback_cases']:
        kwargs={k:tuple(map(F,v)) if isinstance(v,list) else F(v) for k,v in case.items()}
        feedback.append(dict(inputs=kwargs,results=evaluate_exit_feedback(**kwargs)))
    sources=('institutional_lab/ruler_preferences.py','institutional_lab/empirical_exit_game.py',
        'institutional_lab/empirical_exit_capacity.py','institutional_lab/owner_incentives.py',
        'empirical/v23/capacity_profile.json','empirical/v23/manifest.json',
        'validation/ruler_preferences/frozen_design.json','validation/ruler_preferences/run_checks.py')
    return _jsonable(dict(schema='institutional-lab/ruler-preference-validation/v1',
        source_verification=verification,external_authentication=False,
        frozen_design=design,frozen_design_sha256=hashlib.sha256(design_path.read_bytes()).hexdigest(),
        source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
        cases=rows,exit_feedback_cases=feedback,
        finite_cap_witness=finite_cap_witness(gain=1000,loss_cap=1390),
        favorable_governance=evaluate_exit_scenario(profile,configs['ample_feasible_exit'],
            alpha=F(1,10),private=(400,400),sanction=(500,500),product_domain=True),
        scope='Illustrative exact utility box, not prevalence; retained SHED validates only source capacity, not weights/transport/exit behavior.'))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'runs/ruler-preferences.json')
    args=parser.parse_args()
    try: output=safe_output_path(args.output)
    except (ValueError,OSError,RuntimeError) as exc: parser.error(str(exc))
    results=run()
    raw=json.dumps(results,sort_keys=True,indent=2,allow_nan=False)+'\n'
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',dir=output.parent,suffix='.tmp',delete=False) as f:
        temporary=Path(f.name);f.write(raw)
    try: os.replace(temporary,output)
    finally: temporary.unlink(missing_ok=True)
    print(json.dumps(dict(output=str(output),cases=len(results['cases']),
                         frozen_design_sha256=results['frozen_design_sha256'])))

if __name__=='__main__':main()
