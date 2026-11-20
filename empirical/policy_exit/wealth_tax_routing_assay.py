"""Synthetic annual outflow with fallback routing and displacement."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json

from .wealth_tax_admission_assay import INITIAL, ORIGIN, ROOT, THRESHOLD, YEARS, replay, run_phase
from .wealth_tax_design import Cell, PathBin, fit
from .wealth_tax_target import TARGET, exact

ASSAY_RECEIPT = '1546a1ef744603dc0cf5b9b177833aa13a04640c0ddb927829f77ec5d24469ec'


def run(b_slots, treated, year, x):
    if type(b_slots) is not int or b_slots not in (1, 2):
        raise ValueError('scenario requires one or two B admission slots')
    if type(treated) is not bool or type(year) is not int or year not in YEARS:
        raise ValueError('invalid synthetic group or calendar')
    if type(x) not in (F, int) or x > 0:
        raise ValueError('expected an exact nonpositive log net-of-tax input')
    routes = dict(sensitive1=['C', 'B'] if x < THRESHOLD else ['B'], sensitive2=['B'])
    capacities = dict(O=0, B=b_slots, C=1)
    end, ledger = run_phase(INITIAL, routes, capacities, 1)
    if replay(INITIAL, [ledger]) != end:
        raise AssertionError('move ledger disagrees with endpoint')
    # All synthetic moves happen at the interior snapshot and persist to year end.
    grouping = Counter((site != ORIGIN, end[r] != ORIGIN, end[r] != ORIGIN)
                       for r, site in INITIAL.items())
    cell = Cell(treated, year, F(x),
                tuple(PathBin(n, *flags) for flags, n in sorted(grouping.items())))
    annual = {r: end[r] for r, start in INITIAL.items() if start == ORIGIN and end[r] != ORIGIN}
    flows = {d: sum(v == d for v in annual.values()) for d in ('B', 'C')}
    if len(annual) != len(ledger['moves']) or sum(flows.values()) != len(annual):
        raise AssertionError('path, placement and destination totals disagree')
    return cell, dict(treated=treated, year=year, x=exact(x), flow=flows,
                      outflow=annual, ledger=ledger)


def evaluate(root=ROOT):
    raw = (root / 'validation/wealth_tax_admission_assay/report.json').read_bytes()
    if sha256(raw).hexdigest() != ASSAY_RECEIPT:
        raise ValueError('baseline admission receipt changed')
    cases = {}
    for slots in (1, 2):
        rows = [run(slots, g, y, F(-12 + 5 * (y >= 2007) if g else -8, 1000))
                for g in (False, True) for y in YEARS]
        cells, ledger = zip(*rows)
        design = fit(cells, outcome=TARGET.outcome, policy_variable=TARGET.policy_variable)
        for cell, path in zip(design['cells'], ledger):
            if cell['gross_out'] != sum(path['flow'].values()):
                raise AssertionError('design and destination counts disagree')
        prev, post = [r for r in ledger if r['treated'] and r['year'] in (2006, 2007)]
        delta = {d: post['flow'][d] - prev['flow'][d] for d in ('B', 'C')}
        cases[str(slots)] = dict(cells=ledger, design=design, treated_post_minus_pre=delta)
    return dict(predecessor_sha256=ASSAY_RECEIPT, cases=cases,
                scope='matched synthetic admission replay, no fit to Sweden or inference of discipline')


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
