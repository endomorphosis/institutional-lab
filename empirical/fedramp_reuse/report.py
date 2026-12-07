"""Aggregate administrative FedRAMP reuse records; not validity findings."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).parent
DESIGN='8ef633489b826177a9c618413f3bad11b627ebde1a310f0b733bc29bd297cabd'
CATS=('earlier','at_or_after','blank')


def instant(value):
    if not isinstance(value,str):
        raise ValueError('non-string date field')
    dt=datetime.fromisoformat(value[:-1]+'+00:00' if value.endswith('Z') else value)
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError('date field must have a timezone')
    return dt.astimezone(timezone.utc)


def classify(value,cutoff,utc_day=False):
    if value=='':
        return 'blank'
    dt=instant(value)
    earlier=dt.date()<cutoff.date() if utc_day else dt<cutoff
    return 'earlier' if earlier else 'at_or_after'


def check_sources(path,which):
    pins=json.loads((HERE/'sources.json').read_text(encoding='utf8'))
    b=path.read_bytes()
    if (len(b),sha256(b).hexdigest()) != (pins[which]['bytes'],pins[which]['sha256']):
        raise ValueError('source pin mismatch')
    return json.loads(b)


def group(rows):
    by_key=defaultdict(set)
    for product,agency,c in rows:
        by_key[product,agency].add(c)
    classes=Counter('+'.join(c for c in CATS if c in s) for s in by_key.values())
    lower=sum('at_or_after' in s for s in by_key.values())
    upper=sum(bool({'at_or_after','blank'}&s) for s in by_key.values())
    return dict(pairs=len(by_key),classes=dict(classes),timestamp_witness_bounds=[lower,upper])


def unique(rows,key):
    values=[row[key] for row in rows]
    if any(not isinstance(v,str) or not v for v in values):
        raise ValueError('bad record key')
    if len(set(values))!=len(values):
        raise ValueError('duplicate record key')


def summarize(ato,agency):
    rows=ato['data']['atos']
    mapping=agency['data']['agencies']
    if (ato['metadata']['total_entries']!=len(rows) or
        agency['metadata']['total_entries']!=len(mapping)):
        raise ValueError('metadata count mismatch')
    unique(rows,'uuid')
    unique(mapping,'id')
    if any(not isinstance(m['parent_agency_id'],str) or not m['parent_agency_id'] for m in mapping):
        raise ValueError('invalid parent mapping')
    parents={m['id']:m['parent_agency_id'] for m in mapping}
    timestamp=ato['metadata']['export_timestamp']
    now=instant(timestamp)
    eligible=[]
    exact=Counter(dict.fromkeys(CATS,0))
    utc_day=Counter(dict.fromkeys(CATS,0))
    for r in rows:
        if type(r['is_active']) is not bool or type(r['is_reuse']) is not bool:
            raise ValueError('boolean type mismatch')
        if not (r['is_active'] and r['is_reuse']):
            continue
        pid,aid=r['product_id'],r['agency_id']
        if not isinstance(pid,str) or not pid or not isinstance(aid,str):
            raise ValueError('invalid scope key')
        end=r['exp_date']
        bucket=classify(end,now)
        exact[bucket]+=1
        utc_day[classify(end,now,True)]+=1
        eligible.append((pid,aid,bucket))
    return dict(schema='fedramp-reuse-v1',design_sha256=DESIGN,export_timestamp=timestamp,
                counts=dict(all_rows=len(rows),agency_mapping_rows=len(mapping),
                            active_reuse_rows=len(eligible),active_reuse_offerings=len({r[0] for r in eligible}),
                            blank_agency_rows=sum(a=='' for _,a,_ in eligible),
                            unmapped_agency_rows=sum(a not in parents for _,a,_ in eligible)),
                expiration=dict(exact=dict(exact),utc_day=dict(utc_day)),
                groups=dict(literal=group(eligible),
                            nonblank=group((p,a,c) for p,a,c in eligible if a),
                            parent=group((p,parents[a],c) for p,a,c in eligible if a in parents)))


def render(ato,agency):
    if sha256((HERE/'DESIGN.md').read_bytes()).hexdigest()!=DESIGN:
        raise ValueError('design differs')
    return json.dumps(summarize(check_sources(ato,'ato'),check_sources(agency,'agency')),
                      sort_keys=True,indent=2)+'\n'


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('ato','agency','output'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    a.output.write_text(render(a.ato,a.agency),encoding='utf8')
