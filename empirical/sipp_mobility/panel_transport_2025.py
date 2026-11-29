"""Frozen 2024-reference mobility comparison using the incoming 2025 SIPP panel."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
import json
from pathlib import Path
import zipfile

from .conditional_ratio import encoded
from .ingest import integer
from .panel_transport import FIELDS, ROOT, complete_histories, key_for, score
from .propensity_counts import _decode


BASE = 'https://www2.census.gov/programs-surveys/sipp/data/datasets'
SOURCES = {
    2023: ('9c5363d56aca2041db20d46d17b81e9be931eb5b18bd5f5238b367d2dd7fb74b',
           'a1985e1a6dcc8006521bdf22c7ffd36f37f752921b59972f2dbdeb6cd6328113'),
    2024: ('3a78b26988c76c02b9e206f72507390fb6ec9dac7974ec31aa90abc9d9809764',
           '601042d6f32e4c8ccd98952e91d0e25dc02d22d2dcb8babd4a2c269046d87b3d'),
    2025: ('570798a6f512c8f82af311ee01a1668d178063c9076c18a05bc3a5a0039b67ed',
           '6cdc23c537ba1431540e62994f0c05e05e62920e785384872bf5b7c23fe8c241'),
}
KEY_FIELDS = FIELDS[:4]
PRIOR = {
    'all_panels_2022': (
        'validation/sipp_lag_pairs/report.json', 'b1ebd6e49e1f3a553d5bb4de4a28e47b2e987517bd62eb5cfc75df6cc51410df',
        'global_multiplier', F(114850567912286674343563509045, 51121800174543273627176414402)),
    'incoming_2023': (
        'validation/sipp_panel_transport/report.json', '2658a4be4d5137ed958dd5a971a3e99da69a5f1c3a3afc1a0afb204c8efae7fc',
        'observed_multiplier', F(782817062273648873293232864, 510951528594079370664920515)),
}
RAW_INCOMING = 9490


def sources(year):
    return {
        f'pu{year}{suffix}': dict(url=f'{BASE}/{year}/pu{year}{suffix}', sha256=digest)
        for suffix, digest in zip(('_csv.zip', '_schema.json'), SOURCES[year])
    }


def records(directory, year, fields=FIELDS):
    directory = Path(directory)
    for name, pin in sources(year).items():
        digest = sha256()
        with (directory / name).open('rb') as f:
            for chunk in iter(lambda: f.read(1048576), b''):
                digest.update(chunk)
        if digest.hexdigest() != pin['sha256']:
            raise ValueError(f'primary source hash mismatch: {name}')
    header = [v['name'] for v in json.loads((directory / f'pu{year}_schema.json').read_text())]
    if len(header) != len(set(header)) or not set(fields) <= set(header):
        raise ValueError('invalid primary schema')
    indices = [header.index(x) for x in fields]
    member = f'pu{year}.csv'
    with zipfile.ZipFile(directory / f'pu{year}_csv.zip') as archive:
        if archive.namelist() != [member]:
            raise ValueError('unexpected primary archive members')
        with archive.open(member) as raw, io.TextIOWrapper(raw, encoding='utf-8-sig', newline='') as data:
            reader = csv.reader(data, delimiter='|', strict=True)
            if next(reader, None) != header:
                raise ValueError('primary header/schema mismatch')
            for row in reader:
                if len(row) != len(header):
                    raise ValueError('primary row width mismatch')
                yield {name: row[i].strip() for name, i in zip(fields, indices)}


def panel_for(r, release):
    panel = integer(r['SPANEL'], range(release - 3, release + 1), 'SPANEL')
    wave = integer(r['SWAVE'], range(1, 5), 'SWAVE')
    if panel is None or wave != release + 1 - panel:
        raise ValueError('invalid primary panel/wave')
    return panel


def prior_keys(rows, release):
    groups = defaultdict(set)
    for r in rows:
        groups[panel_for(r, release)].add(key_for(r))
    if set(groups) != set(range(release - 3, release + 1)):
        raise ValueError('missing prior release panel')
    return groups


def select(target, prior, expected_count=RAW_INCOMING):
    if set(prior) != {2023, 2024}:
        raise ValueError('both prior releases are required')
    continuing = defaultdict(set)
    incoming_keys = set()
    panels_seen = set()

    def incoming_records():
        for r in target:
            panel = panel_for(r, 2025)
            panels_seen.add(panel)
            key = key_for(r)
            if panel != 2025:
                continuing[panel].add(key)
                continue
            incoming_keys.add(key)
            yield key, r

    rows, domain = complete_histories(incoming_records())
    if panels_seen != set(range(2022, 2026)) or domain['incoming_people'] != expected_count:
        raise ValueError('target release panels or documented incoming count mismatch')
    incoming_units = {k[0] for k in incoming_keys}
    checks = {}
    for year, groups in prior.items():
        people = set().union(*groups.values())
        units = {k[0] for k in people}
        if incoming_keys & people or incoming_units & units:
            raise ValueError('incoming panel overlaps prior released identifiers')
        controls = {}
        for panel in sorted(continuing.keys() & groups.keys()):
            shared = continuing[panel] & groups[panel]
            shared_units = {k[0] for k in continuing[panel]} & {k[0] for k in groups[panel]}
            if not shared or not shared_units:
                raise ValueError('missing continuing-panel positive control')
            controls[str(panel)] = dict(matching_people=len(shared), matching_sample_units=len(shared_units))
        if set(controls) != {str(panel) for panel in range(2022, year + 1)}:
            raise ValueError('missing continuing-panel positive control')
        checks[str(year)] = dict(prior_people=len(people), prior_sample_units=len(units),
                                 incoming_matching_people=0, incoming_matching_sample_units=0,
                                 continuing_panels=controls)
    return rows, dict(**domain, prior_releases=checks)


def frozen_models(root):
    multipliers = {'independence': F(1)}
    pins = {}
    for name, (path, digest, field, multiplier) in PRIOR.items():
        payload = (root / path).read_bytes()
        if sha256(payload).hexdigest() != digest:
            raise ValueError(f'frozen source receipt changed: {name}')
        if _decode(json.loads(payload)['result'][field]) != multiplier:
            raise ValueError(f'frozen source multiplier mismatch: {name}')
        pins[name] = dict(path=path, sha256=digest, field=f'result.{field}', multiplier=encoded(multiplier))
        multipliers[name] = multiplier
    return multipliers, pins


def compare(rows, multipliers):
    baseline = score(rows, F(1))
    observed = baseline['counts']['observed']
    pair_sum = baseline['observed_pair_sum']
    observed_values = dict(pair_sum=pair_sum, **{k: observed['moments'][k] for k in ('repeat', 'any')})
    out = {}
    rank = defaultdict(dict)
    for name, multiplier in multipliers.items():
        x = baseline if multiplier == 1 else score(rows, multiplier)
        expected = x['counts']['transported']
        values = dict(pair_sum=x['expected_pair_sum'], **{k: expected['moments'][k] for k in ('repeat', 'any')})
        errors = {}
        for metric, v in values.items():
            error = abs(_decode(v) - _decode(observed_values[metric]))
            rank[metric][name] = error
            errors[metric] = encoded(error)
        out[name] = dict(multiplier=encoded(multiplier), values=values, absolute_errors=errors,
                         counts=expected, lags=x['lags'])
    # List all co-winners if the exact absolute errors tie.
    closest = {metric: sorted(name for name, e in errs.items() if e == min(errs.values()))
               for metric, errs in rank.items()}
    return dict(target_domain_people=baseline['target_domain_people'], target_weight=baseline['target_weight'],
                target_month_rates=baseline['target_month_rates'], observed_multiplier=baseline['observed_multiplier'],
                observed=dict(values=observed_values, counts=observed), predictions=out, closest=closest)


def evaluate(input_root, root=ROOT):
    multipliers, pins = frozen_models(root)
    input_root = Path(input_root)
    older = {y: prior_keys(records(input_root / str(y), y, KEY_FIELDS), y) for y in (2023, 2024)}
    rows, audit = select(records(input_root / '2025', 2025), older)
    return dict(target_reference_year=2024, target_panel=2025, target_wave=1, primary_metric='pair_sum',
                secondary_metrics=['repeat', 'any'], conditioning='observed target monthly marginals',
                design_based_p_value=None, comparison_type='frozen retrospective cross-release',
                source_audit=audit, prior_receipts=pins, sources={str(y): sources(y) for y in SOURCES},
                result=compare(rows, multipliers))


if __name__ == '__main__':
    import sys

    if len(sys.argv) != 2:
        raise SystemExit('usage: python -m empirical.sipp_mobility.panel_transport_2025 INPUT_ROOT')
    print(json.dumps(evaluate(sys.argv[1]), sort_keys=True, indent=2))
