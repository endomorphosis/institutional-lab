"""Freeze a 2024-only restricted fertility fit, then assess 2025 retrospectively.

Run from repository root: python -m empirical.v20.calibrate
"""
from pathlib import Path
import csv
import hashlib
import json
from dataclasses import replace
from institutional_lab.demographic_calibration import fit_fertility, evaluate_fertility
from institutional_lab.empirical_demography import load_profile
from empirical.v20.source_data import load_population, verify_sources

ROOT = Path(__file__).resolve().parent


def fertility_year(year, root=ROOT):
    # Filtering happens before numeric rate parsing: training never reads 2025 rates.
    with (root/'fertility_rates.csv').open(newline='') as f:
        return [dict(year=int(r['year']),age_start=int(r['age_start']),age_end=int(r['age_end']),births_per_1000_females=float(r['births_per_1000_females'])) for r in csv.DictReader(f) if r['year']==str(year)]


def train(root=ROOT):
    return fit_fertility(fertility_year(2024,root),load_population(2024,root))


def run(root=ROOT):
    root=Path(root)
    # Verify retained source and normalized bytes before writing any output.
    # Do not parse 2025 assessment rates here; source re-extraction is a separate
    # verification command. A corrupt CSV must not overwrite a sound fit first.
    verify_sources(root)
    baseline=load_profile(root)
    artifact=train(root)
    artifact_path=root/'fertility_calibration.json'
    artifact_path.write_text(json.dumps(artifact,indent=2,allow_nan=False)+'\n')
    # Persist before accessing assessment year. Assessment consumes persisted bytes.
    frozen=artifact_path.read_bytes()
    artifact=json.loads(frozen)
    provenance=dict(baseline.provenance)
    provenance.update(rate_status='observed edge forcing + fitted interior descriptive curve',
        fertility_calibration=dict(artifact='fertility_calibration.json',
            artifact_sha256=hashlib.sha256(frozen).hexdigest(),train_year=2024,
            domain='15 <= age < 45; six reporting bins 15-19 through 40-44',
            observation_operator=artifact['observation_operator'],objective=artifact['objective'],
            edge_forcing='2024 empirical table rates retained for 10-14 and 45-49',
            assessment='Retrospective temporal assessment: 2025 already inspected; not pristine unseen validation'))
    profile=replace(baseline,fertility_parameters=artifact['parameters'],provenance=provenance)
    (root/'fitted_profile.json').write_text(json.dumps(profile.to_dict(),indent=2,allow_nan=False)+'\n')
    report=evaluate_fertility(artifact,fertility_year(2025,root))
    report['frozen_artifact_sha256']=hashlib.sha256(frozen).hexdigest()
    (root/'fertility_assessment.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return report


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
