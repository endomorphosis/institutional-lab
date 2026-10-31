"""Reproduce a narrow observed-demographic benchmark without fitting the ABM.

Standard-library extraction of retained official CDC HTML and XLSX bytes. The
XLSX is read-only source data, not a newly authored workbook. No network at runtime.
"""
from pathlib import Path
from html.parser import HTMLParser
from decimal import Decimal
import argparse,csv,hashlib,io,json,re,zipfile
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
D=Decimal

class Tables(HTMLParser):
    def __init__(self):
        super().__init__();self.tables=[];self.rows=[];self.row=[];self.cell='';self.incell=False;self.depth=0;self.sup=0
    def handle_starttag(self,tag,attrs):
        if tag=='sup':self.sup+=1
        if tag=='table':self.depth+=1;self.rows=[]
        if self.depth and tag=='tr':self.row=[]
        if self.depth and tag in ('td','th'):self.incell=True;self.cell=''
    def handle_data(self,data):
        if self.incell and not self.sup:self.cell+=data
    def handle_endtag(self,tag):
        if tag=='sup':self.sup-=1
        if self.depth and tag in ('td','th'):self.row.append(' '.join(self.cell.split()));self.incell=False
        if self.depth and tag=='tr':self.rows.append(self.row)
        if tag=='table':self.tables.append(self.rows);self.depth-=1

def tables(raw):
    parser=Tables();parser.feed(raw.decode('utf-8'));return parser.tables

def numeric(text):
    value=D(text.replace(',','').rstrip('*†'))
    if not value.is_finite() or value<0:raise ValueError('invalid nonnegative numeric source')
    return value

def fertility(raw):
    candidates=[t for t in tables(raw) if t and t[0]==['Age of mother','2024','2025'] and len(t)>1 and t[1]==['Rate']]
    if len(candidates)!=1:raise ValueError('unique specified age-rate table required')
    out=[]
    for cells in candidates[0][2:]:
        if len(cells)!=3:raise ValueError('bad fertility row shape')
        match=re.fullmatch(r'(\d+)[−–-](\d+)',cells[0])
        if not match:raise ValueError('bad age interval')
        lower,upper=map(int,match.groups())
        for year,value in zip((2024,2025),cells[1:]):
            out.append(dict(year=year,age_start=lower,age_end=upper,births_per_1000_females=str(numeric(value))))
    if {(r['year'],r['age_start'],r['age_end']) for r in out}!={(y,a,a+4) for y in (2024,2025) for a in range(10,50,5)} or len(out)!=16:
        raise ValueError('complete unique eight-bin two-year table required')
    return sorted(out,key=lambda r:(r['year'],r['age_start']))

def verify_cross_source_2024(raw535,observations):
    candidates=[t for t in tables(raw535) if t and t[0] and t[0][0]=='Year' and any(r and r[0]=='2023' and len(r)==7 for r in t)]
    if len(candidates)!=1:raise ValueError('unique historical six-bin table required')
    cells=next(r for r in candidates[0] if r and r[0]=='2024')
    # HTML superscript significance marks are excluded by the table parser.
    values=[numeric(c) for c in cells[1:]]
    expected=[D(r['births_per_1000_females']) for r in observations if r['year']==2024 and 15<=r['age_start']<=40]
    if values!=expected:raise ValueError('2024 rates disagree between official source snapshots')
    return len(values)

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
            if v is not None:values[re.sub(r'\d','',c.attrib['r'])]=strings[int(v.text)] if c.attrib.get('t')=='s' else v.text
        age=values.get('A','')
        m=re.fullmatch(r'(\d+)[−–-](\d+)',age)
        if m:lower,upper=map(int,m.groups())
        elif age=='100 and older':lower,upper=100,None
        else:continue
        result=dict(age_start=lower,age_end=upper,open_ended=upper is None)
        for column,key in zip('BCDEFG',('qx','lx','dx','Lx','Tx','ex')):result[key]=str(numeric(values[column]))
        rows.append(result)
    if [r['age_start'] for r in rows]!=list(range(101)):raise ValueError('complete unique ages0..100 required')
    if any(r['age_end']!=r['age_start']+1 for r in rows[:-1]) or not rows[-1]['open_ended']:raise ValueError('age intervals malformed')
    return rows

def csv_bytes(rows,columns):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=columns,lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()

def analyze(asfr,life):
    train={r['age_start']:D(r['births_per_1000_females']) for r in asfr if r['year']==2024}
    test={r['age_start']:D(r['births_per_1000_females']) for r in asfr if r['year']==2025}
    if set(train)!=set(range(10,50,5)) or set(test)!=set(train):raise ValueError('fertility exposure bins mismatch')
    flat=sum(train.values())/D(len(train))
    mse_profile=sum((test[a]-train[a])**2 for a in train)/D(len(train))
    mse_flat=sum((test[a]-flat)**2 for a in train)/D(len(train))
    errors={'lx_next_vs_lx_minus_dx':D(0),'dx_vs_lx_times_qx':D(0),'Tx_next_vs_Tx_minus_Lx':D(0),'ex_vs_Tx_div_lx':D(0)}
    for i,r in enumerate(life):
        q,l,d,L,T,e=[D(r[k]) for k in ('qx','lx','dx','Lx','Tx','ex')]
        if not 0<=q<=1 or not l>0:raise ValueError('invalid life-table probabilities')
        errors['dx_vs_lx_times_qx']=max(errors['dx_vs_lx_times_qx'],abs(d-l*q))
        errors['ex_vs_Tx_div_lx']=max(errors['ex_vs_Tx_div_lx'],abs(e-T/l))
        if i<100:
            nxt=life[i+1]
            if D(nxt['lx'])>l:raise ValueError('survivorship must not increase')
            errors['lx_next_vs_lx_minus_dx']=max(errors['lx_next_vs_lx_minus_dx'],abs(D(nxt['lx'])-(l-d)))
            errors['Tx_next_vs_Tx_minus_Lx']=max(errors['Tx_next_vs_Tx_minus_Lx'],abs(D(nxt['Tx'])-(T-L)))
    # Raw spreadsheet stores finite floating precision. These are rounding tolerances,
    # not a model fitted to arbitrary corrupted source rows.
    bounds={'lx_next_vs_lx_minus_dx':D('.02'),'dx_vs_lx_times_qx':D('.01'),'Tx_next_vs_Tx_minus_Lx':D('1'),'ex_vs_Tx_div_lx':D('.00002')}
    for name,error in errors.items():
        if error>bounds[name]:raise ValueError('life table accounting outside storage tolerance: '+name)
    final=life[-1]
    if D(final['qx'])!=1 or D(final['dx'])!=D(final['lx']) or D(final['Lx'])!=D(final['Tx']):raise ValueError('open-ended terminal identities violated')
    return dict(schema='institutional-lab/observed-demography/v11',
        fertility=dict(training_year=2024,test_year=2025,age_bins=8,units='births per 1000 females in specified age group per year',
            flat_training_mean=str(flat),age_profile_persistence_mse=str(mse_profile),flat_profile_mse=str(mse_flat),
            relative_mse_reduction=str(1-mse_profile/mse_flat),
            five_year_rate_sum_per_woman={str(y):str(sum(D(r['births_per_1000_females'])*5/1000 for r in asfr if r['year']==y)) for y in (2024,2025)},
            peak_age_bin={str(y):next(f"{r['age_start']}-{r['age_end']}" for r in asfr if r['year']==y and D(r['births_per_1000_females'])==max(D(q['births_per_1000_females']) for q in asfr if q['year']==y)) for y in (2024,2025)},
            evaluation='retrospective temporal holdout with equal age-bin weighting; not birth-count-weighted likelihood or independent preregistration'),
        survival=dict(year=2023,population='United States total population, all sexes',rows=len(life),radix=life[0]['lx'],
            life_expectancy_at_birth_years=life[0]['ex'],
            survival_from_birth={str(a):str(D(life[a]['lx'])/D(life[0]['lx'])) for a in (1,15,20,40,65,80,100)},
            max_accounting_discrepancy={k:str(v) for k,v in errors.items()},accounting_tolerances={k:str(v) for k,v in bounds.items()},
            terminal_interval='100 and older is open-ended; qx=1 is not an annual death probability'),
        fitted_abm_parameters=[],claims='Observed aggregate demographic benchmark only; no human genetic, fertility-preference, causal governance, kin-group or ESS inference.')

def reproduce(root=ROOT):
    manifest=json.loads((root/'manifest.json').read_text())
    for item in manifest['sources']+manifest['normalized']:
        data=(root/item['filename']).read_bytes()
        if hashlib.sha256(data).hexdigest()!=item['sha256']:raise ValueError('source/normalized snapshot hash mismatch: '+item['filename'])
    asfr=fertility((root/'cdc_db571_source.html').read_bytes())
    life=life_table((root/'cdc_lifetable_2023_Table01.xlsx').read_bytes())
    matching=verify_cross_source_2024((root/'cdc_db535_source.html').read_bytes(),asfr)
    outputs={'fertility_rates.csv':csv_bytes(asfr,list(asfr[0])), 'period_life_table.csv':csv_bytes(life,list(life[0]))}
    for name,raw in outputs.items():
        if raw!=(root/name).read_bytes():raise ValueError('normalized extraction mismatch: '+name)
    result=analyze(asfr,life);result['cross_source_2024_matching_age_bins']=matching
    result['source_sha256']={r['filename']:r['sha256'] for r in manifest['sources']}
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);args=p.parse_args()
    text=json.dumps(reproduce(),indent=2,sort_keys=True)+'\n'
    if args.output:args.output.write_text(text)
    else:print(text,end='')
