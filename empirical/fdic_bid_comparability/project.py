"""Reproduce the numeric first-table projection from a pinned page snapshot."""
import argparse
import csv
from decimal import Decimal
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re

from replay import file_sha

HERE=Path(__file__).resolve().parent
HEAD=('id','winning','deposits','premium','discount_m','asset_display','asset_m',
      'discount_pct_display','discount_pct','no_share','commercial','combined','note','nonconforming','equity')

class FirstTable(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables=0
        self.row=[]
        self.cell=None
        self.rows=[]

    def handle_starttag(self,tag,attrs):
        if tag=='table':
            self.tables+=1
        if self.tables!=1:
            return
        if tag=='tr':
            self.row=[]
        if tag in ('td','th'):
            self.cell=[]
        if tag=='br' and self.cell is not None:
            self.cell.append(' ')

    def handle_endtag(self,tag):
        if self.tables!=1:
            return
        if tag in ('td','th') and self.cell is not None:
            self.row.append(' '.join(' '.join(self.cell).replace('\u200b','').split()))
            self.cell=None
        if tag=='tr':
            self.rows.append(self.row)

    def handle_data(self,value):
        if self.cell is not None:
            self.cell.append(value)

def money(token):
    m=re.fullmatch(r'\$(\d+(?:\.\d+)?)(B|MM)',token)
    if not m:
        return None
    n=Decimal(m[1])*(1000 if m[2]=='B' else 1)
    if n!=int(n):
        raise ValueError('not an integer million')
    return int(n)

def project(text):
    p=FirstTable()
    p.feed(text)
    header,*body=p.rows
    if len(header)!=13 or header[:6]!=['Bidder','Type of Transaction','Deposits Passing',
                                    'Deposit Premium','Asset Discount','Assets Purchased']:
        raise ValueError('unexpected first table')
    s=io.StringIO(newline='')
    w=csv.writer(s,lineterminator='\n')
    w.writerow(HEAD)
    i=0
    for cells in body:
        if cells[0]=='Other Bids:' and not any(cells[1:]):
            continue
        if len(cells)!=13 or cells[1]!='Purchase and Assumption':
            raise ValueError('unexpected bid row')
        who,_,deposits,premium,discount,assets,pct,*terms=cells
        if (i==0 and not who.startswith('Winning Bid:')) or (i>0 and who!='Other'):
            raise ValueError('unexpected winner or bidder label')
        if not (discount.startswith('(') and discount.endswith(')')):
            raise ValueError('expected discount magnitude in parentheses')
        d=money(discount[1:-1])
        if d is None:
            raise ValueError('unknown discount magnitude')
        w.writerow(('W' if i==0 else f'O{i:02d}','N' if i else 'Y',deposits,premium,d,
                    assets,money(assets),pct,int(pct[:-1]) if re.fullmatch(r'\d+%',pct) else None,*terms))
        i+=1
    if i!=10:
        raise ValueError('expected ten itemized P&A rows')
    return s.getvalue()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw',type=Path)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    source=json.loads((HERE/'sources.json').read_text(encoding='utf-8'))['bid_summary']
    if file_sha(args.raw)!=source['sha256'] or args.raw.stat().st_size!=source['bytes']:
        raise ValueError('raw bytes differ from pinned publisher representation')
    s=project(args.raw.read_text(encoding='utf-8'))
    if args.output:
        args.output.write_text(s,encoding='utf-8')
    else:
        print(s,end='')

if __name__=='__main__':
    main()
