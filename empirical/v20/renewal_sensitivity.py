"""Read-only sensitivity of retained table and fitted period fertility schedules."""
from dataclasses import replace
import hashlib
import json
from .replacement import ROOT
from .source_data import verify_sources
from institutional_lab.empirical_demography import load_profile
from institutional_lab.renewal_sensitivity import analyze


def evaluate(root=ROOT):
    verify_sources(root);profile=load_profile(root)
    frozen=(root/'fertility_calibration.json').read_bytes()
    fitted=replace(profile,fertility_parameters=json.loads(frozen)['parameters'])
    return {'schema':'institutional-lab/empirical-renewal-sensitivity/v1',
            'source_manifest_sha256':hashlib.sha256((root/'source_manifest.json').read_bytes()).hexdigest(),
            'frozen_fit_sha256':hashlib.sha256(frozen).hexdigest(),
            'schedules':{name:analyze(p) for name,p in [('empirical_table',profile),('fitted_interior',fitted)]},
            'scope':'Existing2024 period inputs,48 cells/year; no refit, target-year lookup or model selection. '
                    'Synthetic newborn female renewal model with no migration or age-structure momentum. '
                    'Derivative magnitudes use different units across fertility and mortality; do not rank policies by them.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2,allow_nan=False))
