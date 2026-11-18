"""Apply period renewal reproductive-value weights to retained female counts."""
from dataclasses import replace
import hashlib
import json
from .replacement import ROOT
from .source_data import verify_sources
from institutional_lab.empirical_demography import load_profile
from institutional_lab.reproductive_value import analyze


def evaluate(root=ROOT):
    verify_sources(root);profile=load_profile(root)
    frozen=(root/'fertility_calibration.json').read_bytes()
    fitted=replace(profile,fertility_parameters=json.loads(frozen)['parameters'])
    return {'schema':'institutional-lab/empirical-reproductive-value/v1',
            'source_manifest_sha256':hashlib.sha256((root/'source_manifest.json').read_bytes()).hexdigest(),
            'frozen_fit_sha256':hashlib.sha256(frozen).hexdigest(),
            'population_reference_date':'2024-07-01',
            'schedules':{name:analyze(p) for name,p in [('empirical_table',profile),('fitted_interior',fitted)]},
            'scope':'Existing female population counts weighted by remaining discounted daughter production in a stationary no-migration renewal model. '
                    'No new fitting or target-year validation. Source sex categories and45+ reporting proxy retained. '
                    'A mathematical demographic accounting quantity, not human worth or an observed population forecast.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2,allow_nan=False))
