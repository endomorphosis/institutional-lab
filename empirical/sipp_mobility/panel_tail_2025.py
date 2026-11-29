"""Post-hoc tail-shape audit of the fixed 2025 SIPP mobility panel."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from math import comb, fsum, sqrt
from pathlib import Path

from .conditional_ratio import encoded
from .panel_brr_2025 import (
    POINT_PATH, POINT_HASH, REPLICATE_SOURCES, REPLICATES, SCALE, SITE, Z,
    december_replicates, incoming_domain, join,
)
from .panel_transport import key_for
from .panel_transport_2025 import ROOT, frozen_models, panel_for, records, sources
from .propensity_counts import _decode

BRR_PATH = 'validation/sipp_panel_brr_2025/report.json'
BRR_HASH = 'a77bd2cd5535df886d567d5f8466ddb93a266d108d44cfe0358ef2b59edbdb9d'
METRICS = ('pairs_exactly_two', 'pairs_three_plus', 'triples')
STATUS = ('all_reported_code_1', 'any_2_to_8_no_9', 'any_9')
CELLS = tuple(f'{metric}:{status}' for metric in METRICS for status in STATUS)


def receipt(root, path, expected):
    raw = (root / path).read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('frozen predecessor receipt hash mismatch: ' + path)
    return json.loads(raw)


def contribution(flags, statuses):
    """Counts of positive pair/triples, partitioned by participating status flags."""
    if (len(flags) != 11 or len(statuses) != 11
            or not all(x in (0, 1) for x in flags)
            or not all(1 <= x <= 9 for x in statuses)):
        raise ValueError('expected eleven flags and in-universe statuses')
    active = [s for flag, s in zip(flags, statuses) if flag]
    row = [0] * len(CELLS)
    for arity, bucket in ((2, 0 if len(active) == 2 else 1), (3, 2)):
        for codes in combinations(active, arity):
            status = 2 if 9 in codes else 0 if all(c == 1 for c in codes) else 1
            row[3*bucket + status] += 1
    return row


class Shape:
    def __init__(self, statuses, n=REPLICATES + 1):
        self.statuses = statuses
        self.counts = [[0] * n for _ in range(12)]
        self.cells = [[0] * n for _ in CELLS]
        self.people = [0] * 12
        self.units = [set() for _ in range(12)]
        self.unit_weights = defaultdict(lambda: [0, 0])

    def on_match(self, key, flags, weights):
        k = sum(flags)
        unit = key[0]
        self.people[k] += 1
        self.units[k].add(unit)
        self.unit_weights[unit][0] += weights[0]
        self.unit_weights[unit][1] += weights[0] * (comb(k, 2) if k >= 3 else 0)
        self.counts[k] = [a + b for a, b in zip(self.counts[k], weights)]
        status = self.statuses[key]
        row = contribution(flags, [status[m] for m in range(2, 13)])
        for i, n in enumerate(row):
            if n:
                self.cells[i] = [a + n*b for a, b in zip(self.cells[i], weights)]

    def support(self, total):
        tail_units = set().union(*self.units[3:])
        high = sum(w[1] for w in self.unit_weights.values())
        omit = [F(high - h, total - w) for w, h in self.unit_weights.values() if total > w]
        if sum(w for w, _ in self.unit_weights.values()) != total:
            raise ValueError('unit mass mismatch')
        return dict(
            people_by_flag_count=self.people,
            exactly_two_units=len(self.units[2]), three_plus_units=len(tail_units),
            units_in_both=len(tail_units & self.units[2]),
            max_unit_share_three_plus_pairs=encoded(F(max(h for _, h in self.unit_weights.values()), high))
            if high else None,
            omit_one_unit_three_plus_min=encoded(min(omit)) if omit else None,
            omit_one_unit_three_plus_max=encoded(max(omit)) if omit else None,
        )


def predict(month_rates, multiplier):
    """Exact coefficient of two and exact factorial moments of the frozen mixture."""
    scaled = [multiplier*q for q in month_rates]
    if len(scaled) != 11 or multiplier < 1 or any(not 0 <= p <= 1 for p in scaled):
        raise ValueError('infeasible frozen probability')
    p0, p1, p2 = F(1), F(), F()
    e1, e2, e3 = F(), F(), F()
    for q, p in zip(month_rates, scaled):
        p0, p1, p2 = p0*(1-p), p1*(1-p)+p0*p, p2*(1-p)+p1*p
        e1, e2, e3 = e1+q, e2+q*e1, e3+q*e2
    exactly_two = p2/multiplier
    return exactly_two, multiplier*e2 - exactly_two, multiplier**2*e3


def paired_summary(actual, predicted):
    diff = [a-b for a, b in zip(actual, predicted)]
    if len(diff) != REPLICATES + 1 or len(actual) != len(predicted):
        raise ValueError('full plus 240 paired replicate scores required')
    center = diff[0]
    # Deviations computed exactly, and the remaining variance/CI displayed in
    # floating point. This is exploratory, not the earlier simultaneous rule.
    variance = fsum(float((d-center)**2) for d in diff[1:])/60
    se = sqrt(variance)
    return dict(observed=encoded(actual[0]), predicted=encoded(predicted[0]), observed_minus_predicted=encoded(center),
                approximate_fay_se=se, approximate_two_sided_95=[float(center)-float(Z)*se, float(center)+float(Z)*se],
                positive_replicates=sum(d > 0 for d in diff[1:]), zero_replicates=sum(d == 0 for d in diff[1:]))


def analyze(previous_rows, counts, cells, models):
    if (len(previous_rows) != REPLICATES+1 or len(counts) != 12 or len(cells) != len(CELLS)
            or any(len(v) != len(previous_rows) for v in [*counts, *cells])):
        raise ValueError('unexpected aggregate dimensions')
    ratios = [[] for _ in METRICS]
    pred = {name: [[] for _ in METRICS] for name in models}
    for i, (total, joint, *monthly) in enumerate(previous_rows):
        cc = [v[i] for v in counts]
        ss = [v[i] for v in cells]
        if (total <= 0 or len(monthly) != 11 or any(v < 0 for v in cc+ss)
                or sum(cc) != total or sum(ss[:6]) != joint
                or sum(k*v for k,v in enumerate(cc)) != sum(monthly)):
            raise ValueError('parent aggregate conservation failed')
        expected = (cc[2], sum(comb(k,2)*cc[k] for k in range(3,12)),
                    sum(comb(k,3)*cc[k] for k in range(3,12)))
        if tuple(sum(ss[j:j+3]) for j in (0,3,6)) != expected:
            raise ValueError('status contribution partition failed')
        qs = [F(x,total) for x in monthly]
        for seq, mass in zip(ratios, expected):
            seq.append(F(mass,total))
        for name, m in models.items():
            for seq, value in zip(pred[name], predict(qs,m)):
                seq.append(value)
    total, joint, *monthly = previous_rows[0]
    return dict(
        main_exploratory_contrast='incoming_2023:pairs_three_plus',
        observed_three_plus_share_of_pairs=encoded(ratios[1][0] / F(joint,total)) if joint else None,
        observed_count_probabilities=[encoded(F(row[0],total)) for row in counts],
        observed_status_contributions={key: encoded(F(row[0],total)) for key,row in zip(CELLS,cells)},
        candidates={name: {metric: paired_summary(y, p) for metric,y,p in zip(METRICS,ratios,pred[name])}
                    for name in models},
    )


def evaluate(directory, root=ROOT):
    point = receipt(root, POINT_PATH, POINT_HASH)
    brr = receipt(root, BRR_PATH, BRR_HASH)
    models, _ = frozen_models(root)
    codes = defaultdict(dict)

    def primary():
        for row in records(directory,2025):
            if panel_for(row,2025) == 2025:
                month, status = row['MONTHCODE'], row['AMOVER']
                if month and status and month.isascii() and month.isdigit() and status.isascii() and status.isdigit():
                    codes[key_for(row)][int(month)] = int(status)
            yield row

    eligible, raw_december, domain = incoming_domain(primary())
    shape = Shape(codes)
    masses, audit = join(eligible, raw_december, december_replicates(directory), on_match=shape.on_match)
    old = [list(row) for row in zip(*masses)]
    if (old != brr['aggregates']['rows'] or brr['aggregates']['weight_scale'] != SCALE
            or audit != brr['join_audit'] or domain != brr['source_audit']):
        raise ValueError('complete parent Fay aggregate or join parity failed')
    result = analyze(old, shape.counts, shape.cells, models)
    prior = point['result']
    if ([_decode(x) for x in result['observed_count_probabilities']]
            != [_decode(x) for x in prior['observed']['counts']['distribution']]):
        raise ValueError('frozen observed count distribution parity failed')
    for name, candidate in result['candidates'].items():
        dist = [_decode(x) for x in prior['predictions'][name]['counts']['distribution']]
        direct = [dist[2], sum(comb(k,2)*dist[k] for k in range(3,12)),sum(comb(k,3)*dist[k] for k in range(3,12))]
        if [_decode(candidate[k]['predicted']) for k in METRICS] != direct:
            raise ValueError('frozen model count distribution parity failed')
    return dict(
        predecessors={POINT_PATH: POINT_HASH, BRR_PATH: BRR_HASH},
        primary_sources=sources(2025),
        replicate_sources={k: dict(url=f'{SITE}/{p}/{k}', sha256=h) for k,(p,h) in REPLICATE_SOURCES.items()},
        source_audit=domain, support=shape.support(masses[0][0]),
        aggregates=dict(weight_scale=SCALE, count_columns=list(range(12)), status_columns=CELLS,
                        counts=[list(row) for row in zip(*shape.counts)],
                        status=[list(row) for row in zip(*shape.cells)]),
        scope='post-hoc within the same selected target histories; no new holdout, refit or ranking change',
        result=result,
    )


if __name__ == '__main__':
    import sys

    if len(sys.argv) != 2:
        raise SystemExit('usage: python -m empirical.sipp_mobility.panel_tail_2025 INPUT_DIR')
    print(json.dumps(evaluate(sys.argv[1]), sort_keys=True, indent=2))
