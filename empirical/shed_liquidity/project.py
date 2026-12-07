"""Aggregate only the declared fields of the official SHED archive."""
from collections import defaultdict
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
HEAD = ('imputed','route','savings','cash','family_hyp','family_actual','n','w')
MODES = tuple('EF3_'+c for c in 'abcdefgh')


def binary(value):
    if value not in ('0','1'):
        raise ValueError(f'not a binary response: {value!r}')
    return int(value)


def labeled(value, no='No', yes='Yes'):
    if value not in (no,yes):
        raise ValueError(f'not a recognized label: {value!r}')
    return int(value==yes)


def skipped(value):
    return value in ('','.')


def group(row):
    funds = [labeled(row[c]) for c in MODES]
    a,b,c,d,e,f,g,h = funds
    cash = int(bool(a or c) and not any((b,d,e,f,g,h)))
    used = list(MODES)+['EF5C']
    if labeled(row['EF5C']):
        used.append('EF5D')
        route = 'difficult_paid' if labeled(row['EF5D']) else 'outside'
    else:
        if not skipped(row['EF5D']):
            raise ValueError('EF5D answered outside its route')
        route = 'unpaid'
    if route=='outside':
        if not skipped(row['EF8_g']):
            raise ValueError('help answered outside bill-trouble route')
        actual = '-'
    else:
        used.append('EF8_g')
        actual = str(labeled(row['EF8_g'],'Not selected','Borrowed or received money from friends or family'))
    chosen,other = ('EF7','EF7A') if binary(row['dov_ef7']) else ('EF7A','EF7')
    value = row[chosen]
    low,middle = 'Under $100', '$100 to $499'
    common = (low,middle,'$500 to $999','$1,000 to $1,999')
    top = ('$2,000 or more',) if chosen=='EF7' else ('$2,000 to $4,999','$5,000 or more')
    if value not in common+top or not skipped(row[other]):
        raise ValueError('invalid savings-only split')
    saving = {low:'low',middle:'middle'}.get(value,'high')
    used.append(chosen)
    imputed = int(sum(binary(row[c+'_iflag']) for c in used)>0)
    w = Decimal(row['weight'])*10000
    if w <= 0 or w != int(w):
        raise ValueError('invalid sample weight scale')
    return (imputed,route,saving,cash,e,actual),int(w)


def project(raw):
    config=json.loads((HERE/'sources.json').read_bytes())['microdata']
    content=Path(raw).read_bytes()
    if len(content)!=config['bytes'] or hashlib.sha256(content).hexdigest()!=config['sha256']:
        raise ValueError('microdata archive pin differs')
    counts=defaultdict(lambda:[0,0])
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        if z.namelist()!=[config['member']] or z.getinfo(config['member']).file_size!=config['member_bytes']:
            raise ValueError('ZIP member differs')
        with z.open(config['member']) as stream:
            for row in csv.DictReader(io.TextIOWrapper(stream,encoding='utf-8-sig')):
                k,w=group(row)
                counts[k][0]+=1
                counts[k][1]+=w
    dst=io.StringIO()
    out=csv.writer(dst,lineterminator='\n')
    out.writerow(HEAD)
    out.writerows((*k,*v) for k,v in sorted(counts.items()))
    return dst.getvalue()
