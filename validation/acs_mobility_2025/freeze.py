"""Freeze 2025 B07001 endpoint-composition predictions without target input."""
from fractions import Fraction as F
import hashlib
import json
from math import fsum
from pathlib import Path

from empirical.residential_mobility.geographic import STATES, extract_panel, fit_state_baselines
from empirical.residential_mobility.ingest import AGES, GEO_ID, ROOT, load_verified
from empirical.residential_mobility.shrinkage import _panel_counts
from empirical.residential_mobility.temporal import CATS

HERE = Path(__file__).resolve().parent
PRIOR_TABLE = "acsdt1y2024-b07001.dat"
TARGET_TABLE = "https://www2.census.gov/programs-surveys/acs/summary_file/2025/table-based-SF/data/1YRData/acsdt1y2025-b07001.dat"
TARGET_METADATA = "https://api.census.gov/data/2025/acs/acs1/groups/B07001.json"
ALPHA = F("0.8910513350292882")
METHODS = ("state_age", "national_age", "frozen_blend")
PROTOCOL = {
    "primary": "Within-cell excess Brier weighted by 2025 state-age population shares",
    "secondary": [
        "Within-cell excess Brier with equal state/DC weight and 2025 age composition within state",
        "National pooled excess Brier after standardizing predictions to 2025 state-age composition",
        "Complete per-state mean excess Brier, exact winner labels including ties",
    ],
    "failure_policy": "Reject missing, duplicate, incompatible or nonreconciling target cells; do not trim or change methods",
    "evidence_scope": "Current-resident past-year endpoint composition, not move hazards or policy effects",
}


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"))+"\n").encode()


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def predictions(panel):
    base = fit_state_baselines(panel)
    rows = []
    for geo in STATES:
        for age in AGES:
            local = [base[geo]["state_age"][age][c] for c in CATS]
            national = [base[geo]["national_age"][age][c] for c in CATS]
            blend = [ALPHA*a + (1-ALPHA)*b for a,b in zip(local, national)]
            rows.append([geo, age, [[str(p) for p in row] for row in (local, national, blend)]])
    return rows


def freeze():
    blobs = load_verified(ROOT)
    panel = extract_panel(blobs[PRIOR_TABLE], blobs["B07001.json"])
    rows = predictions(panel)
    return dict(schema="institutional-lab/acs-b07001-2025-freeze/v1",
                prediction_input_year=2024, outcome_year=2025,
                state_weight=str(ALPHA), weight_fit_transition=[2022, 2023],
                methods=list(METHODS), geographies=list(STATES),
                age_bins=list(AGES), categories=list(CATS),
                cells=len(rows), prediction_rows_sha256=digest(encoded(rows)),
                row_layout=["state_geoid", "age_label", "method_ordered_category_vectors"],
                prior_sources_sha256={n: digest(b) for n, b in blobs.items()},
                planned_target_sources=dict(table=TARGET_TABLE, metadata=TARGET_METADATA),
                scoring=PROTOCOL, target_outcomes_included=False, prospective_issuance=False)


def score_frozen(rows, packet, outcome_panel):
    """Score separately supplied, validated survey rows without fitting parameters."""
    if packet != freeze() or digest(encoded(rows)) != packet["prediction_rows_sha256"]:
        raise ValueError("Prediction rows or frozen design do not match origin-only inputs")
    counts = _panel_counts(outcome_panel)
    losses = {g: {m: F(0) for m in METHODS} for g in STATES}
    predictions_mass = {m: [F(0)] * len(CATS) for m in METHODS}
    state_totals = {g: 0 for g in STATES}
    for g, age, by_method in rows:
        values = counts[g][age]
        n = sum(values.values())
        state_totals[g] += n
        observed = [F(values[c], n) for c in CATS]
        for m, vector in zip(METHODS, by_method):
            forecast = [F(v) for v in vector]
            losses[g][m] += n*sum((x-y)**2 for x, y in zip(forecast, observed))
            for i, x in enumerate(forecast):
                predictions_mass[m][i] += n*x
    total = sum(state_totals.values())
    observed = [F(sum(row[c] for row in counts[GEO_ID].values()), total) for c in CATS]
    score = {m: dict(
        population_weighted_within_cell=fsum(float(losses[g][m]/total) for g in STATES),
        equal_state_within_cell=fsum(float(losses[g][m]/state_totals[g]/len(STATES)) for g in STATES),
        nationally_pooled=float(sum((x/total-y)**2 for x,y in zip(predictions_mass[m],observed))),
    ) for m in METHODS}
    by_state = {g: dict(score={m: float(v/state_totals[g]) for m,v in losses[g].items()},
                        winners=[m for m,v in losses[g].items() if v == min(losses[g].values())])
                for g in STATES}
    return dict(metrics=score, by_state=by_state)


if __name__ == "__main__":
    print(encoded(freeze()).decode(), end="")
