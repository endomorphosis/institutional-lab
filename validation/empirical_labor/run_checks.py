"""Reproduce source, calibration, ledger and retrospective artifacts offline."""
import hashlib
import json
from pathlib import Path

from empirical.v22.evaluate import ROOT, TRAIN, evaluate, load_rows
from empirical.v22.fetch_sources import verify_sources
from institutional_lab.empirical_labor import fit_transitions, source_accounting

OUT = Path(__file__).resolve().parent


def run():
    manifest = verify_sources()
    source = ROOT / 'sources/monthly.csv'
    rows = load_rows(source)
    calibration = json.loads((ROOT / 'calibration.json').read_text())
    regenerated = json.loads(json.dumps(fit_transitions([r for r in rows if r['month'] in TRAIN])))
    if (calibration['fit'] != regenerated or calibration['training_months'] != list(TRAIN)
            or calibration['source_csv_sha256'] != hashlib.sha256(source.read_bytes()).hexdigest()):
        raise ValueError('Separate training-only calibration artifact mismatch')
    report = evaluate(rows)
    report['source_manifest'] = manifest
    report['source_csv_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    (OUT / 'retrospective.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    residuals = [abs(x) for previous, current in zip(rows, rows[1:])
                 for vector in source_accounting(previous, current).values() for x in vector]
    receipt = {
        'schema': 'institutional-lab/empirical-labor-numerical-checks/v1',
        'source_bytes_and_derivation_verified': True,
        'separate_training_artifact_reproduced': True,
        'source_observations': manifest['observation_count'],
        'max_source_reconciliation_residual_thousands': max(residuals),
        'max_scope_conditioned_ledger_residual_thousands': max(abs(m['scope_conditioned_ledger']['accounting_residual']) for m in report['months']),
        'comparisons': report['comparisons'],
        'whole_society_validated': False,
        'full_monorepo_regression': False,
        'legacy_cli_available': False,
        'scope': 'Recovered component-only source checkout; numerical/provenance checks, not empirical predictive acceptance.',
    }
    (OUT / 'acceptance.json').write_text(json.dumps(receipt, indent=2, allow_nan=False) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    run()
