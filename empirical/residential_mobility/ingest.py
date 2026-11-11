"""Descriptive 2024 ACS current-resident composition, not an exit model."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parent
GEO_ID = '0100000US'
URLS = {
 'acsdt1y2024-b07001.dat': 'https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b07001.dat',
 'B07001.json': 'https://api.census.gov/data/2024/acs/acs1/groups/B07001.json',
}
CATEGORIES = ('total', 'same_house', 'within_county', 'different_county_same_state', 'different_state', 'from_abroad')
LABELS = ('Total:', 'Same house 1 year ago:', 'Moved within same county:', 'Moved from different county within same state:', 'Moved from different state:', 'Moved from abroad:')
AGES = ('1 to 4 years', '5 to 17 years', '18 and 19 years', '20 to 24 years', '25 to 29 years', '30 to 34 years', '35 to 39 years', '40 to 44 years', '45 to 49 years', '50 to 54 years', '55 to 59 years', '60 to 64 years', '65 to 69 years', '70 to 74 years', '75 years and over')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def serialize(obj):
    return (json.dumps(obj, indent=2, sort_keys=True) + '\n').encode()


def extract(data, metadata, *, geography=GEO_ID):
    """Extract one explicitly selected geography; national scope remains default."""
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig')), delimiter='|')
    expected = ['GEO_ID'] + [f'B07001_{kind}{i:03}' for i in range(1, 97) for kind in ('E', 'M')]
    if reader.fieldnames != expected:
        raise ValueError('Unexpected columns/order')
    selected = [r for r in reader if r['GEO_ID'] == geography]
    if len(selected) != 1:
        raise ValueError('Require exactly one selected geography row')
    source = selected[0]
    if None in source or any(v is None for v in source.values()):
        raise ValueError('Malformed selected geography row')
    variables = json.loads(metadata)['variables']
    rows = []
    for i in range(1, 97):
        group, offset = divmod(i - 1, 16)
        e, m = source[f'B07001_E{i:03}'], source[f'B07001_M{i:03}']
        if not re.fullmatch(r'[0-9]+', e) or not re.fullmatch(r'[0-9]+', m):
            raise ValueError('Missing, sentinel or invalid estimate/MOE')
        api = f'B07001_{i:03}'
        prefix = 'Estimate!!Total:' + ('!!' + LABELS[group] if group else '')
        age = AGES[offset - 1] if offset else '1 year and over'
        label = prefix + ('!!' + age if offset else '')
        if variables[api + 'E']['label'] != label or variables[api + 'M']['label'] != label.replace('Estimate!!', 'Margin of Error!!', 1):
            raise ValueError('Metadata label mismatch')
        rows.append(dict(variable=api+'E', moe_variable=api+'M', category=CATEGORIES[group], age=age, estimate=int(e), moe_90=int(m), source_label=label))
    for group in range(6):
        base = group * 16
        if sum(r['estimate'] for r in rows[base+1:base+16]) != rows[base]['estimate']:
            raise ValueError('Age sum mismatch')
    for offset in range(16):
        if sum(rows[g*16+offset]['estimate'] for g in range(1, 6)) != rows[offset]['estimate']:
            raise ValueError('Category partition mismatch')
        if rows[offset]['estimate'] <= 0:
            raise ValueError('Nonpositive denominator')
    return rows


def profile(rows):
    summaries = []
    for offset in range(16):
        n = rows[offset]['estimate']
        summaries.append(dict(age=rows[offset]['age'], population=n,
            shares={CATEGORIES[g]: rows[g*16+offset]['estimate']/n for g in range(1, 6)},
            any_move_share=sum(rows[g*16+offset]['estimate'] for g in range(2, 6))/n))
    return dict(dataset='2024 ACS 1-year B07001', geography=GEO_ID,
        units='persons; shares are fractions in [0,1]', universe='Current US residents age 1 year and over',
        coverage_notes='Includes household and group-quarters residents; group-quarters mobility distributions may differ from household distributions',
        category_definitions={'same_house':'Includes nonmovers and people who moved and returned to the same residence as one year earlier', 'from_abroad':'Previous residence in a foreign country, Puerto Rico, or a U.S. Island Area, including Armed Forces members and their dependents; not foreign-country-only immigration'},
        definition_source={'url':'https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2024_ACSSubjectDefinitions.pdf', 'pages':[132,133], 'section':'Residence 1 Year Ago'},
        period='Residence at survey versus residence one year earlier; interviews across 2024',
        interpretation='Retrospective current-resident composition, not policy-induced exit or a forecast',
        uncertainty='Source 90% count margins of error retained; no derived share MOEs or confidence intervals calculated',
        observations=rows, summaries=summaries)


def manifest(blobs):
    return dict(retrieved_at_utc=datetime.now(timezone.utc).isoformat(), data_kind='observed survey estimates', sources={n:dict(url=URLS[n], sha256=digest(b), bytes=len(b)) for n,b in blobs.items()})


def load_verified(root):
    provenance=json.loads((root/'manifest.json').read_text())
    blobs={}
    for name,url in URLS.items():
        data=(root/'raw'/name).read_bytes()
        entry=provenance['sources'][name]
        if entry['url'] != url or entry['sha256'] != digest(data) or entry['bytes'] != len(data):
            raise ValueError('Source integrity/provenance mismatch')
        blobs[name]=data
    return blobs


def fetch(root):
    if (root/'manifest.json').exists() or (root/'raw').exists():
        raise ValueError('Destination already contains evidence')
    blobs={}
    for name,url in URLS.items():
        with urllib.request.urlopen(url, timeout=60) as response:
            blobs[name]=response.read()
    extract(blobs['acsdt1y2024-b07001.dat'],blobs['B07001.json'])
    (root/'raw').mkdir(parents=True)
    for name,data in blobs.items():
        (root/'raw'/name).write_bytes(data)
    (root/'manifest.json').write_bytes(serialize(manifest(blobs)))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--fetch',action='store_true')
    modes.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    try:
        if args.fetch:
            fetch(args.output)
        blobs=load_verified(args.output)
        result=serialize(profile(extract(blobs['acsdt1y2024-b07001.dat'],blobs['B07001.json'])))
        path=args.output/'profile.json'
        if args.verify:
            if path.read_bytes() != result:
                raise ValueError('Profile reproduction mismatch')
            print('Verified source hashes, 96 estimates/MOEs, 22 sum checks and exact profile reproduction')
        else:
            path.write_bytes(result)
            print(path)
    except (OSError,ValueError,KeyError) as exc:
        parser.exit(1,f'Mobility extraction failed; no substitute evidence used: {exc}\n')


if __name__ == '__main__':
    main()
