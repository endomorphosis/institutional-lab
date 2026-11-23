"""2026 CPS ASEC survey-replicate uncertainty in movement reason contrasts."""
import argparse
from collections import Counter
from contextlib import contextmanager
import gzip
from hashlib import sha256
import json
from math import fsum, sqrt
from pathlib import Path

from empirical.cps_move_reason_microdata import assay as micro

HERE = Path(__file__).parent
REPLICATES = 160
REP_SHA = 'cf85597dc247466c8549f85a28b4dc2afb4cc629f80674d97947b9f736572d8b'
Z95 = 1.959963984540054
# SAS release-specific layout (the general instructions describe wider fields).
RELEASE_SIZE = 1456
REASONS = ('employment','housing')
GROUPS = ('intracounty','domestic_intercounty')
SELECTIONS = ('all','known_unflagged')


def decimal_columns(blob, width=9):
    if len(blob) % width:
        raise ValueError('Misaligned replicate weight columns')
    return [int(blob[i:i+width]) for i in range(0,len(blob),width)]


def match_key(row, hstart, pstart):
    return micro.integer(row,hstart,5), micro.integer(row,pstart,2)


def person_index(lines):
    out = {}
    for raw in lines:
        row = raw.rstrip(b'\r\n')
        if row[:1] in (b'1',b'2'):
            continue
        if row[:1] != b'3' or len(row) != 1614:
            raise ValueError('Unexpected 2026 person record shape')
        key = match_key(row,36,43)
        if key in out:
            raise ValueError('Duplicate person key')
        scope = micro.integer(row,1587,1)
        reason = micro.integer(row,1593,2)
        flag = micro.integer(row,1614,1)
        if scope not in range(9) or reason not in range(21) or flag not in range(6):
            raise ValueError('Invalid code in person release')
        out[key] = (scope,reason,flag,micro.integer(row,71,8))
    if not out:
        raise ValueError('No person records')
    return out


def sums(persons, lines):
    people = dict(persons)
    sums = Counter()
    totals = [0]*(REPLICATES+1)
    groups = {}
    for raw in lines:
        row = raw.rstrip(b'\r\n')
        if len(row) != RELEASE_SIZE:
            raise ValueError('Unexpected replicate record shape')
        key = match_key(row,1450,1455)
        if key not in people:
            raise ValueError('Duplicate or unmatched replicate key')
        scope,reason,flag,point = people.pop(key)
        weights = decimal_columns(row[:1449])
        if abs(point*100-weights[0])>50:
            raise ValueError('Full sample weight disagrees beyond its recorded precision')
        sums['matched'] += 1
        sums['any_negative_replicate_weight'] += int(min(weights[1:])<0)
        sums['individual_negative_replicate_weights'] += sum(w<0 for w in weights[1:])
        sums['max_abs_full_weight_delta_1e4'] = max(sums['max_abs_full_weight_delta_1e4'],
                                                 abs(point*100-weights[0]))
        for i,w in enumerate(weights):
            totals[i] += w
        if scope not in range(2,7):
            continue
        name = GROUPS[scope!=2]
        weights[0] = point*100
        apply = SELECTIONS if flag==0 and reason else SELECTIONS[:1]
        fields = ('total',)+tuple(k for k in REASONS if reason in micro.REASONS[k])
        for selection in apply:
            sums[f'{name}/{selection}'] += 1
            for field in fields:
                v = groups.setdefault((name,selection,field),[0]*(REPLICATES+1))
                for i,w in enumerate(weights):
                    v[i] += w
    if people:
        raise ValueError('Some person records lack replicate weights')
    return groups, totals, dict(sums)


def load_totals():
    out = []
    for i,line in enumerate((HERE/'official_totals.csv').read_text().splitlines()):
        name,value = line.split(',')
        whole, frac = value.split('.')
        if name!=f'PWWGT{i}' or not (whole.isdigit() and frac.isdigit() and len(frac)==4):
            raise ValueError('Unexpected Census total fixture')
        out.append(int(whole+frac))
    if len(out)!=REPLICATES+1:
        raise ValueError('Incomplete totals audit fixture')
    return out


def covariance(a,b):
    if len(a)!=REPLICATES+1 or len(b)!=REPLICATES+1:
        raise ValueError('Expected full estimate and 160 matched replicates')
    return 4/REPLICATES*fsum((x-a[0])*(y-b[0]) for x,y in zip(a[1:],b[1:],strict=True))


def interval(series):
    se = sqrt(covariance(series,series))
    point = series[0]
    return dict(point=point, se=se, normal95=[point-Z95*se,point+Z95*se])


def estimates(groups):
    def rates(scope,selection,measure):
        denom = groups[scope,selection,'total']
        if any(d<=0 for d in denom):
            raise ValueError('Nonpositive survey-weighted denominator')
        return [n/d for n,d in zip(groups[scope,selection,measure],denom,strict=True)]
    result = {}
    for selection in SELECTIONS:
        result[selection] = {}
        for reason in REASONS:
            a,b = [rates(g,selection,reason) for g in GROUPS]
            gap = [r-l for l,r in zip(a,b,strict=True)]
            result[selection][reason] = dict(local=interval(a),cross=interval(b),
                                             cross_minus_local=interval(gap),
                                             scope_covariance=covariance(a,b))
    return result


def verify_point_weight(groups):
    prior = json.loads((micro.HERE/'report.json').read_text())['waves']['2026']['groups']
    for g in GROUPS:
        for sel in SELECTIONS:
            for reason in ('total',)+REASONS:
                if reason=='total':
                    value=prior[g]['total' if sel=='all' else 'retained']
                else:
                    value=prior[g]['reasons' if sel=='all' else 'unflagged_reasons'][reason]
                if groups[g,sel,reason][0] != 100*value['centipersons']:
                    raise ValueError('Linked full-weight point tally does not match frozen benchmark')


@contextmanager
def checked_open(path, digest):
    h = sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
        if h.hexdigest()!=digest:
            raise ValueError('Input does not match its official release hash')
        f.seek(0)
        with gzip.GzipFile(fileobj=f) as stream:
            yield stream


def replay(person_path, replicate_path):
    with checked_open(person_path,micro.ARCHIVES['2026']) as f:
        people = person_index(f)
    with checked_open(replicate_path,REP_SHA) as f:
        groups,totals,audit = sums(people,f)
    if totals!=load_totals():
        raise ValueError('At least one of the 161 sums differs from SAS checksums')
    verify_point_weight(groups)
    return dict(schema='institutional-lab/cps-move-reason-sdr/v1',
                sources=dict(person=micro.ARCHIVES['2026'],replicate=REP_SHA),
                audit=audit, official_weight_totals_verified=len(totals),
                method=dict(replicates=REPLICATES,fay_scaling=4/REPLICATES,
                            unit='share; multiply by 100 for percent or percentage points',
                            uncertainty='design sampling only, approximate pointwise 95% normal intervals'),
                results=estimates(groups))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('person',type=Path)
    cli.add_argument('replicates',type=Path)
    args = cli.parse_args()
    print(json.dumps(replay(args.person,args.replicates),indent=2,sort_keys=True))
