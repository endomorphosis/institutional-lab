"""Pinned 2023 release, wave-one, aggregate-only diagnostic. No network writes."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
import zipfile

from .observe import Month, observe

FIELDS = ('SSUID', 'PNUM', 'SPANEL', 'SWAVE', 'MONTHCODE', 'ERESIDENCEID',
          'ARESIDENCEID', 'TMOVER', 'AMOVER', 'RIN_UNIV', 'THHLDSTATUS',
          'TEHC_ST', 'TAGE_EHC')
MISSING = ('', '.', '.N', 'N')
DOMESTIC = {1,2,4,5,6,8,9,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,
            29,30,31,32,33,34,35,36,37,38,39,40,41,42,44,45,46,47,48,49,50,51,53,54,55,56}


def integer(value, allowed, name):
    if value in MISSING:
        return None
    if not isinstance(value, str) or not value.isascii() or not value.isdigit() or int(value) not in allowed:
        raise ValueError('unsupported value for ' + name)
    return int(value)


def normalize(records):
    """Validate wave-one records; retain raw code histograms without IDs."""
    by_person, codes = {}, {f: Counter() for f in FIELDS if f not in ('SSUID','PNUM','ERESIDENCEID')}
    n = 0
    for r in records:
        if set(r) != set(FIELDS):
            raise ValueError('exact selected fields required')
        if integer(r['SWAVE'], range(1,5), 'SWAVE') != 1:
            continue
        n += 1
        for f in codes: codes[f][r[f]] += 1
        if integer(r['SPANEL'], {2023}, 'SPANEL') != 2023:
            raise ValueError('wave-one panel must be 2023')
        if not r['SSUID'].isascii() or not r['SSUID'].isdigit() or len(r['SSUID']) != 14:
            raise ValueError('14-digit sample key required')
        p = integer(r['PNUM'], range(101,500), 'PNUM')
        m = integer(r['MONTHCODE'], range(1,13), 'MONTHCODE')
        if p is None or m is None: raise ValueError('person/month key missing')
        key = (r['SSUID'], str(p))
        months = by_person.setdefault(key, {})
        if m in months: raise ValueError('duplicate person-month')
        status = integer(r['THHLDSTATUS'], range(1,7), 'THHLDSTATUS')
        universe = integer(r['RIN_UNIV'], {1,2}, 'RIN_UNIV')
        state = integer(r['TEHC_ST'], DOMESTIC | {60,61}, 'TEHC_ST')
        age = integer(r['TAGE_EHC'], range(91), 'TAGE_EHC')
        residence = integer(r['ERESIDENCEID'], range(100001,401000), 'ERESIDENCEID')
        aflag = integer(r['ARESIDENCEID'], range(10), 'ARESIDENCEID')
        mover = integer(r['TMOVER'], range(8), 'TMOVER')
        mflag = integer(r['AMOVER'], range(10), 'AMOVER')
        # Code 0 is never a nonmove. Status 0 marks NIU, not reported data.
        residence = None if aflag in (None,0) else residence
        mover = None if mover in (None,0) or mflag in (None,0) else mover
        months[m] = (status, universe, state, age, residence, mover)
    cohort, excluded = {}, Counter()
    for key, months in by_person.items():
        jan = months.get(1)
        reason = ('no_january' if jan is None else
                  'january_not_in_frame' if jan[0] not in (1,2,3,4) or jan[1] != 1 else
                  'january_not_domestic' if jan[2] not in DOMESTIC else
                  'january_age_missing' if jan[3] is None else
                  'january_under18' if jan[3] < 18 else None)
        if reason: excluded[reason] += 1
        else: cohort[key] = jan[3]
    rows, suppressed = [], Counter()
    for key in cohort:
        months = by_person[key]
        for m, (status, universe, state, age, residence, mover) in months.items():
            if status not in (1,2,3,4) or universe != 1 or state not in DOMESTIC:
                suppressed['outside_observation_universe_rows'] += 1
                residence = mover = None
            previous = months.get(m-1)
            if m == 1 or previous is None or previous[2] not in DOMESTIC:
                if mover is not None: suppressed['flag_without_domestic_previous_month'] += 1
                mover = None
            rows.append(Month(*key, m, None if residence is None else str(residence), mover))
    return dict(selected_wave1_rows=n, selected_wave1_people=len(by_person),
                raw_codes={f: dict(sorted(c.items())) for f,c in codes.items()},
                excluded_people=dict(sorted(excluded.items())), suppression=dict(sorted(suppressed.items())),
                diagnostic=observe(rows, baseline_ages=cohort, reference_year=2022, clock_basis='calendar_month'),
                allocation_policy='retain edited values except NIU/missing; status histograms do not certify reported-only data',
                weighted=False, confidence_intervals=None)


def read_records(source_dir, *, extra_fields=()):
    source_dir = Path(source_dir)
    manifest = json.loads(Path(__file__).with_name('manifest.json').read_text())
    for name, info in manifest['files'].items():
        h = hashlib.sha256()
        with (source_dir/name).open('rb') as f:
            for block in iter(lambda: f.read(1048576), b''): h.update(block)
        if h.hexdigest() != info['sha256']: raise ValueError('source hash mismatch: '+name)
    schema = json.loads((source_dir/'schema.json').read_text())
    expected = [v['name'] for v in schema]
    with zipfile.ZipFile(source_dir/'pu2023_csv.zip') as z:
        if z.namelist() != ['pu2023.csv']: raise ValueError('unexpected archive members')
        with z.open('pu2023.csv') as raw, io.TextIOWrapper(raw, encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f, delimiter='|')
            header = next(reader)
            if header != expected: raise ValueError('header/schema mismatch')
            names = FIELDS + tuple(extra_fields)
            if len(set(names)) != len(names): raise ValueError("duplicate selected fields")
            indices = [header.index(x) for x in names]
            for row in reader:
                if len(row) != len(header): raise ValueError('row width mismatch')
                yield {name:row[i].strip() for name,i in zip(names,indices)}


def evaluate(source_dir):
    manifest = json.loads(Path(__file__).with_name('manifest.json').read_text())
    return dict(source=manifest, result=normalize(read_records(source_dir)))


if __name__ == '__main__':
    import sys
    print(json.dumps(evaluate(sys.argv[1]), sort_keys=True, indent=2))
