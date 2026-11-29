"""Audit the residence-ID and mover recodes on the frozen incoming SIPP cohort."""
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path

from .conditional_ratio import encoded
from .ingest import integer
from .panel_brr_2025 import POINT_HASH, POINT_PATH, incoming_domain
from .panel_tail_2025 import receipt
from .panel_transport import FIELDS, key_for
from .panel_transport_2025 import ROOT, panel_for, records, sources
from .propensity_counts import _decode

TAIL_PATH = 'validation/sipp_panel_tail_2025/report.json'
TAIL_HASH = '55c65988399ec12656f554d37465722daab6f00b8a5e843ae3ddd442d1d5139d'
LABELS = ('same', 'changed', 'unknown')
EXTRA_FIELDS = ('ERESIDENCEID', 'ARESIDENCEID')


def normalize_id(residence, status):
    address = integer(residence, range(100001, 401000), 'ERESIDENCEID')
    flag = integer(status, range(10), 'ARESIDENCEID')
    return (address if flag not in (None, 0) else None), flag


def compare(before, after, reported_only=False):
    if any(address is None or (reported_only and status != 1) for address, status in (before, after)):
        return 2
    return int(before[0] != after[0])


def measures(table):
    """Support, missing-label bounds, and directional rates in the same unit."""
    a, b = table
    total = sum(a) + sum(b)
    known_agree = a[0] + b[1]
    unknown = a[2] + b[2]

    def rate(num, den):
        return encoded(F(num, den)) if den else None

    return dict(
        unknown_share=rate(unknown,total),
        agreement_on_known=rate(known_agree,total-unknown),
        match_bounds_ignoring_missingness_model=[rate(known_agree,total),rate(known_agree+unknown,total)],
        changed_among_known_flagged=rate(b[1],b[0]+b[1]),
        changed_among_known_unflagged=rate(a[1],a[0]+a[1]),
    )


def summarize(eligible, metadata):
    table, strict, statuses = ([[[0]*size for _ in range(2)] for _ in range(2)] for size in (3,3,9))
    full_mass = F()
    month_masses, count_masses = [F()]*11, [F()]*12
    count_people = [0]*12
    tail = dict(
        people=0, all_three_flagged_months_address_comparable=0, all_three_flagged_months_id_changed=0,
        exactly_three_id_changes_known_months=0, exactly_three_id_changes_fully_comparable_history=0,
        same_month_matches=0, positives_same_id=0, positives_unknown_id=0, unflagged_id_changes=0,
    )
    for key, (flags, weight) in eligible.items():
        code = metadata[key]
        ids = [normalize_id(code[m][0],code[m][1]) for m in range(1,13)]
        k = sum(flags)
        full_mass += weight
        count_people[k] += 1
        count_masses[k] += weight
        aligned = []
        for i, flag in enumerate(flags):
            c = compare(ids[i],ids[i+1])
            s = compare(ids[i],ids[i+1],reported_only=True)
            m = integer(code[i+2][2], range(1,10), 'AMOVER')
            if m is None:
                raise ValueError('missing eligible mover status')
            aligned.append(c)
            month_masses[i] += flag * weight
            for grid,j in ((table,c),(strict,s),(statuses,m-1)):
                grid[0][flag][j] += 1
                grid[1][flag][j] += weight
        if k == 3:
            matched = [c for flag,c in zip(flags,aligned) if flag]
            tail['people'] += 1
            tail['all_three_flagged_months_address_comparable'] += 2 not in matched
            tail['all_three_flagged_months_id_changed'] += matched.count(1) == 3
            tail['exactly_three_id_changes_known_months'] += aligned.count(1) == 3
            tail['exactly_three_id_changes_fully_comparable_history'] += aligned.count(1) == 3 and 2 not in aligned
            tail['same_month_matches'] += matched.count(1)
            tail['positives_same_id'] += matched.count(0)
            tail['positives_unknown_id'] += matched.count(2)
            tail['unflagged_id_changes'] += aligned.count(1) - matched.count(1)
    if full_mass <= 0:
        raise ValueError('positive adult domain weight required')
    if not all([sum(row) for row in g] == [sum(row) for row in base]
               for grid in (strict,statuses) for g,base in zip(grid,table)):
        raise ValueError('inconsistent aggregate cross-tab margins')
    if sum(map(sum,table[0])) != len(eligible)*11 or sum(map(sum,table[1])) != 11*full_mass:
        raise ValueError('inconsistent opportunity denominator')

    def result(grid):
        raw, weighted = grid
        return dict(people_months=raw, december_weight_mass=[[encoded(x) for x in row] for row in weighted])

    return dict(
        total_person_weight=encoded(full_mass),
        month_mover_rates=[encoded(m/full_mass) for m in month_masses],
        people_by_mover_month_count=count_people,
        weighted_mover_month_count_probabilities=[encoded(x/full_mass) for x in count_masses],
        rows=['unflagged', 'flagged'], residence_columns=LABELS, amover_columns=list(range(1,10)),
        amover_by_mover=result(statuses),
        address_id=dict(**result(table), raw_metrics=measures(table[0]), weighted_metrics=measures(table[1])),
        address_id_both_status_one=dict(**result(strict),raw_metrics=measures(strict[0]), weighted_metrics=measures(strict[1])),
        exactly_three_flagged_months=tail,
    )


def evaluate(directory, root=ROOT):
    point = receipt(root,POINT_PATH,POINT_HASH)
    tail = receipt(root,TAIL_PATH,TAIL_HASH)
    metadata = defaultdict(dict)

    def observed_rows():
        for row in records(directory,2025,fields=(*FIELDS,*EXTRA_FIELDS)):
            if panel_for(row,2025) == 2025:
                month = integer(row['MONTHCODE'],range(1,13),'MONTHCODE')
                metadata[key_for(row)][month] = (row['ERESIDENCEID'],row['ARESIDENCEID'],row['AMOVER'])
            yield row

    eligible, _, domain = incoming_domain(observed_rows())
    out = summarize(eligible, metadata)
    orig = point['result']
    equal = lambda a,b: [_decode(x) for x in a] == [_decode(x) for x in b]
    if (domain != tail['source_audit'] or _decode(out['total_person_weight']) != _decode(orig['target_weight'])
            or not equal(out['month_mover_rates'],orig['target_month_rates'])
            or not equal(out['weighted_mover_month_count_probabilities'],orig['observed']['counts']['distribution'])
            or out['people_by_mover_month_count'] != tail['support']['people_by_flag_count']):
        raise ValueError('frozen population, mover marginals, or count parity failed')
    return dict(predecessors={POINT_PATH:POINT_HASH,TAIL_PATH:TAIL_HASH}, primary_sources=sources(2025),
                scope='edited measurement concordance on the fixed incoming adult domain, not a new holdout',
                source_audit=domain, result=out)


if __name__ == '__main__':
    import sys

    if len(sys.argv) != 2:
        raise SystemExit('usage: python -m empirical.sipp_mobility.panel_residence_2025 INPUT_DIR')
    print(json.dumps(evaluate(Path(sys.argv[1])), sort_keys=True, indent=2))
