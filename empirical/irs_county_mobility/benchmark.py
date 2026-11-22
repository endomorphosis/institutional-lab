"""Extract frozen public county endpoints without treating suppressed flows as zero."""
from fractions import Fraction
from pathlib import Path
from io import StringIO
import argparse
import csv
import hashlib
import json

DESIGN=Path(__file__).with_name('design.json')
DOMESTIC_TOTAL='97000'


def selected_rows(path, primary, panel):
    """The inflow file is destination-first; normalize both to origin, destination."""
    primary, other = str(primary),str(3-int(primary))
    with StringIO(path.read_bytes().removeprefix(b'\xef\xbb\xbf').decode('latin-1'), newline='') as f:
        reader=csv.DictReader(f)
        expected=[f'y{n}_{label}fips' for n in (primary,other) for label in ('state','county')]
        if reader.fieldnames is None or reader.fieldnames[:4]!=expected or 'n1' not in reader.fieldnames:
            raise ValueError('Unexpected IRS directional layout')
        kept={}
        for row in reader:
            focus=row[expected[0]]+row[expected[1]]
            partner=row[expected[2]]+row[expected[3]]
            if focus not in panel or partner not in {*panel,DOMESTIC_TOTAL}:
                continue
            key=(focus,partner) if primary=='1' else (partner,focus)
            if key in kept:
                raise ValueError(f'Duplicate county row: {key}')
            count=int(row['n1'])
            if count < 20:
                raise ValueError(f'Suppressed or invalid selected county row: {key}')
            kept[key]=count
        return kept


def build(outflow,inflow,panel):
    keys={(a,b) for a in panel for b in panel}
    if set(outflow)!=keys|{(a,DOMESTIC_TOTAL) for a in panel} or set(inflow)!=keys|{
            (DOMESTIC_TOTAL,b) for b in panel}:
        raise ValueError('Incomplete required county coverage')
    if any(outflow[k]!=inflow[k] for k in keys):
        raise ValueError('Duplicated IRS directional copies disagree')
    if any(type(v) is not int or v<20 for v in [*outflow.values(),*inflow.values()]):
        raise ValueError('Invalid required count')
    stats={}
    for a in panel:
        stay=outflow[a,a]
        out=outflow[a,DOMESTIC_TOTAL]
        inc=inflow[DOMESTIC_TOTAL,a]
        outgoing={b:outflow[a,b] for b in panel}
        incoming={b:inflow[b,a] for b in panel}
        for total,rows in ((out,outgoing),(inc,incoming)):
            outside=total+stay-sum(rows.values())
            if outside<0:
                raise ValueError('Within-panel cells exceed the domestic total')
            rows['outside']=outside
        stats[a]=dict(stay=stay, domestic_out=out,domestic_in=inc,domestic_net=inc-out,
                      origin_total=out+stay,destination_total=inc+stay,
                      outgoing=outgoing,incoming=incoming)
    return stats


def metric(reference, observed):
    if set(reference)!=set(observed):
        raise ValueError('County panels differ')
    cells={}
    for county in reference:
        a,b=reference[county],observed[county]
        outputs={}
        for label,total in [('outgoing','origin_total'),('incoming','destination_total')]:
            if set(a[label])!=set(b[label]):
                raise ValueError('County destination buckets differ')
            outputs[label]={k:str(abs(Fraction(a[label][k],a[total])-Fraction(b[label][k],b[total]))*100)
                            for k in a[label]}
        cells[county]=outputs
    error=[Fraction(v) for a in cells.values() for d in a.values() for v in d.values()]
    return dict(cell_absolute_percentage_point_errors=cells,
                macro_mean_absolute_percentage_point_error=str(sum(error)/len(error)))


def extract(out_path, in_path, *, expected=None):
    design=json.loads(DESIGN.read_text())
    hashes={k:hashlib.sha256(p.read_bytes()).hexdigest()
            for k,p in [('outflow',out_path),('inflow',in_path)]}
    if expected is not None and expected!=hashes:
        raise ValueError('Input source checksum mismatch')
    panel=design['panel']
    outflow, inflow = selected_rows(out_path,1,panel),selected_rows(in_path,2,panel)
    rows={d:[list(k)+[n] for k,n in sorted(items.items())]
          for d,items in [('outflow',outflow),('inflow',inflow)]}
    return dict(source_sha256=hashes, selected_rows=rows, counties=build(outflow,inflow,panel))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('outflow',type=Path)
    ap.add_argument('inflow',type=Path)
    a=ap.parse_args()
    d=json.loads(DESIGN.read_text())
    expected={k:v['sha256'] for k,v in d['sources_2022_2023'].items()}
    print(json.dumps(extract(a.outflow,a.inflow,expected=expected),indent=2,sort_keys=True))
