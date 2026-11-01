"""Fetch public official BLS CPS series; no API key or registration required.

Run from anywhere. Existing raw evidence is never overwritten without --refresh.
Use --verify to reproduce monthly CSV from hashed raw response without network.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parent
SERIES = {
    'E': 'LNS12000000', 'U': 'LNS13000000', 'N': 'LNS15000000',
    'EE': 'LNS17000000', 'EU': 'LNS17400000', 'EN': 'LNS17800000',
    'UE': 'LNS17100000', 'UU': 'LNS17500000', 'UN': 'LNS17900000',
    'NE': 'LNS17200000', 'NU': 'LNS17600000', 'NN': 'LNS18000000',
    'OE': 'LNS17300000', 'OU': 'LNS17700000', 'ON': 'LNS18100000',
    'EO': 'LNS18200000', 'UO': 'LNS18300000', 'NO': 'LNS18400000',
}
URLS = {
    'gross_flows_methodology.pdf': 'https://www.bls.gov/opub/mlr/2005/09/art1full.pdf',
    'series_catalog.html': 'https://www.bls.gov/webapps/legacy/cpsflowstab.htm',
    'methodology.html': 'https://www.bls.gov/cps/cps_flows.htm',
    'bls_response.json': 'https://api.bls.gov/publicAPI/v2/timeseries/data/',
}
REQUEST = {'seriesid': list(SERIES.values()), 'startyear': '2021', 'endyear': '2024'}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def extract(raw):
    obj = json.loads(raw)
    if obj.get('status') != 'REQUEST_SUCCEEDED':
        raise ValueError('BLS request failed: ' + str(obj.get('message')))
    result = {}
    for series in obj['Results']['series']:
        sid = series['seriesID']
        if sid in result or sid not in SERIES.values():
            raise ValueError('Unexpected/duplicate series ' + sid)
        result[sid] = {}
        for row in series['data']:
            period = row['period']
            if period == 'M13':
                continue
            if not re.fullmatch('M(0[1-9]|1[012])', period):
                raise ValueError('Unexpected period')
            month = row['year'] + '-' + period[1:]
            if month in result[sid]:
                raise ValueError('Duplicate month')
            value = row['value'].replace(',', '')
            if not re.fullmatch('-?[0-9]+', value):
                raise ValueError('Unavailable/nonintegral observation: ' + sid + ' ' + month)
            result[sid][month] = int(value)
    if set(result) != set(SERIES.values()):
        raise ValueError('Missing series')
    months = ['2021-12'] + [f'{y}-{m:02}' for y in range(2022, 2025) for m in range(1, 13)]
    return [dict(month=month, **{key: result[sid][month] for key, sid in SERIES.items()}) for month in months]

def normalize(raw, destination):
    rows = extract(raw)
    with destination.open('w', newline='') as f:
        writer = csv.DictWriter(f, ['month'] + list(SERIES), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    return rows

def labels(catalog):
    out = {}
    for row in re.findall(r'<tr\b[^>]*>.*?</tr>', catalog, flags=re.S|re.I):
        ids = re.findall(r'value="(LNS[0-9]+)"', row)
        if not ids:
            continue
        heading = re.search(r'<th\b[^>]*>(.*?)</th>', row, flags=re.S|re.I)
        label = html.unescape(re.sub('<[^>]+>', '', heading[1])).strip()
        for sid in ids:
            out[sid] = ' '.join(label.split())
    return {key: dict(series_id=sid, source_label=out[sid]) for key, sid in SERIES.items()}

def verify_sources(root=ROOT):
    """Verify retained bytes and regenerate the derivative in memory, offline."""
    root = Path(root)
    manifest = json.loads((root / 'manifest.json').read_text())
    for name, item in manifest['files'].items():
        if digest(root / name) != item['sha256']:
            raise ValueError('Source hash mismatch: ' + name)
    expected = extract((root / 'sources/bls_response.json').read_bytes())
    with (root / 'sources/monthly.csv').open() as stream:
        actual = list(csv.DictReader(stream))
    if [{k: str(v) for k, v in row.items()} for row in expected] != actual:
        raise ValueError('Derived CSV mismatch')
    if manifest['series'] != labels((root / 'sources/series_catalog.html').read_text()):
        raise ValueError('Series catalog mapping mismatch')
    if manifest['windows'] != json.loads((root / 'sources/window_specification.json').read_text()):
        raise ValueError('Window specification mismatch')
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    source = ROOT / 'sources'
    if args.verify:
        verify_sources()
        print('Verified source hashes and 37 x 18 monthly observations.')
        return
    source.mkdir(parents=True, exist_ok=True)
    if (ROOT / 'manifest.json').exists() and not args.refresh:
        raise SystemExit('Evidence exists; use --verify or explicitly --refresh.')
    metadata = {}
    for name, url in URLS.items():
        data = json.dumps(REQUEST).encode() if name == 'bls_response.json' else None
        request = urllib.request.Request(url, data=data, headers={'Content-Type':'application/json'} if data else {})
        with urllib.request.urlopen(request, timeout=90) as response:
            raw = response.read()
        (source / name).write_bytes(raw)
        metadata['sources/' + name] = dict(url=url, sha256=digest(source / name), bytes=len(raw))
    (source / 'request.json').write_text(json.dumps(REQUEST, indent=2) + '\n')
    rows = normalize((source / 'bls_response.json').read_bytes(), source / 'monthly.csv')
    for name in ['monthly.csv', 'request.json', 'window_specification.json']:
        metadata['sources/' + name] = dict(sha256=digest(source / name), bytes=(source / name).stat().st_size)
    manifest = dict(
        schema='institutional-lab/cps-labor-flows-sources/v1',
        retrieved_at_utc=datetime.now(timezone.utc).isoformat(),
        agency='U.S. Bureau of Labor Statistics',
        product='Research series on labor force status flows from the Current Population Survey',
        universe='United States civilian noninstitutional population age 16 and over, both sexes',
        adjustment='seasonally adjusted', units='thousands of persons',
        temporal_convention='Month labels describe destination month; first flow letter is origin status in previous month.',
        series=labels((source / 'series_catalog.html').read_text()),
        observation_count=len(rows)*len(SERIES), missing_observations=[],
        windows=json.loads((source / 'window_specification.json').read_text()),
        limitations=[
            'Current retrieved revised vintage, not data available at forecast origin. Seasonal factors may use later information.',
            'BLS research flow estimates reconcile sample overlap, nonresponse and stock estimates; not raw independently sampled individual trajectories.',
            'O inflows include persons turning 16 and population-control adjustments; O outflows include estimated deaths and population-control adjustments.',
            'Other flows are survey-universe accounting terms, not separately identified migration, mortality or causal labor behavior.',
            'Separately seasonally adjusted series and rounding may leave stock-flow discrepancies. Retain and report them.',
            'No survey covariance or uncertainty intervals supplied by these point estimates.',
        ], files=metadata)
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('Saved', len(rows), 'months,', len(SERIES), 'series.')

if __name__ == '__main__':
    main()
