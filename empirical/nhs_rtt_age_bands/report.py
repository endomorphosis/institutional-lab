"""October 2023 NHS pathway-count bounds; excludes patient-level linkage."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

HERE=Path(__file__).resolve().parent
LIMITS=(52,65,78,104)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def csv_int(value):
    return int(value.replace(',', ''))


def tenths(value):
    whole,sub=value.split('.')
    require(len(sub)==1, 'Expected one decimal')
    return 10*int(whole)+int(sub)


def page(path,n):
    return subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),str(path),'-'],
                                   text=True,encoding='utf-8')


def extract(root):
    ref=json.loads((HERE/'sources.json').read_text())['nhs_october2023_original']
    path=root/ref['local_name']
    raw=path.read_bytes()
    require(len(raw)==ref['bytes'] and hashlib.sha256(raw).hexdigest()==ref['sha256'],
            'Wrong original press notice')
    intro,table,trend=(page(path,n) for n in ref['pdf_pages'])
    line=re.search(r'in (\d[\d,]*) cases the patient was waiting more than 52 weeks,\s*'
                   r'in (\d[\d,]*) cases they were waiting more than 65 weeks, in (\d[\d,]*) cases they were\s*'
                   r'waiting more than 78 weeks, and in (\d[\d,]*) cases they were waiting more than 104',intro)
    require(line is not None, 'Expected the four national strict-threshold counts')
    over={str(n):csv_int(x) for n,x in zip(LIMITS,line.groups())}
    rows=re.findall(r'^(.+?) {2,}(\d[\d,]*) +([\d.]+)% +[\d,]+ +[\d,]+\s*$',table,re.M)
    require(len(rows)==24 and rows[-1][0]=='Total','Treatment-function layout drift')
    specialties=[dict(name=k,total=csv_int(n),within18_pct_tenths=tenths(p)) for k,n,p in rows[:-1]]
    _,n,p=rows[-1]
    percentile=re.search(r'^Oct-23 +[\d.]+ +([\d.]+) +([\d.]+)%$',trend,re.M)
    require(percentile is not None and percentile[2]==p, 'Original table2 agreement')
    return dict(total=csv_int(n),within18_pct_tenths=tenths(p),over_weeks=over,
                p92_weeks_tenths=tenths(percentile[1]),specialties=specialties)


def rounding_interval(total,pct_tenths):
    """Integer counts under nearest tenth of a percent, either boundary tie."""
    require(isinstance(total,int) and total>0 and isinstance(pct_tenths,int)
            and 0<=pct_tenths<=1000,'Invalid count or displayed percentage')
    low=max(0, -(-(2*pct_tenths-1)*total//2000))
    high=min(total, (2*pct_tenths+1)*total//2000)
    require(low<=high,'No integer realizes the displayed percentage')
    return [low,high]


def add_bounds(observed):
    n=observed['total']
    nat=rounding_interval(n,observed['within18_pct_tenths'])
    special=observed['specialties']
    require(len({x['name'] for x in special})==len(special),'Duplicate treatment function')
    require(sum(s['total'] for s in special)==n,'Disjoint treatment-function totals do not reconcile')
    sr=[rounding_interval(s['total'],s['within18_pct_tenths']) for s in special]
    sums=[sum(col) for col in zip(*sr)]
    within=[max(nat[0],sums[0]),min(nat[1],sums[1])]
    require(within[0]<=within[1], 'National and specialty rounded margins conflict')
    a,b,c,d=(observed['over_weeks'][str(k)] for k in LIMITS)
    require(0<=d<=c<=b<=a<=n-within[1], 'Non-nested observed long-wait counts')
    national=[a,n-nat[0]]
    primary=[a,n-within[0]]
    # This sensitivity assumes F(40)<.92, not that a binned published
    # estimate directly determines a patient-level order statistic.
    require(observed['p92_weeks_tenths']>400,'P92 sensitivity premise not motivated')
    conditional=[max(a,2*n//25+1),primary[1]]
    require(conditional[0]<=conditional[1], 'P92 conditional premise incompatible')
    def witness(longer):
        return {'18':within[0], '19':n-within[0]-longer,'41':longer-a,
                '53':a-b,'66':b-c,'79':c-d,'105':d}
    return dict(observed=observed,
                margins=dict(national_within18=nat,summed_specialty_within18=sums,joint_within18=within),
                bounds=dict(national_only_at_least40=national,joint_at_least40=primary,
                            conditional_at_least40=conditional),
                witnesses=dict(primary_low=witness(primary[0]),primary_high=witness(primary[1]),
                               conditional_low=witness(conditional[0])))


def report(sources):
    return add_bounds(extract(sources))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--sources',type=Path,required=True)
    cli.add_argument('--output',type=Path,required=True)
    args=cli.parse_args()
    args.output.write_text(json.dumps(report(args.sources),indent=2,sort_keys=True)+'\n',encoding='utf-8')
