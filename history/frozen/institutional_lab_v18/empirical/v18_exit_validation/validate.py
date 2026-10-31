"""Recompute public summary-estimate intervals, NOT an independent RCT replication.
No fitting to v17, no inference about sovereignty, and no subgroup/genetic analysis.
"""
import json
import math
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def _required_text(obj, key, context):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context}.{key} must be nonempty text")


def _finite_number(row, key, context):
    value = row.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{context}.{key} must be a finite number, not bool")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        raise ValueError(f"{context}.{key} must be finite")
    return value


def evaluate(data):
    if not isinstance(data, dict):
        raise ValueError("data must be an object")
    for key in ('study', 'doi', 'source_url', 'accessed_utc_date', 'provenance', 'units'):
        _required_text(data, key, 'data')
    rows = data.get('rows')
    if not isinstance(rows, list) or not rows:
        raise ValueError("data.rows must be a nonempty list")
    results = []
    seen = set()
    for i, row in enumerate(rows):
        context = f"rows[{i}]"
        if not isinstance(row, dict):
            raise ValueError(f"{context} must be an object")
        for key in ('id', 'figure'):
            _required_text(row, key, context)
        if row['id'] in seen:
            raise ValueError(f"{context}.id must be unique")
        seen.add(row['id'])
        page = row.get('pdf_page_1based')
        if isinstance(page, bool) or not isinstance(page, int) or page < 1:
            raise ValueError(f"{context}.pdf_page_1based must be a positive integer")
        for key in ('control_percent', 'adjusted_treated_percent', 'effect_pp', 'robust_se_pp'):
            _finite_number(row, key, context)
        for key in ('control_percent', 'adjusted_treated_percent'):
            if not 0 <= row[key] <= 100:
                raise ValueError(f"{context}.{key} must lie in [0, 100]")
        if row['robust_se_pp'] <= 0:
            raise ValueError(f"{context}.robust_se_pp must be positive")
        if abs(row['adjusted_treated_percent'] - row['control_percent'] - row['effect_pp']) >= .11:
            raise ValueError(f"{context} rounded means and effect are inconsistent")
        e, se = row['effect_pp'], row['robust_se_pp']
        lo, hi = e-1.96*se, e+1.96*se
        if not math.isfinite(lo) or not math.isfinite(hi):
            raise ValueError(f"{context} interval overflow")
        results.append({'id':row['id'], 'effect_pp':e,
                        'approx_normal_95_interval_pp':[round(lo,3),round(hi,3)],
                        'excludes_zero':not (lo <= 0 <= hi)})
    return {'status':'published_summary_arithmetic_validated_not_microdata_replicated',
            'method':'normal 1.96 Wald interval using published rounded robust standard errors; not exact randomization inference; no multiplicity adjustment',
            'results':results,
            'transportability':'Local randomized mobility-assistance effects, not sovereign exit rates or ESS evidence. No pooled estimate: Phase 2 arms share controls.'}

if __name__ == '__main__':
    result = evaluate(json.loads((ROOT/'observed_aggregates.json').read_text()))
    (ROOT/'validation_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
