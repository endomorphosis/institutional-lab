"""Transfer previously fitted objective-specific weights, without target refitting."""
from fractions import Fraction as F
import json
from .geographic import extract_panel, load_state_prior
from .ingest import ROOT, load_verified
from .shrinkage import blend_baselines, load_calibration, score_panel
from .weighting_audit import audit, SCHEMES


def evaluate():
    older, _ = load_calibration()
    prior, _ = load_state_prior()
    fits = audit(older, prior)
    # Retain the prior audit's 50-digit decimal weights; do not refit on 2024.
    weights = {s: F(fits['results'][s]['state_weight_decimal']) for s in SCHEMES}
    models = {s: blend_baselines(prior, w) for s, w in weights.items()}
    blobs = load_verified(ROOT)
    target = extract_panel(blobs['acsdt1y2024-b07001.dat'], blobs['B07001.json'])
    results = {}
    for s in SCHEMES:
        scores = score_panel(models[s], target)
        results[s] = dict(state_weight=str(weights[s]),
            score_summaries={k:v['calibrated_blend'] for k,v in scores['score_summaries'].items()},
            national_pooled=scores['target_composition_standardized_national']['calibrated_blend'],
            versus_state_age=scores['calibrated_blend_vs_state_age'])
    return dict(schema='institutional-lab/mobility-weighting-transfer/v1',
        calibration_years=[2022,2023], prediction_input_year=2023, evaluation_year=2024,
        results=results,
        scope='Retrospective comparison of all three previously specified calibration objectives. '
              '2024 was already inspected during model development; this is not held-out validation. '
              'No target refitting, default selection, uncertainty, fairness, causal effect or institutional ranking. '
              'Weights use the prior audit 50-digit decimal output, not exact symbolic minimizers. '
              'Target population weights standardize evaluation; population totals are not forecast.')

if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
