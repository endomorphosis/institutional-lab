"""Compare resetting and retaining already-filed priority during unavailable bulletins."""
import json
from itertools import product
from pathlib import Path

from validation.native_boundary_timing.assay import shadow

SOURCE = Path(__file__).resolve().parents[1]/'native_boundary_timing/report.json'
ROSTERS = {
    'simultaneous': dict(shadow_0=1, shadow_1=1, shadow_2=1),
    'staggered': dict(shadow_0=3, shadow_1=1, shadow_2=1),
}
POLICIES = ('reset', 'retain')


def contrast(offers, lag, slots, starts):
    return {p: shadow(offers, lag, slots, starts=starts, retain_on_missing=(p == 'retain'))
            for p in POLICIES}


def condensed(arm):
    return dict(by_window=[row['admitted'] for row in arm['windows']],
                inside=arm['inside'], spending=arm['spending'])


def evaluate():
    source = json.loads(SOURCE.read_text())
    results = []
    for trial in source['states']:
        state = dict(seed=trial['seed'], environment=trial['environment'], outcomes=[])
        for mode, calendar, lag, side, roster in product(
                ('all', 'peers'), ('opening', 'next'), source['lags'], ('control', 'requested'), ROSTERS):
            slots = source['calendars'][calendar]
            ref = [None if x is None else 0 for x in trial['offers'][mode]]
            series = ref if side == 'control' else trial['offers'][mode]
            pair = contrast(series, lag, slots, ROSTERS[roster])
            if roster == 'simultaneous' and pair['reset'] != trial['scenarios'][mode][calendar][lag][side]:
                raise ArithmeticError('Unchanged default must reproduce the original timing trace')
            state['outcomes'].append(dict(signal=mode, calendar=calendar, lag=lag, arm=side, roster=roster,
                                          **{p: condensed(x) for p, x in pair.items()}))
        results.append(state)
    controls = []
    # A recoverable information outage between an early filing and the first
    # usable appointment. Bulletin and slots are identical between policies.
    for outage, sustained, slots, roster in product((False, True), (False, True), (1, 2), ROSTERS):
        offers = [1, None if outage else 1, 1, int(sustained), 0, 0, 0]
        schedule = [0, 0, slots, 1, 0, 0, 0]
        controls.append(dict(outage=outage, sustained=sustained, recovery_slots=slots, roster=roster,
                             offers=offers, slots=schedule, **contrast(offers, 0, schedule, ROSTERS[roster])))
    summary = {}
    for scope, entries in (('native', [r for t in results for r in t['outcomes']]), ('fixture', controls)):
        summary[scope] = dict(contrasts=len(entries),
                              terminal_identity_changes=sum(x['retain']['inside']!=x['reset']['inside']
                                                            for x in entries),
                              terminal_count_changes=sum(len(x['retain']['inside'])!=len(x['reset']['inside'])
                                                         for x in entries))
    return dict(schema='institutional-lab/boundary-priority-outage/v1', rosters=ROSTERS,
                native=results, fixture=controls, summary=summary)


def render(data):
    keys = ('fixture', 'native')
    head = json.dumps({k: v for k, v in data.items() if k not in keys},
                      sort_keys=True, indent=2).removesuffix('\n}')
    arrays = [json.dumps(k)+': [\n'+',\n'.join(
        '    '+json.dumps(row, sort_keys=True, separators=(',', ':')) for row in data[k])+'\n  ]' for k in keys]
    return head+',\n  '+',\n  '.join(arrays)+'\n}'


if __name__ == '__main__':
    print(render(evaluate()))
