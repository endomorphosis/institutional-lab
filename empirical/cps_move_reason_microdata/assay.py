"""Validated fixed-width extract of public CPS ASEC mover reasons."""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path

from empirical.cps_move_reasons import report as table13

HERE = Path(__file__).parent
ARCHIVES = {
    '2023': 'dcc44223bbffff631e7d2145aabef493f6fbb63f208f515d957b7640246574c7',
    '2026': '06bbbecc4e64bc529c2d7149ad62c56db86f65336b767225627444854a1a263c',
}
SCOPES = {
    'intracounty': (2,), 'domestic_intercounty': (3, 4, 5, 6),
    'intercounty_same_state': (3,), 'interstate': (4, 5, 6),
}
REASONS = {
    'family': (1, 2, 3), 'employment': tuple(range(5, 10)),
    'housing': tuple(range(10, 16)), 'other': (4, 16, 17, 18, 19, 20),
    'new_job_or_transfer': (5,), 'cheaper_housing': (13,),
    'foreclosure_or_eviction': (14,),
}


def integer(line, start, width):
    field = line[start-1:start-1+width].strip()
    if not field.isdigit():
        raise ValueError(f'Invalid numeric field at position {start}')
    return int(field)


def tally(lines, layout):
    counts, weights, sizes = Counter(), Counter(), Counter()
    for raw in lines:
        line = raw.rstrip(b'\r\n')
        if line[:1] not in (b'1', b'2', b'3'):
            raise ValueError('Unknown record type')
        sizes[f'{line[:1].decode()}:{len(line)}'] += 1
        if line[:1] != b'3':
            continue
        if len(line) < layout['flag']:
            raise ValueError('Truncated person record')
        scope = integer(line,layout['scope'],1)
        reason = integer(line,layout['reason'],2)
        flag = integer(line,layout['flag'],1)
        weight = integer(line,71,8)
        if scope not in range(9) or reason not in range(21) or flag not in range(6):
            raise ValueError('Unexpected scope, reason or flag code')
        key = scope, reason, flag
        counts[key] += 1
        weights[key] += weight
    if not counts:
        raise ValueError('No person records')
    return counts, weights, sizes


def summarize(counts, weights, scope_codes):
    def sum_pairs(ok):
        keys = [k for k in counts if k[0] in scope_codes and ok(k[1],k[2])]
        return dict(records=sum(counts[k] for k in keys),
                    centipersons=sum(weights[k] for k in keys))
    return dict(total=sum_pairs(lambda r,f: True),
                unknown=sum_pairs(lambda r,f: r==0),
                flagged=sum_pairs(lambda r,f: f!=0),
                uncertain=sum_pairs(lambda r,f: r==0 or f!=0),
                reasons={k:sum_pairs(lambda r,f: r in v) for k,v in REASONS.items()},
                retained=sum_pairs(lambda r,f: r>0 and f==0),
                unflagged_reasons={k:sum_pairs(lambda r,f: r in v and f==0)
                                   for k,v in REASONS.items()})


def aggregate(counts, weights, sizes):
    return dict(record_lengths=dict(sizes),
                scope_codes={str(i):summarize(counts,weights,(i,))['total'] for i in range(9)},
                groups={k:summarize(counts,weights,v) for k,v in SCOPES.items()})


def read_archive(path, layout, expected_digest):
    with path.open('rb') as raw:
        digest = sha256()
        for block in iter(lambda: raw.read(1024*1024),b''):
            digest.update(block)
        if digest.hexdigest() != expected_digest:
            raise ValueError('Unexpected bytes for the official archive')
        raw.seek(0)
        with gzip.GzipFile(fileobj=raw) as stream:
            wave = aggregate(*tally(stream, layout))
    return dict(archive_sha256=digest.hexdigest(),**wave)


def validate_2023(wave):
    data = table13.load((table13.HERE/'table13.csv').read_bytes())
    results = {}
    for scope in ('intracounty','domestic_intercounty'):
        row = wave['groups'][scope]
        exact = dict(total=row['total']['centipersons'],
                     **{k:v['centipersons'] for k,v in row['reasons'].items()})
        got = {k:(v+50000)//100000 for k,v in exact.items()}
        expect = data['2023',scope]
        if got != expect:
            raise ValueError(f'2023 Table 13 validation failed for {scope}: {got} versus {expect}')
        results[scope] = got
    return results


def rates(row, reason):
    t = row['total']['centipersons']
    u = row['uncertain']['centipersons']
    n = row['unflagged_reasons'][reason]['centipersons']
    if t<=0 or not 0<=n<=t-u:
        raise ValueError('Invalid denominator or reason accounting')
    keep = row['retained']['centipersons']
    if keep != t-u or keep<=0:
        raise ValueError('Missing or inconsistent known reason denominator')
    return dict(all=Fraction(row['reasons'][reason]['centipersons'],t),
                unflagged_known=Fraction(n,keep),
                reassignment_lower=Fraction(n,t),reassignment_upper=Fraction(n+u,t))


def compare(wave):
    local, cross = (wave['groups'][g] for g in ('intracounty', 'domestic_intercounty'))
    output = {}
    for field in ('employment','housing'):
        a,b = rates(local,field),rates(cross,field)
        gap = b['all']-a['all']
        output[field] = dict(
            gap=gap, predicted_direction=(gap>0 if field=='employment' else gap<0),
            unflagged_known_gap=b['unflagged_known']-a['unflagged_known'],
            reassignment_gap_bounds=(b['reassignment_lower']-a['reassignment_upper'],
                                     b['reassignment_upper']-a['reassignment_lower']),
            shares={k:rates(row,field) for k,row in wave['groups'].items()})
    return output


def replay(path2023, path2026=None):
    raw = (HERE/'design.json').read_bytes()
    design = json.loads(raw)
    old = read_archive(path2023,design['layout']['2023'],ARCHIVES['2023'])
    check = validate_2023(old)
    result = dict(schema='institutional-lab/cps-reason-microdata/v1',
                  design_sha256=sha256(raw).hexdigest(), validation_2023=check,
                  waves={'2023':old})
    if path2026 is not None:
        result['waves']['2026'] = read_archive(path2026,design['layout']['2026'],ARCHIVES['2026'])
    for wave in result['waves'].values():
        wave['contrasts'] = compare(wave)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline_2023',type=Path)
    p.add_argument('replication_2026',type=Path,nargs='?')
    a = p.parse_args()
    print(json.dumps(replay(a.baseline_2023,a.replication_2026),sort_keys=True,indent=2,default=str))


if __name__=='__main__':
    main()
