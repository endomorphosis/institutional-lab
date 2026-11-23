"""Independently check the frozen transcription against exact Census XLSX bytes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from .report import HERE, REASONS, load

NS = {'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
COLUMNS = dict(zip(('total',)+REASONS, ('B','C','G','M','T','H','Q','R'), strict=True))
HEADERS = {
    'B4':'Total','C4':'Family-related reasons','G4':'Employment-related reasons',
    'M4':'Housing-related reasons','T4':'Other reasons',
    'H5':'New job or job transfer','Q5':'Cheaper housing3','R5':'Foreclosure/ eviction',
    'A3':'(Numbers in thousands)','A76':'Type of Move',
    'A77':'Intracounty','A79':'Intercounty',
}


def verify(path, year, release, table):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != release['sha256']:
        raise ValueError(f'{year}: workbook bytes differ from the pinned release')
    with ZipFile(path) as z:
        texts = ET.fromstring(z.read('xl/sharedStrings.xml'))
        sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    shared = [''.join(t.text or '' for t in x.findall('.//s:t',NS)) for x in texts]
    cells = {}
    for item in sheet.findall('.//s:c',NS):
        v = item.find('s:v',NS)
        if v is not None:
            cells[item.attrib['r']] = shared[int(v.text)] if item.get('t') == 's' else v.text
    for cell, expected in HEADERS.items():
        actual = ' '.join(cells[cell].strip().lstrip('.').split())
        if actual != expected:
            raise ValueError(f'{year}: heading check failed at {cell}: {actual}')
    for scope, r in (('intracounty',77),('domestic_intercounty',79)):
        for field, col in COLUMNS.items():
            if int(cells[f'{col}{r}']) != table[year,scope][field]:
                raise ValueError(f'{year}: count check failed at {col}{r}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook_2022',type=Path)
    parser.add_argument('workbook_2023',type=Path)
    args = parser.parse_args()
    sources = json.loads((HERE/'sources.json').read_text())
    table = load((HERE/'table13.csv').read_bytes())
    for year,path in (('2022',args.workbook_2022),('2023',args.workbook_2023)):
        verify(path,year,sources[year],table)
    print('Verified 32 numeric cells plus row and column labels against both hashed Census workbooks.')


if __name__=='__main__':
    main()
