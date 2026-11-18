"""Fixed-period replacement diagnostic; no refitting or temporal validation."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_demography import load_profile
from institutional_lab.demographic_replacement import from_profile
from .source_data import verify_sources

ROOT=Path(__file__).resolve().parent


def evaluate(root=ROOT):
    root=Path(root);verify_sources(root)
    profile=load_profile(root)
    frozen=(root/'fertility_calibration.json').read_bytes()
    fit=json.loads(frozen)
    fitted=replace(profile,fertility_parameters=fit['parameters'])
    return {'schema':'institutional-lab/period-replacement/v1',
            'source_manifest_sha256':hashlib.sha256((root/'source_manifest.json').read_bytes()).hexdigest(),
            'frozen_fit_sha256':hashlib.sha256(frozen).hexdigest(),
            'profile_year':profile.year,'female_birth_fraction':1000/2045,
            'schedules':{name:[from_profile(p,steps_per_year=k) for k in (12,24,48)]
                         for name,p in [('empirical_table',profile),('fitted_interior',fitted)]},
            'scope':'2024 period fertility and female mortality schedules held stationary indefinitely. '
                    'No new fit, no 2025 assessment and no initial population weighting. '
                    'Replacement multiplier uniformly rescales every fertility cell; it is not a feasible policy or a refit. '
                    'Rounded sex ratio1045 male per1000 female births retained from the existing adapter. '
                    'Not official cohort NRR, actual population growth, institutional fitness, a human forecast or a formal theorem.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2,allow_nan=False))
