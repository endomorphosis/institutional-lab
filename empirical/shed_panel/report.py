"""Privacy-bounded linkage of SHED hypothetical borrowing to later help."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from io import TextIOWrapper
import json
from pathlib import Path
import re
from zipfile import ZipFile

HERE = Path(__file__).parent
DESIGN = '0603f118f0ff4e657469cd5ca5a87fb7538f77f91775e772bf2cab00e54464df'
ACTUAL = 'Borrowed or received money from friends or family'
BINS = ((0,0),(0,1),(1,0),(1,1))
MIN_CELL = 20


def checked_rows(path, year, needed):
    pins = json.loads((HERE/'sources.json').read_text(encoding='utf8'))
    f = pins[f'microdata_{year}']
    if path.stat().st_size != f['bytes'] or sha256(path.read_bytes()).hexdigest() != f['sha256']:
        raise ValueError(f'SHED {year} archive pin mismatch')
    with ZipFile(path) as src:
        if src.namelist() != [f['member']] or src.getinfo(f['member']).file_size != f['member_bytes']:
            raise ValueError(f'SHED {year} member mismatch')
        with TextIOWrapper(src.open(f['member']),encoding='utf-8-sig',newline='') as stream:
            rows = csv.reader(stream,strict=True)
            head = next(rows)
            if len(head) != len(set(head)) or not set(needed) <= set(head):
                raise ValueError('bad header')
            ix = [head.index(k) for k in needed]
            for row in rows:
                if len(row) != len(head):
                    raise ValueError('bad row width')
                yield tuple(row[i] for i in ix)


def checked_header_values(sid, answer, *flags):
    if not re.fullmatch(r'[0-9]+',sid) or answer not in ('No','Yes') or any(f not in ('0','1') for f in flags):
        raise ValueError('unexpected required value')


def routing(paid, difficulty, actual, dflag, aflag):
    if paid == 'No' and difficulty == '' or paid == 'Yes' and difficulty == 'Yes':
        if actual not in ('Not selected',ACTUAL) or (not difficulty and dflag != '0'):
            raise ValueError('wrong routed labels')
        return int(actual == ACTUAL)
    if paid == 'Yes' and difficulty == 'No' and actual == '' and aflag == '0':
        return None
    raise ValueError('unexpected actual-help route')


def panel_units(weight):
    if not re.fullmatch(r'(?:[0-9]+(?:\.[0-9]{1,4})?|\.[0-9]{1,4})',weight):
        raise ValueError('bad panel weight')
    units = Fraction(weight)*10000
    if units <= 0 or units.denominator != 1:
        raise ValueError('nonpositive or overprecise panel weight')
    return int(units)


def load_panel(old, new):
    prior = {}
    for sid, answer, flag in checked_rows(old,2024,('shedid','EF3_e','EF3_e_iflag')):
        checked_header_values(sid,answer,flag)
        if sid in prior:
            raise ValueError('duplicate old ID')
        prior[sid] = (int(answer=='Yes'),flag=='1')
    seen = set()
    merged = []
    cols = ('shedid','panel_weight','EF3_e','EF3_e_iflag','EF5C','EF5D','EF8_g','EF5C_iflag','EF5D_iflag','EF8_g_iflag')
    for sid,weight,answer,flag,paid,difficulty,actual,pflag,dflag,aflag in checked_rows(new,2025,cols):
        checked_header_values(sid,answer,flag,pflag,dflag,aflag)
        if sid in seen:
            raise ValueError('duplicate new ID')
        seen.add(sid)
        active = routing(paid,difficulty,actual,dflag,aflag)
        if weight and sid not in prior:
            raise ValueError('positive-weight case missing prior match')
        if weight:
            lag, prior_imputed = prior[sid]
            merged.append((lag,int(answer=='Yes'),active,panel_units(weight),
                           prior_imputed or '1' in (flag,pflag,dflag,aflag)))
    if (len(prior),len(seen),len(merged)) != (12295,12934,4419):
        raise ValueError('release or join denominator differs')
    return merged


def table(rows, a, b, weighted):
    n = dict.fromkeys(BINS,0)
    mass = dict.fromkeys(BINS,0)
    for row in rows:
        key = row[a],row[b]
        n[key] += 1
        mass[key] += row[3] if weighted else 1
    if min(n.values()) < MIN_CELL:
        return None
    return tuple(mass[k] for k in BINS)


def measures(tab):
    if tab is None:
        return None
    a,b,c,d = tab
    def bp(num,den):
        return round(Fraction(10000*num,den))
    return dict(selected_bps=bp(c+d,a+b+c+d),outcome_bps=bp(b+d,a+b+c+d),
                outcome_given_selected_bps=bp(d,c+d),outcome_given_unselected_bps=bp(b,a+b),
                capture_bps=bp(d,b+d))


def direction(x):
    return 'positive' if x>0 else 'negative' if x<0 else 'zero'


def dependence(t):
    if t is None:
        return None
    a,b,c,d=t
    return direction(d*a-b*c)


def capture_change(a,b):
    if a is None or b is None:
        return None
    if a[1]+a[3] != b[1]+b[3]:
        raise ValueError('must compare captures on the same target mass')
    return direction(b[3]-a[3])


def summarize(joined):
    routed = [r for r in joined if r[2] is not None]
    def tables(w):
        return dict(persistence=measures(table(joined,0,1,w)),
                    lag=measures(table(routed,0,2,w)),current=measures(table(routed,1,2,w)))
    unflagged = [r for r in routed if not r[4]]
    lag,current = (table(unflagged,i,2,True) for i in (0,1))
    return dict(schema='shed-panel-v1',design_sha256=DESIGN,joined_n=len(joined),routed_n=len(routed),
                weighted=tables(True),unweighted=tables(False),
                no_imputation_direction=dict(lag=dependence(lag),current=dependence(current),
                                             capture_current_minus_lag=capture_change(lag,current)))


def render(old,new):
    if sha256((HERE/'DESIGN.md').read_bytes()).hexdigest()!=DESIGN:
        raise ValueError('design differs')
    return json.dumps(summarize(load_panel(old,new)),indent=2,sort_keys=True)+'\n'


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('old','new','output'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    a.output.write_text(render(a.old,a.new),encoding='utf8')
