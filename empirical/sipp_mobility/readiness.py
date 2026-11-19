"""No population estimator: released-weight coverage and fixed-cohort sensitivity."""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import json
from pathlib import Path

from .ingest import FIELDS, normalize, read_records
from .observe import ratio


def repeat_bounds(ones, observed, opportunities=11):
    """Sharp indicator extrema over independent missing binary flag completions."""
    if any(type(x) is not int for x in (ones, observed, opportunities)) or not 0 <= ones <= observed <= opportunities:
        raise ValueError('integer counts 0 <= ones <= observed <= opportunities required')
    return int(ones >= 2), int(ones + opportunities - observed >= 2)


def weight(value):
    # Exact decimal parsing, no rounding or sums of repeated monthly weights.
    try:
        d = Decimal(value)
    except (InvalidOperation, TypeError):
        raise ValueError('invalid weight') from None
    if not d.is_finite() or d < 0:
        raise ValueError('nonnegative finite weight required')
    return Fraction(d)


def fraction(value):
    return dict(numerator=value.numerator, denominator=value.denominator)


def audit(records):
    people = defaultdict(list)
    december_keys = set()
    panels = {}
    for row in records:
        if set(row) != set(FIELDS) | {'WPFINWGT'}:
            raise ValueError('exact fields plus WPFINWGT required')
        if row['MONTHCODE'] == '12':
            key = (row['SSUID'], row['PNUM'])
            if key in december_keys: raise ValueError('duplicate December person')
            december_keys.add(key)
            w = weight(row['WPFINWGT'])
            p = panels.setdefault(row['SPANEL'], dict(people=0, positive_weight_people=0, weight_sum=Fraction(0)))
            p['people'] += 1
            p['positive_weight_people'] += w > 0
            p['weight_sum'] += w
        if row['SWAVE'] == '1':
            people[(row['SSUID'],row['PNUM'])].append({f:row[f] for f in FIELDS})
    counts = Counter()
    agreement = Counter({f'id_repeat_{a}_flag_repeat_{b}': 0 for a in (0,1) for b in (0,1)})
    for rows in people.values():
        d = normalize(rows)['diagnostic']
        if d['baseline_adults'] == 0: continue
        counts['baseline_adults'] += 1
        t = d['totals']
        lo, hi = repeat_bounds(t['flagged_move_months'], t['flag_observed_months'])
        counts['repeat_flag_lower'] += lo
        counts['repeat_flag_upper'] += hi
        counts['complete_flag_people'] += t['complete_flag_histories']
        counts['incomplete_flag_people'] += 1-t['complete_flag_histories']
        counts['observed_flag_months'] += t['flag_observed_months']
        counts['missing_flag_months'] += 11-t['flag_observed_months']
        if t['complete_flag_histories'] and t['complete_residence_histories']:
            a, b = t['repeat_residence_change_people'], t['repeat_flagged_people']
            agreement[f'id_repeat_{a}_flag_repeat_{b}'] += 1
        else:
            counts['excluded_from_complete_definition_comparison'] += 1
    for p in panels.values(): p['weight_sum'] = fraction(p['weight_sum'])
    n = counts['baseline_adults']
    return dict(weight_audit_scope='all released panels, one December weight per person',
                outcome_scope='wave one only; January adult domestic in-frame cohort',
                december_weight_audit=dict(sorted(panels.items())),
                fixed_cohort=dict(sorted(counts.items())),
                complete_definition_table=dict(sorted(agreement.items())),
                repeat_flag_share_bounds=[ratio(counts['repeat_flag_lower'],n), ratio(counts['repeat_flag_upper'],n)],
                population_estimation_ready=False,
                blockers=['wave-one-only target excludes other overlapping panels',
                          'baseline January selection is not the December interviewed population',
                          'replicate weights have not been acquired or joined',
                          'edited flags and missing outcomes require explicit interpretation'],
                interpretation='unweighted bounds over binary completions of suppressed/unobserved flags; not confidence intervals or missing people outside release')


def evaluate(source_dir):
    manifest=json.loads(Path(__file__).with_name('manifest.json').read_text())
    return dict(source=manifest, result=audit(read_records(source_dir, extra_fields=('WPFINWGT',))))


if __name__ == '__main__':
    import sys
    print(json.dumps(evaluate(sys.argv[1]), sort_keys=True, indent=2))
