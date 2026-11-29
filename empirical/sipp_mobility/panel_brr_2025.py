"""Paired Census Fay BRR for the frozen SIPP incoming-panel midpoint margins."""
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from itertools import combinations
import json
from math import sqrt
from pathlib import Path
import zipfile

from .conditional_ratio import encoded
from .ingest import integer
from .panel_transport import keyed_complete_histories, key_for
from .panel_transport_2025 import RAW_INCOMING, ROOT, frozen_models, panel_for, records, sources
from .propensity_counts import _decode

REPLICATES = 240
SCALE = 10**12
Z = F('1.959963984540054')  # one-sided alpha=.025, for two lower bounds
FAY_FACTOR = F(1, 2)
FINAL_RECONCILIATION_LIMIT = F(1, 2_000_000)  # half the dictionary’s nominal decimal unit
POINT_PATH = 'validation/sipp_panel_transport_2025/report.json'
POINT_HASH = '9bad183331bba4c103a2da4d00bccde52132ad78c3b0a8d785bde2aa1a9f0b5a'
SITE = 'https://www2.census.gov/programs-surveys/sipp'
REPLICATE_SOURCES = {
    'rw2025_csv.zip': (
        'data/datasets/2025',
        '3bf35c17723de10697d581d1122fda4d7cdecb34c6f9e9dfcb18ddc561c7c6b6'),
    'rw2025_schema.json': (
        'data/datasets/2025',
        '9a7c9ddfa1344f96a65425590a4efc34919a131a34b669f0fa89a075dd85c6e9'),
    'rw2025_dictionary.txt': (
        'tech-documentation/data-dictionaries/2025',
        '818e434ae1ac25b0be5b370826950ca46d2f538e38c49860a28e6cc25d2a8d60'),
}
KEY_FIELDS = ('ssuid', 'pnum', 'spanel', 'swave', 'monthcode')
EXPECTED_HEADER = (*KEY_FIELDS, *(f'repwgt{i}' for i in range(REPLICATES + 1)))


def weight_units(text):
    """Read nonnegative released decimal weights as exact integer units."""
    whole, dot, fraction = text.strip().partition('.')
    if (not whole.isascii() or not whole.isdigit() or int(whole) >= 10**7
            or (dot and (not fraction.isascii() or not fraction.isdigit() or len(fraction) > 12))):
        raise ValueError('invalid replicate weight decimal')
    return int(whole) * SCALE + int(fraction.ljust(12, '0'))


def december_replicates(directory):
    directory = Path(directory)
    for name, (_, expected) in REPLICATE_SOURCES.items():
        digest = sha256()
        with (directory / name).open('rb') as f:
            for block in iter(lambda: f.read(1048576), b''):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise ValueError(f'replicate source hash mismatch: {name}')
    schema = tuple(x['name'].lower() for x in json.loads((directory / 'rw2025_schema.json').read_text()))
    if schema != EXPECTED_HEADER:
        raise ValueError('replicate schema mismatch')
    with zipfile.ZipFile(directory / 'rw2025_csv.zip') as archive:
        if archive.namelist() != ['rw2025.csv']:
            raise ValueError('unexpected replicate archive members')
        with archive.open('rw2025.csv') as binary, io.TextIOWrapper(binary, encoding='utf-8-sig', newline='') as data:
            reader = csv.reader(data, delimiter='|', strict=True)
            if tuple(x.lower() for x in next(reader, ())) != schema:
                raise ValueError('replicate header/schema mismatch')
            for row in reader:
                if len(row) != len(schema):
                    raise ValueError('replicate row width mismatch')
                key = dict(zip((name.upper() for name in KEY_FIELDS), (v.strip() for v in row[:5])))
                panel = panel_for(key, 2025)
                month = integer(key['MONTHCODE'], range(1, 13), 'MONTHCODE')
                if month is None:
                    raise ValueError('missing replicate month')
                if month == 12:
                    yield key_for(key), panel, row[5:]


def incoming_domain(primary):
    raw_december = set()

    def selected():
        for r in primary:
            if panel_for(r, 2025) == 2025:
                key = key_for(r)
                if r['MONTHCODE'] == '12':
                    raw_december.add(key)
                yield key, r

    eligible, audit = keyed_complete_histories(selected())
    if audit['incoming_people'] != RAW_INCOMING:
        raise ValueError('documented incoming count mismatch')
    return eligible, raw_december, audit


def join(eligible, raw_december, december_rows, replicates=REPLICATES, *, on_match=None):
    """Return aggregates; an optional observer gets immutable matched in-memory rows."""
    seen = set()
    matched = set()
    total, joint = [0] * (replicates + 1), [0] * (replicates + 1)
    monthly = [[0] * (replicates + 1) for _ in range(11)]
    zeros = [0] * (replicates + 1)
    other = Counter()
    ineligible = ineligible_positive = 0
    mismatches = 0
    max_discrepancy = F()
    sum_discrepancy = F()
    sum_absolute_discrepancy = F()
    for key, panel, raw in december_rows:
        if key in seen:
            raise ValueError('duplicate replicate December key')
        seen.add(key)
        if panel != 2025:
            if key in raw_december:
                raise ValueError('replicate panel/wave disagrees with primary')
            other[panel] += 1
            continue
        if key not in raw_december:
            raise ValueError('replicate incoming December key absent from primary')
        if len(raw) != replicates + 1:
            raise ValueError('replicate weight count mismatch')
        if key not in eligible:
            ineligible += 1
            ineligible_positive += weight_units(raw[0]) > 0
            continue
        flags, base = eligible[key]
        w = [weight_units(s) for s in raw]
        # Census examples center the variance at the primary WPFINWGT estimate.
        # Keep released REPWGT0 as a reconciliation field, never as a substitute.
        discrepancy = F(w[0], SCALE) - base
        if abs(discrepancy) > FINAL_RECONCILIATION_LIMIT:
            raise ValueError('REPWGT0 mismatch exceeds half a nominal decimal unit')
        mismatches += discrepancy != 0
        max_discrepancy = max(max_discrepancy, abs(discrepancy))
        sum_discrepancy += discrepancy
        sum_absolute_discrepancy += abs(discrepancy)
        scaled_base = base * SCALE
        if scaled_base.denominator != 1:
            raise ValueError('primary precision above exact weight scale')
        w[0] = scaled_base.numerator
        matched.add(key)
        if on_match is not None:
            on_match(key, tuple(flags), tuple(w))
        active = [i for i, flag in enumerate(flags) if flag]
        pairs = len(active) * (len(active) - 1) // 2
        for j, n in enumerate(w):
            total[j] += n
            zeros[j] += n == 0
            joint[j] += n * pairs
        for i in active:
            monthly[i] = [x + n for x, n in zip(monthly[i], w)]
    if matched != eligible.keys():
        raise ValueError('eligible histories missing December replicate weights')
    if any(t <= 0 for t in total):
        raise ValueError('nonpositive replicate domain mass')
    return [total, joint, *monthly], dict(
        eligible_matches=len(matched), eligible_missing=0, eligible_final_weight_mismatches=mismatches,
        repwgt0_max_absolute_difference=encoded(max_discrepancy),
        repwgt0_reconciliation_limit=encoded(FINAL_RECONCILIATION_LIMIT),
        repwgt0_signed_difference_sum=encoded(sum_discrepancy),
        repwgt0_absolute_difference_sum=encoded(sum_absolute_discrepancy),
        other_panel_december={str(k): v for k, v in other.items()}, incoming_ineligible_matches=ineligible,
        incoming_ineligible_with_positive_final=ineligible_positive,
        incoming_ineligible_missing=len(raw_december - eligible.keys()) - ineligible,
        eligible_zero_weights=zeros,
    )


def estimates(masses):
    """From absolute weight masses, recompute J and S together in every replicate."""
    total, joint, *monthly = masses
    if (len(monthly) != 11 or len(total) < 2 or any(len(v) != len(total) for v in [joint, *monthly])
            or any(n <= 0 for n in total)):
        raise ValueError('inconsistent aggregate dimensions or nonpositive total')
    j = [F(a, d) for a, d in zip(joint, total)]
    s = [F(sum(a*b for a, b in combinations(months, 2)), d*d)
         for months, d in zip(zip(*monthly), total)]
    return j, s


def lower_bound(series):
    """Use the exact squared comparison for strict separation at the fixed z."""
    full, *reps = series
    if len(reps) != REPLICATES:
        raise ValueError('exactly 240 replicate estimates required')
    variance = sum(((x - full)**2 for x in reps), F()) / (REPLICATES * (1 - FAY_FACTOR)**2)
    se = sqrt(float(variance))
    return dict(point=encoded(full), variance=float(variance), standard_error=se,
                simultaneous_approx_lower=float(full) - float(Z) * se,
                strictly_positive_lower=full > 0 and full**2 > Z**2 * variance,
                negative_replicates=sum(x < 0 for x in reps), tied_replicates=sum(x == 0 for x in reps))


def analyze(masses, models):
    j, s = estimates(masses)
    a, b, c = (models[n] for n in ('independence', 'incoming_2023', 'all_panels_2022'))
    if not a < b < c or any(x <= 0 for x in s):
        raise ValueError('ordered multipliers and positive pair baseline required in every replicate')
    low, high = (a + b)/2, (b + c)/2
    lower = lower_bound([x - low*y for x, y in zip(j, s)])
    upper = lower_bound([high*y - x for x, y in zip(j, s)])
    return dict(observed_pair_sum=encoded(j[0]), independent_pair_sum=encoded(s[0]),
                observed_multiplier=encoded(j[0]/s[0]), lower_multiplier_boundary=encoded(low),
                upper_multiplier_boundary=encoded(high), lower_margin=lower, upper_margin=upper,
                wins_both_boundaries=lower['strictly_positive_lower'] and upper['strictly_positive_lower'],
                replicates_strictly_nearest=sum(low*y < x < high*y for x, y in zip(j[1:], s[1:])))


def evaluate(directory, root=ROOT):
    payload = (root / POINT_PATH).read_bytes()
    if sha256(payload).hexdigest() != POINT_HASH:
        raise ValueError('frozen point receipt hash mismatch')
    prior = json.loads(payload)
    models, _ = frozen_models(root)
    eligible, dec, domain = incoming_domain(records(directory, 2025))
    if domain != {k: prior['source_audit'][k] for k in domain}:
        raise ValueError('primary domain audit disagrees with frozen point receipt')
    masses, audit = join(eligible, dec, december_replicates(directory))
    result = analyze(masses, models)
    full, _, *monthly = masses
    old = prior['result']
    if (F(full[0], SCALE) != _decode(old['target_weight'])
            or [F(row[0], full[0]) for row in monthly] != [_decode(v) for v in old['target_month_rates']]
            or _decode(result['observed_pair_sum']) != _decode(old['observed']['values']['pair_sum'])
            or _decode(result['independent_pair_sum']) != _decode(old['predictions']['independence']['values']['pair_sum'])):
        raise ValueError('exact full-sample aggregate differs from frozen point receipt')
    return dict(
        point_receipt=dict(path=POINT_PATH, sha256=POINT_HASH),
        primary_sources=sources(2025),
        replicate_sources={k: dict(url=f'{SITE}/{p}/{k}', sha256=h) for k, (p, h) in REPLICATE_SOURCES.items()},
        source_audit=domain, join_audit=audit, candidate_multipliers={k: encoded(v) for k,v in models.items()},
        design=dict(fay=encoded(FAY_FACTOR), replicates=REPLICATES, variance_multiplier=encoded(F(1, 60)),
                    simultaneous_one_sided_family_alpha=0.05, normal_critical_value=encoded(Z),
                    scope='selected incoming complete adults; target-sample variance only'),
        aggregates=dict(weight_scale=SCALE, columns=['total', 'joint_pair_mass', *range(2, 13)],
                        rows=[list(row) for row in zip(*masses)]),
        result=result,
    )


if __name__ == '__main__':
    import sys

    if len(sys.argv) != 2:
        raise SystemExit('usage: python -m empirical.sipp_mobility.panel_brr_2025 INPUT_DIR')
    print(json.dumps(evaluate(sys.argv[1]), sort_keys=True, indent=2))
