"""Finite two-departure experiment; no calibrated parameters."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGN = '85b097186601653a15d9299bc77ba7ccf9821cd773e63111f0e5ba18cf774c0c'
MARGINALS = (F(1, 4), F(1, 2), F(3, 4))
GAINS = tuple(map(F, ('1/4', '3/4', '1', '3/2', '2', '5/2', '3')))


def departure(first_liquid, second_liquid, bridge_delivery, cutoff=2):
    if bridge_delivery < 1:
        raise ValueError('bridge cannot be received before the first move')
    first = bool(first_liquid)
    bridged = first and not second_liquid and bridge_delivery <= cutoff
    second = bool(second_liquid) or bridged
    return int(first), int(second)


def joint_law(p1, p2, q):
    if not max(0, p1 + p2 - 1) <= q <= min(p1, p2) or not (
            0 <= p1 <= 1 and 0 <= p2 <= 1):
        raise ValueError('joint distribution incompatible with margins')
    mass = {(1, 1): q, (1, 0): p1 - q, (0, 1): p2 - q, (0, 0): 1 - p1 - p2 + q}
    return sorted(mass.items())


def case(p1, p2, law, q, l1, l2, g):
    branches = [[a, b, w, *departure(a, b, 2), *departure(a, b, 3)]
                for (a, b), w in joint_law(p1, p2, q)]
    def score(i):
        first = sum(row[2] * row[i] for row in branches)
        second = sum(row[2] * row[i + 1] for row in branches)
        loss = first * l1 + second * l2
        margin = g - loss
        return dict(exits=first + second, loss=loss, margin=margin,
                    decision='extract' if margin > 0 else 'restrain' if margin < 0 else 'tie')
    early, late = score(3), score(5)
    return dict(p1=p1, p2=p2, law=law, q=q, l1=l1, l2=l2, g=g, branches=branches,
                early=early, late=late, extra=early['exits'] - late['exits'],
                movement=late['decision'] + '->' + early['decision'])


def report():
    rows = []
    decisions = defaultdict(set)
    endpoints = defaultdict(list)
    for p1, p2 in product(MARGINALS, repeat=2):
        laws = [('low', F(max(0, p1 + p2 - 1))),
                ('independent', p1 * p2), ('high', min(p1, p2))]
        for (law, q), l1, l2, g in product(laws, (2, 4), (-4, 0, 4), GAINS):
            r = case(p1, p2, law, q, l1, l2, g)
            rows.append(r)
            k = p1, p2, l1, l2, g
            decisions[k].add(r['early']['decision'])
            if law != 'independent':
                endpoints[k].append(r['early']['margin'])
    def identified(ms):
        lo, hi = min(ms), max(ms)
        return '+'.join(name for ok, name in ((hi > 0, 'extract'), (lo < 0, 'restrain'),
                                               (lo <= 0 <= hi, 'tie')) if ok)
    return dict(schema='exit-guarantor-clock-v1', design_sha256=DESIGN,
                rows=rows, summary=dict(movement=dict(Counter(r['movement'] for r in rows)),
                    early_identification=dict(Counter('+'.join(sorted(x)) for x in decisions.values())),
                    early_continuous_identification=dict(Counter(identified(x) for x in endpoints.values()))))


def render():
    if hashlib.sha256((HERE / 'DESIGN.md').read_bytes()).hexdigest() != DESIGN:
        raise ValueError('design differs')
    doc = report()
    def js(x):
        return json.dumps(x, sort_keys=True, default=str, separators=(',', ':'))
    rows = doc.pop('rows')
    return (js(doc)[:-1] + ',\n"rows":[\n' + ',\n'.join(js(r) for r in rows) + '\n]}\n').encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    target = parser.parse_args().output
    with target.open('wb') as stream, gzip.GzipFile(filename='', mode='wb', fileobj=stream, mtime=0) as zipped:
        zipped.write(render())


if __name__ == '__main__':
    main()
