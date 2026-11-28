"""Oregon 2024 ACS PUMS paired score against fixed 2023 B07001 predictions."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
import json
from pathlib import Path
import zipfile

from empirical.pums_mobility.age_profile import age_bin
from empirical.pums_mobility.pilot import WEIGHTS, integer, sdr, verified
from empirical.residential_mobility.geographic import STATE_CODES, load_state_prior
from empirical.residential_mobility.ingest import AGES, ROOT
from validation.acs_mobility_2025.freeze import ALPHA, digest, predictions

HERE = Path(__file__).resolve().parent
STATE = '41'
GEO = '0400000US' + STATE
ARCHIVE_URL = ('https://www2.census.gov/programs-surveys/acs/data/pums/'
               '2024/1-Year/csv_por.zip')
VERIFICATION = ROOT.parent / 'v21' / 'pums' / 'pums_estimates_24.csv'
VERIFY_URL = ('https://www2.census.gov/programs-surveys/acs/tech_docs/pums/'
              'estimates/pums_estimates_24.csv')
CATEGORIES = ('same_house', 'same_state_move', 'different_state', 'from_abroad')
CHECKS = {'all': 'Total population', 'gq': 'GQ population (RELSHIPP=37-38)',
          'age_0_4': 'Age 0-4', 'age_20_24': 'Age 20-24'}
DOMESTIC = {'0'+code for code in STATE_CODES}
# Only MIGSP codes from the Census 2024 1-year PUMS dictionary, not a range.
OUTSIDE = frozenset((
    '109 110 111 113 114 120 134 138 139 163 164 200 207 210 215 217 233 240 '
    '243 247 251 252 253 301 303 312 313 314 317 327 329 332 333 344 362 364 '
    '365 370 373 374 440 467 468 469 555'
).split())
SCHEMA = 'institutional-lab/acs-pums-oregon-four-category/v1'


def encode(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n').encode()


def classify(age, mig, origin):
    if age == 0 and not mig and not origin:
        return None
    if not 1 <= age <= 99:
        raise ValueError('Invalid age/mobility universe')
    if mig == '1' and not origin:
        return 0
    if mig == '3':
        if origin == '0'+STATE:
            return 1
        if origin in DOMESTIC:
            return 2
        if origin == '072':
            return 3  # B07001 US from-abroad includes Puerto Rico.
    if mig == '2' and origin in OUTSIDE:
        return 3  # Outside US/PR, including coded Island Areas.
    raise ValueError('Inconsistent MIG / MIGSP combination')


def aggregate(raw):
    """Retain cell counts and paired weight masses only, never identifiers."""
    checks = {name: [0]*81 for name in CHECKS}
    groups = {age: dict(sample_records=[0]*4, mass=[[0]*81 for _ in CATEGORIES])
              for age in AGES}
    records = gq_eligible = 0
    seen = set()
    member = 'psam_p41.csv'
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist().count(member) != 1:
            raise ValueError('Require one Oregon person CSV')
        with archive.open(member) as file:
            reader = csv.DictReader(io.TextIOWrapper(file, encoding='utf-8-sig', newline=''))
            required = {'RT', 'STATE', 'SERIALNO', 'SPORDER', 'AGEP', 'RELSHIPP',
                        'MIG', 'MIGSP', *WEIGHTS}
            columns = reader.fieldnames or []
            if not required <= set(columns) or len(columns) != len(set(columns)):
                raise ValueError('Missing or duplicate person columns')
            for row in reader:
                if (None in row or None in row.values() or row['RT'] != 'P'
                        or row['STATE'] != STATE):
                    raise ValueError('Malformed or out-of-frame person row')
                person = (row['SERIALNO'], integer(row['SPORDER']))
                if not person[0] or person[1] < 1 or person in seen:
                    raise ValueError('Missing or duplicate person identity')
                seen.add(person)
                age, relationship = integer(row['AGEP']), integer(row['RELSHIPP'])
                if not 20 <= relationship <= 38:
                    raise ValueError('Invalid relationship')
                category = classify(age, row['MIG'], row['MIGSP'])
                weights = [integer(row[k]) for k in WEIGHTS]
                if weights[0] <= 0:
                    raise ValueError('Nonpositive full person weight')
                records += 1
                is_gq = relationship in (37, 38)
                for key, include in (('all', True), ('gq', is_gq),
                                     ('age_0_4', age <= 4), ('age_20_24', 20 <= age <= 24)):
                    if include:
                        checks[key] = [a+b for a,b in zip(checks[key], weights)]
                if category is not None:
                    gq_eligible += is_gq
                    g = groups[age_bin(age)]
                    g['sample_records'][category] += 1
                    g['mass'][category] = [a+b for a,b in zip(g['mass'][category], weights)]
    return dict(schema=SCHEMA, state=STATE, year=2024, weight_columns=list(WEIGHTS),
                groups=groups, checks=checks, records=records, gq_eligible=gq_eligible)


def collapse(vector):
    a,b,c,d,e = map(F, vector)
    return (a, b+c, d, e)


def prior_predictions():
    panel, sources = load_state_prior()
    vectors = {age: [collapse(row) for row in methods]
               for geo,age,methods in predictions(panel) if geo == GEO}
    models = {a: (m[0], m[2]) for a,m in vectors.items()}
    return models, {n:digest(b) for n,b in sources.items()}


def report(data, models, verification):
    if (data['schema'], data['state'], data['year'], data['weight_columns']) != (
            SCHEMA, STATE, 2024, list(WEIGHTS)) or set(data['groups']) != set(AGES):
        raise ValueError('Wrong target aggregate frame or weight order')
    if set(models) != set(AGES) or any(
            len(pair) != 2 or any(len(p) != 4 or sum(p) != 1 or min(p) < 0 for p in pair)
            for pair in models.values()):
        raise ValueError('Incomplete or invalid fixed prediction vectors')
    by_age = data['groups']
    eligible = 0
    for cell in by_age.values():
        counts, mass = cell['sample_records'], cell['mass']
        if (len(counts) != 4 or any(type(n) is not int or n < 0 for n in counts)
                or len(mass) != 4 or any(len(v) != 81 or type(v[0]) is not int
                    or v[0] < 0 or any(type(x) is not int for x in v) for v in mass)
                or any(sum(w) <= 0 for w in zip(*mass))
                or any((not n and any(w)) or (n and w[0] < n) for n,w in zip(counts,mass))):
            raise ValueError('Invalid target counts, masses or denominator')
        eligible += sum(counts)
    if not 0 <= data['gq_eligible'] <= eligible <= data['records']:
        raise ValueError('Invalid target record totals')
    out = [[], []]
    excess = [F(0), F(0)]
    for k in range(81):
        total = 0
        loss = [F(0), F(0)]
        for age in AGES:
            masses = [v[k] for v in by_age[age]['mass']]
            n = sum(masses)
            total += n
            # One-hot expected Brier, less the common outcome-only term 1.
            for j,p in enumerate(models[age]):
                loss[j] += n*sum(x*x for x in p) - 2*sum(x*w for x,w in zip(p,masses))
                if k == 0:
                    excess[j] += n*sum((x-F(w,n))**2 for x,w in zip(p,masses))
        if k == 0:
            excess = [value/total for value in excess]
        for j in range(2):
            out[j].append(1+loss[j]/total)
    difference = [a-b for a,b in zip(*out)]
    if excess[0]-excess[1] != difference[0]:
        raise ArithmeticError('Paired expected and excess scores disagree')
    stats = sdr(difference, allow_zero=True)
    return dict(eligible_records=eligible, gq_eligible_records=data['gq_eligible'],
                full_weighted_population=sum(v[0] for g in by_age.values() for v in g['mass']),
                category_sample_records={c:sum(g['sample_records'][i] for g in by_age.values())
                                         for i,c in enumerate(CATEGORIES)},
                full_expected_brier=dict(state_age=float(out[0][0]), fixed_blend=float(out[1][0])),
                full_excess_brier=dict(state_age=float(excess[0]), fixed_blend=float(excess[1])),
                state_minus_blend=stats, normal_interval_90=[
                    stats['estimate']-stats['moe_90'], stats['estimate']+stats['moe_90']],
                replicate_differences=[str(x) for x in difference],
                estimated_variance_zero=(stats['standard_error'] == 0),
                official_verification=check_official(data['checks'], verification))


def check_official(checks, source):
    if set(checks) != set(CHECKS):
        raise ValueError('Incomplete official cross-check groups')
    rows = list(csv.DictReader(io.StringIO(source.decode('utf-8-sig'))))
    result = {}
    for group, label in CHECKS.items():
        found = [r for r in rows if r['STATE'] == STATE and r['CHARACTERISTIC'] == label]
        if len(found) != 1:
            raise ValueError('Missing or duplicate official verification row')
        stats = sdr(checks[group], allow_zero=True)
        official = [int(found[0]['PUMS_'+k+'_24']) for k in ('EST','SE','MOE')]
        if (stats['estimate'] != official[0] or abs(stats['standard_error']-official[1]) > .5
                or abs(stats['moe_90']-official[2]) > .5):
            raise ValueError('Official PUMS verification mismatch: '+group)
        result[group] = official
    return result


def evaluate(source_zip=None):
    models, source_hashes = prior_predictions()
    manifest = json.loads((HERE/'manifest.json').read_bytes())
    normalized = verified((HERE/'aggregates.json').read_bytes(), manifest['aggregates'])
    verification = verified(VERIFICATION.read_bytes(), manifest['verification'])
    data = json.loads(normalized)
    if (manifest['archive']['url'] != ARCHIVE_URL
            or manifest['verification']['url'] != VERIFY_URL):
        raise ValueError('Unexpected input source URL')
    if source_zip is not None:
        raw = verified(Path(source_zip).read_bytes(), manifest['archive'])
        if encode(aggregate(raw)) != normalized:
            raise ValueError('Archive does not reproduce retained aggregate')
    outcome = report(data, models, verification)
    return dict(schema=SCHEMA, target_year=2024, prediction_year=2023,
                alpha=str(ALPHA), categories=list(CATEGORIES), state=STATE,
                prediction_sha256=digest(encode({a:[[str(x) for x in p] for p in pair]
                                                  for a,pair in models.items()})),
                source_hashes=dict(prior=source_hashes, target_archive=manifest['archive']['sha256'],
                                   target_aggregate=sha256(normalized).hexdigest(),
                                   verification=manifest['verification']['sha256']),
                analysis=outcome,
                scope='Retrospective Oregon-only four-category PUMS sensitivity; fixed prior '
                      'predictions and target-only SDR, not 2025 B07001 uncertainty or governance evidence.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-zip', type=Path)
    args = parser.parse_args()
    print(encode(evaluate(source_zip=args.source_zip)).decode(), end='')
