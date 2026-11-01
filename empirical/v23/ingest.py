"""Read-only verification of retained SHED transcription and derived profile.

No fetch, fit, regeneration or manifest rewriting occurs. The retained manifest
is a local trust anchor, not independent government authentication; coordinated
replacement of evidence and manifest requires an external trusted digest to detect.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
FILES = frozenset(('shed2024_table22_excerpt.json', 'capacity_profile.json',
                   'scenario_protocol.json', 'ingest.py'))
EDGES = (0, 100, 500, 1000, 2000, None)


def _read_json(path):
    try:
        def reject_constant(value):
            raise ValueError('nonfinite JSON constant: ' + value)
        return json.loads(path.read_text(), parse_constant=reject_constant)
    except (OSError, ValueError) as exc:
        raise ValueError('cannot read finite JSON: ' + str(path)) from exc


def derive(root=ROOT):
    root = Path(root)
    source_path = root / 'shed2024_table22_excerpt.json'
    source = _read_json(source_path)
    if not isinstance(source, dict) or source.get('schema') != 'institutional-lab/shed-table-excerpt/v1':
        raise ValueError('invalid source excerpt schema')
    for key, expected in (('year', 2024), ('table_number', 22)):
        if type(source.get(key)) is not int or source[key] != expected:
            raise ValueError('invalid source ' + key)
    rows = source.get('bins')
    if not isinstance(rows, list) or len(rows) != 5:
        raise ValueError('five source bins required')
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or set(row) != {'lower_usd', 'upper_exclusive_usd', 'published_percent'}:
            raise ValueError('invalid source bin schema')
        for key, expected in (('lower_usd', EDGES[i]), ('upper_exclusive_usd', EDGES[i+1])):
            value = row[key]
            if (expected is None and value is not None) or (expected is not None and (type(value) is not int or value != expected)):
                raise ValueError('invalid source boundary')
        pct = row['published_percent']
        if type(pct) is not int or not 0 <= pct <= 100:
            raise ValueError('source percentage must be integer 0..100')
    total = source.get('published_percent_sum')
    if type(total) is not int or total != sum(r['published_percent'] for r in rows):
        raise ValueError('source percentage sum mismatch')
    if not sum(max(0,2*r['published_percent']-1) for r in rows) <= 200 <= sum(min(200,2*r['published_percent']+1) for r in rows):
        raise ValueError('source percentage rounding envelope infeasible')
    comparison = source.get('same_page_aggregate_comparison')
    if not isinstance(comparison, dict) or type(comparison.get('threshold_usd')) is not int or comparison['threshold_usd'] != 500 or type(comparison.get('published_percent')) is not int or comparison['published_percent'] != 69 or comparison.get('used_to_fit_or_tighten_bounds') is not False:
        raise ValueError('invalid comparison-only source aggregate')
    for key in ('source_url', 'universe', 'estimand', 'capture_method'):
        if not isinstance(source.get(key), str) or not source[key].strip():
            raise ValueError('missing source metadata: ' + key)
    return dict(schema='institutional-lab/empirical-exit-capacity/v1', year=2024,
                units='2024 nominal US dollars', universe=source['universe'],
                estimand=source['estimand'], bins=rows,
                same_page_aggregate_comparison=comparison,
                rounding_half_width_percentage_points='1/2',
                source_excerpt_sha256=hashlib.sha256(source_path.read_bytes()).hexdigest(),
                source_url=source['source_url'], provenance_kind=source['capture_method'])


def verify(root=ROOT):
    root = Path(root).resolve()
    manifest_path = root/'manifest.json'
    if manifest_path.resolve().parent != root:
        raise ValueError('manifest must remain inside data directory')
    manifest = _read_json(manifest_path)
    if not isinstance(manifest, dict) or manifest.get('schema') != 'institutional-lab/empirical-exit-sources/v1':
        raise ValueError('invalid manifest schema')
    files = manifest.get('files')
    if not isinstance(files, dict) or set(files) != FILES:
        raise ValueError('manifest must list exactly the four expected local files')
    for name, digest in files.items():
        if not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest):
            raise ValueError('invalid SHA256 digest')
        path = root/name
        if path.resolve().parent != root:
            raise ValueError('source must remain inside data directory')
        try:
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError as exc:
            raise ValueError('missing retained file: ' + name) from exc
        if actual != digest:
            raise ValueError('retained source hash mismatch: ' + name)
    expected = (json.dumps(derive(root), indent=2, sort_keys=True)+'\n').encode()
    if (root/'capacity_profile.json').read_bytes() != expected:
        raise ValueError('derived profile bytes do not match retained profile')
    return dict(verified=True, files_checked=len(FILES), writes_performed=False,
                source_authentication=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='Read-only verification (also the default)')
    parser.add_argument('--data-root', type=Path, default=ROOT)
    args = parser.parse_args(argv)
    result = verify(args.data_root)
    print(json.dumps(result, sort_keys=True))
    return result


if __name__ == '__main__':
    main()
