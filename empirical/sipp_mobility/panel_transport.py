"""Transfer a frozen pair multiplier to the incoming 2024 SIPP panel."""
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
import json
from pathlib import Path
import zipfile

from .conditional_ratio import encoded
from .count_benchmark import independent_distribution, moments
from .ingest import DOMESTIC, integer, read_records
from .lag_pairs import summarize as lag_summary
from .propensity_counts import SOURCES, _decode
from .readiness import weight

ROOT = Path(__file__).resolve().parents[2]
TARGET_FILES = {
    'pu2024_csv.zip': '3a78b26988c76c02b9e206f72507390fb6ec9dac7974ec31aa90abc9d9809764',
    'pu2024_schema.json': '601042d6f32e4c8ccd98952e91d0e25dc02d22d2dcb8babd4a2c269046d87b3d',
}
TARGET_URL = 'https://www2.census.gov/programs-surveys/sipp/data/datasets/2024/'
FIELDS = ('SSUID','PNUM','SPANEL','SWAVE','MONTHCODE','TEHC_ST','RIN_UNIV',
          'THHLDSTATUS','TAGE_EHC','TMOVER','AMOVER','WPFINWGT')


def target_records(directory):
    directory = Path(directory)
    for name,digest in TARGET_FILES.items():
        h = sha256()
        with (directory/name).open('rb') as file:
            for block in iter(lambda: file.read(1048576), b''):
                h.update(block)
        if h.hexdigest() != digest:
            raise ValueError('target source hash mismatch: '+name)
    header = [x['name'] for x in json.loads((directory/'pu2024_schema.json').read_text())]
    indices = [header.index(x) for x in FIELDS]
    with zipfile.ZipFile(directory/'pu2024_csv.zip') as archive:
        if archive.namelist() != ['pu2024.csv']:
            raise ValueError('unexpected archive members')
        with archive.open('pu2024.csv') as binary, io.TextIOWrapper(binary, encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream,delimiter='|')
            if next(reader) != header:
                raise ValueError('target header/schema mismatch')
            for row in reader:
                if len(row)!=len(header):
                    raise ValueError('target row width mismatch')
                yield {name:row[i].strip() for name,i in zip(FIELDS,indices)}


def key_for(row):
    ssuid,pnum = row['SSUID'],row['PNUM']
    if len(ssuid)!=14 or not ssuid.isascii() or not ssuid.isdigit():
        raise ValueError('invalid SSUID')
    if integer(pnum,range(101,500),'PNUM') is None:
        raise ValueError('missing PNUM')
    return ssuid,pnum


def select(records, old_keys):
    old_units={k[0] for k in old_keys}
    continuing=set(); continuing_units=set()

    def incoming_records():
        for r in records:
            k=key_for(r)
            panel=integer(r['SPANEL'],range(2021,2025),'SPANEL')
            wave=integer(r['SWAVE'],range(1,5),'SWAVE')
            if panel is None or wave!=2025-panel:
                raise ValueError('invalid target panel/wave')
            if panel!=2024:
                if k in old_keys: continuing.add(k)
                if k[0] in old_units: continuing_units.add(k[0])
                continue
            if k in old_keys or k[0] in old_units:
                raise ValueError('incoming panel overlaps source release identifiers')
            yield k,r

    rows,domain=complete_histories(incoming_records())
    if not continuing or not continuing_units:
        raise ValueError('no continuing-panel positive control for cross-release key stability')
    return rows,dict(source_people=len(old_keys), source_sample_units=len(old_units),
                     incoming_matching_people=0,incoming_matching_sample_units=0,
                     continuing_matching_people=len(continuing),continuing_matching_sample_units=len(continuing_units),
                     **domain)


def complete_histories(keyed_incoming_records):
    """Collapse preselected incoming records to the shared weighted adult domain."""
    by_key, audit = keyed_complete_histories(keyed_incoming_records)
    return list(by_key.values()), audit


def keyed_complete_histories(keyed_incoming_records):
    """Preserve in-memory keys for an exact, non-exported replicate-weight join."""
    incoming={}
    for k,r in keyed_incoming_records:
        month=integer(r['MONTHCODE'],range(1,13),'MONTHCODE')
        if month is None:raise ValueError('missing month')
        history=incoming.setdefault(k,{})
        if month in history:raise ValueError('duplicate person-month')
        state=integer(r['TEHC_ST'],DOMESTIC|{60,61},'state')
        frame=integer(r['RIN_UNIV'],{1,2},'frame')
        status=integer(r['THHLDSTATUS'],range(1,7),'status')
        age=integer(r['TAGE_EHC'],range(91),'age')
        mover=integer(r['TMOVER'],range(8),'mover')
        allocation=integer(r['AMOVER'],range(10),'allocation')
        valid=(state in DOMESTIC and frame==1 and status in (1,2,3,4))
        flag=None if not valid or mover in (None,0) or allocation in (None,0) else int(mover>=2)
        history[month]=(valid,age,flag,weight(r['WPFINWGT']))
    no_dec=not_adult=incomplete=0
    rows={}
    for key,m in incoming.items():
        dec=m.get(12)
        if dec is None:no_dec+=1;continue
        if not dec[0] or dec[1] is None or dec[1]<18:not_adult+=1;continue
        if set(m)!=set(range(1,13)) or not all(x[0] for x in m.values()) or any(m[i][2] is None for i in range(2,13)):
            incomplete+=1;continue
        rows[key]=([m[i][2] for i in range(2,13)],dec[3])
    return rows,dict(incoming_people=len(incoming),incoming_sample_units=len({k[0] for k in incoming}),
                     no_december=no_dec,outside_december_adult_domain=not_adult,incomplete_history=incomplete,
                     complete_history=len(rows))


def score(rows, multiplier):
    if type(multiplier) not in (int,F) or multiplier<1:
        raise ValueError('frozen multiplier must be exact and at least one')
    multiplier=F(multiplier)
    o=lag_summary(rows)
    total=_decode(o['domain_weight'])
    rates=[_decode(x)/total for x in o['month_weight_mass']]
    if multiplier*max(rates)>1:
        raise ValueError('transported multiplier implies invalid probability')
    independent=independent_distribution(rates)
    stable=[x/multiplier for x in independent_distribution([multiplier*q for q in rates])]
    stable[0]+=1-1/multiplier
    observed=[_decode(x)/total for x in o['count_weight_mass']]
    def summary(cell):
        actual=_decode(cell['mean_joint_rate']); baseline=_decode(cell['mean_independent_rate'])
        predicted=multiplier*baseline
        base={k:v for k,v in cell.items() if k not in ('stable_propensity_mean_joint_rate','relative_to_global_multiplier')}
        return {**base,'transported_mean_joint_rate':encoded(predicted),
                'relative_to_frozen_multiplier':encoded(actual/predicted) if predicted else None,
                'observed_minus_transported':encoded(actual-predicted)}
    expected=multiplier*_decode(o['independent_pair_sum'])
    return dict(frozen_multiplier=encoded(multiplier), target_weight=o['domain_weight'],
                target_month_rates=[encoded(q) for q in rates], observed_pair_sum=o['joint_pair_sum'],
                expected_pair_sum=encoded(expected), independent_pair_sum=o['independent_pair_sum'],
                observed_multiplier=o['global_multiplier'],
                observed_minus_transported_pair_sum=encoded(_decode(o['joint_pair_sum'])-expected),
                target_domain_people=o['domain_people'],
                counts={n:dict(distribution=[encoded(x) for x in pmf],moments={k:encoded(v) for k,v in moments(pmf).items()})
                        for n,pmf in [('observed',observed),('independent',independent),('transported',stable)]},
                lags=[summary(x) for x in o['by_lag']], adjacent=summary(o['adjacent']),nonadjacent=summary(o['nonadjacent']),
                design_based_p_value=None)


def evaluate(old_dir,new_dir,root=ROOT):
    raw=(root/'validation/sipp_lag_pairs/report.json').read_bytes()
    digest=SOURCES['sipp_lag_pairs']
    if sha256(raw).hexdigest()!=digest:raise ValueError('frozen training receipt changed')
    prior=json.loads(raw)
    old={key_for(r) for r in read_records(old_dir)}
    rows,audit=select(target_records(new_dir),old)
    return dict(training_receipt_sha256=digest, training_reference_year=2022,target_reference_year=2023,
                target_panel=2024,target_wave=1, source_audit=audit,
                target_sources={name:dict(url=TARGET_URL+name,sha256=value) for name,value in TARGET_FILES.items()},
                result=score(rows,_decode(prior['result']['global_multiplier'])))


if __name__=='__main__':
    import sys
    print(json.dumps(evaluate(*sys.argv[1:]),sort_keys=True,indent=2))
