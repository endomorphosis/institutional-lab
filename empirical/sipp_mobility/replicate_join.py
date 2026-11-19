"""Release-specific all-panel replicate join QA; no ratio or variance estimate."""
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile

from .ingest import DOMESTIC, integer, read_records
from .readiness import weight


def collapse(records):
    people = defaultdict(dict)
    for r in records:
        key=(r['SSUID'],r['PNUM'])
        if len(key[0]) != 14 or not key[0].isascii() or not key[0].isdigit(): raise ValueError('invalid sample key')
        if integer(key[1],range(101,500),'PNUM') is None: raise ValueError('missing person')
        m=integer(r['MONTHCODE'],range(1,13),'month')
        panel=integer(r['SPANEL'],range(2020,2024),'panel')
        wave=integer(r['SWAVE'],range(1,5),'wave')
        if m is None or panel is None or wave != 2024-panel: raise ValueError('invalid panel/wave/month')
        if m in people[key]: raise ValueError('duplicate primary person-month')
        state=integer(r['TEHC_ST'],DOMESTIC|{60,61},'state')
        frame=integer(r['RIN_UNIV'],{1,2},'frame')
        status=integer(r['THHLDSTATUS'],range(1,7),'status')
        age=integer(r['TAGE_EHC'],range(91),'age')
        mover=integer(r['TMOVER'],range(8),'mover')
        allocation=integer(r['AMOVER'],range(10),'allocation')
        valid=(state in DOMESTIC and frame==1 and status in (1,2,3,4))
        flag=None if not valid or mover in (None,0) or allocation in (None,0) else int(mover>=2)
        people[key][m]=(panel,wave,valid,age,flag,weight(r['WPFINWGT']))
    result={}; exclusions=Counter()
    for key, months in people.items():
        if len({(r[0],r[1]) for r in months.values()})!=1: raise ValueError('panel changed for person')
        dec=months.get(12)
        if dec is None:
            exclusions['no_december']+=1; continue
        eligible=dec[2] and dec[3] is not None and dec[3]>=18
        complete=(eligible and set(months)==set(range(1,13)) and all(r[2] for r in months.values())
                  and all(months[m][4] is not None for m in range(2,13)))
        repeat=complete and sum(months[m][4] for m in range(2,13))>=2
        result[key]=dict(panel=dec[0],wave=dec[1],weight=dec[5],eligible=eligible,complete=complete,repeat=repeat)
    return result,dict(exclusions)


def summarize(primary, replicate_rows):
    # Integer sums on the common 10^-8 release precision avoid order dependence.
    # Reject greater precision rather than silently round it.
    scale=10**8
    def units(value):
        w=weight(value)*scale
        if w.denominator!=1: raise ValueError('weight exceeds supported 8-decimal precision')
        return w.numerator
    num=[0]*241; den=[0]*241
    stages=Counter(); stage_weights=Counter(); panels=Counter(); seen=set()
    mismatches=0; max_difference=0; within_half_unit=0
    for r in replicate_rows:
        if set(r)!=set(['SSUID','PNUM','SPANEL','SWAVE','MONTHCODE']+[f'REPWGT{i}' for i in range(241)]):
            raise ValueError('replicate fields mismatch')
        if integer(r['MONTHCODE'],range(1,13),'replicate month')!=12: continue
        key=(r['SSUID'],r['PNUM'])
        if key in seen: raise ValueError('duplicate December replicate person')
        seen.add(key)
        if key not in primary: raise ValueError('unmatched December replicate person')
        p=primary[key]
        if (integer(r['SPANEL'],range(2020,2024),'panel'),integer(r['SWAVE'],range(1,5),'wave'))!=(p['panel'],p['wave']):
            raise ValueError('replicate panel/wave mismatch')
        ws=[units(r[f'REPWGT{i}']) for i in range(241)]
        primary_units=p['weight']*scale
        if primary_units.denominator != 1: raise ValueError('primary weight exceeds supported 8-decimal precision')
        difference=abs(ws[0]-primary_units.numerator)
        if difference:
            mismatches+=1
            max_difference=max(max_difference,difference)
            within_half_unit+=difference<=50
        panels[str(p['panel'])]+=1
        stage='not_december_adult_domain' if not p['eligible'] else 'incomplete_history' if not p['complete'] else 'complete_history'
        stages[stage]+=1; stage_weights[stage]+=ws[0]
        if p['complete']:
            for i,w in enumerate(ws):
                den[i]+=w
                if p['repeat']:num[i]+=w
            if p['repeat']:stages['repeat_people']+=1
    missing=Counter()
    for key in set(primary)-seen:
        p=primary[key]
        missing['people']+=1
        missing['positive_primary_weight_people']+=p['weight']>0
        missing['complete_history_people']+=p['complete']
    return dict(joined_december_people=len(seen),primary_december_people=len(primary),
                unmatched_primary=dict(sorted(missing.items())),
                repwgt0_primary_mismatch_people=mismatches,
                maximum_absolute_weight_difference_units=int(max_difference),
                mismatches_within_half_six_decimal_unit=within_half_unit,
                panel_people=dict(sorted(panels.items())),
                matched_stage_people=dict(sorted(stages.items())),matched_stage_weight_units=dict(sorted(stage_weights.items())),
                weight_scale=scale,matched_complete_numerator_units=num,matched_complete_denominator_units=den,
                ratio=None,standard_error=None,variance=None,
                strict_join_ready=not missing and mismatches==0,
                estimation_performed=False,
                scope='all-panel December join and complete-record domain denominator QA only; no missing replicate weights filled')


def evaluate(primary_dir, replicate_dir):
    primary, exclusions=collapse(read_records(primary_dir,extra_fields=('WPFINWGT',)))
    manifest=json.loads(Path(__file__).with_name('replicate_manifest.json').read_text())
    replicate_dir=Path(replicate_dir)
    for name,info in manifest['files'].items():
        h=hashlib.sha256()
        with (replicate_dir/name).open('rb') as f:
            for block in iter(lambda:f.read(1048576),b''): h.update(block)
        if h.hexdigest()!=info['sha256']: raise ValueError('replicate source hash mismatch')
    schema=json.loads((replicate_dir/'rw2023_schema.json').read_text())
    expected=[v['name'] for v in schema]
    with zipfile.ZipFile(replicate_dir/'rw2023_csv.zip') as z:
        if z.namelist()!=['rw2023.csv']:raise ValueError('unexpected replicate member')
        with z.open('rw2023.csv') as raw,io.TextIOWrapper(raw,encoding='utf-8-sig',newline='') as f:
            reader=csv.reader(f,delimiter='|')
            if next(reader)!=[name.lower() for name in expected]:raise ValueError('replicate header mismatch')
            def rows():
                for r in reader:
                    if len(r)!=len(expected):raise ValueError('replicate row width mismatch')
                    yield dict(zip(expected,(v.strip() for v in r)))
            result=summarize(primary,rows())
    return dict(primary_source=json.loads(Path(__file__).with_name('manifest.json').read_text()),
                replicate_source=manifest,primary_no_december=exclusions,result=result)


if __name__=='__main__':
    import sys
    print(json.dumps(evaluate(sys.argv[1],sys.argv[2]),sort_keys=True,indent=2))
