"""Auditable, offline stdlib extraction of public aggregate demographic sources.

Mortality parser adapted from empirical/v11/benchmark.py; original unchanged.
No racial, ethnic, genetic or person-level observations are extracted.
"""
from pathlib import Path
from decimal import Decimal
import csv, hashlib, importlib.util, io, json, re, zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent

def _safe_path(root, name):
    """Reject absolute, traversal, noncanonical and escaping symlink paths."""
    if not isinstance(name,str) or not name or "\\" in name:
        raise ValueError('Invalid manifest filename')
    path=Path(name)
    if path.is_absolute() or any(part in ('', '.', '..') for part in name.split('/')):
        raise ValueError('Manifest filename must be a canonical relative path')
    base=Path(root).resolve(); result=(base/path).resolve()
    if not result.is_relative_to(base): raise ValueError('Manifest path escapes root')
    return result

def verify_sources(root=ROOT):
    root=Path(root)
    manifest=json.loads(_safe_path(root,'source_manifest.json').read_text())
    if not isinstance(manifest,dict): raise ValueError('Manifest must be an object')
    seen=set(); checked=[]
    for category in ('sources','normalized'):
        entries=manifest.get(category)
        if not isinstance(entries,list) or not entries: raise ValueError('Missing manifest entries: '+category)
        for item in entries:
            if not isinstance(item,dict): raise ValueError('Invalid manifest entry')
            path=_safe_path(root,item.get('filename'))
            if path in seen: raise ValueError('Duplicate manifest path')
            seen.add(path)
            size=item.get('bytes'); digest=item.get('sha256')
            if type(size) is not int or size<0: raise ValueError('Invalid manifest byte count')
            if not isinstance(digest,str) or not re.fullmatch(r'[0-9a-f]{64}',digest):
                raise ValueError('Invalid manifest SHA256')
            if category=='sources': checked.append((item,path))
    for item,path in checked:
        raw=path.read_bytes()
        if len(raw)!=item['bytes'] or hashlib.sha256(raw).hexdigest()!=item['sha256']:
            raise ValueError('Source snapshot mismatch: '+item['filename'])
    return manifest

def load_population(year=2024, root=ROOT):
    if year not in (2023,2024): raise ValueError('Supported population years: 2023, 2024; vintage 2024')
    raw=list(csv.DictReader(io.StringIO((root/'sources/census_v2024_age_sex.csv').read_text())))
    out=[]
    for s,sex in [('1','male'),('2','female')]:
        rows=[r for r in raw if r['SEX']==s and r['AGE']!='999']
        if [int(r['AGE']) for r in rows]!=list(range(101)): raise ValueError('Incomplete ages')
        total=int(next(r for r in raw if r['SEX']==s and r['AGE']=='999')[f'POPESTIMATE{year}'])
        if sum(int(r[f'POPESTIMATE{year}']) for r in rows)!=total: raise ValueError('Population total mismatch')
        for r in rows:
            a=int(r['AGE']); n=int(r[f'POPESTIMATE{year}'])
            if n<0: raise ValueError('Negative population')
            out.append(dict(year=year,sex=sex,age_start=a,age_end=a+1 if a<100 else None,open_ended=a==100,population=n))
    return out

def life_table(raw):
    ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        strings=[''.join(si.itertext()) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',ns)]
        sheet=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    rows=[]
    for row in sheet.findall('.//s:row',ns):
        values={}
        for c in row:
            v=c.find('s:v',ns)
            if v is not None: values[re.sub(r'\d','',c.attrib['r'])]=strings[int(v.text)] if c.attrib.get('t')=='s' else v.text
        age=values.get('A',''); m=re.fullmatch(r'(\d+)[−–-](\d+)',age)
        if m: lower,upper=map(int,m.groups())
        elif age in ('100 and older','100 and over'): lower,upper=100,None
        else: continue
        result=dict(age_start=lower,age_end=upper,open_ended=upper is None)
        for column,key in zip('BCDEFG',('qx','lx','dx','Lx','Tx','ex')):
            value=Decimal(values[column])
            if not value.is_finite() or value<0: raise ValueError('Invalid nonnegative value')
            result[key]=str(value)
        if not 0<=Decimal(result['qx'])<=1: raise ValueError('Invalid qx')
        rows.append(result)
    if [r['age_start'] for r in rows]!=list(range(101)): raise ValueError('Incomplete life table')
    if any(r['age_end']!=r['age_start']+1 for r in rows[:-1]) or not rows[-1]['open_ended']: raise ValueError('Invalid intervals')
    if Decimal(rows[-1]['qx'])!=1: raise ValueError('Invalid terminal interval')
    return rows

def load_mortality(year=2024, root=ROOT):
    if year not in (2023,2024): raise ValueError('Supported mortality years: 2023, 2024')
    return [dict(year=year,sex=sex,**r) for table,sex in [('02','male'),('03','female')] for r in life_table((root/f'sources/cdc_{year}_Table{table}.xlsx').read_bytes())]

def load_fertility(root=ROOT):
    # Retain the tested v11 HTML extractor, without modifying the historical module.
    spec=importlib.util.spec_from_file_location('demographic_v11_extractor',ROOT.parent/'v11/benchmark.py')
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module.fertility((root/'sources/cdc_db571_source.html').read_bytes())

def newborn_female_fraction():
    """Approximation from published rounded male births per 1000 female births."""
    return Decimal(1000)/Decimal(2045)

def csv_bytes(rows):
    f=io.StringIO(newline=''); w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()

def normalized_outputs(root=ROOT):
    return {'population_age_sex.csv':csv_bytes([r for y in (2023,2024) for r in load_population(y,root)]),
            'mortality_age_sex.csv':csv_bytes([r for y in (2023,2024) for r in load_mortality(y,root)]),
            'fertility_rates.csv':csv_bytes(load_fertility(root))}

def extract_all(root=ROOT, write=False):
    root=Path(root)
    manifest=verify_sources(root)
    outputs=normalized_outputs(root)
    declared={item['filename']:item for item in manifest['normalized']}
    if set(declared)!=set(outputs): raise ValueError('Unexpected normalized manifest filenames')
    for name,raw in outputs.items():
        if name in declared and (len(raw)!=declared[name]['bytes'] or hashlib.sha256(raw).hexdigest()!=declared[name]['sha256']):
            raise ValueError('Normalized manifest mismatch: '+name)
    for filename,raw in outputs.items():
        path=_safe_path(root,filename)
        if write: path.write_bytes(raw)
        elif path.read_bytes()!=raw: raise ValueError('Normalized extraction mismatch: '+filename)
    return {name:dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()) for name,raw in outputs.items()}

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');args=p.parse_args()
    print(json.dumps(extract_all(write=args.write),indent=2))
