"""Model-implied spell/return separation across retained pooled calibration windows."""
import argparse
import hashlib
import json
from pathlib import Path
from institutional_lab.labor_spell_diagnostic import spell_diagnostic
from institutional_lab.empirical_exit_game import _hash
from .calibration_sensitivity import fit_window, WINDOWS
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def evaluate(path):
    fits={}
    for window in WINDOWS:
        matrix,fit=fit_window(path,window)
        fits[str(window)]=dict(fit=fit,fit_sha256=_hash(fit),states={s:spell_diagnostic(matrix,s,12) for s in 'EUN'})
    return dict(schema='institutional-lab/labor-spell-development/v1',fits=fits,
        evidence_role='model_implied_paths_from_empirical_transition_inputs_not_observed_spells',
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['Inputs are the unchanged pooled 12/18/24-month pre-Dec2023-origin CPS core transition fits. No observed individual spell-duration records are supplied.',
            'One transition step is imposed as one source month; repeated stationary transitions and duration-independent hazards are model assumptions, not calibrated spell mechanisms.',
            'Conditioning on an initial state ignores elapsed duration, subgroup mix, population entry/exit, censoring and length-biased sampling.',
            'Window comparisons are descriptive sensitivity, not confidence intervals. Revised-vintage inspected survey inputs, no causal institutional effects, Lean proof or society validation.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':main()
